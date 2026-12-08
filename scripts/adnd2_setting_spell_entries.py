"""Read native-text spell entries from the Forgotten Realms sourcebooks."""

import json
from pathlib import Path
import re
import unicodedata

from adnd_book_entries import Line, _as_sections, reading_text
from adnd2_extra_entries import page_lines


BOOKS = json.loads(Path(__file__).with_name("adnd2_setting_spell_catalog.json").read_text(encoding="utf-8"))
NETHERIL = "adnd2-spells-netheril"
SISTERS = "adnd2-spells-seven-sisters"
PAGES = "adnd2-spells-pages-from-the-mages"
TRANSLATION = str.maketrans({"Æ": "’", "æ": "’", "‚": ",", "ô": "“", "ö": "”", "«": "®", "»": "™", "Θ": "é"})
MAGES_INDEX_ALIASES = {
    "effulgentepuration": "elminsterseffulgentepuration",
    "powerwardsilence": "powerwordsilence",
    "thesimbulssynostodweomer": "simbulssynostodweomerthe",
}
SISTER_INDEX_ALIASES = {"thehowlingchain": "howlingchain", "thesimbulsspellsequencer": "thesimbulsspellsequencerå"}


def _key(value):
    text = unicodedata.normalize("NFKC", value.translate(TRANSLATION)).casefold()
    return "".join(character for character in text if character.isalnum())


def _location(physical, gutter, line):
    return physical, int(line.x >= gutter), round(line.y, 2), round(line.x, 2)


def _lines(page, printed):
    lines = []
    for number, block in enumerate(page.get_text("dict", flags=3)["blocks"]):
        for row in block.get("lines", ()):
            x, y, right, _ = row["bbox"]
            text = reading_text(row["spans"]).translate(TRANSLATION)
            if not text or (y > 720 and (str(printed) == text.replace(" ", "") or "Spells" in text)):
                continue
            lines.append(Line(y, x, right, text, "Bold" in row["spans"][0]["font"], number))
    return lines


def _spell_index(doc):
    # The Pages from the Mages index uses three printed columns.
    lines = page_lines(doc[128])
    entries = {}
    for low, high, margin in ((25, 200, 44), (200, 374, 215), (374, 575, 386)):
        rows = [line for line in lines if low <= line.x < high and 110 < line.y < 728]
        heads = sorted((line for line in rows if abs(line.x - margin) < 3 and line.text[0].isalpha()),
                       key=lambda line: line.y)
        for number, head in enumerate(heads):
            next_y = heads[number + 1].y if number + 1 < len(heads) else 730
            # Sort each printed line left to right, including detached figures
            # that sit slightly above their title or continuation baseline.
            parts = [line for line in rows if head.y - 2 <= line.y < next_y - 2]
            parts.sort(key=lambda line: (round((line.y - head.y) / 8), line.x))
            text = " ".join(line.text for line in parts).translate(TRANSLATION)
            match = re.match(
                r"^(.+?),\s*([1-9](?:st|nd|rd|th),?\s*\([^)]+\)).*?"
                r"((?:\d\s*){1,3}(?:,\s*(?:\d\s*){1,3})*)$", text,
            )
            if match:
                pages = re.sub(r"\s+", "", match[3])
                entries[_key(match[1])] = match[1], match[2], pages
    return entries


def _reference_rows(book_id, doc, record, context):
    name = _key(record["name"])
    if book_id == SISTERS:
        if "sister_index" not in context:
            page = page_lines(doc[62])
            index = {}
            for low, high, margin in ((64, 180, 67), (181, 296, 186), (297, 414, 301), (415, 554, 419)):
                groups = []
                for line in sorted((line for line in page if low <= line.x < high and 345 <= line.y < 718),
                                   key=lambda value: value.y):
                    if abs(line.x - margin) < 5:
                        groups.append([])
                    if groups:
                        groups[-1].append(line.text.translate(TRANSLATION))
                for parts in groups:
                    text = " ".join(parts)
                    index[_key(text)] = text
            context["sister_index"] = index
        alias = SISTER_INDEX_ALIASES.get(name, name)
        if alias in context["sister_index"]:
            return [{
                "page": 62, "title": "Rare and Unusual Wizard Spells Used by the Seven Sisters",
                "table": {"rows": [[context["sister_index"][alias]]]},
            }]
    elif book_id == PAGES:
        if "mages_index" not in context:
            context["mages_index"] = _spell_index(doc)
        name = _key(record["name"].removesuffix(" (Priest Spell)"))
        alias = MAGES_INDEX_ALIASES.get(name, name)
        if alias in context["mages_index"]:
            return [{"page": 128, "title": "Spell Index",
                     "table": {"rows": [context["mages_index"][alias]]}}]
    return []


def extract(book_id, doc, record, offset, context):
    gutter = BOOKS[book_id]["gutter"]
    if "setting_spell_pages" not in context:
        context["setting_spell_pages"] = {}
    cache = context["setting_spell_pages"]
    sections = []
    clips = record.get("clips", ((record["start"], record["stop"]),))
    for first, last in clips:
        start, stop = tuple(first), tuple(last)
        for physical in range(start[0], stop[0] + 1):
            if (physical, 0, 0, 0) >= stop:
                break
            printed = physical - offset
            if physical not in cache:
                cache[physical] = _lines(doc[physical - 1], printed)
            for column in (0, 1):
                selected = [line for line in cache[physical] if int(line.x >= gutter) == column
                            and start <= _location(physical, gutter, line) < stop]
                sections.extend(_as_sections(printed, selected))
    if sections:
        sections.extend(_reference_rows(book_id, doc, record, context))
    return {"sections": sections, "incomplete": not sections}
