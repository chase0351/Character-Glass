"""Map catalog IDs to print sources at export time."""

from dataclasses import dataclass
from functools import lru_cache
import json
from pathlib import Path
import re

import adnd_book_entries
import adnd_book_tables
import odnd_book_entries
import published_book_catalog
import published_spell_catalog


PROJECT = Path(__file__).resolve().parent.parent
ORIGINAL_EDITION = Path("1st Edition (ODD, D&D Basic, AD&D)") / " D&D Original Edition"
PREMIUM = Path("Premium Editions")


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
    """Match the standalone app's catalog IDs."""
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
    """Extract one entry, its tables and the original citation."""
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


def book_path(archive, book):
    root = archive.resolve(strict=True)
    path = (root / book.filename).resolve(strict=True)
    if not path.is_file() or not path.is_relative_to(root):
        raise FileNotFoundError(book.filename)
    return path
