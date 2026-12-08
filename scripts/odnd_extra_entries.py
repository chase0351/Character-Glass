"""Locate magic items in additional original D&D sources."""

from hashlib import sha256
from pathlib import Path
import re


GODS = "odnd-gods-demi-gods-heroes"
WINTERCON = "odnd-wintercon-tsojconth"
ORIGINAL = "1st Edition (ODD, D&D Basic, AD&D)/ D&D Original Edition"
_LIGATURES = str.maketrans({"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl", "\u00ad": None})
_TYPES = {
    "a": "armor", "h": "shields", "w": "weapons", "s": "weapons",
    "g": "weapons", "m": "miscellaneous", "t": "staves", "d": "rods",
    "n": "wands", "r": "rings", "f": "artifacts", "p": "potions",
}

# Printed page and text-block index. Multiple ranges preserve continuation
# pages and associate variants with the complete list that defines them.
_GODS_ITEMS = """
1.11|m|Ra’s Sun Galley
1.14|a|Shu’s Phoenix Armor +5
1.14|t|Shu’s Double-Strength Staff of Wizardry
2.0|m|Geb’s Crown of Summoning
2.0|t|Geb’s Staff of Regeneration and Energy Drain
2.4|d|Thoth’s Death Scepter
2.7|w|Javelin of Darkness
2.15|m|Crown of Osiris
2.15|d|Osiris’s Scepter of Cancellation
3.1|w|Anhur’s Sun Mace +5
3.3|d|Scepter of the Gods
3.4|m|Thet
3.6|w|Seker’s Mace of Disruption +3
3.9|w|Horus’s Lance
3.9|s|Horus’s Sword +3
4.6|m|Isis’s Headdress
4.7|m|Isis’s Spell-Resisting Charm
7.0-1|d|Life Scepter
7.6|w|Vajra
7.9|w|Agni’s Shaft of Flame
8.0|m|Red Chariot of Agni
8.2|w|Ajagava
8.2|s|Shiva’s Sword of Wind +3
8.2|w|Pinaka
8.2|w|Khatunanga
8.4|w|Surya’s Shaft of Light +4
8.5|m|Surya’s Chariot
8.7|m|Vishnu’s Shell of Etherealness
8.7|w|Vishnu’s Disc
8.7|m|Vishnu’s Lotus of Healing
8.7|w|Vishnu’s Mace of Disintegration
8.7|w|Sarnge
8.7|s|Mandaka
9.2|w|Brahama’s Bow of Curses
9.2|m|Brahama’s Clay Jug
9.2|m|Brahama’s Bracelet of Wishes
9.9|m|Rudra’s Portable Hole
9.9|m|Rudra’s Talking Skull
9.9|m|Rudra’s Cloning Box
10.12|w|Yama’s Noose +5
10.12|w|Yama’s Mace +3
11.18|w|Fire-Throwing Disc +3
13.9|w|Poseidon’s Spell-Absorbing Trident +5
14.1|w|Apollo’s Bow
14.1|w|Apollo’s Adamant Arrows +3
14.1|m|Apollo’s Harp
14.4|m|Athene’s War Helm
14.4|h|Athene’s Medusa Shield +5
14.4|w|Athene’s Spear
14.8|w|Ares’s Spear
14.8|s|Ares’s Sword +5
14.11|m|Hermes’s Winged Sandals
14.11|m|Hermes’s Helm of Invisibility
14.11|t|Hermes’s White Staff
15.6|w|Cronos’s Adamant Sickle +5
15.9|s|Coeus’s Sword +4
17.2|h|Hephaestus’s Shield +3
17.4|w|Furies’ Barbed Whips
17.9|w|Cyclopes’ Lightning Bolt Javelin
18.10|m|Dagda’s Cauldron
18.10|m|Dagda’s Sentient Harp
18.13|a|Manannan Mac Lir’s Sea-Shell Armor +5
18.13|w|Manannan Mac Lir’s Trident
19.1|w|Yellow Shaft
19.1|w|Red Shaft
19.1|m|Helm of the Red and Yellow Gems
19.1|m|Wave Sweeper
19.10|w|Goibhnie’s Weapons
19.10|m|Goibhnie’s Spell-Nullifying Amulet
19.14|a|Armor of Leaves +5
19.14|w|Wooden Mallet +5
20.4|m|Nuada’s Silver Hand
20.4|s|Nuada’s Sword +5
20.8|a|Brigit’s Armor of Flame +5
20.10|w|Medhbh’s Spears
21.6|w|Gae Bolg
21.9|d|Math’s Rod of Power
21.13-14|m|Torc of the Gods
21.15-16|w|Tathlum
22.7|f|Gungnir
22.8|w|Odin’s Bow
22.9-10|f|Odin’s Rune Wand
22.10|a|Odin’s Corselet of Mail +5
22.11|m|Odin’s Helm +5
23.1|f|Draupnir
23.6|m|Hlidskialf
23.10-11|w|Mjolnir
23.12|m|Megingjarder
24.1|m|Thor’s Magical Gloves of Power
24.1|m|Thor’s Air Chariot
25.2|s|Hofud
25.2|a|Heimdall’s White Armor +3
25.2|m|Gjaller
25.8|s|Vidar’s Two-Handed Sword +3
25.12,26.1|w|Vali’s Bow +4
25.12,26.1|w|Vali’s Arrow of Lightning
25.12,26.1|w|Vali’s Arrow of Monster Slaying
25.12,26.1|w|Vali’s Arrow of Giant Slaying
25.12,26.1|w|Vali’s Arrow of Flight +3
26.3|w|Uller’s Yew Bow +3
26.3|w|Uller’s Arrow of Animal Slaying
26.8|m|Loki’s Magical Boots
27.2|s|Frey’s Sword
27.2|m|Frey’s Ship
28.1|m|Freya’s Cloak of Falcon Feathers
28.1|m|Brisingamen
29.3|m|Valkyr Swan Plumage
29.5|n|Hermod’s Wand of Dispel Magic
32.6|s|Sigurd’s Mithril Vorpal Blade +4
32.7|a|Hauberk of Gold
32.8|m|Helm of Dread
32.9|r|Anvaranaut
34.10|m|Kantele
34.11|w|Vainamoinen’s Self-Loading Crossbow
34.11,41.7|w|Crossbow of Accuracy
34.11|w|Vainamoinen’s Crossbow Bolts +2
34.12|m|Vainamoinen’s Boat of Holding
34.12|m|Vainamoinen’s Stormproof Boat
35.1|m|Vainamoinen’s Belt of Cloud Giant Strength
35.2|w|Vainamoinen’s Axe +5
35.3|w|Knife of Sharpness
35.5|g|Vainamoinen’s Sword
36.3|s|Lemmikainen’s Sword +5
36.4|w|Lemmikainen’s Dagger +3
36.7|w|Javelin of Distance
36.8|w|Lemmikainen’s Bow +3
36.8|w|Lemmikainen’s Animal Slaying Arrows
36.9|m|Snowshoes of Speed and Traveling
36.10|m|Lemmikainen’s Magical Bush
37.2|w|Axe of Cutting
37.3|g|Kullervo’s Sword
37.10|w|Joukahainen’s Crossbow of Speed +3
37.11|m|Joukahainen’s Light Boat
37.11,34.12|m|Joukahainen’s Boat of Holding
37.13|m|Joukahainen’s Golden Helm
38.11|m|Ilmatar’s Ball of Legends
38.12|m|Ilmatar’s Flying Sledge
39.4|w|Thumb Height Man’s Flaming Axe +3
39.11|w|Sampsa’s Axe
40.6|m|Old Crone’s Wood
41.2|s|Ukko’s Flaming Sword
43.11|m|Rake of Iron
43.12|w|Whip of Summoning
44.0|m|Salve of Healing
44.1|m|Fragments of the Great Tree
44.2|m|Goblet of Sleep
44.2|m|Goblet of Death
44.2|m|Goblet of Fixation
44.3|m|Flock-Summoning Wool
44.4|m|Bird-Summoning Feathers
45.12|s|Mitra’s Sword of Cold +4
45.17|w|Asura’s Spear of Light
46.8-9|m|Black Pearls of Yezud
47.8-9|f|Toth Amon’s Ring
49.5|w|Falling-Star Knife
49.12-13|m|Heart of Ahriman
49.14-15|m|Chest of Zorathus
49.21|m|Vampire Gorgon’s Red Mask
50.0-1|r|Star of Khorala
50.4-5|m|Book of Skelos
50.6-7|p|Purple Lotus (Powder)
50.8-9|m|Orichalcum
50.10-11|m|Dragon Ships
50.12-13|m|Golden Serpent Belt
50.14-15|f|Claw of Nergal
50.16-17|m|Cobra Crown
50.18-19|m|Vara’s Gem
50.20-21|p|Black Lotus
50.22-23|d|Dread Sceptre of Munthassem Khan
51.0-1|f|Heart of Tammuz
51.2-3|m|Pictish Bag of Demons
51.4-5|p|Purple Lotus (Drink)
51.6-7|m|Mirror of Lazbekri
51.8-9|r|Ring of Rakhaman
51.10-11|p|Yellow Lotus
52.12-13|r|Ring of Kings
52.14-15|g|Stormbringer
53.7,52.14-15|g|Mournblade
53.14|s|Arioch’s Sword of Cancellation
54.5|m|Dead Gods’ Book
54.8|h|Shield of Chaos
59.13-14|w|Arrows of Law
59.15-16|m|Black Crystal Door
59.17-18|m|Nanorion Stones
59.19-20|m|Noose of Flesh Powder
62.6|w|Huan-Ti’s Halberd +2
62.6|s|Huan-Ti’s Sword of Yin Slaying +3
62.6|m|Huan-Ti’s Chariot
62.9|w|Chih-Chiang Fyu-Ya’s Bow
62.15|a|Lei Kung’s Lightning Armor +3
62.15|w|Lei Kung’s Thunder Hammer +4
62.15|m|Lei Kung’s Drums
63.1|a|Yu Shih’s Rusting Armor +3
63.1|m|Yu Shih’s Blue Helm
63.4|s|Wind Counts’ Lightning Bolt Swords
63.4|m|Wind Counts’ Sack of Winds
63.17|m|Center’s Silver Spoon
63.17|m|Center’s Cloudkill Jug
64.3|s|Fever
64.3|m|Spring’s Plague Bag
64.6|m|Summer’s Fever Fan
64.9|m|Autumn’s Clay Jug
64.13|m|Lu Yueh’s Fan of Chills
64.13|m|Lu Yueh’s Cloudkill Gourd
64.13|r|Lu Yueh’s Ring of Rotting Sickness
64.13|n|Lu Yueh’s Wand of Wolves’ Teeth
64.13|m|Lu Yueh’s Vial of Endless Water
64.16|w|Shang Ti’s Shaft of Light +2
65.16|w|Tou Mu’s Unerring Bow
65.16|w|Tou Mu’s Spear +3
65.16|s|Tou Mu’s Dancing Sword +3
65.16|m|Tou Mu’s Red Flag
65.16|m|Tou Mu’s Living Dragon Head
65.16|m|Tou Mu’s Piece of the Moon
65.16|m|Amulets of Yin and Yang
65.16|m|Tou Mu’s Lotus of Healing
65.16|m|Tou Mu’s Flying Chariots
66.1|m|Tome of Death
66.1|m|Tome of Raising the Dead
66.7|w|Chao Kung Ming’s Exploding Pearls
66.10|w|No Cha’s Disintegrating Spear
66.10|w|No Cha’s Gold Brick
66.10|m|No Cha’s Panther-Skin Bag
66.10|m|No Cha’s Strangling Bracelet
67.1|m|Ma Yuan Shuai’s Weapon Stone
67.11-12|s|Dancing Sword of Lightning
67.13-14|m|Canon of Changes
67.15-16|m|Fire Gems
67.17-18|d|Jade Scepter of Defending
67.19-20|m|The 5 Fire, 7 Feather Fan of Defending
68.1-2|m|Wind Fire Wheels
68.3-4|m|Giant Black Pearl
68.5-6|w|Slay Demon Whip
68.5-6|w|Slay God Whip
68.5-6|w|Slay Law Whip
68.5-6|w|Slay Evil Whip
68.7-8|m|Yin-Yang Mirror
68.9-10|n|Iron Wand
"""


def _records(entries):
    records = []
    for line in entries.strip().splitlines():
        locator, kind, name = line.split("|")
        ranges = []
        for span in locator.split(","):
            page, block_range = span.split(".")
            first, _, last = block_range.partition("-")
            ranges.append((int(page), int(first), int(last or first)))
        record = {
            "name": name,
            "type": _TYPES[kind],
            "page": ranges[0][0],
            "endPage": max(page for page, _, _ in ranges),
            "key": re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"),
            "blocks": ranges,
        }
        if kind == "s":
            record["intelligence"] = "sword"
        elif kind == "f":
            record["intelligence"] = "artifact"
        records.append(record)
    return records


BOOKS = {
    GODS: {
        "filename": ORIGINAL + "/Supplement 4 - Gods, Demi-Gods & Heroes.pdf",
        "book": "Supplement IV: Gods, Demi-Gods & Heroes",
        "edition": "OD&D",
        "printing": "1976",
        "offset": 5,
        "items": _records(_GODS_ITEMS),
    },
    WINTERCON: {
        "filename": ORIGINAL + "/Modules/WinterCon V 1976 - Lost Caverns of Tsojconth.pdf",
        "book": "The Lost Caverns of Tsojconth",
        "edition": "OD&D",
        "printing": "1976 WinterCon V tournament",
        "offset": 0,
        "items": [{
            "name": "Daoud's Wondrous Lanthorn",
            "key": "daouds-wondrous-lanthorn",
            "type": "artifacts",
            "page": 8,
            "pageLabel": "PDF leaf 8 (unpaginated)",
            "distinct": True,
        }],
    },
}


_VALI_ARROWS = {
    "Vali’s Arrow of Lightning": 1,
    "Vali’s Arrow of Monster Slaying": 2,
    "Vali’s Arrow of Giant Slaying": 3,
    "Vali’s Arrow of Flight +3": 4,
}
_GOBLETS = {"Goblet of Sleep": 1, "Goblet of Death": 2, "Goblet of Fixation": 3}
_WHIPS = {"Slay Demon Whip": 1, "Slay God Whip": 2, "Slay Law Whip": 3, "Slay Evil Whip": 4}
_CLIPS = {
    (24, 1, "Thor’s Magical Gloves of Power"): (None, "\nTanngjost & Tanngrisner:"),
    (25, 2, "Hofud"): ("Sword:", "\nArmor:"),
    (25, 2, "Heimdall’s White Armor +3"): ("Armor:", "\nHorn:"),
    (25, 2, "Gjaller"): ("Horn:", None),
    (27, 2, "Frey’s Sword"): ("Sword:", "\nFrey’s Ship:"),
    (27, 2, "Frey’s Ship"): ("Frey’s Ship:", "\nGolden Bristles:"),
}
_NUMBERED_ROW = re.compile(r"(?m)^(\d+\.)(?:[ \t]*\n|[ \t]+)")

# Repairs for the reviewed typewritten scan. Preserve spellings and usages
# in the original even when the later printings changed them.
_LANTHORN_OCR = "30506269cbb171c437f523fcd10ab0c03bde53713af3fed6353497737678ddbd"
_LANTHORN_CORRECTIONS = (
    ("Jeweled", "jeweled"),
    ("never burns out,", "never burns out."),
    ("shuttered, ani", "shuttered, and"),
    ("alipped", "slipped"),
    ("vain certain", "gain certain"),
    ("Saphire\n— beam causes FEAR\nas wand", "Saphire — beam causes FEAR as wand"),
    ("Topas — SLAW apell", "Topaz — SLOW spell"),
    ("Ruby —\nHOLD spell", "Ruby — HOLD spell"),
    ("in « narrow", "in a narrow"),
    ("fora maxiaum", "for a maximum"),
    ('30".', "30'."),
    ("15°", "15'"),
    ("save vs,", "save vs."),
    ("\nit takes", "\nIt takes"),
    ("priem", "prism"),
    ("a 298", "a 25%"),
    ("60°", "60'"),
    ("‘then spun", "then spun"),
    ('«a 20"', "a 20'"),
    ("long ae", "long as"),
    ("lanthorn is spun,", "lanthorn is spun."),
    ("ara uses", "are uses"),
    ("nexpected man-\nner.", "nexpected manner."),
    ('Deaoud"s', "Daoud's"),
    ("eaploy", "employ"),
    ("a amall", "a small"),
    ("compartaant", "compartment"),
    ("muat", "must"),
    ("crushed geome", "crushed gems"),
    ("topases", "topazes"),
    ("rubles", "rubies"),
    ("aiscellaneous", "miscellaneous"),
    ("gems),\nI?", "gems). If"),
    ("not dons", "not done"),
    ("a 2% chance", "a 25% chance"),
    ("je-\nsired", "desired"),
    ("aagidal", "magical"),
    ("there ia", "there is"),
    ("i.e.\n,\n", "i.e.\n"),
    ("the omer", "the owner"),
    ("reclusive ani", "reclusive and"),
    ("lanthorn,\nIts value", "lanthorn.\nIts value"),
)


def _printed_blocks(doc, page, offset, context):
    cache = context.setdefault("printed_item_blocks", {})
    if page not in cache:
        pdf_page = doc[page + offset - 1]
        cache[page] = {
            block[5]: block[4].strip().translate(_LIGATURES)
            for block in pdf_page.get_text("blocks", flags=3)
            if block[6] == 0 and block[4].strip()
        }
    return cache[page]


def _reflow(block):
    """Join visual line wraps while retaining the printed numbered lists."""
    block = re.sub(r"(?<=\w)-\n(?=\w)", "-", block)
    lines = re.split(r"\n(?=\s*(?:\d+\.|—)\s)", block)
    return "\n".join(" ".join(line.split()) for line in lines)


def _clip(block, start, stop):
    if start:
        block = block[block.index(start):]
    if stop:
        block = block[:block.index(stop)]
    return block.strip()


def _list_rows(block, selected=None):
    matches = list(_NUMBERED_ROW.finditer(block))
    if not matches:
        return block, []
    rows = []
    for index, match in enumerate(matches):
        number = match[1]
        if selected is not None and int(number[:-1]) != selected:
            continue
        end = matches[index + 1].start() if index + 1 < len(matches) else len(block)
        rows.append([number, _reflow(block[match.end():end])])
    return block[:matches[0].start()].strip(), rows


def _entry_block(page, index, name, block):
    locator = (page, index)
    if locator == (22, 10):
        wand, armor = block.split("\nCorselet of Mail:", 1)
        if name == "Odin’s Corselet of Mail +5":
            return "Corselet of Mail:" + armor, []
        return _list_rows(wand)
    if locator == (25, 2):
        block = _clip(block, *_CLIPS[page, index, name])
        return _list_rows(block)
    if locator == (25, 12) or locator == (26, 1):
        main, _, footer = block.partition("\nVali will ")
        intro, rows = _list_rows(main, _VALI_ARROWS.get(name))
        if footer and name == "Vali’s Bow +4":
            intro = ("Vali will " + footer).strip()
        return intro, rows
    if locator == (44, 2):
        return _list_rows(block, _GOBLETS[name])
    if locator == (68, 6):
        return _list_rows(block, _WHIPS[name])
    if clip := _CLIPS.get((page, index, name)):
        block = _clip(block, *clip)
    return block, []


def _wintercon_lanthorn(doc, record, context):
    import pymupdf

    texter = Path("D:/Program Files/PDFgear/tessdata")
    if not (texter / "eng.traineddata").is_file():
        return {"sections": [], "incomplete": True, "sourceNote": "The verified OCR engine for this local scan is unavailable."}
    page = record["page"]
    if sections := context.get("lanthorn_sections"):
        return {"sections": sections}
    pix = doc[page - 1].get_pixmap(clip=pymupdf.Rect(337, 124, 568, 418), dpi=475, alpha=False)
    scanned = pix.pdfocr_tobytes(language="eng", tessdata=str(texter))
    with pymupdf.open("pdf", scanned) as recognized:
        text = recognized[0].get_text(flags=3, sort=False).strip()
    if sha256(text.encode("utf-8")).hexdigest() != _LANTHORN_OCR:
        return {"sections": [], "incomplete": True, "sourceNote": "This scan could not be matched to the proofread text."}
    for mistaken, printed in _LANTHORN_CORRECTIONS:
        text = text.replace(mistaken, printed)
    introduction, listed = text.split("\nSaphire", 1)
    gemstone_lines, beams = listed.split("\nThe colored beams", 1)
    beam_text, recharge_text = beams.split("\nWhile the lanthorn", 1)
    rows = [line.split(" — ", 1) for line in ("Saphire" + gemstone_lines).splitlines()]
    citation = {"page": page, "pageLabel": record["pageLabel"]}
    sections = [
        {**citation, "text": " ".join(introduction.split())},
        {**citation, "table": {"headers": [], "rows": rows}},
        {**citation, "text": "\n\n".join((
            "The colored beams" + " " + " ".join(beam_text.split()),
            "While the lanthorn" + " " + " ".join(recharge_text.split()),
        ))},
    ]
    context["lanthorn_sections"] = sections
    return {"sections": sections}


def extract(book_id, doc, record, offset, context):
    """Return item-specific paragraphs or power lists from the local PDF."""
    if book_id == WINTERCON:
        return _wintercon_lanthorn(doc, record, context)
    sections = []
    for page, first, last in record["blocks"]:
        blocks = _printed_blocks(doc, page, offset, context)
        excerpts = []
        for index in range(first, last + 1):
            if index not in blocks:
                continue
            text, rows = _entry_block(page, index, record["name"], blocks[index])
            if text:
                excerpts.append(_reflow(text))
            if rows:
                if excerpts:
                    sections.append({"page": page, "text": "\n\n".join(excerpts)})
                    excerpts.clear()
                sections.append({"page": page, "table": {"headers": [], "rows": rows}})
        if excerpts:
            sections.append({"page": page, "text": "\n\n".join(excerpts)})
    return {"sections": sections}
