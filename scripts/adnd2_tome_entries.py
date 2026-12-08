"""Read selected magic-item descriptions and tables from the 1991 Tome of Magic."""

from collections import defaultdict
import json
from pathlib import Path
import re

from adnd_book_entries import Line, _as_sections, reading_text
from adnd_book_tables import ROLL, SourceTable


BOOK_ID = "adnd2-tome-of-magic"
PDF_PATH = "2nd Edition (AD&D)/Core/Tome of Magic (TSR2121).pdf"
MANIFEST = Path(__file__).with_name("adnd2_tome_catalog.json")
BOOKS = {
    BOOK_ID: {
        "filename": PDF_PATH, "book": "Tome of Magic", "edition": "2e", "printing": "1991",
        "offset": 1, "items": json.loads(MANIFEST.read_text(encoding="utf-8")),
    }
}
# Printed table positions in this printing, followed by the item and XP column starts.
TREASURE_TABLES = (
    (4, 123, 137, 241, 0, 89, 230),
    (5, 123, 273, 366, 0, 89, 230),
    (6, 123, 399, 491, 0, 89, 230),
    (7, 123, 535, 596, 0, 87, 230),
    (8, 123, 639, 702, 0, 87, 229),
    (8, 123, 100, 223, 1, 320, 465),
    (9, 123, 280, 351, 1, 321, 465),
    (10, 123, 394, 485, 1, 320, 465),
    (11, 123, 531, 710, 1, 319, 464),
    (12, 124, 152, 371, 0, 107, 252),
    (13, 124, 152, 383, 1, 340, 486),
)
# One clipping range can contain several tables printed side by side.
INLINE_TABLES = {
    "Oil of Elemental Plane Invulnerability": (
        (127, 0, 405, 474, ((63, 170, (112,)), (175, 280, (223,)))),
        (127, 0, 479, 552, ((63, 170, (105,)), (175, 280, (222,)))),
    ),
    "Ring of Elemental Metamorphosis": ((128, 1, 378, 435, ((342, 520, (435,)),)),),
    "Ring of Randomness": ((129, 0, 541, 632, ((66, 280, (118,)),)),),
    "Disintegration Chamber": ((136, 0, 617, 698, ((100, 280, (170,)),)),),
    "Teleportation Chamber": ((145, 0, 551, 635, ((86, 280, (155,)),)),),
}


def _column(x):
    return int(x >= 282)


def chapter_lines(doc, offset):
    for folio in range(125, 149):
        if folio == 126:
            continue  # This folio is an illustration without an item entry.
        pdf_page = doc[folio + offset - 1]
        page = []
        for block_number, block in enumerate(pdf_page.get_text("dict", flags=3)["blocks"]):
            for row in block.get("lines", ()):
                x, y, right, _ = row["bbox"]
                text = reading_text(row["spans"])
                if 86 <= y < 754 and text and not (y > 707 and text == str(folio)):
                    first = row["spans"][0]
                    page.append(Line(y, x, right, text, "Bold" in first["font"], block_number))
        for column in (0, 1):
            lines = [line for line in page if _column(line.x) == column]
            yield folio, column, sorted(lines, key=lambda line: (line.y, line.x))


def _location(folio, column, line):
    return (folio, column, round(line.y, 2), round(line.x, 2))


def _name_key(name):
    name = re.sub(r"\s+\([A-Za-z, ]+\)$", "", name)
    name = name.replace("Oils of Elemental Plane", "Oil of Elemental Plane")
    return " ".join(re.findall(r"\w+", name.casefold().replace("’", "'")))


def _printed_cells(words, column_edges):
    groups = []
    for word in sorted(words, key=lambda w: (w[3], w[0])):
        if not groups or word[3] - groups[-1][0][3] > 2.3:
            groups.append([word])
        else:
            groups[-1].append(word)
    result = []
    for line in groups:
        cells = [[] for _ in range(len(column_edges) + 1)]
        for word in sorted(line, key=lambda w: w[0]):
            cells[sum(word[0] >= edge for edge in column_edges)].append(word[4])
        result.append([" ".join(cell) for cell in cells])
    return result


def _cells_in_range(page, lo, hi, column, item_edge, xp_edge):
    # The PDF keeps some entire rows in a single text line. Word geometry
    # restores the original table columns.
    words = [word for word in page.get_text("words") if lo <= word[1] < hi and _column(word[0]) == column]
    rows = []
    for roll, name, xp in _printed_cells(words, (item_edge, xp_edge)):
        if ROLL.fullmatch(roll) and name:
            rows.append([roll, name, xp])
        elif rows and not roll and name:
            rows[-1][1] += " " + name
            if xp:
                rows[-1][2] = xp
    return rows


def _rolls(doc, offset):
    result = defaultdict(list)
    for number, folio, top, bottom, column, item_edge, xp_edge in TREASURE_TABLES:
        page = doc[folio + offset - 1]
        for row in _cells_in_range(page, top, bottom, column, item_edge, xp_edge):
            name = _name_key(row[1])
            if number == 5:
                name = "ring of " + name
            table = SourceTable(folio, ("D20 Roll", "Item", "XP Value"), (tuple(row),), f"Table {number}")
            result[name].append(table.section(table.rows))
    return result


def _print_inline_tables(page, folio, lo, hi, panels):
    groups = []
    for left, right, column_edges in panels:
        words = [word for word in page.get_text("words") if lo <= word[1] < hi and left <= word[0] < right]
        rows = _printed_cells(words, column_edges)
        heading = None
        if rows and " ".join(rows[0]).startswith("Table "):
            heading = " ".join(cell for cell in rows.pop(0) if cell)
        if len(rows) > 1:
            table = SourceTable(folio, tuple(rows[0]), tuple(tuple(row) for row in rows[1:]), heading or "")
            groups.append(table.section(table.rows))
    return groups


def _from_chapter(doc, offset, chapter, start, stop, tables):
    sections = []
    for folio, column, lines in chapter:
        if not start[:2] <= (folio, column) <= stop[:2]:
            continue
        selected = [line for line in lines if start <= _location(folio, column, line) < stop]
        for table_folio, table_column, top, bottom, panels in tables:
            if (folio, column) != (table_folio, table_column):
                continue
            sections.extend(_as_sections(folio, [line for line in selected if line.y < top]))
            pdf_page = doc[folio + offset - 1]
            sections.extend(_print_inline_tables(pdf_page, folio, top, bottom, panels))
            selected = [line for line in selected if line.y >= bottom]
        sections.extend(_as_sections(folio, selected))
    return sections


def extract(book_id, doc, record, offset, context):
    if book_id != BOOK_ID:
        raise KeyError(book_id)
    if "tome_chapter" not in context:
        context["tome_chapter"] = list(chapter_lines(doc, offset))
        context["tome_rolls"] = _rolls(doc, offset)
    start, stop = tuple(record["start"]), tuple(record["stop"])
    sections = _from_chapter(doc, offset, context["tome_chapter"], start, stop, INLINE_TABLES.get(record["name"], ()))
    if sections:
        sections.extend(context["tome_rolls"].get(_name_key(record["name"]), ()))
    return {"sections": sections, "incomplete": not sections}
