"""Extract selected item entries from the owner's configured OD&D scans."""

from collections import defaultdict
from dataclasses import dataclass
import re
import unicodedata


MONSTERS = "odnd-monsters-treasure"
GREYHAWK = "odnd-greyhawk"
BLACKMOOR = "odnd-blackmoor"
ELDRITCH = "odnd-eldritch-wizardry"
BOOK_IDS = {MONSTERS, GREYHAWK, BLACKMOOR, ELDRITCH}


@dataclass(frozen=True)
class Line:
    page: int
    x: float
    y: float
    right: float
    bottom: float
    text: str
    font: str


def _key(value):
    value = unicodedata.normalize("NFKD", value).casefold()
    value = value.translate(str.maketrans({
        "\u2019": "'", "\u2212": "-", "\u2013": "-", "\u2014": "-", "\u2032": "'",
        "\u2033": '"', "\u00ad": "",
    }))
    value = re.sub(r"(\d)\s*-\s*(\d)", r"\1 to \2", value)
    value = re.sub(r"([+-])\s*(\d+)", lambda m: (" plus " if m[1] == "+" else " minus ") + m[2], value)
    value = value.replace("&", " and ")
    return " ".join(re.findall(r"[a-z0-9]+", value.replace("'", "")))


def _page(doc, context, printed, offset):
    pages = context.setdefault("odnd_pages", {})
    if printed in pages:
        return pages[printed]
    index = printed + offset - 1
    if not 0 <= index < doc.page_count:
        return []
    page = doc[index]
    rows = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", ()):
            x, y, right, bottom = line["bbox"]
            spans = line["spans"]
            text = "".join(span["text"] for span in spans).strip()
            if not text or (text == str(printed) and y > page.rect.height * .86):
                continue
            font = next((span["font"] for span in spans if span["text"].strip()), "")
            rows.append(Line(printed, x, y, right, bottom, text, font))
    pages[printed] = rows
    return rows


def _visual_rows(rows, tolerance=3.2):
    """Restore same-baseline cells that the PDF saves column by column."""
    grouped = []
    for line in sorted(rows, key=lambda r: (r.y, r.x)):
        if grouped and line.y - grouped[-1][0].y <= tolerance:
            grouped[-1].append(line)
        else:
            grouped.append([line])
    return [sorted(row, key=lambda r: r.x) for row in grouped]


def _ordered(rows):
    return [line for row in _visual_rows(rows) for line in row]


def _text(rows):
    pieces = []
    for group in _visual_rows(rows):
        text = "  ".join(line.text for line in group)
        if pieces and pieces[-1].endswith("-") and text[:1].islower() and len(group) == 1:
            pieces[-1] = pieces[-1][:-1] + text
        else:
            pieces.append(text)
    return "\n".join(pieces)


def _prose_sections(lines, title=None):
    pages = defaultdict(list)
    for line in lines:
        pages[line.page].append(line)
    parts = []
    for printed, rows in pages.items():
        result = {"page": printed, "text": _text(rows)}
        if title and not parts:
            result["title"] = title
        if result["text"]:
            parts.append(result)
    return parts


def _table(page, headers, rows, title=None):
    section = {"page": page, "table": {"headers": headers, "rows": rows}}
    if title:
        section["title"] = title
    return section


# (printed page, menu section, top/bottom bands, left/right column edges)
TABLE_LANES = {
    MONSTERS: (
        (23, "SWORD", 375, 534, 0, 400),
        (24, "ARMOR", 24, 92, 0, 400),
        (24, "MISCELLANEOUS WEAPONS", 113, 264, 0, 400),
        (24, "POTIONS", 284, 420, 0, 165),
        (24, "POTIONS", 284, 420, 165, 400),
        (24, "SCROLLS", 486, 538, 0, 165),
        (24, "SCROLLS", 486, 538, 165, 400),
        (25, "RINGS", 165, 254, 0, 175),
        (25, "RINGS", 165, 254, 175, 400),
        (25, "WANDS AND STAVES", 285, 394, 0, 175),
        (25, "WANDS AND STAVES", 285, 394, 175, 400),
        (25, "MISCELLANEOUS MAGIC", 462, 568, 0, 400),
        (26, "MISCELLANEOUS MAGIC", 10, 232, 0, 400),
    ),
    GREYHAWK: (
        (41, "SWORDS", 5, 260, 0, 400),
        (41, "MISCELLANEOUS WEAPONS", 275, 546, 0, 400),
        (42, "ARMOR", 24, 124, 0, 199),
        (42, "ARMOR", 24, 124, 199, 400),
        (42, "POTIONS", 144, 315, 0, 199),
        (42, "POTIONS", 144, 315, 199, 400),
        (42, "RINGS", 409, 522, 0, 199),
        (42, "RINGS", 409, 522, 199, 400),
        (43, "WANDS, STAVES, AND RODS", 23, 173, 0, 199),
        (43, "WANDS, STAVES, AND RODS", 23, 173, 199, 400),
        (43, "MISCELLANEOUS MAGIC, Table I", 214, 536, 0, 400),
        (44, "MISCELLANEOUS MAGIC, Table I", 17, 61, 0, 400),
        (44, "MISCELLANEOUS MAGIC, Table II", 76, 414, 0, 400),
        (44, "MISCELLANEOUS MAGIC, Table III", 434, 535, 0, 400),
        (45, "MISCELLANEOUS MAGIC, Table III", 13, 258, 0, 400),
        (45, "MISCELLANEOUS MAGIC, Table IV", 272, 524, 0, 400),
        (46, "MISCELLANEOUS MAGIC, Table V", 32, 207, 0, 400),
    ),
}
DICE = re.compile(r"^\d{1,3}(?:\s*[-\u2013\u2014]\s*\d{1,3})?\s*$")


def _catalogue_rows(source, doc, offset, context):
    if "odnd_rolls" in context:
        return context["odnd_rolls"]
    results = []
    for printed, title, top, bottom, left, right in TABLE_LANES.get(source, ()):
        lines = [
            line for line in _page(doc, context, printed, offset)
            if top <= line.y < bottom and left <= line.x < right
        ]
        current = None
        for row in _visual_rows(lines):
            rolls = [line for line in row if line.x < left + 55 and DICE.fullmatch(line.text)]
            words = " ".join(line.text for line in row if line not in rolls).strip()
            if rolls:
                if current:
                    results.append(current)
                current = [printed, title, " ".join(line.text for line in rolls), words]
            elif current and words:
                current[3] += " " + words
        if current:
            results.append(current)
    context["odnd_rolls"] = [row for row in results if row[3].strip()]
    return context["odnd_rolls"]


def _heading(line):
    if not any(style in line.font for style in ("Bold", "Italic", "Oblique")):
        return ""
    variants = (
        "Scarab of Insanity", "Ebony fly", "Onyx Dog", "Marble Elephant",
        "2 Golden Lions", "3 Ivory Goats", "Sword +1. Cursed", "Sword -2. Cursed",
        "Amulet vs. Crystal Balls and ESP",
    )
    for name in variants:
        if line.text.casefold().startswith(name.casefold() + " ") or line.text.startswith(name + ":"):
            return name
    match = re.match(r"^([^:]{2,100}?)(?:\s*:\s*|\.(?=\s+[A-Z]))", line.text)
    if not match:
        return ""
    title = match[1]
    if title == "Protection":
        specific = re.match(r"^Protection:\s*(Lycanthropes|Undead|Elementals|Magic):", line.text)
        if specific:
            title += ": " + specific[1]
    if len(title.split()) > 14 or title[:1].islower():
        return ""
    return title


def _segments(source, doc, offset, context):
    if "odnd_segments" in context:
        return context["odnd_segments"]
    limits = {MONSTERS: (30, 38), GREYHAWK: (46, 60), BLACKMOOR: (24, 24)}
    first, last = limits[source]
    entries = []
    current = None
    for printed in range(first, last + 1):
        for line in _ordered(_page(doc, context, printed, offset)):
            if source == GREYHAWK and printed == 46 and line.y < 236:
                continue
            if source == MONSTERS and printed == 30 and not current and line.y < 490:
                continue
            if source == BLACKMOOR and not current and "new magic and treasure" not in _key(line.text):
                continue
            name = _heading(line)
            if name:
                current = (name, [])
                entries.append(current)
            if current:
                current[1].append(line)
    context["odnd_segments"] = entries
    return entries


# Source titles and matching aliases only. The book text is read at runtime.
VARIANTS = {
    "Sword +1 with Locate Objects": ("Sword +1, Locating Objects Ability",),
    "Sword +1, +3 vs. Trolls": ("Sword +1, +3 vs. Trolls (Clerics)",),
    "Flaming Sword +1": ("Sword, Flaming: +1",),
    "Sword +1 with Wishes": ("Sword +1, Wishes Included",),
    "Sword +2 with Charm Person": ("Sword +2, Charm Person Ability",),
    "Life Energy Draining Sword": ("Sword, One Life Energy Draining Ability",),
    "Cursed Sword -2": ("Sword -2 (Cursed Sword)", "Sword -2. Cursed"),
    "Cursed Sword +1": ("Sword +1. Cursed", "Sword +1, Cursed"),
    "Dagger +1, +2 vs. Goblins and Kobolds": ("Dagger +1 vs. Man-Sized Opponents, +2 vs. Goblins and Kobolds",),
    "Dagger +2, +3 vs. Orcs, Goblins and Kobolds": ("Dagger +2 vs. Man-Sized Opponents, +3 vs. Orcs, Goblins and Kobolds",),
    "Returning War Hammer +3": ("War Hammer +3, 6\" Throwing Range with Return",),
    "Potion of Diminution": ("Diminuation",),
    "Potion of Self-Polymorph": ("Polymorph (Self)",),
    "Cursed Scroll": ("1 Curse",),
    "Protection Scroll \u2014 Lycanthropes": ("Protection: Lycanthropes",),
    "Protection Scroll \u2014 Undead": ("Protection: Undead",),
    "Protection Scroll \u2014 Elementals": ("Protection: Elementals",),
    "Protection Scroll \u2014 Magic": ("Protection: Magic",),
    "Ring of Protection, 5\u2032 Radius": ("Protection, 5' radius", "Protection, 5' r.", "Protection"),
    "Ring of Protection +2 (5-foot Radius)": ("Protection, +2, 5' radius",),
    "Wand of Secret Door and Trap Detection": ("Secret Doors and Traps Detection",),
    "Wand of Paralyzation": ("Paralization",),
    "Crystal Ball": ("Crystal Balls",),
    "Crystal Ball with Clairaudience": ("Crystal Balls",),
    "Crystal Ball with ESP": ("Crystal Ball with E S P", "Crystal Balls"),
    "Medallion of ESP, 3\u2033": ("Medallion of ESP, 3\" Range", "Medallions of ESP"),
    "Medallion of ESP, 9\u2033": ("Medallion of ESP, 9\" Range", "Medallions of ESP"),
    "Amulet against Crystal Balls and ESP": ("Amulet vs. Crystal Balls and ESP",),
    "Jewel of Attacks upon the Owner": ("Jewels of Attacks Upon the Owner",),
    "Brazier Commanding Fire Elementals": ("Elemental Control Items",),
    "Bowl Commanding Water Elementals": ("Elemental Control Items",),
    "Holy Sword +5": ("Holy Sword, +5",),
    "Sword of Cold": ("Sword, of Cold: +3",),
    "Arrow of Slaying": ("Arrows of Slaying",),
    "Armor +4": ("Armor/Shield +4",),
    "Armor +5": ("Armor/Shield +5",),
    "Shield +4": ("Armor/Shield +4",),
    "Shield +5": ("Armor/Shield +5",),
    "Armor & Shield +4": ("Armor/Shield +4",),
    "Armor & Shield +5": ("Armor/Shield +5",),
    "Amulet of Inescapable Location": ("Amulet of Inescapable Locating",),
    "Ring of Telekinesis": ("Telekenesis", "Telekenisis"),
    "Ring of Many Wishes": ("Many Wishes (4-24)",),
    "Censer Controlling Air Elementals": ("Censor Controlling Air Elementals", "Elemental Control Items"),
    "Stone Controlling Earth Elementals": ("Stone of Controlling Earth Elementals", "Elemental Control Items"),
    "Censer of Summoning Hostile Air Elementals": ("Censor Summoning Hostile Air Elementals", "Censor of Summoning Hostile Air Elementals"),
    "Bracers of Defense (AC 6)": ("Bracers of Defense, Armor Class 6", "Bracers of Defense"),
    "Bracers of Defense (AC 4)": ("Bracers of Defense, Armor Class 4", "Bracers of Defense"),
    "Bracers of Defense (AC 2)": ("Bracers of Defense, Armor Class 2", "Bracers of Defense"),
    "Bracers of Defenselessness (AC 12)": ("Bracers of Defenselessness, Armor Class 12", "Bracers of Defenselessness"),
    "Javelin of Lightning": ("2-5 Javelins of Lightning", "Javelins of Lightning"),
    "Figurine of Wondrous Power, Ebony Fly": ("Figurines of Wondrous Power, Ebony Fly", "Ebony fly"),
    "Figurine of Wondrous Power, Onyx Dog": ("Figurines of Wondrous Power, Onyx Dog", "Onyx Dog"),
    "Figurine of Wondrous Power, Marble Elephant": ("Figurines of Wondrous Power, Marble Elephant", "Marble Elephant"),
    "Figurines of Wondrous Power, Golden Lions": ("Figurines of Wondrous Power, 2 Golden Lions", "2 Golden Lions"),
    "Figurines of Wondrous Power, Ivory Goats": ("Figurines of Wondrous Power, 3 Ivory Goats", "3 Ivory Goats"),
    "Black Pearl": ("Black Pearls",),
    "Heward's Mystical Organ": ("Reward's Mystical Organ",),
    "Crowns, Orbs and Sceptres": ("Crowns, Orbs and Scepters",),
}


def _aliases(name):
    variants = [name, *VARIANTS.get(name, ())]
    numbered_scroll = re.fullmatch(r"Spell Scroll \((\d+)\)", name)
    if numbered_scroll:
        count = numbered_scroll[1]
        variants.append(count + (" Spell" if count == "1" else " Spells"))
    for prefix in ("Potion of ", "Ring of ", "Wand of "):
        if name.startswith(prefix):
            variants.append(name.removeprefix(prefix))
    return list(dict.fromkeys(_key(value) for value in variants))


def _short_title(name):
    return re.sub(r"\s*\((?:F|M|C|T|All|C,\s*M)\)\s*$", "", name).strip()


def _matching_rolls(source, doc, offset, context, record):
    aliases = _aliases(record["name"])
    allowed = {
        "potions": ("POTIONS",), "rings": ("RINGS",), "scrolls": ("SCROLLS",),
        "weapons": ("SWORD", "MISCELLANEOUS WEAPONS", "MISCELLANEOUS MAGIC"),
        "staves": ("WANDS",), "wands": ("WANDS",), "rods": ("WANDS",),
        "armor": ("ARMOR",), "shields": ("ARMOR",),
    }
    sections = allowed.get(record["type"], ("MISCELLANEOUS MAGIC",))
    candidates = []
    for printed, title, roll, text in _catalogue_rows(source, doc, offset, context):
        if not any(title.startswith(section) for section in sections):
            continue
        lookup = _key(_short_title(text))
        for priority, alias in enumerate(aliases):
            if lookup == alias:
                candidates.append((3, -priority, printed, title, roll, text))
            elif lookup.startswith(alias + " ") and len(alias.split()) >= 3:
                candidates.append((1, -priority, printed, title, roll, text))
    if not candidates:
        return []
    best = max((row[0], row[1]) for row in candidates)
    # Pick the exact item once. Identical overlapping names are audited explicitly.
    winners = list(dict.fromkeys((p, t, r, n) for s, i, p, t, r, n in candidates if (s, i) == best))
    if len(winners) != 1:
        return []
    printed, title, roll, name = winners[0]
    return [_table(printed, ["Roll", "Item"], [[roll, name]], title)]


def _matches_segment(source, doc, offset, context, record):
    aliases = _aliases(record["name"])
    possibilities = []
    group = None
    category_heads = {
        "POTIONS": "potions", "SCROLLS": "scrolls", "RINGS": "rings",
        "WANDS AND STAVES": "wands", "WANDS, STAVES, AND RODS": "wands",
    }
    for title, lines in _segments(source, doc, offset, context):
        group = category_heads.get(title, group)
        if not lines or (source in {MONSTERS, GREYHAWK} and record["type"] in {"potions", "rings"}
                         and group != record["type"]):
            continue
        printed = lines[0].page
        if not record["page"] - 1 <= printed <= record["endPage"] + 1:
            continue
        head = _key(title)
        if head in aliases:
            possibilities.append((abs(printed - record["page"]), aliases.index(head), title, lines))
    if not possibilities:
        return []
    _, _, title, lines = min(possibilities, key=lambda group: group[:2])
    if source == GREYHAWK:
        return _greyhawk_details(doc, offset, context, record["name"], title, lines)
    return _prose_sections(lines, title)


def _band(doc, offset, context, page, start, end):
    return [line for line in _page(doc, context, page, offset) if start <= line.y < end]


def _dice_table(doc, offset, context, page, start, end, headers, title=None):
    rows = []
    for row in _visual_rows(_band(doc, offset, context, page, start, end)):
        if len(row) > 1:
            rows.append([line.text.strip() for line in row])
    return _table(page, headers, rows, title) if rows else None


def _greyhawk_deck(lines, title):
    pre = [line for line in lines if line.page == 59 and line.y < 254]
    post = [line for line in lines if line.page == 60 or line.y > 501]
    rows = []
    for group in _visual_rows(line for line in lines if line.page == 59 and 254 <= line.y < 501):
        card = next((line for line in group if line.x < 55), None)
        effect = " ".join(line.text for line in group if line is not card)
        if card:
            rows.append([card.text, effect])
        elif rows and effect:
            if rows[-1][1].endswith("-") and effect[:1].islower():
                rows[-1][1] = rows[-1][1][:-1] + effect
            else:
                rows[-1][1] += " " + effect
    sections = _prose_sections(pre, title)
    if rows:
        sections.append(_table(59, ["Card", "Effect"], rows))
    return sections + _prose_sections(post)


def _greyhawk_details(doc, offset, context, name, title, lines):
    if name == "Deck of Many Things":
        return _greyhawk_deck(lines, title)
    if name == "Bag of Tricks":
        bounds = (51, 134, 214, ["Die Roll", "Animal", "Armor Class", "Damage Caused", "Hit Dice"])
    elif name == "Sphere of Annihilation":
        bounds = (56, 112, 216, ["Level of Magic-Use", "Probability of Control/Turn"])
    else:
        return _prose_sections(lines, title)
    page, start, end, headers = bounds
    before = [line for line in lines if line.page < page or (line.page == page and line.y < start)]
    after = [line for line in lines if line.page > page or (line.page == page and line.y >= end)]
    rows = []
    for group in _visual_rows(_band(doc, offset, context, page, start + 9, end)):
        if len(group) == len(headers):
            rows.append([line.text for line in group])
    if not rows:
        return _prose_sections(lines, title)
    return _prose_sections(before, title) + [_table(page, headers, rows)] + _prose_sections(after)


def _monsters_shared(doc, offset, context, record, prose):
    name, kind = record["name"], record["type"]
    if name == "Cursed Scroll":
        start = _prose_sections(_band(doc, offset, context, 25, 0, 70), "Curse Scroll")
        curse = _dice_table(doc, offset, context, 25, 85, 144, ["Die Roll", 'Curse: (Range 3" diameter)'])
        return start + ([curse] if curse else [])
    if kind == "scrolls" and name.startswith("Spell Scroll"):
        return _prose_sections(_band(doc, offset, context, 32, 362, 481), "SCROLLS")
    if kind in ("armor", "shields"):
        return _prose_sections(_band(doc, offset, context, 31, 8, 53), "ARMOR")
    if kind == "weapons":
        if record["page"] == 23:
            return _prose_sections(_band(doc, offset, context, 30, 505, 554), "SWORDS, DAMAGE BONUSES")
        bounds = [
            ("Magic Arrows", 79, 114), ("Magic Bow", 115, 139), ("Axe", 139, 173),
            ("War Hammer", 173, 256), ("Spear", 257, 292),
        ]
        for term, start, end in bounds:
            if term in name:
                return _prose_sections(_band(doc, offset, context, 31, start, end))
        return _prose_sections(_band(doc, offset, context, 31, 55, 76), "MISCELLANEOUS WEAPONS")
    if kind == "potions" and not prose:
        return _prose_sections(_band(doc, offset, context, 31, 292, 343), "POTIONS")
    if name == "Ring of Many Wishes":
        return _prose_sections(_band(doc, offset, context, 33, 318, 426), "Three Wishes")
    if kind == "rings" and not prose:
        return _prose_sections(_band(doc, offset, context, 33, 132, 191), "RINGS")
    return []


def _frog_ring(doc, offset, context):
    lines = sorted(_band(doc, offset, context, 44, 92, 125), key=lambda line: line.y)
    words = " ".join(line.text for line in lines)
    found = re.search(r"These fifth level magic-users each wear a Ring of Killer Frog Control, worth [^.]*\.", words)
    return [{"page": 44, "text": found[0]}] if found else []


def _artifact_entries(doc, offset, context):
    if "odnd_artifacts" in context:
        return context["odnd_artifacts"]
    items = []
    current = None
    heading_lines = []
    for printed in range(40, 50):
        for line in _ordered(_page(doc, context, printed, offset)):
            if line.font.startswith("Albertus") and line.text.isupper():
                if current and not heading_lines:
                    items.append(current)
                heading_lines.append(line)
                current = (
                    " ".join(fragment.text for fragment in heading_lines),
                    list(heading_lines),
                )
                continue
            heading_lines.clear()
            if current:
                current[1].append(line)
    if current:
        items.append(current)
    context["odnd_artifacts"] = items
    return items


ORBS = (
    "Orb of the Hatchling", "Orb of the Dragonette", "Orb of the Dragon",
    "Great Firedrake's Orb", "Orb of the Eldest Worm",
)
POWER_CODE = re.compile(r"(?<![A-Z])((?:III|IV|II|I|V)[A-Z])(?![A-Z])")
POWER_ROW = re.compile(r"^([A-Z\s]{2,9})\s*[-\u2013\u2014]\s*(.*)$")


POWER_REFERENCE = re.compile(r"^TABLE\s*(III|IV|II|I|V|HI)?\s*[:.]?\s+([A-Z][A-Z\s,.;]+)$")


def _power_references(rows):
    codes = []
    unresolved = []
    for row in rows:
        reference = POWER_REFERENCE.fullmatch(row.strip())
        if not reference:
            continue
        prefix, value = reference.groups()
        spaced_prefix = prefix or r"(?:III|IV|II|I|V)"
        value = re.sub(r"\b(" + spaced_prefix + r")\s+([A-Z])\b", r"\1\2", value)
        for code in re.findall(r"[A-Z]+", value):
            if POWER_CODE.fullmatch(code) and (prefix is None or re.fullmatch(prefix + r"[A-Z]", code)):
                codes.append(code)
            else:
                unresolved.append((prefix, code))
    return list(dict.fromkeys(codes)), list(dict.fromkeys(unresolved))


def _artifact_power_rows(doc, offset, context):
    if "odnd_power_rows" in context:
        return context["odnd_power_rows"]
    rows = []
    current = None
    table_name = ""
    for printed in range(51, 56):
        for group in _visual_rows(_page(doc, context, printed, offset)):
            text = " ".join(line.text for line in group)
            heading = re.fullmatch(r"TABLE\s+(I|II|III|IV|V)", text)
            raw = POWER_ROW.fullmatch(text)
            code = re.sub(r"\s", "", raw[1]) if raw else ""
            match = raw if POWER_CODE.fullmatch(code) and group[0].x < 45 else None
            if heading or match:
                if current:
                    rows.append(current)
                    current = None
            if heading:
                table_name = "TABLE " + heading[1]
            elif match:
                current = [printed, table_name, code, match[2]]
            elif current and text and not text.isupper() and group[0].x >= 30:
                current[3] += " " + text
            elif current and group[0].x < 30:
                rows.append(current)
                current = None
    if current:
        rows.append(current)
    context["odnd_power_rows"] = rows
    return rows


def _resolved_powers(doc, offset, context, references):
    codes, unresolved = _power_references(references)
    grouped = defaultdict(list)
    identified = defaultdict(int)
    for printed, title, code, text in _artifact_power_rows(doc, offset, context):
        if code in codes:
            grouped[(printed, title)].append([code, text])
            identified[code] += 1
    results = [_table(page, ["Code", "Effect"], rows, title) for (page, title), rows in grouped.items()]
    warnings = []
    if unresolved:
        refs = [f"{code} under Table {prefix}" if prefix else code for prefix, code in unresolved]
        warnings.append("Printed suggested powers with no matching code in the named table: " + ", ".join(refs) + ".")
    absent = [code for code in codes if not identified[code]]
    if absent:
        warnings.append("Printed suggested powers absent from the power tables: " + ", ".join(absent) + ".")
    duplicated = [code for code in codes if identified[code] > 1]
    if duplicated:
        warnings.append("The source prints more than one power row for " + ", ".join(duplicated) + ".")
    return results, " ".join(warnings)


def _artifact(doc, offset, context, record):
    name = record["name"]
    if name in ORBS:
        idx = ORBS.index(name) + 1
        lines = _ordered(_page(doc, context, 50, offset))
        segments = defaultdict(list)
        current = None
        for line in lines:
            if line.y >= 290:
                break
            prefix = re.match(r"^([1-5])\)\s", line.text)
            if prefix:
                current = int(prefix[1])
            if current:
                segments[current].append(line)
        matrix = []
        row_index = 0
        for line_group in _visual_rows(_band(doc, offset, context, 50, 311, 478)):
            cells = [line.text for line in line_group]
            if cells and re.fullmatch(r"[1-5]\)", cells[0]):
                row_index = int(cells.pop(0)[0])
            if row_index == idx and len(cells) >= 3 and cells[0] == "TABLE":
                matrix.append([" ".join(cells[:2]), " ".join(cells[2:])])
        shared = _band(doc, offset, context, 50, 44, 94)
        sections = _prose_sections(shared + segments[idx], name)
        if matrix:
            sections.append(_table(50, ["Table", "Suggested powers"], matrix))
        power_tables, note = _resolved_powers(doc, offset, context, [" ".join(row) for row in matrix])
        return sections + power_tables, note if matrix else "The orb's row could not be isolated in the original table."

    names = set(_aliases(name))
    for heading, lines in _artifact_entries(doc, offset, context):
        if _key(heading).removeprefix("the ") not in names:
            continue
        text = _text(lines)
        power_tables, note = _resolved_powers(doc, offset, context, text.splitlines())
        return _prose_sections(lines, heading) + power_tables, note
    return [], "The original item's heading could not be identified."


def extract(book_id, doc, record, offset, context=None):
    """Return only the named item prose and its applicable selection rows."""
    if book_id not in BOOK_IDS:
        return {"sections": [], "incomplete": True}
    context = {} if context is None else context
    record = {**record, "endPage": record.get("endPage") or record["page"]}
    if book_id == ELDRITCH:
        sections, note = _artifact(doc, offset, context, record)
        result = {"sections": sections, "incomplete": bool(note)}
        if note:
            result["sourceNote"] = note
        return result
    name = record["name"]
    if book_id == BLACKMOOR and name == "Ring of Killer Frog Control":
        return {
            "sections": _frog_ring(doc, offset, context),
            "incomplete": True,
            "sourceNote": "Blackmoor mentions the ring on page 44 and gives its value. It has no standalone description in this book.",
        }

    prose = _matches_segment(book_id, doc, offset, context, record)
    rolls = _matching_rolls(book_id, doc, offset, context, record)
    if book_id == GREYHAWK and name.startswith("Horn of Valhalla, "):
        metal = name.split(", ", 1)[1]
        headline = _band(doc, offset, context, 53, 106, 140)
        named = []
        for group in _visual_rows(_band(doc, offset, context, 53, 141, 176)):
            row = " ".join(line.text for line in group)
            if row.startswith(metal):
                named.append(row)
        prose = _prose_sections(headline, "Horn of Valhalla")
        if named:
            prose.append({"page": 53, "text": "\n".join(named)})
    if book_id == MONSTERS:
        shared = _monsters_shared(doc, offset, context, record, prose)
        if not prose or record["type"] in ("armor", "shields"):
            prose = shared or prose
        if name == "Protection Scroll \u2014 Undead" and len(prose) >= 2:
            eligible = _dice_table(doc, offset, context, 33, 22, 54, ["Hit Dice", "Affected"])
            if eligible:
                prose[1]["text"] = _text(_band(doc, offset, context, 33, 58, 72))
                prose.insert(1, eligible)

    sections = [*prose, *rolls]
    return {"sections": sections, "incomplete": not sections}
