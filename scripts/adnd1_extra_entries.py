"""Read indexed AD&D 1e supplement entries from the owner's local books."""

from collections import defaultdict
import json
from pathlib import Path
import re

from adnd_book_entries import Line, _as_sections, reading_text
from adnd_book_tables import horizontal_rows, page_lines


BOOKS = {}
manifest = Path(__file__).with_name("adnd1_extra_catalog.json")
if manifest.exists():
    BOOKS = json.loads(manifest.read_text(encoding="utf-8"))


# Cuts separate the printed columns, including pages with centred folios.
LAYOUTS = {
    "adnd1-unearthed-arcana": ((291,), 29, 748),
    "adnd1-oriental-adventures": ((299,), 47, 730),
    "adnd1-greyhawk-adventures": ((287,), 48, 707),
    "adnd1-the-magister": ((195, 382), 73, 718),
    "adnd1-dungeons-of-dread": ((285,), 26, 750),
    "adnd1-moonshae": ((195, 383), 48, 710),
    "adnd1-temple-elemental-evil": ((207, 396), 75, 713),
    "adnd1-the-sentinel": ((275,), 75, 630),
    "adnd1-the-gauntlet": ((280,), 76, 731),
}


MAGISTER_PRINT = str.maketrans({"Æ": "’", "ô": "“", "ö": "”", "ù": "—"})
MAGISTER_RUNNING_HEADS = {
    "Armor", "Clothing", "Miscellaneous Magic Items", "Miscellaneous Magical Items",
    "Potions", "Rings", "ROdS, Staves, and Wands", "Rods, Staves, and Wands", "Swords", "Weapons",
}


def page_columns(book_id, doc, offset, page):
    """Return the printed line geometry without collecting image data."""
    paper = doc[page + offset - 1]
    cuts, top, bottom = LAYOUTS[book_id]
    columns = [[] for _ in range(len(cuts) + 1)]
    seen = set()
    for index, block in enumerate(paper.get_text("dict", flags=3)["blocks"]):
        for row in block.get("lines", ()):
            spans = row["spans"]
            x, y, right, _ = row["bbox"]
            if not (top <= y < bottom) or not spans:
                continue
            if book_id == "adnd1-unearthed-arcana":
                # This printing uses the Symbol minute glyph without a Unicode map.
                spans = [dict(span, text=span["text"].replace("�", "′")) if span["font"] == "Symbol" else span
                         for span in spans]
            text = reading_text(spans)
            if not text or text.strip(" .").isdigit() and abs(x - paper.rect.width / 2) < 12:
                continue
            if book_id in ("adnd1-the-magister", "adnd1-moonshae"):
                if book_id == "adnd1-the-magister" and y < 107 and text in MAGISTER_RUNNING_HEADS:
                    continue
                text = text.translate(MAGISTER_PRINT)
            locator = (round(y, 2), round(x, 2), text)
            if locator in seen:
                continue
            seen.add(locator)
            column = sum(x >= cut for cut in cuts)
            columns[column].append((y, Line(spans[0]["origin"][1], x, right, text,
                                           all("Bold" in span["font"] or span["font"].endswith("-Bd")
                                               for span in spans), index), spans))
    return [sorted(lines, key=lambda line: (line[0], line[1].x)) for lines in columns]


def body_sections(book_id, doc, offset, record, context):
    data = context.setdefault("first_edition_extra_pages", {})
    fragments = record.get("body", ())
    sections = []
    for start, end in fragments:
        for page in range(start[0], end[0] + 1):
            if page not in data:
                data[page] = page_columns(book_id, doc, offset, page)
            for column, rows in enumerate(data[page]):
                where = (page, column)
                if not start[:2] <= list(where) <= end[:2]:
                    continue
                lines = [line for y, line, _ in rows if start <= [page, column, round(y, 2)] < end]
                sections.extend(_as_sections(page, lines))
    return sections


TABLE_LABEL = re.compile(r"^(?:TABLE )?III\.[A-H](?:\.\d+)?\.", re.I)
ROLL_START = re.compile(r"^(\d{1,3}(?:[-–−]\d{1,3})?(?:\*+)?)(?=\s|$)")


def arcana_tables(doc, offset):
    """Read the new treasure tables, accounting for typeset lines that join cells."""
    tables = {}
    for page in range(84, 90):
        for column in range(2):
            rows = horizontal_rows([line for line in page_lines(doc[page + offset - 1])
                                    if int(line.x >= 293) == column])
            headers = [i for i, row in enumerate(rows) if row[0].text == "Dice" and
                       len(row) > 1 and row[1].text == "Result"]
            for i in headers:
                title = next((row[0].text for row in reversed(rows[max(0, i - 4):i])
                              if TABLE_LABEL.match(row[0].text)), "")
                label = TABLE_LABEL.match(title)
                if not label:
                    continue
                heading = label[0].removeprefix("TABLE ").upper()
                if heading not in ("III.A.2.", "III.B.2.", "III.C.2.", "III.D.",
                                   "III.D.2.", "III.E.6.", "III.E.7.", "III.F.2.",
                                   "III.G.2.", "III.H.2."):
                    continue
                head = rows[i]
                names = [line.text for line in head]
                for j, name in enumerate(names):
                    if name.startswith(("Point Value", "Sale Value")):
                        prefix = next((line.text for line in rows[i - 1]
                                       if abs(line.x - head[j].x) < 23 and
                                       line.text in ("Experience", "G.P.")), "")
                        if prefix:
                            names[j] = f"{prefix} {name}"
                cuts = [line.x - 11 for line in head[1:]]
                data = []
                previous_y = head[0].y
                for row in rows[i + 1:]:
                    if (row[0].y - previous_y > 18 or row[0].text.startswith(("*", "Dice"))
                            or TABLE_LABEL.match(row[0].text)):
                        break
                    values = [""] * len(names)
                    match = ROLL_START.match(row[0].text) if row[0].x <= cuts[0] else None
                    for j, line in enumerate(row):
                        if j == 0 and match:
                            values[0] = match[0]
                            value = line.text[match.end():].strip()
                            if value:
                                values[1] = value
                            continue
                        c = sum(line.x >= cut for cut in cuts)
                        values[c] = " ".join(part for part in (values[c], line.text) if part)
                    if match and values[1]:
                        data.append(values)
                    elif data and not values[0]:
                        for col, value in enumerate(values):
                            if value:
                                data[-1][col] = " ".join(part for part in (data[-1][col], value) if part)
                    else:
                        break
                    previous_y = row[0].y
                if data:
                    tables[heading] = (page, title, names, data)
    return tables


def oriental_tables(doc, offset):
    page = 133
    rows = horizontal_rows([line for line in page_lines(doc[page + offset - 1]) if line.x > 315])
    data = []
    for row in rows:
        roll = ROLL_START.match(row[0].text)
        if len(row) == 2 and roll and roll.end() == len(row[0].text) and row[1].x > 360:
            data.append([row[0].text, row[1].text.replace("Biwaof", "Biwa of")])
    return {"86": (page, "Table 86: ORIENTAL MAGICAL ITEMS", [], data)}


def magister_tables(doc, offset):
    """Read the named-item rolls printed on the book's unpaginated front cover."""
    lines = page_lines(doc[offset - 1])
    coordinates = {
        "Rare Item Table": ((39, 203, 579, 668), (224, 405, 78, 361)),
        "Very Rare Item Table": ((224, 405, 384, 662),),
        "Unique Item Table": ((409, 601, 128, 589),),
    }
    tables = {}
    for name, parts in coordinates.items():
        data = []
        for x1, x2, y1, y2 in parts:
            rows = horizontal_rows([line for line in lines if x1 <= line.x < x2 and y1 <= line.y < y2])
            for row in rows:
                first, *rest = row
                roll = ROLL_START.match(first.text) if first.x < x1 + 12 else None
                if roll:
                    value = " ".join(part for part in [first.text[roll.end():].strip(), *(line.text for line in rest)] if part)
                    data.append([roll[0], value])
                elif data and first.x >= x1 + 20:
                    value = " ".join(line.text for line in row)
                    if data[-1][1].endswith("-") and value[:1].islower():
                        data[-1][1] = data[-1][1][:-1] + value
                    else:
                        data[-1][1] = " ".join(part for part in (data[-1][1], value) if part)
        tables[name] = (1, name, [], [[roll, value.translate(MAGISTER_PRINT)] for roll, value in data])
    return tables


def dread_tables(doc, offset):
    folio = 183
    rows = horizontal_rows([line for line in page_lines(doc[folio + offset - 1])
                            if line.x >= 322 and 76 <= line.y < 165])
    data = []
    for row in rows:
        values = ["", ""]
        for line in row:
            column = int(line.x >= 450)
            if line.text != values[column]:
                values[column] = " ".join(part for part in (values[column], line.text) if part)
        data.append(values)
    return {"Demonomicon spells": (folio, "", data[0], data[1:])} if data else {}


def temple_tables(doc, offset):
    folio = 128
    rows = horizontal_rows([line for line in page_lines(doc[folio + offset - 1])
                            if 220 < line.x < 580 and 588 < line.y < 639])
    data = [[line.text for line in row] for row in rows]
    tables = {"Elemental Power Gems": (folio, "", data[0], data[1:])} if data else {}
    folio = 127
    rows = horizontal_rows([line for line in page_lines(doc[folio + offset - 1])
                            if line.x < 207 and 113 < line.y < 700])
    roll_labels = {"716-77": "76-77", "9145": "91-95", "96*99": "96-99"}
    data = []
    for row in rows:
        first, *rest = row
        if first.x < 59:
            label = roll_labels.get(first.text, first.text)
            if not ROLL_START.fullmatch(label):
                continue
            data.append([label, " ".join(line.text for line in rest)])
        elif data:
            line = " ".join(cell.text for cell in row)
            last = data[-1][1]
            data[-1][1] = last + ("" if last.endswith("-") else " ") + line
    if data:
        tables["Wand results"] = (folio, "", [], data)
    return tables


def gauntlet_tables(doc, offset):
    folio = 28
    original = [line.text for line in sorted(page_lines(doc[folio + offset - 1]), key=lambda cell: cell.y)
                if 325 <= line.x < 363 and 230 <= line.y < 290]
    # The right column is printed as artwork in this scan. These are the six
    # numbers read from the original table after checking the scan at 400%.
    gained = ("5", "4", "3", "2", "1", "0")
    titles = [line.text for line in sorted(page_lines(doc[folio + offset - 1]), key=lambda cell: cell.x)
              if 307 <= line.x < 485 and 209 <= line.y < 222]
    if len(original) != len(gained) or len(titles) != 2:
        return {}
    return {"Gauntlet powers": (folio, "", titles, list(zip(original, gained)))}


TABLE_READERS = {
    "adnd1-unearthed-arcana": arcana_tables,
    "adnd1-oriental-adventures": oriental_tables,
    "adnd1-the-magister": magister_tables,
    "adnd1-dungeons-of-dread": dread_tables,
    "adnd1-temple-elemental-evil": temple_tables,
    "adnd1-the-gauntlet": gauntlet_tables,
}


def extract(book_id, doc, record, offset, context):
    sections = body_sections(book_id, doc, offset, record, context)
    if sections and record.get("sourceHeading"):
        sections[0]["title"] = record["sourceHeading"]
    refs = record.get("tables", ())
    if refs:
        if "first_edition_extra_tables" not in context:
            context["first_edition_extra_tables"] = TABLE_READERS[book_id](doc, offset)
        tables = context["first_edition_extra_tables"]
        grouped = defaultdict(list)
        for table_key, index in refs:
            if table_key in tables and index < len(tables[table_key][3]):
                grouped[table_key].append(tables[table_key][3][index])
        for key, rows in grouped.items():
            page, title, headers, _ = tables[key]
            table = {"rows": rows}
            if headers:
                table["headers"] = headers
            section = {"page": page, "table": table}
            if title:
                section["title"] = title
            if book_id == "adnd1-the-magister":
                section["pageLabel"] = "Inside front cover (unpaginated)"
            sections.append(section)
    if book_id == "adnd1-unearthed-arcana" and refs and not record.get("body"):
        notes = []
        if record["type"] == "armor":
            notes.append(([88, 1, 634], [88, 1, 646]))
            if re.search(r" \+[345]$", record["name"]):
                notes.append(([104, 0, 505], [104, 0, 527]))
        elif record["name"].startswith("Scimitar "):
            notes.append(([89, 1, 681], [89, 1, 684]))
        elif any(key == "III.G.2." for key, _ in refs):
            notes.append(([89, 0, 478], [89, 0, 511]))
        sections.extend(body_sections(book_id, doc, offset, {"body": notes}, context))
    return {"sections": sections, "incomplete": not sections}
