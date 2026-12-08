"""Read verified magic-item excerpts from the scanned late AD&D 2e books."""

from hashlib import sha256
from pathlib import Path
import re

HELL = "adnd2-guide-to-hell"
SCARLET = "adnd2-scarlet-brotherhood"
SHAMAN = "adnd2-shaman"
TESSDATA = Path("D:/Program Files/PDFgear/tessdata")

# Printed folio, PDF leaf, rectangle enclosing item text, and fingerprint of
# the reviewed OCR. The PDF is the only source of complete item wording.
_CROPS = {
    "agra1": (24, 25, (294, 378, 547, 715), "e27a2b7ea63ca95d59fae72de76b029c25e442d57c4939347e7607ef8a35add0"),
    "agra2": (25, 26, (17, 111, 278, 256), "496096d9182883cc698f37a1f2e0666ce20448f998a5c091104620a1d2bd3a08"),
    "faith": (25, 26, (17, 283, 278, 385), "ea4162bfd7efd50cdeea83f79feda0e15a509f52ffb8bff681096d905b735855"),
    "axe": (25, 26, (17, 411, 278, 606), "3afcb83063e254fe267aa2a2250faddb0cdebc78ace882b3646cc907a36bf487"),
    "cross": (25, 26, (17, 633, 278, 689), "77329bb4433b0eb9b80472bc6de61a6bc3b401b9a632c315164f1b8d83b5d89e"),
    "scourge": (25, 26, (294, 461, 550, 708), "91ac399dccacc163db9aeb87e8cad0431ed097e016b1b7f38f6002565daa14e3"),
    "staff": (86, 87, (87, 171, 327, 414), "13f5cb4ece28b5b78a314b40626f15384db64e662b3590e3ffff4d45d057147c"),
    "cloak": (86, 87, (87, 433, 327, 504), "9ec042f641b66c9f13c07ec015446284e466665b5ed3c1cd5db7e16821edbc9a"),
    "weeping": (86, 87, (87, 521, 328, 666), "5786b21757fd9765a82fd7c4a7748092c61bc0e4197ffb2d5190c3d8bfc3886d"),
    "black": (86, 87, (334, 148, 578, 239), "ecf5e1681d0253df9b0e37920e98f5d229c1cf8d9b6c558d2ef150814c9f2215"),
    "batra": (86, 87, (334, 259, 578, 349), "baa7c0efd83ab399f6f9d5be2ccc8494968a1f065a221c198464b77a70196b32"),
    'feather1': (65, 67, (44, 413, 325, 860), '58d53082610d9f737317d9d746d7fcab3d03db356a54dc05eb9bfdb99c5aed11'),
    'feather2': (65, 67, (345, 144, 628, 430), '3910daf5878aec44f0a72c0f958cccd4a148b73c5f4b2047416ed75e9fb76370'),
    'bell1': (65, 67, (345, 456, 628, 861), '15d6d575eadf223a144e1141a46b643ae3ba712b79713292880ec9c260eef31b'),
    'bell2': (66, 68, (43, 148, 326, 345), 'f3122ec5b0fcfb370ec4b6a4302bd2a20247781ee58912ccb64824385fa79fc2'),
    'globe1': (66, 68, (43, 371, 326, 864), 'd8af6abad6070aac86c034f8b48c6d5c34aa33ccf049361accd55ef57fd9428a'),
    'globe2': (66, 68, (345, 148, 628, 656), 'd681f2783091c950c1ea017f8d55a969a132d1d5bae911999ceed9801bb4452c'),
    'rain1': (66, 68, (345, 669, 628, 864), '5343162f3c442bc5a65da3851adabed594a8e17f7bc15d9d93e8f70055846613'),
    'rain2': (67, 69, (43, 145, 326, 655), 'db7f74d6d858309208053002a4a3d92476d4d658d49498c2935365ffab8d54ed'),
    'lion1': (67, 69, (43, 681, 327, 861), '137414e7d6041b11e83011a6fe2dfc6165fb683ada3b41bdb12c514821f387a9'),
    'lion2': (67, 69, (345, 146, 628, 508), '07293a95960b3b751ed9ae60c3255b9f36eac77fd8880b903d9b98f0b4171b91'),
    'exorcisms1': (67, 69, (345, 620, 628, 862), 'a4408768bd79878d8a60e427ec8068e9387722c5c1cd911e7eccfd8a6a966017'),
    'exorcisms2': (68, 70, (42, 146, 324, 610), 'f8c023575abe36f5125fe409c23ebdf1663a50fe418b831d9e271fdb2d232f6b'),
    'anika1': (68, 70, (41, 639, 324, 864), '75253b2b9ede63806b55818ba9f5e0c13f814481d81bd6dc7be46313016dd3b4'),
    'anika2': (68, 70, (343, 146, 626, 433), '5f0e36f511c79611fc87767236af374bb7f9f880ffad7cce367a1721404e5371'),
    'incense1': (68, 70, (343, 460, 626, 864), 'b55d6b4be19c8fde459953ba582e82967846f55059fc6292c1bf0ce9ac44cf28'),
    'incense2': (69, 71, (41, 146, 324, 358), 'f0b33967f97492fa93c3706b1cd645c58ab9a1b183813abde53b9df9d63835e6'),
    'gdagger': (69, 71, (40, 636, 324, 774), '0e4b663ebf34ebb75b0f067fa624ec611a472bd90c086b7937e41a574890d157'),
    'garmor1': (69, 71, (40, 801, 324, 864), 'a97c7ca85d0c3687424e6fe413b3753154817a75b7fc0e6191f76dce1bdb759e'),
    'garmor2': (69, 71, (343, 146, 627, 462), 'a6ee60c7815bb95ee58a3eb530d20e137f46449a0491c85cccbeac2a80c5959a'),
    'gsword': (69, 71, (343, 490, 627, 834), '4f2f47b5a90dee5cfefc64b0bb61d6916d217e95052940e3c51f89731d11fa92'),
}
_CORRECTIONS = {
    "agra2": (("true name, Agrippas", "true name. Agrippas"),),
    "faith": (("offaith", "of faith"),),
    "axe": (("1d8+1/\n1d10+1", "1d8+1/1d10+1"),),
    "scourge": (
        ("ofdelight", "of delight"), ("Whena", "When a"),
        ("effects, If", "effects. If"),
    ),
    "staff": (
        ("staffis", "staff is"), ("ofSuel", "of Suel"), ("staffhas", "staff has"),
        ("hypnotusm", "hypnotism"), ("detect Ire", "detect lie"), ("staffmay", "staff may"),
    ),
    "weeping": (("6096 sD", "6096 SD"), ("whena", "when a"), ("IIlshar", "Ilshar")),
    "black": (("6027 sb", "6027 SD"), ("ofSyrul", "of Syrul"), ("Ite", "lie"), ("powerofthis", "power of this")),
    "batra": (("ofthe", "of the"), ("batrachian ts", "batrachian is"), ("ofanimal", "of animal")),
    'feather1': (('—2', '–2'), ('bonus an', 'bonus on'), ('lribute', 'tribute'), ('flack', 'flock'),),
    'feather2': (
        ('seamstress/ tailor', 'seamstress/tailor'),
        ('clork', 'cloak'),
        ('wearct 1s', 'wearer is'),
        ('way ta', 'way to'),
    ),
    'bell1': (
        ('jady', 'jade'),
        ('pift', 'gift'),
        ('fram', 'from'),
        ('uf supernatural', 'of supernatural'),
        ('hung ina', 'hung in a'),
        ('roar af', 'roar of'),
        ('round ar', 'round or'),
        ('the ell', 'the bell'),
    ),
    'bell2': (('beil', 'bell'), ('protection ts', 'protection is'), ('to -2', 'to –2'), ('talling', 'tolling'),),
    'globe1': (
        ('crystal plobe', 'crystal globe'),
        ('globe ofa', 'globe of a'),
        ('\nur crack', '\nor crack'),
        ('\nned slung', '\nried slung'),
        ('prafi-', 'profi-'),
        ('porval', 'poreal'),
    ),
    'globe2': (
        ('only6', 'only 6'),
        ('one paint', 'one point'),
        ('(he spirits', 'the spirits'),
        ('stary of', 'story of'),
    ),
    'rain1': (('rainbow!', 'rainbowl'), ('ntinbow!', 'rainbowl'),),
    'rain2': (
        ('ta shamans—ol', 'to shamans—of'),
        ('[here is', 'There is'),
        ("bow!l's", 'bowl’s'),
        ('rainbow!', 'rainbowl'),
        ('bow!', 'bowl'),
        ('poured fram', 'poured from'),
    ),
    'lion1': (('tions, panthers', 'lions, panthers'),),
    'lion2': (
        ('do nat', 'do not'),
        ('froma', 'from a'),
        ('enstaved', 'enslaved'),
        ('tatem', 'totem'),
        ('gift toa the', 'gift to a the'),
        ('who ance', 'who once'),
    ),
    'exorcisms1': (
        ('spint', 'spirit'),
        ('\ngians,', '\ngions,'),
        ('methads', 'methods'),
        ('ncutral', 'neutral'),
        ('Fach', 'Each'),
        ('poscd', 'posed'),
        ('atfect', 'affect'),
        ('descnbed', 'described'),
    ),
    'exorcisms2': (('affects anly', 'affects only'), ('\nif the spirit', '\nIf the spirit'),),
    'anika1': (('nervaus', 'nervous'), ('rather tao', 'rather too'), ('With s0', 'With so'),),
    'anika2': (('awfui', 'awful'), ('Anika’‘s', 'Anika’s'),),
    'incense1': (
        ('created bya', 'created by a'),
        ('outside af', 'outside of'),
        ('the area\n  The cage', 'the area.\n  The cage'),
        ('buming', 'burning'),
        ('mincrals', 'minerals'),
        ('thraugh', 'through'),
        ('15°', '15’'),
        ('blaw', 'blow'),
    ),
    'incense2': (('ta form', 'to form'),),
    'gdagger': (('waunds', 'wounds'),),
    'garmor1': (('covernng', 'covering'), ('gaunticts', 'gauntlets'),),
    'garmor2': (('it repaired', 'if repaired'),),
    'gsword': (
        ('Gelliad‘s', 'Gelliad’s'),
        ('sparting', 'sporting'),
        ('pawer', 'power'),
        ('energics', 'energies'),
        ('tu take', 'to take'),
        ('sward', 'sword'),
    ),
}


def _item(name, category, *crops):
    return {
        "name": name,
        "key": re.sub(r"[^a-z0-9]+", "-", name.casefold()).strip("-"),
        "type": category,
        "page": _CROPS[crops[0]][0],
        "endPage": _CROPS[crops[-1]][0],
        "crops": crops,
    }


BOOKS = {
    HELL: {
        "book": "Guide to Hell",
        "filename": "2nd Edition (AD&D)/Modules/Guide to Hell.pdf",
        "edition": "2e",
        "printing": "1999",
        "offset": 0,
        "items": [
            _item("Agrippa", "miscellaneous", "agra1", "agra2"),
            _item("Amulet of Faith", "miscellaneous", "faith"),
            _item("Axe of Biting", "weapons", "axe"),
            _item("Crossbow of Devil Slaying", "weapons", "cross"),
            _item("Scourge of Delight", "weapons", "scourge"),
        ],
    },
    SCARLET: {
        "book": "The Scarlet Brotherhood",
        "filename": "2nd Edition (AD&D)/Greyhawk/The Scarlet Brotherhood.pdf",
        "edition": "2e",
        "printing": "1999",
        "offset": 0,
        "items": [
            _item("Staff of Suel Law", "staves", "staff"),
            _item("Cloak of the Couatl", "miscellaneous", "cloak"),
            _item("Weeping Hexagram", "artifacts", "weeping"),
            _item("Black Opal of Syrul", "miscellaneous", "black"),
            _item("Amulet of the Batrachian", "miscellaneous", "batra"),
        ],
    },
    SHAMAN: {
        "book": "Shaman",
        "filename": "2nd Edition (AD&D)/Modules/Shaman.pdf",
        "edition": "2e",
        "printing": "1995",
        "offset": 0,
        "items": [
            _item("The Feather-Cloak and Mask", "miscellaneous", "feather1", "feather2"),
            _item("The Jade Bell", "miscellaneous", "bell1", "bell2"),
            _item("The Globe of a Million Wrongs", "miscellaneous", "globe1", "globe2"),
            _item("The Rainbowl", "miscellaneous", "rain1", "rain2"),
            _item("The Lion Wand", "wands", "lion1", "lion2"),
            _item("Books of Exorcisms", "miscellaneous", "exorcisms1", "exorcisms2"),
            _item("Anika's Mirror", "miscellaneous", "anika1", "anika2"),
            _item("The Incense Cage", "miscellaneous", "incense1", "incense2"),
            _item("Gelliad's Dagger", "weapons", "gdagger"),
            _item("Gelliad's Armor", "armor", "garmor1", "garmor2"),
            _item("Gelliad's Sword", "weapons", "gsword"),
        ],
    },

}


def _ocr_excerpt(doc, crop_id, cache):
    import pymupdf

    if crop_id in cache:
        return cache[crop_id]
    _, leaf, rect, expected = _CROPS[crop_id]
    pix = doc[leaf - 1].get_pixmap(clip=pymupdf.Rect(rect), dpi=400, alpha=False)
    scanned = pix.pdfocr_tobytes(language="eng", tessdata=str(TESSDATA))
    with pymupdf.open("pdf", scanned) as recognized:
        text = recognized[0].get_text(flags=3, sort=True).strip()
    if sha256(text.encode("utf-8")).hexdigest() != expected:
        return None
    if crop_id in ("feather1", "exorcisms1"):
        text = text.split("\n", 1)[1]
    for before, after in _CORRECTIONS.get(crop_id, ()):
        text = text.replace(before, after)
    cache[crop_id] = re.sub(r"(?<=\w)-\n(?=\w)", "", text)
    return cache[crop_id]


def _prose(text):
    return "\n\n".join(" ".join(part.split()) for part in re.split(r"\n(?:\n+| {2,}(?=\S))", text) if part.strip())


def _staff_sections(text, page):
    start = text.index("\n        command")
    end = text.index("The following powers")
    twice = text.index("\n           detect lie", end)
    last = text.index("\n   The staff may be recharged", twice)
    sections = []
    for intro, powers in ((text[:start], text[start:end]), (text[end:twice], text[twice:last])):
        sections.extend((
            {"page": page, "text": " ".join(intro.split())},
            {"page": page, "table": {"headers": [], "rows": [[line.strip()] for line in powers.splitlines() if line.strip()]}},
        ))
    sections.append({"page": page, "text": text[last:].strip()})
    return sections


def extract(book_id, doc, record, offset, context):
    if not (TESSDATA / "eng.traineddata").is_file():
        return {"sections": [], "incomplete": True, "sourceNote": "The verified OCR engine for this local scan is unavailable."}
    cache = context.setdefault("scanned_magic_excerpts", {})
    sections = []
    for crop_id in record["crops"]:
        folio = _CROPS[crop_id][0]
        if (text := _ocr_excerpt(doc, crop_id, cache)) is None:
            return {
                "sections": sections, "incomplete": True,
                "sourceNote": "This scan could not be matched to the proofread text.",
            }
        if crop_id == "staff":
            sections.extend(_staff_sections(text, folio))
        else:
            sections.append({"page": folio, "text": _prose(text)})
    return {"sections": sections}
