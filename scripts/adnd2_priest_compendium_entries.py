"""Serve visually proofread excerpts from the scanned Priest's Spell Compendium."""

from copy import deepcopy
import json
from pathlib import Path


BOOKS = json.loads(Path(__file__).with_name("adnd2_priest_compendium_catalog.json").read_text(encoding="utf-8"))


def extract(book_id, doc, record, offset, context):
    if book_id not in BOOKS:
        raise KeyError(book_id)
    return {"sections": deepcopy(record["proofreadSections"])}
