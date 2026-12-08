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
OCR_BACKGROUND = {
    30: {(172.71, 103.2)},
    61: {(343.15, 484.06)},
    71: {(205.3, 392.3)},
    90: {(519.9, 76.56), (424.87, 94.44), (447.01, 94.56), (538.17, 112.8)},
    100: {(355.72, 334.73)},
    138: {(458.88, 85.18), (250.9, 102.66), (212.93, 381.78), (165.46, 399.74)},
    145: {(341.42, 76.78)},
    148: {(523.56, 347.54), (449.22, 356.42), (565.23, 374.18),
          (567.61, 383.3), (563.41, 410.18), (564.39, 419.06), (565.23, 445.7)},
    154: {(531.55, 409.32), (532.52, 418.32)},
    162: {(124.96, 93.16)},
    166: {(536.24, 141.6)},
    181: {(17.67, 167.04)},
}
# Proofread readings for the specific printed lines the OCR merged or dropped.
OCR_REPAIRS = {
    30: {(41.24, 58.32): ("ld8+3", "1d8+3")},
    61: {(343.15, 475.18): ("mini-", "minimum radius of 5 feet")},
    138: {(106.9, 103.18): ("witfia fun", "with a surface area of 5"),
          (312.82, 147.82): ("Selune", "Selûne")},
    145: {(341.19, 67.9): ("in di-", "in diameter"), (290.2, 203.02): ("vs. s]", "vs. spell")},
    162: {(49.59, 48.13): ("Necromantic", "Necromantic)"),
          (109.59, 84.04): ("roundj^level", "rounds/level"),
          (109.84, 101.48): ("cylino1", "cylinder that is 5")},
    166: {(318.39, 42.6): ("blade bonier", "blade barrier"), (308.55, 69.36): ("6dl2", "6d12")},
    181: {(21.77, 112.84): ("2dl2", "2d12")},
}
WRAPPED_FIELDS = {
    "Banish Flame": "Area of Effect",
    "Cloud of Pestilence": "Area of Effect",
    "Dance of the Fallen": "Area of Effect",
    "Mace of Odo": "Duration",
    "Mist of the Goddess": "Area of Effect",
    "Moon Path": "Area of Effect",
    "Moonweb": "Area of Effect",
    "Wall of Moonlight": "Area of Effect",
}
LUCKBOLT_OCR = {
    168: (("10 yatds/level", "10 yards/level"), ("v,s", "V, S")),
    169: (("luckbok", "luckbolt"), ("^ priest", "priest"), ("Utckbolt", "luckbolt"),
          ("ldlO", "1d10"), ("Id8", "1d8"), ("Id6", "1d6"), ("Id4", "1d4"),
          ("hit, and the spell recipient", "fully hit, and the spell recipient"),
          ("M. aid", "aid"), ("J. greater danger", "greater danger.")),
}


def _lines(doc, folio, offset, context):
    cache = context.setdefault("faiths_spell_layout", {})
    if folio not in cache:
        lines = []
        page = doc[folio + offset - 1]
        for number, block in enumerate(page.get_text("dict", flags=3)["blocks"]):
            for row in block.get("lines", ()):
                x, y, right, _ = row["bbox"]
                position = round(x, 2), round(y, 2)
                if position in OCR_BACKGROUND.get(folio, ()):
                    continue
                text = reading_text(row["spans"])
                if repair := OCR_REPAIRS.get(folio, {}).get(position):
                    text = text.replace(*repair)
                letters = re.sub(r"[^a-z]", "", text.casefold())
                if not text or not (23 <= y < 724) or x < 0 or (y >= 707 and "pantheon" in letters):
                    continue
                if y > 700 and not re.search(r"[a-zA-Z]{2}", text):
                    continue
                for (page_number, ocr), title in HEADING_CORRECTIONS.items():
                    if folio == page_number and text.startswith(ocr + " ("):
                        text = title + text[len(ocr):]
                if (folio == 168 and 661 <= y <= 700) or (folio == 169 and x < 266 and y < 300):
                    for ocr, printed in LUCKBOLT_OCR[folio]:
                        text = text.replace(ocr, printed)
                font = row["spans"][0]["font"]
                lines.append(Line(y, x, right, text, "Bold" in font, number))
                if folio == 148 and text.endswith("pinch of sand and a drop of"):
                    # The printed final line of Fireward is absent from the OCR layer.
                    lines.append(Line(527.06, 312.47, 331.0, "water.", False, number))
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
    wrapped_label = WRAPPED_FIELDS.get(indexed[0].text.partition(" (")[0])
    for number, field in enumerate(fields):
        label, _, initial = field.text.partition(":")
        bottom = fields[number + 1].y - 1.7 if label == wrapped_label else field.y + 1.7
        cells = [line for line in indexed if field.y - 1.7 <= line.y <= bottom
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
