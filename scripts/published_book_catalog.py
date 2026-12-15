"""Index additional published magic items without copying the source text."""

import argparse
from importlib import import_module
import json
from pathlib import Path
import re
import unicodedata


PROJECT = Path(__file__).resolve().parent.parent
MANIFEST_MODULES = (
    "odnd_extra_entries",
    "adnd1_extra_entries",
    "adnd2_tome_entries",
    "adnd2_adventure_entries",
    "adnd2_extra_entries",
    "adnd2_late_entries",
    "magic_encyclopedia_entries",
)
MARKER = "  const additionalBookItems = "
CLIENT_FIELDS = (
    "id", "readerBook", "name", "type", "edition", "book", "printing", "page",
    "endPage", "pageLabel", "intelligence", "intelligenceProfile", "originalEntryId", "bag",
)


def sources(module_names=MANIFEST_MODULES):
    result = {}
    for module_name in module_names:
        module = import_module(module_name)
        for book_id, book in module.BOOKS.items():
            if book_id in result or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", book_id):
                raise ValueError(f"Invalid or duplicate supplemental book ID: {book_id}")
            result[book_id] = book, module.extract
    return result


def normalized_name(value):
    value = unicodedata.normalize("NFKC", value).casefold()
    value = value.replace("’", "'").replace("–", "-").replace("−", "-").replace("&", " and ")
    return " ".join(re.findall(r"\w+|[+-](?=\d)", value))


def records(core, additional, *, id_prefix="published-magic:extra", deduplicate=True):
    known = {(record["edition"], normalized_name(record["name"])) for record in core.values()}
    result = {}
    for book_id, (book, _) in additional.items():
        for ordinal, item in enumerate(book["items"]):
            name = normalized_name(item["name"])
            identity = book["edition"], name
            if deduplicate and identity in known and not item.get("distinct"):
                continue
            key = str(item.get("key", ordinal))
            item_id = f"{id_prefix}:{book_id}:{key}"
            if item_id in result or len(item_id) > 180 or not re.fullmatch(r"[\w-]+", key, re.ASCII):
                raise ValueError(f"Invalid or duplicate supplemental item ID: {item_id}")
            end_page = item.get("endPage") or item["page"]
            if not isinstance(item["page"], int) or item["page"] < 1 or end_page < item["page"]:
                raise ValueError(f"Invalid printed page range for {item_id}")
            result[item_id] = {
                **item,
                **{key: book[key] for key in ("book", "edition", "printing")},
                "id": item_id,
                "readerBook": book_id,
                "endPage": end_page,
            }
            known.add(identity)
    return result


def sync_index(index, output, marker, items, fields):
    public = [{key: item[key] for key in fields if key in item} for item in items.values()]
    encoded = json.dumps(public, ensure_ascii=True, separators=(",", ":")).replace("<", r"\u003c")
    text = index.read_text(encoding="utf-8")
    if text.count(marker) != 1:
        raise ValueError("Could not find the catalog in the preview.")
    start = text.index(marker) + len(marker)
    end = text.index("\n", start)
    output.write_bytes((text[:start] + encoded + ";" + text[end:]).encode("utf-8"))
    return len(items)


def sync(index, output):
    from book_catalog import load_core_catalog

    items = records(load_core_catalog(index), sources())
    return sync_index(index, output, MARKER, items, CLIENT_FIELDS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, default=PROJECT / "index.html")
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    print(f"Indexed {sync(arguments.index, arguments.output):,} additional published magic items.")
