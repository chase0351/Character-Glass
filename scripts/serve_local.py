"""Serve magic-item and spell entries from the local D&D rulebooks."""

import argparse
from dataclasses import dataclass
from functools import lru_cache
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import sys
from threading import Lock, Thread
from urllib.parse import parse_qs, urlsplit

import adnd_book_entries
import adnd_book_tables
from book_source_refs import with_references
import odnd_book_entries
import published_book_catalog
import published_spell_catalog


LOOPBACK = "127.0.0.1"
APP_PORT = 4189
BOOK_PORT = 4213
READER_HEADER = "X-Character-Glass"
READER_VALUE = "local-book-reader"
ALLOWED_ORIGINS = frozenset(f"http://{host}:{APP_PORT}" for host in (LOOPBACK, "localhost"))
PROJECT = Path(__file__).resolve().parent.parent
ORIGINAL_EDITION = Path("1st Edition (ODD, D&D Basic, AD&D)") / " D&D Original Edition"
PREMIUM = Path("Premium Editions")
PDF_LOCK = Lock()


@dataclass(frozen=True)
class Book:
    filename: Path
    offset: int
    title: str


CORE_BOOKS = {
    "odnd-monsters-treasure": Book(
        ORIGINAL_EDITION / "ODnD_Monsters_and_Treasure.pdf", 1,
        "Dungeons & Dragons, Book II: Monsters & Treasure",
    ),
    "odnd-greyhawk": Book(ORIGINAL_EDITION / "ODnD_Greyhawk.pdf", 1, "Supplement I: Greyhawk"),
    "odnd-blackmoor": Book(ORIGINAL_EDITION / "ODnD_Blackmoor.pdf", 4, "Supplement II: Blackmoor"),
    "odnd-eldritch-wizardry": Book(
        ORIGINAL_EDITION / "ODnD_Eldritch_Wizardy.pdf", 4, "Supplement III: Eldritch Wizardry"
    ),
    "adnd1-dmg": Book(
        PREMIUM / "1st Edition" / "Dungeon Masters Guide (Premium Edition).pdf", 1,
        "Dungeon Masters Guide",
    ),
    "adnd2-dmg": Book(
        PREMIUM / "2nd Edition" / "Dungeon Master Guide Revised  (Premium Edition).pdf", 1,
        "Dungeon Master Guide",
    ),
}
BOOKS = CORE_BOOKS.copy()
ADDITIONAL_SOURCES = published_book_catalog.sources()
SPELL_SOURCES = published_spell_catalog.sources()
SPELL_CATALOG = published_spell_catalog.records(SPELL_SOURCES)
if ADDITIONAL_SOURCES.keys() & SPELL_SOURCES.keys():
    raise ValueError("Spell and magic-item sources must have distinct IDs.")
SOURCE_EXTRACTORS = ADDITIONAL_SOURCES | SPELL_SOURCES
for book_id, (source, _) in SOURCE_EXTRACTORS.items():
    if book_id in BOOKS:
        raise ValueError(f"Duplicate source book: {book_id}")
    BOOKS[book_id] = Book(Path(source["filename"]), source.get("offset", 0), source["book"])


def catalog_key(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def load_core_catalog(index):
    """Use the preview's catalog so client and reader share the same item IDs."""
    titles = {book.title: book_id for book_id, book in CORE_BOOKS.items()}
    with index.open(encoding="utf-8") as source:
        rows = next((line for line in source if line.lstrip().startswith('const books = [{"edition":"OD&D"')), None)
    if rows is None:
        raise RuntimeError("The preview's magic-item catalog could not be loaded.")
    records = {}
    for group in json.loads(rows.strip()[len("const books = "):-1]):
        edition, title, printing = (group[key] for key in ("edition", "book", "printing"))
        book_id = titles[title]
        prefix = f"published-magic:{catalog_key(edition)}:{catalog_key(title)}"
        for ordinal, (name, kind, page, end_page, *_) in enumerate(group["items"]):
            if name.strip().casefold() == "bag of holding":
                continue
            item_id = f"{prefix}:{ordinal}"
            records[item_id] = {
                "id": item_id, "readerBook": book_id, "name": name, "type": "shields" if kind == "shield" else kind,
                "edition": edition, "book": title, "printing": printing, "page": page, "endPage": end_page,
            }

    # The catalog presents these as separate selectable sizes.
    bags = (
        ("odd", "odnd-monsters-treasure", "OD&D", "1974", 36),
        ("1e", "adnd1-dmg", "1e", "1979 text, 2012 Premium", 138),
        ("2e", "adnd2-dmg", "2e", "1995 revised text, 2013 Premium", 214),
    )
    for size_prefix, reader_book, edition, printing, page in bags:
        variants = ("",) if edition == "OD&D" else ("I", "II", "III", "IV")
        for variant in variants:
            suffix = f":{variant}" if variant else ""
            item_id = f"published-magic:bag:{size_prefix}{suffix}"
            title = BOOKS[reader_book].title
            records[item_id] = {
                "id": item_id, "readerBook": reader_book, "type": "containers",
                "name": "Bag of Holding" + (f" · Type {variant}" if variant else ""),
                "edition": edition, "book": f"AD&D {title}" if variant else title,
                "printing": printing, "page": page, "endPage": page,
            }
    return records


@lru_cache(maxsize=2)
def load_catalog(index, version):
    core = load_core_catalog(index)
    return core | published_book_catalog.records(core, ADDITIONAL_SOURCES)


def extract_source(book_id, book, document, record, context):
    """Extract the same entry and citation for the reader and static export."""
    if book_id in SOURCE_EXTRACTORS:
        _, extract = SOURCE_EXTRACTORS[book_id]
        result = extract(book_id, document, record, book.offset, context)
    elif record["edition"] == "OD&D":
        result = odnd_book_entries.extract(book_id, document, record, book.offset, context)
    else:
        result = adnd_book_entries.extract(book_id, document, record, book.offset, context)
        result = adnd_book_tables.supplement(document, record, book.offset, context, result)
        sections = result.get("sections", [])
        if sections and all(section.get("table") for section in sections):
            sections.extend(adnd_book_entries.general_sections(book_id, document, record, book.offset, context))
    return {**result, **{key: record[key] for key in ("book", "edition", "printing")}}


class LocalBookLibrary:
    def __init__(self, archive):
        self.archive = archive.resolve(strict=True)
        self.contexts = {}

    def path(self, book):
        path = (self.archive / book.filename).resolve(strict=True)
        if not path.is_file() or not path.is_relative_to(self.archive):
            raise FileNotFoundError
        return path

    def read(self, book_id, item_id):
        index = PROJECT / "index.html"
        catalog_version = index.stat().st_mtime_ns
        catalog = SPELL_CATALOG if item_id.startswith("published-spell:") else load_catalog(index, catalog_version)
        record = catalog[item_id]
        if record["readerBook"] != book_id:
            raise KeyError(item_id)
        with PDF_LOCK:
            def read_entry(entry_id):
                return self._read_entry(catalog[entry_id], catalog, catalog_version)

            return with_references(item_id, read_entry(item_id), read_entry)

    def _read_entry(self, record, catalog, catalog_version):
        book_id = record["readerBook"]
        book = BOOKS[book_id]
        path = self.path(book)
        stat = path.stat()
        version = stat.st_mtime_ns, stat.st_size, catalog_version
        current_version, context = self.contexts.get(book_id, (None, {}))
        if current_version != version:
            context = {"records": [row for row in catalog.values() if row["readerBook"] == book_id]}
            self.contexts[book_id] = version, context
        with PDF.open(path) as document:
            return extract_source(book_id, book, document, record, context)


def source_request(target):
    url = urlsplit(target)
    _, _, book = url.path.partition("/source/")
    if url.path != "/source/" + book or book not in BOOKS:
        raise KeyError
    query = parse_qs(url.query, strict_parsing=True, keep_blank_values=True, max_num_fields=4)
    if query.keys() - {"id", "page", "end", "item"} or any(len(values) != 1 for values in query.values()):
        raise ValueError("Invalid rulebook request.")
    item_id = query.get("id", [""])[0]
    if not (item_id.startswith(("published-magic:", "published-spell:")) and len(item_id) <= 180):
        raise ValueError("Invalid published entry ID.")
    return book, item_id


class BookReaderHandler(BaseHTTPRequestHandler):
    def permitted_origin(self):
        origin = self.headers.get("Origin")
        if self.headers.get("Host") == f"{LOOPBACK}:{BOOK_PORT}" and origin in ALLOWED_ORIGINS:
            return origin
        return None

    def response(self, status, payload=None, origin=None):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else b""
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if origin:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            if self.command == "OPTIONS":
                self.send_header("Access-Control-Allow-Methods", "GET")
                self.send_header("Access-Control-Allow-Headers", READER_HEADER)
                if self.headers.get("Access-Control-Request-Private-Network") == "true":
                    self.send_header("Access-Control-Allow-Private-Network", "true")
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_OPTIONS(self):
        origin = self.permitted_origin()
        if (not origin or self.headers.get("Access-Control-Request-Method") != "GET"
                or self.headers.get("Access-Control-Request-Headers", "").strip().lower() != READER_HEADER.lower()):
            self.response(HTTPStatus.FORBIDDEN, {"error": "Use the local Character Glass preview."})
            return
        self.response(HTTPStatus.NO_CONTENT, origin=origin)

    def do_GET(self):
        origin = self.permitted_origin()
        if not origin or self.headers.get(READER_HEADER) != READER_VALUE:
            self.response(HTTPStatus.FORBIDDEN, {"error": "Use the local Character Glass preview."})
            return
        if self.path == "/status":
            self.response(HTTPStatus.OK, {"reader": "entry-text", "pid": os.getpid()}, origin)
            return
        try:
            request = source_request(self.path)
            result = self.server.library.read(*request)
        except (KeyError, FileNotFoundError):
            self.response(HTTPStatus.NOT_FOUND, {"error": "This item or source book is unavailable."}, origin)
        except ValueError:
            self.response(HTTPStatus.BAD_REQUEST, {"error": "This source citation is unavailable."}, origin)
        except (RuntimeError, OSError):
            self.response(HTTPStatus.SERVICE_UNAVAILABLE, {"error": "The local reader could not open this book."}, origin)
        else:
            self.response(HTTPStatus.OK, result, origin)

    def log_request(self, code="-", size="-"):
        # Avoid logging the items and pages a player reads.
        pass


class PreviewHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if urlsplit(self.path).path not in ("/", "/index.html"):
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        with (PROJECT / "index.html").open("rb") as source:
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(source.seek(0, 2)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            source.seek(0)
            while chunk := source.read(1024 * 1024):
                self.wfile.write(chunk)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path, help="root of the local D&D books archive")
    parser.add_argument("--pymupdf-path", type=Path, help="directory containing an existing PyMuPDF installation")
    parser.add_argument("--books-only", action="store_true", help="use an already running preview on port 4189")
    args = parser.parse_args()
    if args.pymupdf_path:
        sys.path.insert(0, str(args.pymupdf_path.resolve(strict=True)))
    global PDF
    try:
        import pymupdf as PDF
    except ImportError:
        parser.error("Install PyMuPDF or pass --pymupdf-path to a local installation.")
    library = LocalBookLibrary(args.archive)
    with ThreadingHTTPServer((LOOPBACK, BOOK_PORT), BookReaderHandler) as reader:
        reader.library = library
        print(f"Local book reader listening on {LOOPBACK}:{BOOK_PORT}", flush=True)
        if args.books_only:
            reader.serve_forever()
            return
        with ThreadingHTTPServer((LOOPBACK, APP_PORT), PreviewHandler) as preview:
            thread = Thread(target=reader.serve_forever, daemon=True)
            thread.start()
            print(f"Character Glass listening on {LOOPBACK}:{APP_PORT}", flush=True)
            try:
                preview.serve_forever()
            finally:
                reader.shutdown()
                thread.join()


if __name__ == "__main__":
    main()
