"""Serve verified rules and index rows from The Magic Encyclopedia volumes."""

from copy import deepcopy
import json
from pathlib import Path


MANIFEST = json.loads(
    Path(__file__).with_name("magic_encyclopedia_verified.json").read_text(encoding="utf-8")
)
BOOKS = MANIFEST["magicItems"]
SPELL_BOOKS = MANIFEST["spells"]
INDEX_REFERENCES = {
    f"published-magic:extra:{book_id}:{item['key']}": item["originalEntryId"]
    for book_id, book in BOOKS.items()
    for item in book["items"]
    if "originalEntryId" in item
}


def extract(book_id, doc, record, offset, context):
    if book_id not in BOOKS and book_id not in SPELL_BOOKS:
        raise KeyError(book_id)
    sections = deepcopy(record["sections"])
    excerpt = {"sections": sections}
    reference = record.get("originalReference")
    if reference and not any(section.get("source") for section in sections):
        excerpt["sourceNote"] = (
            f"The encyclopedia points to {reference['book']}, p. {reference['page']}."
        )
    return excerpt
