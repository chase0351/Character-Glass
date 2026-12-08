"""Read published OD&D spells from the local Premium Edition rulebooks."""

import json
from pathlib import Path
import re

from adnd_book_entries import Line, _as_sections, reading_text


ARCHIVE_FOLDER = "1st Edition (ODD, D&D Basic, AD&D)/ D&D Original Edition/"
CATALOG = json.loads(Path(__file__).with_name("odnd_spell_catalog.json").read_text(encoding="utf-8"))
SOURCES = (
    ("odnd-spells-men-and-magic", "Dungeons & Dragons, Book I: Men & Magic",
     "ODD - Book 1, Men and Magic (Premium Edition).pdf", 3, "core"),
    ("odnd-spells-greyhawk", "Supplement I: Greyhawk",
     "ODD - Book 4, Greyhawk (Premium Edition).pdf", 2, "greyhawk"),
    ("odnd-spells-eldritch-wizardry", "Supplement III: Eldritch Wizardry",
     "ODD - Book 6, Eldritch Wizardry (Premium Edition).pdf", 5, "eldritch"),
    ("odnd-spells-gods-demi-gods-heroes", "Supplement IV: Gods, Demi-Gods & Heroes",
     "ODnD_Gods_Demi-Gods_Heroes.pdf", 3, "gods"),
)
BOOKS = {
    book_id: {
        "filename": ARCHIVE_FOLDER + filename, "book": title, "edition": "OD&D",
        "printing": "1976" if category == "gods" else "Premium Edition",
        "offset": offset, "items": CATALOG[category],
    }
    for book_id, title, filename, offset, category in SOURCES
}

# Printed table regions and column boundaries keyed by the entry's opening folio.
EFFECT_TABLES = {
    ("odnd-spells-men-and-magic", "Contact Higher Plane", 29): (29, 145, 279, (100, 177, 272, 327), 10),
    ("odnd-spells-greyhawk", "Symbol", 26): (27, 14, 100, (148,), 6),
    ("odnd-spells-greyhawk", "Prismatic Wall", 29): (29, 78, 321, (118, 183), 7),
}
SUBHEADING = re.compile(r"^(?:[1-9](?:st|nd|rd|th) Level:?|Magic-Users:?|Clerics(?: \(Druids\))?:?)$")
NUMBERED = re.compile(r"^\d+\.\s*")
GREYHAWK = "odnd-spells-greyhawk"


def _layout(doc, folio, offset, context):
    cached = context.setdefault("odnd_spell_layout", {})
    if folio not in cached:
        page = doc[folio + offset - 1]
        lines = []
        for block_index, block in enumerate(page.get_text("dict", flags=3)["blocks"]):
            for line in block.get("lines", ()):
                x, y, right, _ = line["bbox"]
                source = line["spans"]
                text = reading_text(source)
                if not text or (y > 569 and text == str(folio)):
                    continue
                font = source[0]["font"].lower()
                lines.append(Line(y, x, right, text, "bold" in font or "oblique" in font, block_index))
        cached[folio] = (lines, page.get_text("words"))
    return cached[folio]


def _table_cells(words, top, bottom, edges):
    groups = []
    for word in sorted((word for word in words if top <= word[1] < bottom), key=lambda word: (word[3], word[0])):
        if not groups or word[3] - groups[-1][0][3] > 2.8:
            groups.append([word])
        else:
            groups[-1].append(word)
    result = []
    for group in groups:
        cells = [[] for _ in range(len(edges) + 1)]
        for word in sorted(group, key=lambda word: word[0]):
            cells[sum(word[0] >= edge for edge in edges)].append(word[4])
        result.append([" ".join(parts) for parts in cells])
    return result


def _effect_table(doc, offset, context, spec):
    folio, top, bottom, edges, row_count = spec
    _, words = _layout(doc, folio, offset, context)
    raw = _table_cells(words, top, bottom, edges)
    if not raw:
        return None
    headers, *body = raw
    rows = []
    for row in body:
        if row[0]:
            rows.append(row)
        elif rows:
            rows[-1] = [" ".join(part for part in (old, new) if part) for old, new in zip(rows[-1], row)]
    if len(rows) != row_count or not all(headers[1:]):
        return None
    return {"page": folio, "table": {"headers": headers, "rows": rows}}


def _summoning_tables(doc, offset, context, level):
    _, first = _layout(doc, 64, offset, context)
    _, second = _layout(doc, 65, offset, context)
    columns = (168, 216, 349)
    tables = {
        1: [(64, first, 35, 187, columns, 0, 12)],
        2: [(64, first, 35, 187, columns, 2, 12)],
        3: [(64, first, 198, 351, (280,), 0, 12)],
        4: [(64, first, 362, 527, columns, 0, 13), (65, second, 20, 101, columns, 0, 7)],
        5: [(64, first, 362, 527, columns, 2, 13), (65, second, 20, 101, columns, 2, 7)],
        6: [(65, second, 112, 240, columns, 0, 10), (65, second, 124, 240, columns, 2, 10)],
    }
    sections = []
    for folio, words, top, bottom, edges, start, count in tables[level]:
        cells = _table_cells(words, top, bottom, edges)
        rows = [row[start:start + 2] for row in cells if row[start + 1].isdigit()]
        if len(rows) != count or any(not name for name, _ in rows):
            raise ValueError(f"Invalid monster level {level} table on page {folio}")
        if sections and sections[-1]["page"] == folio:
            sections[-1]["table"]["rows"].extend(rows)
        else:
            sections.append({
                "page": folio,
                "title": "Monster Level Table",
                "table": {"headers": [str(level), "Die"], "rows": rows},
            })
    if [int(row[1]) for section in sections for row in section["table"]["rows"]] != list(
        range(1, 13 if level <= 3 else 21)
    ):
        raise ValueError(f"Missing rows for the monster level {level} table")
    return sections


def _list_row(doc, offset, context, record):
    folio, y, left, right, number = record["listRow"]
    _, words = _layout(doc, folio, offset, context)
    title = " ".join(
        word[4] for word in sorted(words, key=lambda word: word[0])
        if abs(word[1] - y) < 2.25 and left <= word[0] < right
    )
    name = NUMBERED.sub("", title).strip()
    if not name:
        return None
    return {
        "page": folio, "title": f"Spells Table · Level {record['level']}",
        "table": {"headers": ["No.", "Spell"], "rows": [[number, name]]},
    }


def _greyhawk_corrections(doc, offset, context, record):
    name = record["name"]
    if record["type"] == "Cleric" and name == "Symbol":
        table = _effect_table(doc, offset, context, EFFECT_TABLES[(GREYHAWK, "Symbol", 26)])
        return [table] if table else []
    clips = {"Extension III": (150, 161), "Speak With Dead": (169, 186), "Holy Word": (188, 204)}
    if name not in clips:
        return []
    top, bottom = clips[name]
    lines, _ = _layout(doc, 67, offset, context)
    notes = [line for line in lines if 75 < line.x and top <= line.y < bottom]
    if name == "Extension III" and notes:
        section = notes[0].text.partition(" Add to ")[0]
        sections = [{"page": 67, "title": "Corrections", "text": section}]
    else:
        sections = _as_sections(67, notes, "Corrections")
    if name == "Holy Word":
        table = _effect_table(doc, offset, context, (67, 204, 252, (166, 234, 281), 3))
        if table:
            sections.append(table)
    return sections


def _cleric_gate(doc, offset, context):
    lines, _ = _layout(doc, 67, offset, context)
    notes = [line.text for line in lines if line.x > 75 and (
        140 <= line.y < 149 or 160 <= line.y < 169
    )]
    if len(notes) != 2:
        return []
    errata = {"page": 67, "title": "Corrections", "text": notes[0] + "\n\n" + notes[1].removeprefix("spells: ")}
    reference = next(item for item in BOOKS[GREYHAWK]["items"]
                     if item["type"] == "Magic-User" and item["name"] == "Gate")
    body = [section for section in extract(GREYHAWK, doc, reference, offset, context)["sections"]
            if not section.get("title", "").startswith("Spells Table")]
    if body:
        body[0]["title"] = "Referenced Magic-User entry"
    return [errata, *body]


def extract(book_id, doc, record, offset, context):
    if book_id not in BOOKS:
        raise KeyError(book_id)
    if book_id == GREYHAWK and record["key"] == "cleric-7-gate":
        sections = _cleric_gate(doc, offset, context)
        return {"sections": sections, "incomplete": not sections}
    first, last = tuple(record["start"]), tuple(record["stop"])
    spec = EFFECT_TABLES.get((book_id, record["name"], first[0]))
    table = _effect_table(doc, offset, context, spec) if spec else None
    sections = []
    for folio in range(first[0], last[0] + 1):
        lines, _ = _layout(doc, folio, offset, context)
        selection = [
            line for line in lines
            if first <= (folio, round(line.y, 2)) < last and not SUBHEADING.fullmatch(line.text)
        ]
        if book_id == GREYHAWK and folio == 24:
            continue  # The folio between these spell pages is a full-page illustration.
        if table and folio == table["page"]:
            sections.extend(_as_sections(folio, [line for line in selection if line.y < spec[1]]))
            sections.append(table)
            selection = [line for line in selection if line.y >= spec[2]]
        sections.extend(_as_sections(folio, selection))
    if book_id == GREYHAWK:
        match = re.fullmatch(r"Monster Summoning (I|II|III|IV|V|VI)", record["name"])
        if match:
            level = ("I", "II", "III", "IV", "V", "VI").index(match[1]) + 1
            sections.extend(_summoning_tables(doc, offset, context, level))
    if sections and "listRow" in record:
        if entry := _list_row(doc, offset, context, record):
            sections.append(entry)
    if sections and book_id == GREYHAWK:
        sections.extend(_greyhawk_corrections(doc, offset, context, record))
    return {"sections": sections, "incomplete": not sections}
