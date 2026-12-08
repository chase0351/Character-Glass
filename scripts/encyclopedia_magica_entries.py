"""Index individual magic-item entries in the Encyclopedia Magica scans."""

import argparse
from bisect import bisect_left
from dataclasses import dataclass
import json
from pathlib import Path
import re
import sys
import unicodedata

from adnd_book_entries import Line, _as_sections, reading_text


PREFIX = "adnd2-encyclopedia-magica-"
DIRECTORY = Path(__file__).resolve().parent
INDEX = DIRECTORY / "encyclopedia_magica_index.json"
VERIFIED_INDEX = DIRECTORY / "encyclopedia_magica_verified.json"
FOLIOS = {1: (25, 415), 2: (419, 831)}
PRICE = re.compile(r"^[xg]pva[li1][ue][eoc]", re.I)
MARKS = re.compile(r"[\u0000-\u0008\u000b\u000c\u000e-\u001f]")
TITLE_WORD = re.compile(r"[A-Za-z]{2,}")
LEGACY_KEYS = {
    (25, "Abacus of Calculation"): "abacus-of-calculation",
    (422, "Dust of Revealing"): "dust-of-revealing",
    (423, "Dust of Tracelessness"): "dust-of-tracelessness",
}
LOCAL_CORRECTIONS = {
    "abacus-of-calculation": (("wooden balis.", "wooden balls."),),
    "dust-of-tracelessness": (("1dl2+12", "1d12+12"),),
}
GROUP_TYPES = {
    "armor": "armor", "armour": "armor", "helm": "armor", "helmet": "armor",
    "mail": "armor", "shield": "shields", "buckler": "shields", "staff": "staves",
    "stave": "staves", "wand": "wands", "rod": "rods", "ring": "rings",
    "scroll": "scrolls", "potion": "potions", "elixir": "potions",
    "sword": "weapons", "arrow": "weapons", "axe": "weapons", "bow": "weapons",
    "crossbow": "weapons", "dagger": "weapons", "dart": "weapons", "spear": "weapons",
    "club": "weapons", "mace": "weapons", "lance": "weapons", "trident": "weapons",
    "bag": "containers", "backpack": "containers", "pouch": "containers",
    "satchel": "containers", "sack": "containers", "chest": "containers",
}


@dataclass(frozen=True)
class EntryLine:
    y: float
    x: float
    right: float
    text: str
    size: float
    bold: bool

    def locator(self, page, column):
        return [page, column, round(self.y, 2)]


def price(line):
    label = re.sub(r"[^a-z0-9]", "", line.text.casefold()[:15])
    return label[:2] if PRICE.match(label) else ""


def page_columns(doc, offset, printed, context):
    import pymupdf

    pages = context.setdefault("encyclopedia_pages", {})
    if printed in pages:
        return pages[printed]
    page = doc[printed + offset - 1]
    left, right = [], []
    gutter = page.rect.width / 2 - 6
    page_data = page.get_text("dict", flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES)
    for block in page_data["blocks"]:
        for row in block.get("lines", ()):
            spans = row["spans"]
            x, y, x1, _ = row["bbox"]
            if not spans or not 24 <= y < page.rect.height - 28:
                continue
            text = " ".join(MARKS.sub("", reading_text(spans)).split())
            if not text or text in {"•", "|", "_"}:
                continue
            if re.fullmatch(r"\d{1,4}", text) and y >= page.rect.height - 46:
                continue
            size = max(span["size"] for span in spans)
            bold = any("Bold" in span["font"] for span in spans)
            (left if x < gutter else right).append(EntryLine(y, x, x1, text, size, bold))
    pages[printed] = tuple(sorted(lines, key=lambda line: (round(line.y), line.x)) for lines in (left, right))
    return pages[printed]


def title_line(line, minimum_size=10.65):
    return (line.size >= minimum_size and not price(line) and bool(TITLE_WORD.search(line.text))
            and bool(re.match(r"(?:[A-Z]|of\b|against\b|for\b|from\b|to\b|with\b)", line.text)))


def heading_at(lines, xp, minimum_size):
    header = lines[xp]
    candidate = xp - 1
    while candidate >= 0 and abs(header.y - lines[candidate].y) < 3:
        candidate -= 1
    if candidate < 0:
        return None
    line = lines[candidate]
    if not 6 <= header.y - line.y <= 26 or not title_line(line, minimum_size):
        return None
    while candidate > 0:
        prev = lines[candidate - 1]
        if not title_line(prev, minimum_size) or not 7 <= lines[candidate].y - prev.y <= 15:
            break
        if abs((prev.x + prev.right) - (line.x + line.right)) > 20:
            break
        candidate -= 1
    return candidate


def value_heads(lines, minimum_size=10.65):
    heads = {}
    xp_lines = [i for i, line in enumerate(lines) if price(line) == "xp"]
    gp_lines = [line for line in lines if price(line) == "gp" or ("gpvalue" in re.sub(r"\W", "", line.text.casefold()))]
    for xp in xp_lines:
        row = lines[xp]
        if not any(abs(line.y - row.y) <= 3 for line in gp_lines):
            continue
        head = heading_at(lines, xp, minimum_size)
        if head is not None:
            title = " ".join(line.text for line in lines[head:xp] if not price(line))
            heads[head] = title
    return heads


def display_name(title, category, major):
    title = re.sub(r"^(of|to|from|with)(?=[A-Z])", r"\1 ", title)
    if major or not category or re.search(rf"\b{re.escape(category)}s?\b", title, re.I):
        return title
    if re.match(r"^(of|against|from|with|for|versus|vs\.)\b", title, re.I):
        return f"{category} {title}"
    if re.search(r"\bof\b", title, re.I) or re.search(r"['’]s\s+\w+\s+\w+", title):
        return title
    return f"{category}, {title}"


def item_type(category, name):
    for text in (category or "", name):
        for token in re.findall(r"\b[A-Za-z]+\b", text.casefold()):
            kind = GROUP_TYPES.get(token) or GROUP_TYPES.get(token.rstrip("s"))
            if kind:
                return kind
    return "miscellaneous"


def major_heading(line, column_width):
    # Category titles are displayed in the central part of the printed column.
    center = (line.x + line.right) / 2 - column_width[0]
    return (line.size >= 13.0 and title_line(line) and line.text[0].isupper() and
            .23 * column_width[1] <= center <= .77 * column_width[1] and
            not re.search(r"[:%+=/\d]", line.text) and
            not line.text.endswith((".", ";", ",")))


def scan_volume(doc, volume, offset):
    start, end = FOLIOS[volume]
    pages = (
        (printed, doc[printed + offset - 1].rect.width, page_columns(doc, offset, printed, {}))
        for printed in range(start, end + 1)
    )
    return scan_ordered_pages(pages)


def scan_ordered_pages(pages, minimum_heading_size=10.65):
    category = None
    result = []
    pending = None
    for printed, page_width, page in pages:
        for column, lines in enumerate(page):
            heads = value_heads(lines, minimum_heading_size)
            for i, line in enumerate(lines):
                title = heads.get(i)
                major = major_heading(line, (column * page_width / 2, page_width / 2))
                if title is None and not major:
                    continue
                point = line.locator(printed, column)
                if pending:
                    pending["stop"] = point
                    last_page = point[0]
                    if not any(row.y < point[2] for row in lines) and column == 0:
                        last_page -= 1
                    pending["endPage"] = max(pending["page"], last_page)
                    result.append(pending)
                    pending = None
                if not title:
                    category = line.text.strip()
                    continue
                name = display_name(title, category, major)
                if printed == 26 and title == "Chandrasakar\'s":
                    name = f"{title} Air Spores"
                key = LEGACY_KEYS.get((printed, name), f"p{printed}-c{column + 1}-y{int(round(line.y * 100))}")
                pending = {
                    "name": name, "type": item_type(category, name),
                    "key": key, "page": printed, "start": point, "distinct": True,
                }
    if pending:
        pending["stop"] = [printed, 2, 0]
        pending["endPage"] = printed
        result.append(pending)
    return result


def entry_lines(lines):
    block = 0
    last_y = 0
    last_right = 0
    base_x = min((line.x for line in lines), default=0)
    for line in lines:
        paragraph = (last_y and line.y - last_y > 4 and
                     (line.y - last_y > 15 or line.x - base_x > 7 and last_right - base_x < 175))
        if paragraph:
            block += 1
        yield Line(line.y, line.x, line.right, line.text, line.bold, block)
        last_y, last_right = line.y, line.right


AMBIGUOUS_DICE = re.compile(r"(?<!\w)([0-9IlO]{1,4})([dD])([0-9IlO]{1,4})(\s*[+-]\s*[0-9IlO]{1,4})?(?!\w)")
DIGIT_EQUIVALENTS = str.maketrans("IlO", "110")


def repair_scan_glyphs(text):
    def dice(match):
        count, letter, sides, adjustment = match.groups()
        return count.translate(DIGIT_EQUIVALENTS) + letter + sides.translate(DIGIT_EQUIVALENTS) + (
            adjustment or ""
        ).translate(DIGIT_EQUIVALENTS)

    return re.sub(r"\b[Il](?=st Edition\b)", "1", AMBIGUOUS_DICE.sub(dice, text))


def extract_indexed_encyclopedia(doc, record, offset, context):
    if "sections" in record:
        return {"sections": record["sections"], "incomplete": False}
    start, stop = record["start"], record["stop"]
    pages = []
    for printed in range(start[0], stop[0] + 1):
        for column, lines in enumerate(page_columns(doc, offset, printed, context)):
            kept = [line for line in lines if start <= line.locator(printed, column) < stop]
            pages.extend(_as_sections(printed, list(entry_lines(kept))))
    for section in pages:
        if section.get("text"):
            for wrong, correct in LOCAL_CORRECTIONS.get(record["key"], ()):
                section["text"] = section["text"].replace(wrong, correct)
        if record.get("scanDigits"):
            if "text" in section:
                section["text"] = repair_scan_glyphs(section["text"])
            else:
                table = section["table"]
                table["rows"] = [[repair_scan_glyphs(cell) for cell in row] for row in table["rows"]]
                if "headers" in table:
                    table["headers"] = [repair_scan_glyphs(cell) for cell in table["headers"]]
    return {"sections": pages, "incomplete": not pages}


def load_index(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def indexed_books():
    indexed = load_index(INDEX)
    verified = load_index(VERIFIED_INDEX)
    for book_id, entries in verified.items():
        merged = {entry["key"]: entry for entry in indexed.get(book_id, ())}
        merged.update({entry["key"]: {**entry, "distinct": True} for entry in entries})
        indexed[book_id] = list(merged.values())
    return indexed


PRINT_EQUIVALENTS = str.maketrans({
    "‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-", "−": "-",
})
OCR_NOISE = re.compile(r"�|\b(?:[lI]d[0-9IlO]+|[0-9]+d[0-9IlO]*[IlO][0-9IlO]*)\b")


def transcription_key(text):
    text = unicodedata.normalize("NFKC", text).translate(PRINT_EQUIVALENTS)
    return re.sub(r"[\s_]", "", text)


def nearest_line(center, centers):
    position = bisect_left(centers, (center, -1))
    return min(centers[max(0, position - 1):position + 1], key=lambda row: (abs(row[0] - center), row[1]))[1]


def verify_with_ocr(doc, record, offset, context, audit):
    """Accept only complete entries whose independently recognized text agrees."""
    start, stop = record["start"], record["stop"]
    native = []
    reference = [[], [], []]
    for printed in range(start[0], stop[0] + 1):
        if str(printed) not in audit:
            return False
        for column, lines in enumerate(page_columns(doc, offset, printed, context)):
            words = audit[str(printed)][column]
            kept = [line for line in lines if start <= line.locator(printed, column) < stop]
            if not kept:
                if printed > start[0] and printed < stop[0] and len(words) > 45:
                    return False
                continue
            native.extend(line.text for line in kept)
            lower, upper = kept[0].y - 2, kept[-1].y + 13
            following = next((line for line in lines if line.y >= kept[-1].y + 4), None)
            if following:
                upper = min(upper, (following.y + kept[-1].y) / 2 + 5)
            words = [(x, y, (y + bottom) / 2 - 4, text) for x, y, bottom, text in words
                     if lower <= (y + bottom) / 2 - 4 <= upper]
            centers = sorted((line.y + 0.15 * line.size, i) for i, line in enumerate(kept))
            pixel_order = sorted(words, key=lambda word: (round(word[1] / 3), word[0]))
            aligned_order = sorted(words, key=lambda word: (nearest_line(word[2], centers), word[0]))
            for result, sequence in zip(reference, (pixel_order, aligned_order, words)):
                result.extend(word[3] for word in sequence)
    body = " ".join(native)
    if record.get("scanDigits"):
        body = repair_scan_glyphs(body)
        reference = [repair_scan_glyphs(" ".join(result)) for result in reference]
    else:
        reference = [" ".join(result) for result in reference]
    if not body or OCR_NOISE.search(body) or OCR_NOISE.search(record["name"]):
        return False
    key = transcription_key(body)
    if all(key != transcription_key(result) for result in reference):
        return False
    rendered = []
    for section in extract_indexed_encyclopedia(doc, record, offset, context)["sections"]:
        if "text" in section:
            rendered.append(section["text"])
        else:
            table = section["table"]
            rendered.extend(table.get("headers", ()))
            rendered.extend(cell for row in table["rows"] for cell in row)
    # Table grouping may reorder multi-line headers. Every printed character still has to survive.
    return sorted(key) == sorted(transcription_key(" ".join(rendered)))


def image_audit_page(doc, offset, printed, tessdata):
    """Read independently recognized word coordinates from the printed page image."""
    page = doc[printed + offset - 1]
    image_text = page.get_textpage_ocr(dpi=200, full=True, tessdata=str(tessdata))
    columns = [], []
    for x, top, _, bottom, value, *_ in page.get_text("words", textpage=image_text):
        if 24 <= (top + bottom) / 2 <= page.rect.height - 24:
            column = int(x >= page.rect.width / 2 - 6)
            columns[column].append((round(x, 2), round(top, 2), round(bottom, 2), value))
    return columns


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pymupdf-path", type=Path)
    validation = parser.add_mutually_exclusive_group(required=True)
    validation.add_argument("--ocr-audit", type=Path,
                            help="independently recognized PDF words, grouped by volume, page and column")
    validation.add_argument("--tessdata", type=Path,
                            help="Tesseract data directory for a new independent scan audit")
    parser.add_argument("--volumes", type=int, nargs="+", choices=(1, 2), default=(1, 2))
    args = parser.parse_args()
    if args.pymupdf_path:
        sys.path.insert(0, str(args.pymupdf_path.resolve(strict=True)))
    import pymupdf

    archive = args.archive.resolve(strict=True) / "2nd Edition (AD&D)" / "Accessories"
    data = load_index(args.output)
    audit = load_index(args.ocr_audit) if args.ocr_audit else {}
    for volume in args.volumes:
        offset = 1 - 416 * (volume - 1)
        if args.ocr_audit and str(volume) not in audit:
            parser.error(f"No independent text audit for volume {volume}.")
        with pymupdf.open(archive / f"Encyclopedia Magica Volume {volume}.pdf") as document:
            candidates = scan_volume(document, volume, offset)
            reference = audit.get(str(volume))
            if reference is None:
                first, last = FOLIOS[volume]
                reference = {str(page): image_audit_page(document, offset, page, args.tessdata)
                             for page in range(first, last + 1)}
            context = {}
            records = []
            for record in candidates:
                if verify_with_ocr(document, record, offset, context, reference):
                    records.append(record)
                    continue
                candidate = {**record, "scanDigits": True}
                if verify_with_ocr(document, candidate, offset, context, reference):
                    records.append(candidate)
        data[f"{PREFIX}{volume}"] = records
        print(f"Volume {volume}: {len(records):,} of {len(candidates):,} entries pass the text audit.")
    with args.output.open("w", encoding="utf-8", newline="\n") as target:
        json.dump(data, target, ensure_ascii=False, indent=2)
        target.write("\n")


if __name__ == "__main__":
    main()
