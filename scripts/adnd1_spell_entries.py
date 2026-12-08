"""Text-only spell passages from the local first-edition rulebooks."""

from collections import defaultdict
from itertools import zip_longest
from pathlib import Path
import re
import unicodedata
import json

from adnd_book_entries import Line, _as_sections, _baseline_rows, reading_text, wrapped_text


MANIFEST = Path(__file__).with_name("adnd1_spell_catalog.json")
BOOKS = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.is_file() else {}

# Column splits and body bounds from these particular local printings.
LAYOUTS = {
    "adnd1-phb-spells": ((291,), 33, 744),
    "adnd1-ua-spells": ((291,), 29, 752),
    "adnd1-oa-spells": ((299,), 46, 731),
    "adnd1-greyhawk-spells": ((287,), 48, 707),
    "adnd1-magister-spells": ((195, 383), 57, 719),
}

MAGISTER_PRINT = str.maketrans({"Æ": "’", "ô": "“", "ö": "”", "ù": "—"})
MAGISTER_RUNNING_HEADS = {
    "Book of Thorns", "Caddelyn’s Workbook", "Detho’s Libram", "Jaluster’s Orizon",
    "The Libram of Lathintel", "Selvar’s Ineffable Conjurations, Magicks, and Phantasms",
    "The Shadowtome", "Shandaril’s Workbook", "The Tome of Rathdaen", "Unique Mageries",
    "Vaerendroon’s Ineffable Enchantments",
}
SCHOOLS = re.compile(
    r"^(.+?)\s+\(((?:Abjuration|Alteration|Conjuration|Divination|Enchantment|Evocation"
    r"|Illusion|Invocation|Necromantic|Necromancy|Phantasm|Charm|Possession)[^)]*)\)(?:\s+.*)?$",
    re.IGNORECASE,
)
CLASS_HEADS = {
    "CLERIC SPELLS": "Cleric",
    "DRUID SPELLS": "Druid",
    "MAGIC-USER SPELLS": "Magic-user",
    "ILLUSIONIST SPELLS": "Illusionist",
}
LEVEL_WORDS = {name: number for number, name in enumerate(
    ("Cantrip", "First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth")
)}
LEVEL_HEADING = re.compile(r"^(?:First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth) Level Spells:?$", re.I)
LEVEL_FIELD = re.compile(r"^Level:\s*(\d)\b", re.I)
STAT_FIELDS = re.compile(r"^(?:Level|Range|Duration|Area of Effect|Components|Casting Time|Saving Throw)\s*:", re.I)
LIST_PANELS = {
    "adnd1-phb-spells": (
        (40, "Cleric", 469, 618, (133, 265, 396), (1, 2, 3)),
        (40, "Cleric", 624, 743, (105, 213, 321, 430), (4, 5, 6, 7)),
        (41, "Druid", 59, 235, (120, 226, 337, 455), (1, 2, 3, 4)),
        (41, "Druid", 241, 397, (169, 292, 434), (5, 6, 7)),
        (41, "Magic-user", 419, 742, (100, 189, 289, 395, 487), (1, 2, 3, 4, 5)),
        (42, "Magic-user", 39, 463, (126, 234, 346, 454), (6, 7, 8, 9)),
        (42, "Illusionist", 486, 640, (153, 289, 424), (1, 2, 3)),
        (42, "Illusionist", 648, 741, (126, 234, 343, 451), (4, 5, 6, 7)),
    ),
    "adnd1-ua-spells": (
        (28, "Cleric", 532, 748, (147, 251, 372), (1, 2, 3)),
        (29, "Cleric", 64, 240, (84, 203, 323, 443), (4, 5, 6, 7)),
        (29, "Druid", 277, 459, (156, 260, 381), (1, 2, 3)),
        (29, "Druid", 466, 745, (84, 203, 323, 443), (4, 5, 6, 7)),
        (30, "Magic-user", 58, 246, (74, 154, 234, 314, 394, 473),
         ("Useful", "Reversed", "Legerdemain", "Person-Affecting", "Personal", "Haunting")),
        (30, "Magic-user", 272, 744, (67, 166, 265, 354, 448), (1, 2, 3, 4, 5)),
        (31, "Magic-user", 59, 369, (84, 203, 323, 443), (6, 7, 8, 9)),
        (31, "Illusionist", 400, 571, (91, 203, 323, 443), ("Minor Illusion Cantrips", 1, 2, 3)),
        (31, "Illusionist", 579, 746, (84, 203, 323, 443), (4, 5, 6, 7)),
    ),
}


def _fold_ligatures(text):
    # These Unicode presentation glyphs encode ordinary letters in the print.
    return text.translate(str.maketrans({"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl"}))


def _print_text(book_id, spans):
    if book_id == "adnd1-ua-spells":
        # The Symbol single-prime glyph lacks a Unicode map in this book.
        spans = [dict(span, text=span["text"].replace("\ufffd", "′")) if span["font"] == "Symbol" else span
                 for span in spans]
    if book_id == "adnd1-phb-spells":
        # Leomund's Secret Chest prints multiplication signs with an
        # unmapped Symbol glyph. The rendered source confirms the math.
        spans = [dict(span, text=span["text"].replace("\ufffd\ufffd", "× "))
                 if span["font"] == "Symbol" else span for span in spans]
    value = _fold_ligatures(reading_text(spans))
    return value.translate(MAGISTER_PRINT) if book_id == "adnd1-magister-spells" else value


def _pdf_columns(book_id, doc, offset, folio):
    paper = doc[folio + offset - 1]
    cuts, top, bottom = LAYOUTS[book_id]
    columns = [[] for _ in range(len(cuts) + 1)]
    seen = set()
    for block_number, block in enumerate(paper.get_text("dict", flags=3)["blocks"]):
        for row in block.get("lines", ()):
            x, y, right, _ = row["bbox"]
            spans = row["spans"]
            if not (top <= y < bottom) or not spans:
                continue
            text = _print_text(book_id, spans)
            if not text or text.isdigit() and abs(x - paper.rect.width / 2) < 14:
                continue
            if book_id == "adnd1-magister-spells" and 82 < y < 92 and text in MAGISTER_RUNNING_HEADS:
                continue
            sig = (round(y, 2), round(x, 2), text)
            if sig in seen:
                continue
            seen.add(sig)
            first = spans[0]["font"]
            bold = "Bold" in first or first.endswith("-Bd") or first.startswith("MSTT")
            column = sum(x >= cut for cut in cuts)
            columns[column].append((round(y, 2), Line(spans[0]["origin"][1], x, right, text, bold, block_number)))
    return [sorted(column, key=lambda row: (row[0], row[1].x)) for column in columns]


def _spell_candidate(rows, index):
    y, line = rows[index]
    nearby = [other for yy, other in rows[index + 1:index + 14] if 0 < yy - y < 58]
    level = next((match[1] for other in nearby if (match := LEVEL_FIELD.match(other.text))
                  and abs(other.x - line.x) < 6), None)
    field_count = sum(STAT_FIELDS.match(other.text) is not None for other in nearby)
    is_cantrip = field_count >= 2 and level is None and any(
        other.text.casefold().startswith("area of effect:") and abs(other.x - line.x) < 6 for other in nearby
    )
    if field_count >= 2 and level is not None:
        return int(level)
    if is_cantrip:
        return 0
    return None


def _spell_key(name, spell_class, level):
    title = unicodedata.normalize("NFKD", name).casefold()
    slug = re.sub(r"[^a-z0-9]+", "-", title).strip("-")
    kind = re.sub(r"[^a-z0-9]+", "-", spell_class.casefold()).strip("-")
    return f"{kind}-{level}-{slug}"


def _list_key(name, spell_class, level):
    name = _fold_ligatures(name).casefold().replace("&", " and ")
    normalized = re.sub(r"[^\w]", "", name)
    aliases = {
        ("Cleric", 1, "endurecoldendureheat"): "endurecoldheat",
        ("Magic-user", 3, "melfsminutemeteors"): "melfsminutemeteor",
        ("Illusionist", 0, "twodlusion"): "twodiusion",
    }
    index = spell_class, level, normalized
    return spell_class, level, aliases.get(index, normalized)


def _panel_lines(book_id, paper, clip):
    lines = []
    for block in paper.get_text("dict", flags=3, clip=clip)["blocks"]:
        for row in block.get("lines", ()):
            x, y, _, _ = row["bbox"]
            text = _print_text(book_id, row["spans"])
            if text:
                lines.append((y, x, text))
    return sorted(lines)


def _spell_lists(book_id, doc, offset):
    result = defaultdict(list)
    for folio, kind, top, bottom, positions, labels in LIST_PANELS.get(book_id, ()):
        paper = doc[folio + offset - 1]
        edges = [position - 3 for position in positions] + [paper.rect.width]
        numbers = [(y, number) for y, _, number in _panel_lines(book_id, paper, (0, top, edges[0], bottom))
                   if re.fullmatch(r"\d{1,2}", number)]
        for column, level in enumerate(labels):
            heading = (f"{level}{('st', 'nd', 'rd')[level - 1] if level <= 3 else 'th'} Level"
                       if isinstance(level, int) else level)
            lines = _panel_lines(book_id, paper, (edges[column], top, edges[column + 1], bottom))
            for i, (y, number) in enumerate(numbers):
                next_y = numbers[i + 1][0] if i + 1 < len(numbers) else min(y + 20, bottom)
                label = wrapped_text([text for ly, _, text in lines if y - 1.1 <= ly < next_y - 1.1])
                if not label or label.isdigit() or label in ("—", "-"):
                    continue
                index = _list_key(label, kind, level if isinstance(level, int) else 0)
                result[index].append({
                    "page": folio,
                    "title": "Spell Tables · " + kind,
                    "table": {"headers": ["Number", heading], "rows": [[number, label]]},
                })
    return result


def _magister_lists(book_id, doc, offset):
    result = defaultdict(list)
    for folio, top, bottom, cuts in (
        (28, 164, 718, (295, 326, 426, 526, 568)),
        (29, 119, 598, (14, 44, 144, 243, 289)),
    ):
        page = doc[folio + offset - 1]
        cells = [_panel_lines(book_id, page, (left, top, right, bottom))
                 for left, right in zip(cuts, cuts[1:])]
        numbered = [(y, text) for y, _, text in cells[0] if re.fullmatch(r"\d(?:\([a-e]\))?|can\.", text)]
        for i, (y, printed_level) in enumerate(numbered):
            start = y - 3
            stop = (numbered[i + 1][0] - 3) if i + 1 < len(numbered) else min(y + 17, bottom)
            name, school, book = (wrapped_text([text for y0, _, text in column if start <= y0 < stop])
                                  for column in cells[1:])
            if not name or not school:
                continue
            spell_class = "Cleric" if "(c)" in printed_level else "Druid" if "(d)" in printed_level else "Magic-user"
            level = int(printed_level[0]) if printed_level[0].isdigit() else 0
            school = school.replace("/ ", "/")
            key = _list_key(name, spell_class, level)
            result[key].append({
                "page": folio, "title": "The Spells of the Forgotten Realms",
                "table": {"headers": ["Level", "Spell Name", "School", "Book"],
                          "rows": [[printed_level, name, school, book]]},
            })
    return result


def discover_core(book_id, doc, start, end, offset=1):
    """Build locators from spell headings with the source's stat lines below them."""
    markers = []
    spell_class = None
    for folio in range(start, end + 1):
        for column, rows in enumerate(_pdf_columns(book_id, doc, offset, folio)):
            for index, (y, line) in enumerate(rows):
                text = line.text
                label = " ".join(text.split())
                here = [folio, column, y]
                if label in CLASS_HEADS:
                    spell_class = CLASS_HEADS[label]
                    markers.append((here, None))
                    continue
                if line.heading and (
                    LEVEL_HEADING.fullmatch(text)
                    or text.upper() in ("SPELL CASTING", "SPELLS", "CANTRIPS")
                    or text.endswith("Cantrips:")
                    or text.startswith("Notes Regarding ")
                ):
                    markers.append((here, None))
                    continue
                if not spell_class or not line.heading:
                    continue
                match = SCHOOLS.fullmatch(text)
                if not match and text != "First Level Magic-user Spells":
                    continue
                level = _spell_candidate(rows, index)
                if level is None:
                    continue
                name = match[1] if match else text
                markers.append((here, {
                    "name": name, "type": spell_class, "level": level,
                    "page": folio, "key": _spell_key(name, spell_class, level),
                }))
    markers.append(([end + 1, 0, 0], None))
    return _records(markers)


def _records(markers):
    result = []
    for index, (start, record) in enumerate(markers[:-1]):
        if record is None:
            continue
        stop = markers[index + 1][0]
        end_page = stop[0] - (stop[1:] == [0, 0])
        result.append(dict(record, endPage=max(start[0], end_page), clips=[[start, stop]]))
    return result


def _prismatic_table(columns):
    """The color chart continues at the top of the next printed column."""
    headings = [[], [], [], []]
    rows = []
    for column, top, bottom, edges in ((0, 548, 744, (76, 114, 236)),
                                       (1, 36, 89, (360, 398, 519))):
        lines = [line for y, line in columns[column] if top <= y < bottom]
        for line in _baseline_rows(lines):
            cells = ["", "", "", ""]
            for part in line:
                index = sum(part.x >= edge for edge in edges)
                cells[index] = " ".join(filter(None, (cells[index], part.text)))
            if column == 0 and line[0].y < 579:
                for i, cell in enumerate(cells):
                    if cell:
                        headings[i].append(cell)
            elif cells[0]:
                rows.append(cells)
            elif rows:
                rows[-1] = [wrapped_text([before, after]) if after else before
                            for before, after in zip(rows[-1], cells)]
    return {"page": 93, "table": {"headers": [" ".join(words) for words in headings], "rows": rows}}


def _body_sections(book_id, doc, record, offset, context):
    cache = context.setdefault("first_edition_spell_pages", {})
    sections = []
    for start, stop in record["clips"]:
        for folio in range(start[0], min(stop[0] + 1, len(doc) - offset + 2)):
            if folio not in cache:
                cache[folio] = _pdf_columns(book_id, doc, offset, folio)
            for column, rows in enumerate(cache[folio]):
                if not start[:2] <= [folio, column] <= stop[:2]:
                    continue
                selected = [(y, line) for y, line in rows if start <= [folio, column, y] < stop]
                sphere = book_id == "adnd1-phb-spells" and record["name"] == "Prismatic Sphere" and folio == 93
                if sphere:
                    selected = [(y, line) for y, line in selected if y < 548] if column == 0 else [
                        (y, line) for y, line in selected if y >= 89
                    ]
                lines = [line for _, line in selected]
                if lines and [folio, column] == start[:2]:
                    # The spell heading precedes the printed statistics. Keep it
                    # separate from similarly positioned columns in that table.
                    if book_id == "adnd1-magister-spells" and record["name"] == "Spelltrap":
                        index = next(i for i, line in enumerate(lines) if line.text == "Spelltrap")
                    else:
                        index = 0
                    heading = lines.pop(index).text
                    if lines and f"{heading} {lines[0].text}" == record["name"]:
                        heading = f"{heading} {lines.pop(0).text}"
                    sections.append({"page": folio, "text": heading})
                sections.extend(_as_sections(folio, lines))
                if sphere and column == 0:
                    sections.append(_prismatic_table(cache[93]))
    return sections


def extract(book_id, doc, record, offset, context):
    sections = _body_sections(book_id, doc, record, offset, context)
    note = None
    if book_id == "adnd1-phb-spells" and record["type"] == "Cleric":
        if record["name"] == "Control Weather":
            # The three lists are laid out independently on the printed page.
            clouds = ("CLEAR WEATHER", "Very clear", "Light clouds or hazy", "PARTLY CLOUDY WEATHER",
                      "Clear weather", "Cloudy", "Mist/Light rain/small hail", "Sleet/Light snow", "CLOUDY WEATHER",
                      "Partly cloudy", "Deep clouds", "Fog", "Heavy rain/Large hail", "Driving sleet/Heavy snow")
            temperature = ("HOT WEATHER", "Warm weather", "Sweltering heat", "WARM WEATHER", "Hot weather",
                           "Cool weather", "COOL WEATHER", "Warm weather", "Cold weather", "COLD WEATHER",
                           "Cool weather", "Arctic cold")
            wind = ("CALM", "Dead calm", "Light breeze", "LIGHT WIND", "Calm", "Strong wind", "STRONG WIND",
                    "Light wind", "Gale", "GALE", "Strong wind", "Storm", "STORM", "Gale", "Hurricane-Typhoon")
            for section in sections:
                table = section.get("table", {})
                if table.get("rows", [[]])[0][:1] == ["CLEAR WEATHER"]:
                    table["rows"] = [list(row) for row in zip_longest(clouds, temperature, wind, fillvalue="")]
        elif record["name"] == "Speak With Dead":
            for section, following in zip(sections, sections[1:]):
                text = section.get("text", "")
                headers = following.get("table", {}).get("headers", [])
                if text.endswith("\n\nMaximum") and headers[1:2] == ["Length of Time Dead"]:
                    section["text"] = text.removesuffix("\n\nMaximum")
                    headers[1] = "Maximum Length of Time Dead"
    if book_id == "adnd1-phb-spells" and record["name"] == "Holy (Unholy) Word":
        for section in sections:
            table = section.get("table", {})
            headers = table.get("headers", [])
            if not headers or headers[0] != "Creature’s Hit Dice or Level":
                continue
            rows = []
            for cells in table["rows"]:
                if cells[0]:
                    rows.append(cells)
                elif rows:
                    rows[-1] = [" ".join(filter(None, (first, second)))
                                for first, second in zip(rows[-1], cells)]
            table["rows"] = rows
            headers[3] = "Attack Dice"
            section["title"] = "Effects"
    if book_id == "adnd1-phb-spells" and record["name"] in ("Prismatic Spray", "Prismatic Wall"):
        if any("prismatic sphere spell" in section.get("text", "").lower() for section in sections):
            chart = _prismatic_table(_pdf_columns(book_id, doc, offset, 93))
            chart["title"] = "Prismatic Sphere · color chart"
            sections.append(chart)
    if sections and (book_id in LIST_PANELS or book_id == "adnd1-magister-spells"):
        if "first_edition_spell_lists" not in context:
            loader = _magister_lists if book_id == "adnd1-magister-spells" else _spell_lists
            context["first_edition_spell_lists"] = loader(book_id, doc, offset)
        key = _list_key(record["name"], record["type"], record["level"])
        if book_id == "adnd1-magister-spells":
            if record["name"] == "Backlash":
                key = _list_key("Backlash", "Magic-user", 4)
                note = "The description gives level 3. The printed spell table gives level 4."
            elif record["name"] == "Censure":
                key = _list_key("Censure", "Magic-user", 4)
                note = "The description specifies a cleric caster. The printed spell table omits the cleric marker."
            elif record["name"] == "Beltyrn’s Burning Blood":
                key = _list_key("Beltyn’s Burning Blood", "Magic-user", 4)
        sections.extend(context["first_edition_spell_lists"].get(key, ()))
    result = {"sections": sections, "incomplete": not sections or note is not None}
    if note:
        result["sourceNote"] = note
    return result
