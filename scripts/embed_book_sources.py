"""Embed validated, per-book PDF extracts in the standalone Character Glass app."""

import argparse
from base64 import b64encode, b64decode
from collections import defaultdict
import gzip
import json
from pathlib import Path
import re

from book_catalog import PROJECT, SPELL_CATALOG, load_catalog
from export_book_sources import check_embedded_catalogs, check_source


START = b"<!-- Character Glass book extracts -->"
END = b"<!-- End book extracts -->"


def build(index, directory, check=False):
    magic = load_catalog(index, index.stat().st_mtime_ns)
    check_embedded_catalogs(index, magic)
    groups = defaultdict(dict)
    for record in (magic | SPELL_CATALOG).values():
        groups[record["readerBook"]][record["id"]] = record

    original = index.read_bytes()
    if original.count(START) != 1 or original.count(END) != 1:
        raise ValueError("Expected one book extracts block in index.html.")
    prefix, block = original.split(START)
    current, suffix = block.split(END)
    embedded = dict(re.findall(rb'id="cg-book-([a-z0-9-]+)">([A-Za-z0-9+/=]+)</script>', current))
    lines = []
    for book_id, records in sorted(groups.items()):
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", book_id):
            raise ValueError(f"Invalid book ID {book_id}")
        bundle = json.loads((directory / f"{book_id}.json").read_text(encoding="utf-8"))
        entries = bundle["entries"]
        if bundle["bookId"] != book_id or records.keys() != entries.keys():
            raise ValueError(f"Catalog mismatch for {book_id}")
        for key, record in records.items():
            check_source(record, entries[key])

        # Reuse unchanged streams across Python and zlib versions.
        key = book_id.encode("ascii")
        data = embedded.get(key)
        if not data or json.loads(gzip.decompress(b64decode(data))) != entries:
            raw = json.dumps(entries, ensure_ascii=False, separators=(",", ":")).encode()
            data = b64encode(gzip.compress(raw, compresslevel=9, mtime=0))
        lines.append(b'<script type="application/octet-stream" id="cg-book-' + key + b'">' + data + b'</script>')

    packed = b"\n" + b"\n".join(lines) + b"\n"
    if current.replace(b"\r\n", b"\n") != packed:
        if check:
            raise ValueError("Run scripts/embed_book_sources.py to update the embedded book entries.")
        if index.read_bytes() != original:
            raise RuntimeError("The app changed while packing the book entries.")
        index.write_bytes(prefix + START + packed + END + suffix)
    print(f"Verified {len(magic):,} magic items and {len(SPELL_CATALOG):,} spells in {len(groups)} books.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify all entries without updating the app")
    parser.add_argument("--index", type=Path, default=PROJECT / "index.html")
    parser.add_argument("--sources", type=Path, default=PROJECT / "book-sources")
    args = parser.parse_args()
    build(args.index, args.sources, args.check)
