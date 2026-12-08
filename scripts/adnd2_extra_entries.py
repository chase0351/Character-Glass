"""Read supplemental second-edition magic entries from the local PDFs."""

import re
from dataclasses import dataclass
from pathlib import Path

from encyclopedia_magica_entries import extract_indexed_encyclopedia, indexed_books


ARTIFACTS = "adnd2-book-of-artifacts"
VOLO = "adnd2-volos-all-things-magical"
SEVEN_SISTERS = "adnd2-the-seven-sisters"
NETHERIL = "adnd2-netheril-encyclopedia-arcana"
ENCYCLOPEDIA_PREFIX = "adnd2-encyclopedia-magica-"
TESSDATA = Path("D:/Program Files/PDFgear/tessdata")
ARTIFACT_STARTS = (
    (11, "Acorn of Wo Mai"), (12, "All-Knowing Eye of Yasmin Sira"),
    (13, "Apparatus"), (16, "Artifurnace"), (17, "Axe of the Dwarvish Lords"),
    (19, "Axe of the Emperors"), (21, "Baba Yaga's Hut"), (24, "Blackjammer's Cutlass"),
    (25, "Book with No End"), (27, "Codex of the Infinite Planes"),
    (28, "Coin of Jisan the Bountiful"), (29, "Crystal of the Ebon Flame"),
    (30, "Cup and Talisman of Al'Akbar"), (32, "Death Rock"), (33, "Hammer of Gesen"),
    (35, "Hand and Eye of Vecna"), (37, "Herald of Mei Lung"),
    (38, "Heward's Mystical Organ"), (42, "Horn of Change"),
    (43, "Invulnerable Coat of Arnd"), (44, "Iron Bow of Gesen"),
    (45, "Iron Flask of Tuerny the Merciless"), (46, "Ivory Chain of Pao"),
    (48, "Jacinth of Inestimable Beauty"), (49, "Johydee's Mask"),
    (50, "Kuroth's Quill"), (52, "Mace of Cuthbert"), (53, "Machine of Lum the Mad"),
    (58, "Mighty Servant of Leuk-o"), (61, "Monocle of Bagthalos"),
    (63, "Obsidian Man of Urik"), (65, "Orbs of Dragonkind"),
    (77, "Psychometron of Nerad"), (78, "Queen Ehlissa's Marvelous Nightingale"),
    (79, "Recorder of Ye'Cind"), (80, "Regalia of Might"), (90, "Ring of Gaxx"),
    (91, "Rod of Seven Parts"), (93, "Rod of Teeth"), (95, "Scepter of the Sorcerer-Kings"),
    (97, "Seal of Jafar al-Samal"), (98, "Silencer of Bodach"), (100, "Sword of Kas"),
    (101, "Teeth of Dahlver-Nar"), (103, "Throne of the Gods"), (105, "Triad of Betrayal"),
)
APPENDIX_NUMBERS = {
    139: (10,), 140: (11,), 141: (12, 13), 142: (14,), 143: (15, 16),
    144: (17,), 145: (18,), 146: (19,), 147: (20, 21), 148: (22,),
    149: (23,), 150: (24,), 151: (25,), 152: (26,), 153: (27, 28),
    154: (29, 30), 155: (31,), 157: (32,), 158: (33,),
}
TABLE_REF = re.compile(r"\bTable\s+(\d{1,2})\b", re.I)


def chapter_items(starts, end):
    locators = [locator for _, _, locator in starts] + [end]
    return [
        {
            "name": name,
            "type": item_type,
            "page": start[0],
            "endPage": locators[index + 1][0],
            "key": f"p{start[0]}-{start[1]}-{start[2]}",
            "start": start,
            "stop": locators[index + 1],
            **({"intelligence": "artifact"} if item_type == "artifacts" else {}),
        }
        for index, (name, item_type, start) in enumerate(starts)
    ]


VOLO_ARTIFACTS = (
    ("Beacon of Light", (95, 1, 512)), ("Blood of Lathander", (96, 1, 476)),
    ("Chessmen of Ultham-Urre", (97, 1, 507)), ("Crenshinibon the Crystal Shard", (99, 0, 550)),
    ("Crown of Horns", (101, 0, 287)), ("Cyrinishad", (102, 1, 342)),
    ("Dawnstone", (103, 1, 90)), ("Death Moon Orb", (104, 0, 455)),
    ("The Dragonking’s Eye", (105, 0, 88)), ("Gatekeeper’s Crystal", (106, 1, 596)),
    ("Guardian’s Tear", (108, 1, 93)), ("Iron Helm of Heroes", (109, 1, 513)),
    ("Living Gem", (110, 1, 99)), ("Ring of Winter", (112, 0, 98)),
    ("Scepter of Savras", (113, 0, 434)), ("Starym Moonblade", (114, 1, 318)),
    ("Thakorsil’s Seat", (116, 1, 644)), ("Tear of Selûne", (118, 1, 97)),
    ("Windwalker Amulet", (120, 0, 401)), ("Wyvern Crown of Cormyr", (121, 1, 434)),
    ("Yuthla the Eye of the Beholder", (123, 0, 215)), ("Zeladazar the Ghost Sword", (124, 0, 614)),
)
VOLO_RINGS = chapter_items((
    ("Ring of Burning", "rings", (67, 0, 363)), ("Ring of Coldfire", "rings", (67, 0, 469)),
    ("Ring of Night", "rings", (67, 0, 563)), ("Ring of Scribes", "rings", (67, 1, 268)),
    ("Ring of Stone", "rings", (67, 1, 405)), ("Ring of the Tshala", "rings", (67, 1, 584)),
    ("Ring of Wayfaring", "rings", (68, 0, 386)),
), (68, 0, 480))
VOLO_ITEMS = [
    *chapter_items((
        ("Latheebree’s Folio of Reversal", "miscellaneous", (64, 1, 586)),
        ("Latheebree’s Pantograph Pages", "miscellaneous", (65, 0, 442)),
    ), (65, 1, 652)),
    *VOLO_RINGS,
    *chapter_items((
        ("Helm of Zulae", "miscellaneous", (69, 0, 101)),
        ("Luck Medallion of Tymora", "miscellaneous", (69, 1, 101)),
        ("Thunderstaff", "staves", (69, 1, 314)),
    ), (74, 0, 0)),
    *chapter_items((
        ("Weirdstone", "miscellaneous", (78, 1, 207)),
        ("Wonderful Throne", "miscellaneous", (78, 1, 439)),
        ("Zarangan", "miscellaneous", (79, 0, 532)),
    ), (81, 0, 91)),
    *chapter_items((
        ("Annath’s Draft", "potions", (84, 0, 375)),
        ("The Flame Elixir", "potions", (84, 1, 485)),
        ("Halaster’s Quaff", "potions", (85, 1, 213)),
        ("The Great Elixir", "potions", (86, 0, 492)),
    ), (87, 0, 264)),
    *chapter_items(tuple((name, "artifacts", locator) for name, locator in VOLO_ARTIFACTS), (125, 1, 441)),
]
SISTERS_ITEMS = chapter_items((
    ("Alustriel’s Sword Pendant", "miscellaneous", (106, 1, 385)),
    ("Dove’s Harp", "miscellaneous", (108, 0, 487)),
    ("Laeral’s Spell Shield", "shields", (109, 0, 289)),
    ("Laeral’s Storm Armor", "armor", (109, 0, 637)),
    ("Qilué’s Blast Scepter", "rods", (109, 1, 637)),
    ("Qilué’s Singing Sword", "weapons", (110, 1, 324)),
    ("Spellstar", "miscellaneous", (111, 0, 237)),
    ("Staff of Silverymoon", "staves", (111, 0, 625)),
    ("Storm’s Garter", "miscellaneous", (112, 1, 299)),
), (113, 0, 0))
NETHERIL_ITEMS = [
    *chapter_items((
        ("Amulet of the Archwizard", "miscellaneous", (3, 1, 273)),
        ("Fjord’s Stave of Sentience", "staves", (3, 1, 500)),
        ("Mantles", "miscellaneous", (4, 0, 28)),
        ("Ioulaum’s Mantle", "miscellaneous", (4, 0, 550)),
        ("Karsus’s Mantle", "miscellaneous", (4, 0, 594)),
        ("Shadow’s Mantle", "miscellaneous", (4, 0, 648)),
        ("Fortressmantle", "miscellaneous", (4, 1, 32)),
        ("Spielepelzmantle", "miscellaneous", (4, 1, 88)),
        ("Mistress Mask", "miscellaneous", (4, 1, 146)),
        ("Ring of the Archwizard", "rings", (4, 1, 257)),
        ("Robe of the Archwizard", "miscellaneous", (4, 1, 474)),
        ("Rod of Multiport", "rods", (4, 1, 574)),
    ), (5, 0, 0)),
    *chapter_items((
        ("Chardalyn", "miscellaneous", (5, 0, 136)),
        ("Congenio’s Pebble", "miscellaneous", (5, 0, 445)),
        ("Halavar’s Universal Pantograph", "miscellaneous", (6, 1, 631)),
        ("Lefeber’s Enchanter", "miscellaneous", (7, 0, 619)),
        ("Mythallar", "miscellaneous", (7, 1, 563)),
        ("Nether Scrolls", "scrolls", (8, 0, 210)),
        ("Netherpelter", "miscellaneous", (8, 1, 532)),
        ("Skimmers", "miscellaneous", (9, 0, 191)),
        ("Storm Star", "weapons", (9, 0, 499)),
    ), (10, 0, 0)),
]


def encyclopedia_book(volume, items):
    numerals = ("I", "II", "III", "IV")
    return {
        "filename": f"2nd Edition (AD&D)/Accessories/Encyclopedia Magica Volume {volume}.pdf",
        "book": f"Encyclopedia Magica, Volume {numerals[volume - 1]}",
        "edition": "2e",
        "printing": "1994" if volume == 1 else "1995",
        "offset": 1 - 416 * (volume - 1),
        "items": items,
    }


BOOKS = {
    ARTIFACTS: {
        "filename": "2nd Edition (AD&D)/Core/Book of Artifacts.pdf",
        "book": "Book of Artifacts",
        "edition": "2e",
        "printing": "1993",
        "offset": 3,
        "items": [
            {
                "name": name,
                "type": "artifacts",
                "page": page,
                "endPage": (ARTIFACT_STARTS[index + 1][0] - 1) if index + 1 < len(ARTIFACT_STARTS) else 106,
                "key": f"p{page}",
                "distinct": True,
                "intelligence": "artifact",
            }
            for index, (page, name) in enumerate(ARTIFACT_STARTS)
        ],
    },
    VOLO: {
        "filename": "2nd Edition (AD&D)/Forgotten Realms/Volo's Guide to all Things Magical.pdf",
        "book": "Volo’s Guide to All Things Magical",
        "edition": "2e",
        "printing": "1996",
        "offset": 1,
        "items": VOLO_ITEMS,
    },
    SEVEN_SISTERS: {
        "filename": "2nd Edition (AD&D)/Forgotten Realms/FOR6 - The Seven Sisters.pdf",
        "book": "The Seven Sisters",
        "edition": "2e",
        "printing": "1995",
        "offset": 1,
        "items": SISTERS_ITEMS,
    },
    NETHERIL: {
        "filename": "2nd Edition (AD&D)/Forgotten Realms/Netheril Empire of Magic Boxed Set.pdf",
        "book": "Netheril: Encyclopedia Arcana",
        "edition": "2e",
        "printing": "1996",
        "offset": 132,
        "items": NETHERIL_ITEMS,
    },
    f"{ENCYCLOPEDIA_PREFIX}1": encyclopedia_book(1, [{
        "name": "Abacus of Calculation", "type": "miscellaneous", "page": 25,
        "key": "abacus-of-calculation", "clip": (15, 40, 207, 184),
        "corrections": (("wooden balis.", "wooden balls."),),
    }]),
    f"{ENCYCLOPEDIA_PREFIX}2": encyclopedia_book(2, [{
        "name": "Dust of Revealing", "type": "miscellaneous", "page": 422,
        "key": "dust-of-revealing", "clip": (16, 37, 207, 224),
    }, {
        "name": "Dust of Tracelessness", "type": "miscellaneous", "page": 423,
        "key": "dust-of-tracelessness", "clip": (16, 433, 207, 631),
        "corrections": (("1dl2+12", "1d12+12"),),
    }]),
    f"{ENCYCLOPEDIA_PREFIX}3": encyclopedia_book(3, [{
        "name": "Pillow of Regeneration", "type": "miscellaneous", "page": 838,
        "key": "pillow-of-regeneration", "clip": (24, 94, 210, 275), "ocr": True,
    }]),
    f"{ENCYCLOPEDIA_PREFIX}4": encyclopedia_book(4, [{
        "name": "Aric’s Staff of Power", "type": "staves", "page": 1273,
        "key": "arics-staff-of-power", "clip": (28, 86, 210, 238),
        "corrections": (("XPValue:", "XP Value:"), ("G P Value:", "GP Value:"),
                        ("continuallight,fire", "continual light, fire")),
    }]),
}


for book_id, indexed_items in indexed_books().items():
    if book_id not in BOOKS or not book_id.startswith(ENCYCLOPEDIA_PREFIX):
        raise ValueError(f"Unknown Encyclopedia Magica volume: {book_id}")
    legacy = {item["key"]: {**item, "distinct": True} for item in BOOKS[book_id]["items"]}
    items = {item["key"]: item for item in indexed_items}
    for key, item in legacy.items():
        if key not in items or "sections" not in items[key]:
            items[key] = item
    BOOKS[book_id]["items"] = list(items.values())


@dataclass(frozen=True)
class SourceLine:
    x: float
    y: float
    text: str


def clean(text):
    return text.translate(str.maketrans({"ﬁ": "fi", "ﬂ": "fl", "\u00ad": ""}))


def page_lines(page):
    return [
        SourceLine(line["bbox"][0], line["bbox"][1], text)
        for block in page.get_text("dict", flags=3)["blocks"]
        for line in block.get("lines", ())
        if (text := clean("".join(span["text"] for span in line["spans"])).strip())
    ]


def page_number(page, offset):
    return page + offset - 1


def table_rows(lines, first_y, maximum_y, lower_x, column_x, upper_x):
    """Associate each printed roll with the result lines alongside it."""
    rolls = []
    powers = []
    for line in lines:
        if not (first_y <= line.y < maximum_y and lower_x <= line.x < upper_x):
            continue
        if line.x >= column_x - 4:
            powers.append(line)
            continue
        cells = re.fullmatch(r"(\d{1,3}(?:[-–]\d{1,3})?)(?:\s{3,}(.+))?", line.text)
        if cells:
            rolls.append(SourceLine(line.x, line.y, cells[1]))
            if cells[2]:
                powers.append(SourceLine(column_x, line.y, cells[2]))
    rolls.sort(key=lambda line: line.y)
    powers.sort(key=lambda line: line.y)
    rows = []
    for index, roll in enumerate(rolls):
        next_y = rolls[index + 1].y - 2 if index + 1 < len(rolls) else maximum_y
        values = [line for line in powers if roll.y - 2 <= line.y < next_y]
        result = []
        prior_y = roll.y
        for line in values:
            if line.y - prior_y > 15:
                break
            result.append(line.text)
            prior_y = line.y
        if result:
            rows.append([roll.text, "\n".join(result)])
    return rows


def table_section(page, title, headers, rows):
    return {"page": page, "title": title, "table": {"headers": headers, "rows": rows}}


def artifact_power_tables(doc, offset):
    tables = {}
    for printed, numbers in APPENDIX_NUMBERS.items():
        page = doc[page_number(printed, offset)]
        lines = page_lines(page)
        headers = sorted(
            (line for line in lines if line.text == "Die Roll"), key=lambda line: line.x
        )
        for number, roll_header in zip(numbers, headers):
            power_header = next(
                (line for line in lines if line.text == "Power" and line.x > roll_header.x
                 and abs(line.y - roll_header.y) < 2),
                None,
            )
            if not power_header:
                continue
            upper_x = page.rect.width + 1
            if len(headers) == 2 and roll_header == headers[0]:
                upper_x = headers[1].x - 8
            if number in (25, 26):
                continuation_x = 315 if number == 25 else 281
                rows = table_rows(lines, roll_header.y + 3, 707, roll_header.x - 2,
                                  power_header.x, continuation_x)
                result_x = 372 if number == 25 else 330
                rows.extend(table_rows(lines, roll_header.y - 2, 707, continuation_x,
                                       result_x, upper_x))
            else:
                rows = table_rows(lines, roll_header.y + 3, 707, roll_header.x - 2,
                                  power_header.x, upper_x)
            if rows:
                tables[number] = table_section(printed, f"Table {number}", ["Die Roll", "Power"], rows)
    return tables


def artifact_inline_tables(printed, lines):
    if printed == 57:
        rows = table_rows(lines, 191, 347, 307, 362, 535)
        return [table_section(printed, "Table 2: Machine Failure", ["d100", "Results"], rows)]
    if printed == 40:
        rows = table_rows(lines, 469, 511, 291, 372, 523)
        return [table_section(printed, "Bad Reviews", ["d10 Roll", "Result"], rows)]
    return []


def extract_artifact(doc, record, offset, context):
    sections = []
    table_refs = set()
    for printed in range(record["page"], record.get("endPage", record["page"]) + 1):
        page = doc[page_number(printed, offset)]
        lines = page_lines(page)
        text = "\n".join(line.text for line in lines
                         if not (line.y > 685 and line.text == str(printed))).strip()
        if text:
            sections.append({"page": printed, "text": text})
            table_refs.update(int(value) for value in TABLE_REF.findall(text))
        sections.extend(table for table in artifact_inline_tables(printed, lines) if table["table"]["rows"])
    if "artifact_power_tables" not in context:
        context["artifact_power_tables"] = artifact_power_tables(doc, offset)
    sections.extend(context["artifact_power_tables"][number]
                    for number in sorted(table_refs) if number in context["artifact_power_tables"])
    if record["page"] == 38:
        return {
            "sections": sections,
            "incomplete": True,
            "sourceNote": "Appendix C on printed p. 159 records the organ’s stop settings and songs in musical notation.",
        }
    return {"sections": sections, "incomplete": not sections}


VOLO_CHARACTERS = str.maketrans({
    "Æ": "’", "ù": "—", "ò": "•", "ô": "“", "ö": "”", "√": "û",
    "╫": "×", "╜": "½", "Θ": "é", "░": "°", "Ö": "™", "û": "–",
    "«": "®", "⌐": "©",
})
VOLO_ELIXIR_TABLES = {
    (84, 0, 375): (84, 463, 580, 26, 57, 268),
    (84, 1, 485): (85, 93, 204, 26, 58, 268),
    (85, 1, 213): (85, 365, 601, 291, 332, 560),
    (86, 0, 492): (86, 93, 507, 288, 322, 560),
}


def in_table(line, printed, table):
    return (table and printed == table[0] and table[1] <= line.y < table[2]
            and table[3] <= line.x < table[-1])


def excerpt_between(doc, offset, start, stop, corrections, table_spans=()):
    sections = []
    for printed in range(start[0], stop[0] + 1):
        page = doc[page_number(printed, offset)]
        lines = sorted(page_lines(page), key=lambda line: (int(line.x >= 268), line.y, line.x))
        text = "\n".join(line.text.translate(corrections) for line in lines
                         if start <= (printed, int(line.x >= 268), round(line.y)) < stop
                         and not any(in_table(line, printed, table) for table in table_spans)
                         and not (line.y > 718 and (
                             line.text == str(printed) or line.text.endswith("Magical Items")
                             or "Magical Items of the Seven" in line.text
                             or line.text.startswith("Magical Items •")
                         ))).strip()
        if text:
            sections.append({"page": printed, "text": text})
    return sections


def extract_volo(doc, record, offset):
    start = tuple(record["start"])
    table = VOLO_ELIXIR_TABLES.get(start)
    table_spans = (table,) if table else ()
    sections = excerpt_between(doc, offset, start, tuple(record["stop"]), VOLO_CHARACTERS, table_spans)
    if table:
        printed, y_start, y_stop, x_start, x_column, x_stop = table
        page = doc[page_number(printed, offset)]
        lines = [SourceLine(line.x, line.y, line.text.translate(VOLO_CHARACTERS)) for line in page_lines(page)]
        rows = table_rows(lines, y_start + 12, y_stop, x_start, x_column, x_stop)
        if rows:
            sections.append(table_section(printed, "", ["d100 Roll", "Elixir Result"], rows))
    if record["type"] == "rings" and record["page"] in (67, 68):
        sections.extend(excerpt_between(doc, offset, (66, 0, 301), (67, 0, 363), VOLO_CHARACTERS))
    return {"sections": sections, "incomplete": not sections}


NETHERIL_CHARACTERS = str.maketrans({"Æ": "’", "‚": ","})
NETHERIL_TABLE_FOLIOS = {
    (4, 0, 28): ((4, 197, 496, 37, 90, 268),),
    (5, 0, 445): ((6, 32, 88, 81, 145, 267),
                  (6, 101, 270, 33, 78, 267),
                  (6, 277, 714, 33, 78, 267),
                  (6, 33, 283, 308, 355, 560),
                  (6, 287, 625, 307, 355, 560)),
    (9, 0, 499): ((9, 614, 664, 50, 107, 268),),
}


def netheril_roll_rows(lines, span, result_columns, number_y):
    _, y_start, y_stop, x_start, _, x_stop = span
    rows = []
    results = []
    for line in sorted(lines, key=lambda line: (line.y, line.x)):
        if not (y_start <= line.y < y_stop and x_start <= line.x < x_stop):
            continue
        column = sum(line.x >= x for x in result_columns)
        if not column:
            if number_y is not None and line.y < number_y:
                continue
            value = line.text
            if value == "85438":
                value = "85-88"
            elif value == "2 1-24":
                value = "21-24"
            if re.fullmatch(r"[\d-]+|Post-\s*1365", value):
                rows.append([line.y, value, *[""] * len(result_columns)])
        else:
            results.append((column, line))
    for column, line in results:
        row = next((row for row in reversed(rows) if row[0] <= line.y + 2.5), None)
        if row:
            row[column + 1] = "\n".join(part for part in (row[column + 1], line.text) if part)
    return [row[1:] for row in rows if all(row[2:])]


def netheril_tables(doc, offset, start):
    locations = NETHERIL_TABLE_FOLIOS.get(start)
    if not locations:
        return []
    printed = locations[0][0]
    lines = [
        SourceLine(line.x, line.y, line.text.translate(NETHERIL_CHARACTERS))
        for line in page_lines(doc[page_number(printed, offset)])
    ]
    if printed == 4:
        rows = netheril_roll_rows(lines, locations[0], (89,), 203)
        return [table_section(printed, "", ["Roll", "Provided the effects of:"], rows)] if len(rows) == 25 else []
    if printed == 9:
        rows = netheril_roll_rows(lines, locations[0], (106, 183), 620)
        return [table_section(printed, "", ["d10 Roll", "Dweomer", "Damage"], rows)] if len(rows) == 3 else []
    year, early, middle_left, middle_right, later = locations
    periods = netheril_roll_rows(lines, year, (141,), 56)
    early_rows = netheril_roll_rows(lines, early, (77, 146), 119)
    middle_rows = (
        netheril_roll_rows(lines, middle_left, (77, 145), 298)
        + netheril_roll_rows(lines, middle_right, (350, 418), 34)
    )
    later_rows = netheril_roll_rows(lines, later, (350, 420), 306)
    return [
        table_section(printed, title, headers, rows)
        for title, headers, rows in (
            ("", ["Year NY", "Rolls Allowed on Table Below"], periods),
            ("Congenio’s Pebbles (397-451 NY)", ["d20 Roll", "Shape", "Effects"], early_rows),
            ("Ioun’s Stone (452-1365 NY)", ["2d20 Roll", "Shape", "Effects"], middle_rows),
            ("Ioun stone (1365 NY and later)", ["d20 Roll", "Shape", "Effect"], later_rows),
        )
        if rows
    ]


def encyclopedia_ocr(page, clip):
    import pymupdf

    # OCR only the selected article. The raster stays in memory.
    if not (TESSDATA / "eng.traineddata").is_file():
        return ""
    image = page.get_pixmap(dpi=175, clip=clip, colorspace=pymupdf.csRGB, alpha=False)
    with pymupdf.open("pdf", image.pdfocr_tobytes(language="eng", tessdata=str(TESSDATA))) as source:
        lines = source[0].get_text().strip().splitlines()
    if not lines or lines[0].strip() != "Pillow of Regeneration":
        return ""
    stop = next((index for index, line in enumerate(lines) if line.strip() == "Pipe of Heated Wind"), None)
    if stop is None:
        return ""
    line_corrections = (
        (r"GP Value:\s*4,000[)]?", "GP Value: 4,000"),
        (r"(?m)^.*Newszine 43.*$", "POLYHEDRON Newszine 43"),
        (r"(?<=[-\w])[|\]][ \t]*$", ""),
    )
    text = "\n".join(lines[:stop])
    for pattern, replacement in line_corrections:
        text = re.sub(pattern, replacement, text, flags=re.M)
    return text


def extract_encyclopedia(doc, record, offset):
    printed = record["page"]
    page = doc[page_number(printed, offset)]
    clip = record["clip"]
    if record.get("ocr"):
        text = encyclopedia_ocr(page, clip)
    else:
        x0, y0, x1, y1 = clip
        lines = sorted(page_lines(page), key=lambda line: (round(line.y), line.x))
        text = "\n".join(line.text for line in lines if x0 <= line.x < x1 and y0 <= line.y < y1)
    for original, corrected in record.get("corrections", ()):
        text = text.replace(original, corrected)
    return {"sections": [{"page": printed, "text": text}] if text else [], "incomplete": not text}


def extract(book_id, doc, record, offset, context):
    if book_id == ARTIFACTS:
        return extract_artifact(doc, record, offset, context)
    if book_id == VOLO:
        return extract_volo(doc, record, offset)
    if book_id in (SEVEN_SISTERS, NETHERIL):
        start = tuple(record["start"])
        characters = VOLO_CHARACTERS if book_id == SEVEN_SISTERS else NETHERIL_CHARACTERS
        tables = netheril_tables(doc, offset, start) if book_id == NETHERIL else []
        table_spans = NETHERIL_TABLE_FOLIOS[start] if tables else ()
        sections = excerpt_between(doc, offset, start, tuple(record["stop"]), characters, table_spans)
        sections.extend(tables)
        return {"sections": sections, "incomplete": not sections}
    if book_id.startswith(ENCYCLOPEDIA_PREFIX):
        if "start" in record or "sections" in record:
            return extract_indexed_encyclopedia(doc, record, offset, context)
        return extract_encyclopedia(doc, record, offset)
    return {"sections": [], "incomplete": True}
