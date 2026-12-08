"""Extract Faiths & Avatars spell entries from the original local PDF."""

import json
from pathlib import Path
import re

from adnd_book_entries import Line, _as_sections, reading_text


BOOK_ID = "adnd2-spells-faiths-and-avatars"
BOOKS = {
    BOOK_ID: {
        "filename": "2nd Edition (AD&D)/Forgotten Realms/Faiths & Avatars.pdf",
        "book": "Faiths & Avatars",
        "edition": "2e",
        "printing": "1996",
        "offset": 1,
        "items": json.loads(Path(__file__).with_name("adnd2_faiths_spell_catalog.json").read_text(encoding="utf-8")),
    },
}

# The first title is misrecognized in the OCR text layer. Its spelling is
# confirmed by the printed spell index and every subsequent in-book citation.
HEADING_CORRECTIONS = {(65, "Probing Ann"): "Probing Arm"}
SPELL_FIELDS = re.compile(r"^(?:Sphere|Range|Components|Duration|Casting Time|Area of Effect|Saving Throw):\s*(.*)$")


def _lines(doc, folio, offset, context):
    cache = context.setdefault("faiths_spell_layout", {})
    if folio not in cache:
        lines = []
        page = doc[folio + offset - 1]
        for number, block in enumerate(page.get_text("dict", flags=3)["blocks"]):
            for row in block.get("lines", ()):
                x, y, right, _ = row["bbox"]
                text = reading_text(row["spans"])
                letters = re.sub(r"[^a-z]", "", text.casefold())
                if not text or not (23 <= y < 724) or x < 0 or (y >= 707 and "pantheon" in letters):
                    continue
                if y > 700 and not re.search(r"[a-zA-Z]{2}", text):
                    continue
                for (page_number, ocr), title in HEADING_CORRECTIONS.items():
                    if folio == page_number and text.startswith(ocr + " ("):
                        text = title + text[len(ocr):]
                font = row["spans"][0]["font"]
                lines.append(Line(y, x, right, text, "Bold" in font, number))
        cache[folio] = lines
    return cache[folio]


def _spell_sections(folio, lines):
    """Keep the printed spell-stat fields in a two-column table."""
    indexed = sorted(lines, key=lambda line: (line.y, line.x))
    fields = [line for line in indexed if SPELL_FIELDS.match(line.text)]
    if not fields:
        return _as_sections(folio, lines)
    start, end = fields[0].y, fields[-1].y
    rows = []
    used = set(fields)
    for field in fields:
        label, _, initial = field.text.partition(":")
        cells = [line for line in indexed if abs(line.y - field.y) <= 1.7
                 and line.x > field.x + 24 and line is not field]
        used.update(cells)
        value = " ".join(part for part in (initial.strip(), *(cell.text for cell in cells)) if part)
        rows.append([label + ":", value])
    if not all(row[1] for row in rows) or any(
        line not in used and start - 1.7 <= line.y <= end + 1.7 for line in indexed
    ):
        return _as_sections(folio, lines)
    title = _as_sections(folio, [line for line in indexed if line.y < start - 1.7])
    data = {"page": folio, "table": {"headers": ["Field", "Value"], "rows": rows}}
    body = _as_sections(folio, [line for line in indexed if line.y > end + 1.7])
    return [*title, data, *body]


def extract(book_id, doc, record, offset, context):
    if book_id != BOOK_ID:
        raise KeyError(book_id)
    start, stop = tuple(record["start"]), tuple(record["stop"])
    sections = []
    for folio in range(start[0], stop[0] + 1):
        lines = _lines(doc, folio, offset, context)
        for column in (0, 1):
            selected = [line for line in lines if column == int(line.x >= 266)
                        and start <= (folio, column, round(line.y, 2)) < stop]
            if selected:
                sections.extend(_spell_sections(folio, selected))
    return {"sections": sections, "incomplete": not sections}
