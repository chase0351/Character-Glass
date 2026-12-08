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
ARABIAN = "adnd2-spells-arabian-adventures"
DRAGON = "adnd2-spells-dragon-kings"
VOLO = "adnd2-spells-volos-guide-to-all-things-magical"
TRANSLATION = str.maketrans({"Æ": "’", "æ": "’", "‚": ",", "ô": "“", "ö": "”", "«": "®", "»": "™", "Θ": "é"})
VOLO_GLYPHS = str.maketrans({"√": "û", "Ö": "™", "ù": "—", "û": "—", "╜": "½", "╛": "¾",
                            "ò": "•", "╫": "×", "å": "†", "ç": "‡"})
# These printed footnotes belong to different entries or to the chapter introduction.
VOLO_FOOTNOTES = {11: 718, 68: 718, 81: 638}
MAGES_INDEX_ALIASES = {
    "effulgentepuration": "elminsterseffulgentepuration",
    "powerwardsilence": "powerwordsilence",
    "thesimbulssynostodweomer": "simbulssynostodweomerthe",
}
SISTER_INDEX_ALIASES = {"thehowlingchain": "howlingchain", "thesimbulsspellsequencer": "thesimbulsspellsequencerå"}
DRAGON_HEADERS = {"Psionic Enchantments", "An example of avangion metamorphosis"}
# Pronounced spacing and merged cells in these tables' text layer need
# proofread readings to preserve the distinct printed columns and row ends.
FORESTATION_TABLES = {
    106: ((147.97, 322.7), ["Caster Level", "Max Radius", "Rough Circumf", "Time to Walk", "Trees in Grove*"], (
        "21|10 yards|63 yards|1 round|15",
        "22|20 yards|125 yards|1 round|62",
        "23|30 yards|188 yards|2 rounds|140",
        "24|45 yards|282 yards|3 rounds|315",
        "25|60 yards|377 yards|4 rounds|560",
        "26|70 yards|565 yards|5 rounds|1,260",
        "27|120 yards|754 yards|7 rounds|2,250",
        "28|180 yards|1131 yards|10 rounds|5,040 trees",
        "29|240 yards|1507 yards|13 rounds|9,000 trees",
        "30|480 yards|3016 yards|26 rounds|36,000 trees",
    )),
    136: ((325.61, 422.34), ["Caster Level", "Max. Radius", "Rough Circumf.", "Time to Walk", "Trees in Grove*"], (
        "27|30 yards|188 yards|2 rounds|140",
        "28|60 yards|377 yards|4 rounds|560",
        "29|120 yards|754 yards|7 rounds|2,250",
        "30|240 yards|1507 yards|13 rounds|9,000",
    )),
}
SANDS_TABLE = {
    "page": 85, "title": "Sands of Time Table",
    "table": {
        "headers": ["Level", "Time Reversed", "Effects on Papyrus", "Wood", "Soft Stone", "Hard Stone", "Metal"],
        "rows": [row.split("|") for row in (
            "9|30 days|Faded||||", "10|1 year|Fragile||||", "11|2 years|Brittle|Faded|||",
            "12|5 years|Crumbled|Fragile|||", "13|10 years|Dust|Brittle|||", "14|20 years||Crumbled|Paint||",
            "15|50 years|||||", "16|100 years||Dust|Etching||", "17|200 years|||Relief|Paint|",
            "18|500 years|||Form||Paint", "19|1,000 years|||½|Etching|", "20|2,000 years|||¾||Etching",
            "21|5,000 years|||Dust|Relief|", "22|10,000 years|||||Relief", "23|20,000 years||||Form|",
            "24|50,000 years|||||Form", "25|100,000 years||||½|", "26|200,000 years|||||½",
            "27|500,000 years||||¾|", "28|1,000,000 years|||||¾", "29|2,000,000 years||||Dust|",
            "30|5,000,000 years|||||Dust",
        )],
    },
}


def _key(value):
    text = unicodedata.normalize("NFKC", value.translate(TRANSLATION)).casefold()
    return "".join(character for character in text if character.isalnum())


def _location(physical, gutter, line):
    return physical, int(line.x >= gutter), round(line.y, 2), round(line.x, 2)


def _lines(page, printed, book_id=None):
    lines = []
    seen = set()
    for number, block in enumerate(page.get_text("dict", flags=3)["blocks"]):
        for row in block.get("lines", ()):
            x, y, right, _ = row["bbox"]
            text = reading_text(row["spans"]).translate(TRANSLATION)
            if not text or (y > 720 and (str(printed) == text.replace(" ", "") or "Spells" in text)):
                continue
            if book_id in (ARABIAN, DRAGON, VOLO) and (abs(row["dir"][1]) >= .04 or
                    y >= 735 or (y > 700 and text.replace(" ", "") == str(printed))):
                continue
            if book_id == DRAGON and text in DRAGON_HEADERS:
                continue
            if book_id == DRAGON:
                text = re.sub(r"D\s*A\s*R\s*K\s*S\s*U\s*N\s*Ö", "DARK SUN™", text)
            if book_id == VOLO:
                if y >= VOLO_FOOTNOTES.get(printed, 735) or text in ("9th Level", "Priest Spells"):
                    continue
                text = text.translate(VOLO_GLYPHS)
            if book_id in (ARABIAN, DRAGON, VOLO):
                position = round(x, 2), round(y, 2), text
                if position in seen:
                    continue
                seen.add(position)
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
    elif book_id == ARABIAN:
        if "arabian_index" not in context:
            index = {}
            for folio in (154, 155):
                for line in doc[folio].get_text().splitlines():
                    match = re.fullmatch(r"\s*(.+?)\s+\((Wiz\s+[1-9])\),\s*(\d+)\s*", line)
                    if match:
                        index[_key(match[1])] = folio, list(match.groups())
            context["arabian_index"] = index
        if name in context["arabian_index"]:
            folio, row = context["arabian_index"][name]
            return [{"page": folio, "title": "Appendix B: Spell Index", "table": {"rows": [row]}}]
    elif book_id == DRAGON and record.get("listed"):
        folio, label = record["listed"]
        return [{"page": folio, "title": f"{record['type']} Spells", "table": {"rows": [[label]]}}]
    elif book_id == VOLO:
        references = []
        if record["name"] == "Wandering Glyphs":
            note = next((line.text for line in _lines(doc[11], 11) if line.text.startswith("7 Some glyphs")), "")
            if note:
                references.append({"page": 11, "text": note})
        references.append({"page": 128, "title": "Appendix II: Spell and Magical Item Index",
                           "table": {"rows": [record["indexRow"]]}})
        return references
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
                cache[physical] = _lines(doc[physical - 1], printed, book_id)
            for column in (0, 1):
                selected = [line for line in cache[physical] if int(line.x >= gutter) == column
                            and start <= _location(physical, gutter, line) < stop]
                if book_id == DRAGON and record["name"] == "Sands of Time" and printed == 85:
                    selected = [line for line in selected if line.y < 382]
                table = FORESTATION_TABLES.get(printed)
                if book_id == DRAGON and record["name"] == "Prolific Forestation" and column == 1 and table:
                    (top, bottom), headers, rows = table
                    sections.extend(_as_sections(printed, [line for line in selected if round(line.y, 2) < top]))
                    sections.append({"page": printed, "table": {"headers": headers,
                                     "rows": [row.split("|") for row in rows]}})
                    selected = [line for line in selected if round(line.y, 2) >= bottom]
                sections.extend(_as_sections(printed, selected))
    if sections:
        if book_id == DRAGON and record["name"] == "Sands of Time":
            sections.append(SANDS_TABLE)
        sections.extend(_reference_rows(book_id, doc, record, context))
    return {"sections": sections, "incomplete": not sections}
