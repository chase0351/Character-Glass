"""Export the catalog's entry text and tables for the hosted site."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

import published_book_catalog
import published_spell_catalog
from book_source_refs import with_references
from serve_local import BOOKS, PROJECT, SPELL_CATALOG, LocalBookLibrary, extract_source, load_catalog


def check_embedded_catalogs(index, magic):
    expected = {
        published_book_catalog.MARKER: {
            entry_id: entry["readerBook"] for entry_id, entry in magic.items()
            if entry_id.startswith("published-magic:extra:")
        },
        published_spell_catalog.MARKER: {
            entry_id: entry["readerBook"] for entry_id, entry in SPELL_CATALOG.items()
        },
    }
    with index.open(encoding="utf-8") as source:
        for line in source:
            marker = next((marker for marker in expected if line.startswith(marker)), None)
            if marker is None:
                continue
            entries = json.loads(line[len(marker):].strip().removesuffix(";"))
            actual = {entry["id"]: entry["readerBook"] for entry in entries}
            if len(entries) != len(actual) or actual != expected[marker]:
                raise ValueError(f"Embedded catalog does not match the source registry: {marker.strip()}")
            del expected[marker]
            if not expected:
                return
    raise ValueError("The spell or supplemental item catalog is missing from index.html.")


def string_cells(cells):
    return isinstance(cells, (list, tuple)) and all(isinstance(cell, str) for cell in cells)


def check_source(record, result):
    if not isinstance(result, dict) or result.keys() - {"book", "edition", "printing", "sections", "incomplete", "sourceNote"}:
        raise ValueError("Unsupported source fields.")
    for key in ("book", "edition", "printing"):
        if not isinstance(result.get(key), str) or result[key] != record[key]:
            raise ValueError(f"Incorrect source citation field: {key}.")
    if "incomplete" in result and not isinstance(result["incomplete"], bool):
        raise ValueError("Invalid incomplete flag.")
    if result.get("sourceNote") is not None and not isinstance(result["sourceNote"], str):
        raise ValueError("Invalid source note.")
    sections = result.get("sections")
    if not isinstance(sections, (list, tuple)) or not sections:
        raise ValueError(result.get("sourceNote") or "No text or table sections found.")
    for section in sections:
        if not isinstance(section, dict) or section.keys() - {"page", "pageLabel", "title", "text", "table", "source"}:
            raise ValueError("Unsupported section fields.")
        if type(section.get("page")) is not int or section["page"] < 1:
            raise ValueError("Invalid source page.")
        for field in ("pageLabel", "title", "text"):
            if section.get(field) is not None and not isinstance(section[field], str):
                raise ValueError(f"Invalid section field: {field}.")
        citation = section.get("source")
        if citation is not None and (
            not isinstance(citation, dict) or citation.keys() != {"book", "edition", "printing"}
            or not all(isinstance(value, str) and value.strip() for value in citation.values())
        ):
            raise ValueError("Invalid referenced source citation.")
        table = section.get("table")
        if table is None:
            if not (section.get("text") or "").strip():
                raise ValueError("Empty source section.")
            continue
        if not isinstance(table, dict) or table.keys() - {"headers", "rows"}:
            raise ValueError("Unsupported table fields.")
        rows = table.get("rows")
        if not isinstance(rows, (list, tuple)) or not rows or not all(string_cells(row) for row in rows):
            raise ValueError("Invalid source table rows.")
        if table.get("headers") is not None and not string_cells(table["headers"]):
            raise ValueError("Invalid source table headers.")


def export(archive, output, pdf):
    index = PROJECT / "index.html"
    magic = load_catalog(index, index.stat().st_mtime_ns)
    check_embedded_catalogs(index, magic)
    if magic.keys() & SPELL_CATALOG.keys():
        raise ValueError("Duplicate spell and magic-item IDs.")
    grouped = defaultdict(list)
    for record in (magic | SPELL_CATALOG).values():
        grouped[record["readerBook"]].append(record)

    library = LocalBookLibrary(archive)
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    file_names = {f"{book_id}.json" for book_id in grouped}
    if output.exists() and any(not file.is_file() or file.name not in file_names for file in output.iterdir()):
        raise ValueError("The export directory contains files outside the current book catalog.")

    table_count = row_count = note_count = 0
    with TemporaryDirectory(dir=output.parent, prefix=".book-sources-export-") as directory:
        staging = Path(directory).resolve()
        if not staging.is_relative_to(output.parent):
            raise ValueError("The staging directory is outside the export's parent directory.")
        original = {}
        for book_id, records in sorted(grouped.items()):
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", book_id):
                raise ValueError(f"Invalid bundle ID: {book_id}")
            book = BOOKS[book_id]
            with pdf.open(library.path(book)) as document:
                context = {"records": records}
                for record in records:
                    original[record["id"]] = extract_source(book_id, book, document, record, context)

        for book_id, records in sorted(grouped.items()):
            entries = {}
            for record in records:
                entry_id = record["id"]
                result = with_references(entry_id, original[entry_id], original.__getitem__)
                try:
                    check_source(record, result)
                except ValueError as error:
                    raise ValueError(f"{book_id}, {entry_id}: {error}") from error
                entries[entry_id] = result
                note_count += bool(result.get("sourceNote"))
                for section in result["sections"]:
                    if (table := section.get("table")) is not None:
                        table_count += 1
                        row_count += len(table["rows"])
            with (staging / f"{book_id}.json").open("w", encoding="utf-8", newline="\n") as file:
                json.dump({"bookId": book_id, "entries": entries}, file, ensure_ascii=False, indent=2)
                file.write("\n")
            print(f"Prepared {book_id}: {len(entries):,} entries", flush=True)

        output.mkdir(exist_ok=True)
        for name in sorted(file_names):
            (staging / name).replace(output / name)

    size = sum((output / name).stat().st_size for name in file_names)
    print(f"Exported {len(magic):,} magic items and {len(SPELL_CATALOG):,} spells from {len(grouped)} books.")
    print(f"{table_count:,} tables, {row_count:,} rows, {note_count} source notes, {size:,} bytes.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path, help="root of the local D&D books archive")
    parser.add_argument("--output", type=Path, default=PROJECT / "book-sources", help="export directory")
    parser.add_argument("--pymupdf-path", type=Path, help="directory containing an existing PyMuPDF installation")
    args = parser.parse_args()
    if args.pymupdf_path:
        sys.path.insert(0, str(args.pymupdf_path.resolve(strict=True)))
    try:
        import pymupdf
    except ImportError:
        parser.error("Install PyMuPDF or pass --pymupdf-path to a local installation.")
    export(args.archive, args.output, pymupdf)


if __name__ == "__main__":
    main()
