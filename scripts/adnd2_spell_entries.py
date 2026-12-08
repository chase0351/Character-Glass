"""Read AD&D 2e spell entries from locally supplied rulebook PDFs."""

import json
from pathlib import Path
import re
import unicodedata
from dataclasses import replace

from adnd_book_entries import Line, _as_sections, _baseline_rows, reading_text, wrapped_text


_MANIFEST = Path(__file__).with_name("adnd2_spell_catalog.json")
_ITEMS = json.loads(_MANIFEST.read_text(encoding="utf-8")) if _MANIFEST.exists() else {}
BOOKS = {
    "adnd2-spells-players-handbook": {
        "filename": "Premium Editions/2nd Edition/Player's Handbook Revised (Premium Edition).pdf",
        "book": "Player’s Handbook", "edition": "2e", "printing": "1995 revised text, 2013 Premium",
        "offset": 1, "spellLeaves": (171, 300),
    },
    "adnd2-spells-tome-of-magic": {
        "filename": "2nd Edition (AD&D)/Core/Tome of Magic (TSR2121).pdf",
        "book": "Tome of Magic", "edition": "2e", "printing": "1991",
        "offset": 1, "spellLeaves": (18, 122),
    },
    "adnd2-spells-and-magic": {
        "filename": "2nd Edition (AD&D)/Accessories/Player's Option - Spells & Magic.pdf",
        "book": "Player’s Option: Spells & Magic", "edition": "2e", "printing": "1996",
        "offset": 1, "spellLeaves": (141, 180),
    },
    "adnd2-spells-wizards-compendium-3": {
        "filename": "2nd Edition (AD&D)/Accessories/Wizards Spell Compendium Volume 3.pdf",
        "book": "Wizard’s Spell Compendium, Volume Three", "edition": "2e",
        "printing": "February 1998, first printing", "offset": -575,
        "items": [{
            "name": "Mordenkainen’s Involuntary Wizardry", "key": "wizard-5-mordenkainensinvoluntarywizardry",
            "type": "Wizard", "level": 5, "page": 596, "endPage": 596,
            "clips": ((44, 341, 232, 664), (243, 46, 440, 138)),
        }],
    },
}
for _book_id, _book in BOOKS.items():
    _book["items"] = _ITEMS.get(_book_id, _book.get("items", []))

COMPENDIUM_PREFIX = "adnd2-spells-wizards-compendium-"
_COMPENDIUM_VOLUMES = {
    "1": ("One", "1996", 1),
    "2": ("Two", "1997", -287),
    "3": ("Three", "February 1998, first printing", -575),
    "4": ("Four", "1998", -863),
}
_COMPENDIUM_ITEMS = json.loads(
    Path(__file__).with_name("adnd2_wizard_compendium_verified.json").read_text(encoding="utf-8")
)
for _volume, _items in _COMPENDIUM_ITEMS.items():
    _numeral, _printing, _offset = _COMPENDIUM_VOLUMES[_volume]
    _reader_book = COMPENDIUM_PREFIX + _volume
    _registered = BOOKS.setdefault(_reader_book, {
        "filename": f"2nd Edition (AD&D)/Accessories/Wizards Spell Compendium Volume {_volume}.pdf",
        "book": f"Wizard\u2019s Spell Compendium, Volume {_numeral}",
        "edition": "2e",
        "printing": _printing,
        "offset": _offset,
        "items": [],
    })
    _existing = {record["key"]: record for record in _registered["items"]}
    _existing.update({record["key"]: record for record in _items})
    _registered["items"] = list(_existing.values())



_LEVEL_LABEL = re.compile(
    r"^(?:(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|[&s]ixth)[ -]*level|quest) spells$",
    re.I,
)
_CHAPTER_LABEL = re.compile(
    r"^(?:(?:new )?(?:wizard|priest)s? spells(?:[ ,(].*)?|appendix(?: \d+)?)$", re.I,
)


def _title(text):
    title = re.sub(r"\s+\([^()]+\)(?:\s+Reversible)?$", "", text, flags=re.I)
    return title.strip(" *\u200b\ufffc")


def _name_key(title):
    title = unicodedata.normalize("NFKC", _title(title)).casefold()
    return "".join(re.findall(r"[a-z0-9]+", title))


def _heading(book_id, span):
    font, size = span["font"], span["size"]
    if book_id == "adnd2-spells-players-handbook":
        return font == "UniversityRomanStd-Bold" and 15.4 <= size <= 17.2
    if book_id == "adnd2-spells-tome-of-magic":
        return "Bold" in font and 8.8 <= size <= 12.2
    return font.startswith("TimesNewRoman") and 12.3 <= size <= 16.0


def _source_line(book_id, spans):
    text = reading_text(spans)
    if book_id == "adnd2-spells-players-handbook":
        # The revised printing uses a small-cap font for these book references.
        # Its lower-case letters and one multiplication glyph lack Unicode mappings.
        for damaged, restored in (
            ("D" + "\ufffd" * 6 + " M" + "\ufffd" * 5, "Dungeon Master"),
            ("M" + "\ufffd" * 8 + " M" + "\ufffd" * 5, "Monstrous Manual"),
            ("M" + "\ufffd" * 8, "Monstrous"),
            ("M" + "\ufffd" * 5, "Manual"),
            ("P" + "\ufffd" * 9, "Planescape"),
            ("10 or 100 \ufffd fire", "10 or 100 \u00d7 fire"),
        ):
            text = text.replace(damaged, restored)
    elif book_id in {"adnd2-spells-tome-of-magic", "adnd2-spells-and-magic"}:
        # The scanned text layer splits this school name and misreads the
        # leading digit in dice notation.
        text = text.replace("Conj uration", "Conjuration")
        text = re.sub(r"\bId(?=\d+\b)", "1d", text)
    return text


def _wild_surge_tables(doc, offset):
    # The printed table flows down two columns on each of the two folios.
    panels = {
        7: ((54, 73, 83, 280), (289, 307, 313, 536)),
        8: ((95, 113, 123, 309), (330, 346, 355, 559)),
    }
    result = []
    for folio, columns in panels.items():
        page = doc[folio + offset - 1]
        lines = []
        for number, block in enumerate(page.get_text("dict", flags=3)["blocks"]):
            for row in block.get("lines", ()):
                x, y, right, _ = row["bbox"]
                if 104 <= y <= 712:
                    text = _source_line("adnd2-spells-tome-of-magic", row["spans"])
                    if text:
                        lines.append(Line(y, x, right, text, False, number))
        rows = []
        for left, right, text_left, text_right in columns:
            rolls = sorted(
                (line for line in lines if left <= line.x < right and re.fullmatch(r"\d{2}|100", line.text)),
                key=lambda line: line.y,
            )
            for index, roll in enumerate(rolls):
                next_y = rolls[index + 1].y if index + 1 < len(rolls) else 714
                matched = [
                    line for line in lines
                    if text_left <= line.x < text_right and roll.y - 2 < line.y <= next_y - 2
                ]
                text = wrapped_text([" ".join(line.text for line in row) for row in _baseline_rows(matched)])
                rows.append([roll.text, text])
        result.append({"page": folio, "title": "Table 2: WILD SURGE RESULTS",
                       "table": {"headers": ["D100 Roll", "Result"], "rows": rows}})
    rolls = [row for section in result for row in section["table"]["rows"]]
    expected = [f"{n:02}" for n in range(1, 101)]
    return result if [row[0] for row in rolls] == expected and all(row[1] for row in rolls) else []


def _column_lines(doc, book_id, folio, offset):
    page = doc[folio + offset - 1]
    lines = []
    for idx, block in enumerate(page.get_text("dict", flags=3)["blocks"]):
        for raw in block.get("lines", ()):
            if not raw["spans"] or abs(raw["dir"][1]) > .05:
                continue
            x, y, right, _ = raw["bbox"]
            if y < 75 or y > 735:
                continue
            text = _source_line(book_id, raw["spans"])
            if not text or (text == str(folio) and y > 704) or text in ("\ufffc", "\u2022"):
                continue
            if _LEVEL_LABEL.fullmatch(text) or _CHAPTER_LABEL.fullmatch(text):
                continue
            heading = any(_heading(book_id, span) for span in raw["spans"])
            lines.append(Line(y, x, right, text, heading, idx))
    options = [
        line.x for line in lines
        if .42 * page.rect.width <= line.x <= .64 * page.rect.width and line.right - line.x > 115
    ]
    if options:
        right_margin = min(options) - 4.5
    else:
        right_margin = .49 * page.rect.width
    for column in (0, 1):
        selection = [line for line in lines if (line.x >= right_margin) == bool(column)]
        yield column, sorted(selection, key=lambda line: (round(line.y, 2), line.x))


def _compendium_excerpt(doc, record, offset):
    # This OCR excerpt is limited to the two proofread blocks on printed p. 596.
    folio = record["page"]
    page = doc[folio + offset - 1]
    first, second = [page.get_text(clip=clip).strip().splitlines() for clip in record["clips"]]
    field_names = ("Level:", "Range:", "Components:", "Casting Time:", "Duration:",
                   "Area of Effect:", "Saving Throw:")

    def repair(text):
        text = re.sub(r"\s+([:;.,])", r"\1", text)
        text = re.sub(r"(?<=\w)\s+'(?=\w)", "'", text)
        return text.replace("'", "\u2019")

    first = [repair(line.strip()) for line in first if line.strip()]
    if not first or first[0] != record["name"]:
        return {"sections": [], "incomplete": True}
    notes = next((index for index, line in enumerate(second) if repair(line).startswith("Notes:")), len(second))
    stats = []
    for field, line in zip(field_names, first[3:10]):
        if not line.startswith(field):
            return {"sections": [], "incomplete": True}
        value = line[len(field):].strip()
        if field == "Area of Effect:" and value == "I spellcaster":
            value = "1 spellcaster"
        stats.append([field, value])
    if len(stats) != len(field_names):
        return {"sections": [], "incomplete": True}

    def paragraph(lines):
        text = re.sub(r"(?<=\w)-\n(?=\w)", "", "\n".join(lines))
        return repair(" ".join(text.split())).replace("with a -3", "with a \u22123")

    body = first[10:]
    continuation = next((i for i, line in enumerate(body) if line.startswith("While ")), len(body))
    text = "\n\n".join(filter(None, (
        paragraph(body[:continuation]),
        paragraph(body[continuation:] + second[:notes]),
        paragraph(second[notes:]),
    )))
    return {"sections": [
        {"page": folio, "text": "\n".join(first[:3])},
        {"page": folio, "table": {"rows": stats}},
        {"page": folio, "text": text},
    ]}


def extract(book_id, doc, record, offset, context):
    if book_id.startswith(COMPENDIUM_PREFIX):
        if "sections" in record:
            return {"sections": record["sections"]}
        return _compendium_excerpt(doc, record, offset)
    pages = context.setdefault("spell_lines", {})
    start, stop = tuple(record["start"]), tuple(record["stop"])
    sections = []
    for folio in range(start[0], min(stop[0], record["endPage"]) + 1):
        if folio not in pages:
            pages[folio] = tuple(_column_lines(doc, book_id, folio, offset))
        for column, lines in pages[folio]:
            selection = [
                line for line in lines
                if start <= (folio, column, round(line.y, 3), round(line.x, 3)) < stop
            ]
            if (folio, column) == start[:2] and selection and record.get("repairHeading"):
                first = selection[0]
                if first.text.startswith(record["repairHeading"]):
                    repaired = record["name"] + first.text[len(record["repairHeading"]):]
                    selection[0] = replace(first, text=repaired)
            sections.extend(_as_sections(folio, selection))
    if book_id == "adnd2-spells-tome-of-magic" and any(
        re.search(r"\b(?:Table\s*2\b|wild surge)", section.get("text", ""), re.I)
        for section in sections
    ):
        if "wild_surge_tables" not in context:
            context["wild_surge_tables"] = _wild_surge_tables(doc, offset)
        sections.extend(context["wild_surge_tables"])
    return {"sections": sections, "incomplete": not sections}
