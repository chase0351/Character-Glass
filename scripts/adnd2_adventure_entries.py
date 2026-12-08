"""Magic-item excerpts from native-text AD&D 2e adventures."""

from dataclasses import replace
import re

from adnd_book_entries import Line, _as_sections, reading_text


def _adventure(filename, title, printing, offset, items):
    return {
        "filename": f"2nd Edition (AD&D)/{filename}", "book": title, "edition": "2e",
        "printing": printing, "offset": offset,
        "items": [{
            "name": name, "type": kind, "key": re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"),
            "page": clips[0][0], "endPage": clips[-1][0], "clips": clips,
        } for name, kind, *clips in items],
    }


BOOKS = {
    "adnd2-secrets-of-the-lamp": _adventure("Al-Qadim/ALQ4 - Secrets of the Lamp.pdf", "Secrets of the Lamp", "1993", 2, (
        ("Al-Azid's Ghostly Palace", "miscellaneous magic", (60, 87, 315, 218, 505)),
        ("Carpet of Diving", "miscellaneous magic", (60, 87, 315, 505, 645)),
        ("Dagger of Truth", "weapons", (60, 87, 315, 645, 705), (60, 315, 595, 72, 126)),
        ("Feather Turban", "miscellaneous magic", (60, 315, 595, 126, 211)),
        ("Hood of Servitude", "miscellaneous magic", (60, 315, 595, 211, 309)),
        ("Lithocentric Pendulum", "miscellaneous magic", (60, 315, 595, 309, 421)),
        ("Mourner's Armor", "armor", (60, 315, 595, 421, 703), (61, 38, 274, 70, 326)),
        ("Net of Plenty", "miscellaneous magic", (61, 38, 274, 326, 451)),
        ("Oil of Sulfur", "potions", (61, 38, 274, 451, 606)),
        ("Orrery of the Inner Planes", "miscellaneous magic", (61, 38, 274, 606, 704), (61, 275, 595, 70, 395)),
        ("Portable Spring", "miscellaneous magic", (61, 275, 595, 395, 479)),
        ("Scimitar of Shame", "weapons", (61, 275, 595, 479, 606)),
        ("Traveler's Pearl", "miscellaneous magic", (61, 275, 595, 606, 705), (62, 80, 322, 70, 311)),
        ("White Copper Ring of Fire", "rings", (62, 80, 322, 311, 463)),
    )),
    "adnd2-taladas-minotaurs": _adventure("Dragonlance/DLR2 - Taladas, The Minotaurs.pdf",
        "Taladas: The Minotaurs", "1991", 1, (
            ("Axe of the Emperors", "weapons", (55, 29, 248, 77, 716), (55, 249, 595, 77, 716)),
            ("Ring of Branding", "rings", (56, 110, 385, 45, 440)),
        )),
    "adnd2-shadowdale": _adventure("Forgotten Realms/FRE1 - Shadowdale.pdf", "Shadowdale", "1989", 2, (
        ("Whip of Frost, Fire, and Fear", "weapons", (42, 12, 190, 493, 731)),
        ("Blink Ring", "rings", (42, 193, 375, 438, 668)),
        ("Smokespear", "weapons", (42, 193, 375, 668, 734), (42, 378, 600, 429, 731)),
    )),
    "adnd2-waterdeep": _adventure("Forgotten Realms/FRE3 - Waterdeep.pdf", "Waterdeep", "1989", 2, (
        ("The Tablets of Fate", "artifacts", (46, 12, 192, 87, 320)),
        ("Cyric's Sword", "weapons", (46, 194, 377, 87, 520), (46, 379, 600, 87, 360)),
    )),
    "adnd2-the-rod-of-seven-parts": _adventure("Modules/Tomes - The Rod of Seven Parts.pdf",
        "The Rod of Seven Parts, Book III: Adventures", "1996", 166, (
            ("Ointment of Protection from Fungi", "potions", (13, 18, 292, 117, 249)),
            ("Vaati Blade", "weapons", (13, 18, 292, 249, 451)),
            ("Wand of Vapors", "rods, staves and wands", (13, 18, 292, 451, 707)),
            ("Wind Chariot", "miscellaneous magic", (13, 294, 575, 117, 706)),
        )),
}

QUOTE_ENCODING = str.maketrans({"Æ": "’", "ô": "“", "ö": "”"})


def _page_lines(doc, folio, offset, quote_encoding):
    pdf_page = doc[folio + offset - 1]
    lines = []
    for block_number, block in enumerate(pdf_page.get_text("dict", flags=3)["blocks"]):
        for row in block.get("lines", ()):
            x, y, right, _ = row["bbox"]
            text = reading_text(row["spans"])
            if quote_encoding:
                text = text.translate(QUOTE_ENCODING)
            if text:
                span = row["spans"][0]
                lines.append(Line(y, x, right, text, "Bold" in span["font"], block_number))
    return lines


def _lamp_award(lines, name):
    def key(text):
        return re.sub(r"[^\w]+", "", text.casefold())

    labels = sorted((line for line in lines if 490 <= line.y < 690 and 80 <= line.x < 276), key=lambda line: line.y)
    values = sorted((line for line in lines if 490 <= line.y < 690 and 280 < line.x < 318), key=lambda line: line.y)
    row = next(([label.text, value.text] for label, value in zip(labels, values) if key(label.text) == key(name)), None)
    if row:
        return {"page": 62, "table": {"headers": ["Magical Item", "XP"], "rows": [row]}}
    return None


def extract(book_id, doc, record, offset, context):
    if "adventure_lines" not in context:
        context["adventure_lines"] = {}
    cache = context["adventure_lines"]
    lamp = book_id == "adnd2-secrets-of-the-lamp"
    quoted = lamp or book_id in {"adnd2-shadowdale", "adnd2-waterdeep"}
    sections = []
    for folio, left, right, top, bottom in record["clips"]:
        if folio not in cache:
            cache[folio] = _page_lines(doc, folio, offset, quoted)
        selection = [line for line in cache[folio] if left <= line.x < right and top <= line.y < bottom]
        if lamp and record["name"] == "Al-Azid's Ghostly Palace":
            selection = [replace(line, text="A" + line.text) if line.text.startswith("l-Azid") else line
                         for line in selection if line.text != "A"]
        sections.extend(_as_sections(folio, selection))
    if sections and lamp:
        if 62 not in cache:
            cache[62] = _page_lines(doc, 62, offset, quoted)
        if row := _lamp_award(cache[62], record["name"]):
            sections.append(row)
    return {"sections": sections, "incomplete": not sections}
