"""Read individual magic-item descriptions from the local AD&D Premium DMGs."""

from dataclasses import dataclass
import re
import unicodedata


EDITIONS = {
    "adnd1-dmg": (125, 169, "FuturaStd-Bold", 24, 755),
    "adnd2-dmg": (191, 247, "Formata-Regular", 95, 731),
}
TITLE_ALIASES = {
    "short sword of quickness": "sword short of quickness",
    "sword of quickness": "sword short of quickness",
    "sword vorpal weapon": "vorpal sword",
    "sword vorpal": "vorpal sword",
    "saw of might cutting": "saw of mighty cutting",
    "treasure findings": "treasure finding",
    "cursed scrolls": "cursed scroll",
}
PREFIX_TITLES = {"sword +1 flame tongue", "sword +3 frost brand"}
BODY_HEADERS = {
    "armor and shield", "armor and shields", "miscellaneous weapons", "swords",
    "the sword", "use of rods staves and wands", "intelligent weapons",
    "notes regarding artifacts and relics", "possible destruction means for artifacts relics",
    "artifacts and relics powers effects tables", "scrolls", "protection scrolls",
    "special note", "note", "appendices", "rods", "staves", "wands", "maps",
    "magical weapons", "miscellaneous", "miscellaneous magic", "light generation",
    "unknown or unusual qualities", "list of protection scrolls", "list of wands",
    "armor and", "intelligent", "weapons",
}
DASHES = str.maketrans({"−": "-", "–": "-", "‐": "-", "’": "'", "\xad": ""})
BULLETS = re.compile(r"^\s*(?:\d+[\.)]|[•*])(?:\s|$)")
WRAPPED_WORD = re.compile(r"[A-Za-z]{2,}-$")
PRINT_ENCODING = {code: chr(code + 31) for code in range(1, 96) if code != 32}
PRINT_ENCODING.update({111: "\u2013", 116: "\u2022", 137: ":"})
BROKEN_MANUAL = "\x06\x03\x08\t\n\x06\x02\x08 M\x07\x03\x02\x07\x0f"
TABLE_HEADER = re.compile(r"^(?:die|dice|roll|d\d+|type|weight|level|score|chance|power|hit|number|xp)\b", re.I)


def title_key(text):
    normal = unicodedata.normalize("NFKC", text).translate(DASHES).casefold()
    normal = re.sub(r"['’]", "", normal)
    normal = re.sub(r"[^a-z0-9+\-]+", " ", normal)
    normal = re.sub(r"(?<=\w)-(?=[a-z])", " ", normal)
    normal = re.sub(r"^(?:the |potion of |scroll of )", "", normal.strip())
    return TITLE_ALIASES.get(normal, normal)


def record_key(name):
    name = re.sub(r"\s*[·,]\s*Type\s+(?:I|II|III|IV)$", "", name, flags=re.I)
    return title_key(name)


@dataclass(frozen=True)
class Line:
    y: float
    x: float
    right: float
    text: str
    heading: bool
    block: int


@dataclass(frozen=True)
class Block:
    page: int
    column: int
    y: float
    x: float
    number: int
    lines: tuple
    title: str = ""
    boundary: bool = False
    wide: bool = False


def span_text(span):
    text, font = span["text"], span["font"]
    # A subset in the revised DMG maps its printed bullet glyphs to control codes.
    if font == "Formata-Light" and "\x01" in text:
        return text.translate(PRINT_ENCODING)
    if font == "Formata-LightItalic":
        return text.replace(BROKEN_MANUAL, "ONSTER MANUAL")
    if font == "Symbol":
        return text.replace("\x03", "")
    return text


def reading_text(spans):
    text = ""
    previous = None
    for span in spans:
        part = span_text(span)
        if not part.strip():
            continue
        if (text and not text.endswith((" ", "\t")) and not part.startswith((" ", "\t"))
                and part[0] not in ",.;:?!)]’”" and text[-1] not in "([‘“"
                and span["bbox"][0] - previous["bbox"][2] > .8):
            text += " "
        text += part
        previous = span
    return unicodedata.normalize("NFC", text.strip().replace("\xad", ""))


def wrapped_text(lines):
    text = ""
    for line in lines:
        if not text:
            text = line
        elif WRAPPED_WORD.search(text) and line[:1].islower():
            # Keep the printed hyphen when the PDF does not distinguish it from a compound hyphen.
            text += line
        else:
            text += " " + line
    return text


def _head_info(lines, title_font):
    if lines[0][0]["font"] != title_font:
        return ""
    title = []
    for line in lines[:4]:
        first = []
        for span in line:
            if span["font"] != title_font:
                break
            first.append(span)
        if not first:
            break
        title.append(reading_text(first))
        if title[-1].endswith(":") or len(first) != len(line):
            break
    value = wrapped_text(title)
    if len(value) > 220 or not re.search(r"[a-zA-Z]{3}", value):
        return ""
    return value


def _read_blocks(doc, offset, page, title_font, y_min, y_max, edition, table_names):
    import pymupdf

    paper = doc.load_page(page + offset - 1)
    gutter = paper.rect.width / 2
    raw = paper.get_text("dict", flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES)
    for number, block in enumerate(raw["blocks"]):
        if not block.get("lines"):
            continue
        spans = [tuple(s for s in line["spans"] if span_text(s).strip()) for line in block["lines"]]
        spans = [row for row in spans if row and y_min <= min(s["bbox"][1] for s in row) <= y_max]
        if not spans:
            continue
        starts = [0]
        # Some exported PDF text blocks combine a completed chart with the heading of the next item.
        for i in range(1, len(spans)):
            if spans[i][0]["font"] != title_font or len(reading_text(spans[i])) < 5:
                continue
            key = title_key(_head_info(spans[i:], title_font))
            if key and (key in table_names or key.startswith(("ring of ", "wand of ", "staff of ", "rod of "))):
                starts.append(i)
        for left, stop in zip(starts, starts[1:] + [len(spans)]):
            current = spans[left:stop]
            lines = tuple(Line(row[0]["origin"][1], min(s["bbox"][0] for s in row),
                               max(s["bbox"][2] for s in row), reading_text(row),
                               all(s["font"] == title_font for s in row), number * 100 + left) for row in current)
            x = min(line.x for line in lines)
            right = max(line.right for line in lines)
            y = min(line.y for line in lines)
            wide = x < gutter - 6 and right > gutter + 10
            title = _head_info(current, title_font)
            plain_head = reading_text(current[0])
            first = current[0][0]
            heading_font = first["font"] in (title_font, "UniversityRomanStd-Bold")
            label = plain_head if len(current) == 1 else wrapped_text([
                plain_head, reading_text(current[1])])
            plain_key = title_key(plain_head)
            if heading_font and (plain_key in {"cursed scroll"} or plain_head == "Cursed Scrolls"):
                title = plain_head
            if edition == "adnd2-dmg" and page == 193 and title.startswith("Oil of Disenchant-"):
                # The long heading wraps around a sidebar and the word breaks across two lines.
                title = title.replace("Disenchant-ment", "Disenchantment")
            boundary = heading_font and (
                plain_key in BODY_HEADERS or title_key(label) in BODY_HEADERS
                or "(III." in plain_head and plain_head.split()[0].isupper()
                or plain_head.startswith(("TABLE ", "APPENDIX "))
            )
            if edition == "adnd2-dmg" and page == 191 and x >= gutter and y < 580:
                # The right-column Potion Miscibility chart is inset alongside the descriptions.
                continue
            # In the revised printing a large heading sits slightly below the
            # first line of the body that wraps around its right edge.
            if boundary and first["font"] == "UniversityRomanStd-Bold":
                y -= 14
            yield Block(page, int(x >= gutter), y, x, number, lines, title, boundary, wide)


def _build_index(book_id, doc, offset, context):
    start, finish, title_font, y_min, y_max = EDITIONS[book_id]
    columns, extras, names = [], [], {}
    table_names = set()
    for record in context.get("records", ()):
        if isinstance(record, dict):
            table_names.add(record_key(record["name"]))
    for page in range(start, min(finish, doc.page_count - offset) + 1):
        blocks = list(_read_blocks(doc, offset, page, title_font, y_min, y_max, book_id, table_names))
        extras.extend(block for block in blocks if block.wide)
        col = [block for block in blocks if not block.wide]
        columns.extend(sorted(col, key=lambda block: (block.column, round(block.y, 1), block.x)))
    for number, block in enumerate(columns):
        if block.title:
            names.setdefault(title_key(block.title), []).append(number)
    return columns, extras, names, table_names


def _match(record, names, blocks):
    key = record_key(record["name"])
    candidates = list(names.get(key, ()))
    if key in PREFIX_TITLES:
        candidates.extend(index for head, indexed in names.items() if head.startswith(key + " ")
                          for index in indexed)
    if not candidates:
        return None
    start = record["page"]
    return min(candidates, key=lambda index: (abs(blocks[index].page - start), blocks[index].page < start, index))


def _start_heading(block, table_names):
    key = title_key(block.title)
    if key in table_names or key.startswith(("bag of holding", "sword", "ring of", "rod of", "wand of", "staff of")):
        return bool(block.title) and not TABLE_HEADER.match(block.title)
    if not block.title.endswith(":"):
        return False
    if block.x >= (315 if block.column else 52) and block.lines[0].x - block.x > 28:
        return False
    seed = block.lines[0].text
    # The prose headings start the block. Mere labels such as “Notes:” can introduce its internal details.
    return (len(title_key(block.title).split()) > 1 or block.lines[0].text != block.title
            or block.lines[1:] and seed == block.title)


def _next_heading(blocks, start, table_names):
    for n in range(start + 1, len(blocks)):
        block = blocks[n]
        if block.page > blocks[start].page + 5:
            return n, True
        if block.boundary or _start_heading(block, table_names):
            return n, False
    return len(blocks), True


def _baseline_rows(lines):
    rows = []
    for line in sorted(lines, key=lambda line: (line.y, line.x)):
        if rows and abs(line.y - rows[-1][0].y) < .8:
            rows[-1].append(line)
        else:
            rows.append([line])
    for row in rows:
        row.sort(key=lambda line: line.x)
    return rows


def _cells(row):
    cells = []
    for line in row:
        if cells and line.x - cells[-1][-1].right < 4:
            cells[-1].append(line)
        else:
            cells.append([line])
    return [(group[0].x, group[-1].right, " ".join(line.text for line in group),
             all(line.heading for line in group)) for group in cells]


def _make_table(rows):
    cells = [_cells(row) for row in rows]
    width = max(map(len, cells))
    if width < 2:
        return None
    # The densest rows show every column. Align a short row to their spatial centers.
    patterns = [row for row in cells if len(row) == width]
    anchor_centers = [sum((p[i][0] + p[i][1]) / 2 for p in patterns) / len(patterns) for i in range(width)]
    anchor_edges = [sum(p[i][0] for p in patterns) / len(patterns) for i in range(width)]
    header_rows, data = [], []
    for row in cells:
        if len(row) == 1 and data and not row[0][3]:
            left, _, text, _ = row[0]
            column = min(range(width), key=lambda i: abs(anchor_edges[i] - left))
            data[-1][column] = wrapped_text([data[-1][column], text])
            continue
        if len(row) == width:
            values = [cell[2] for cell in row]
        else:
            values = [""] * width
            for left, right, text, _ in row:
                column = min(range(width), key=lambda i: abs(anchor_centers[i] - (left + right) / 2))
                values[column] = " ".join(part for part in (values[column], text) if part)
        if not data and all(cell[3] for cell in row):
            header_rows.append(values)
        else:
            data.append(values)
    if not data:
        return None
    table = {"rows": data}
    if header_rows:
        table["headers"] = [" ".join(part for part in names if part) for names in zip(*header_rows)]
    return table


def _table_run(rows, start):
    cells = _cells(rows[start])
    leading = start
    if len(cells) == 1 and cells[0][3] and TABLE_HEADER.match(cells[0][2]) and start + 1 < len(rows):
        leading = start + 1
        cells = _cells(rows[leading])
    if len(cells) < 2:
        return None, start + 1
    first_column, second_column = cells[0][0], cells[1][0]
    data_lines = 1
    end = leading + 1
    while end < len(rows) and rows[end][0].y - rows[end - 1][0].y <= 14:
        following = _cells(rows[end])
        if len(following) > 1:
            data_lines += 1
        elif following[0][3] or following[0][0] < (first_column + second_column) / 2:
            break
        end += 1
    if data_lines < 2:
        return None, start + 1
    return _make_table(rows[start:end]), end


def _as_sections(page, lines, title=None):
    rows = _baseline_rows(lines)
    groups = []
    paragraphs = []
    previous_block = None

    def flush_text():
        if paragraphs:
            value = {"page": page, "text": "\n\n".join(wrapped_text(p) for p in paragraphs if p)}
            if title and not groups:
                value["title"] = title
            if value["text"]:
                groups.append(value)
            paragraphs.clear()

    i = 0
    while i < len(rows):
        row = rows[i]
        table, end = _table_run(rows, i)
        if table:
            flush_text()
            value = {"page": page, "table": table}
            if title and not groups:
                value["title"] = title
            groups.append(value)
            i = end
            previous_block = None
            continue
        primary = row[0]
        if not paragraphs or previous_block != primary.block or BULLETS.match(primary.text):
            paragraphs.append([])
        paragraphs[-1].append(" ".join(line.text for line in row))
        previous_block = primary.block
        i += 1
    flush_text()
    return groups


def _detached_tables(book_id, record, wide):
    if book_id != "adnd2-dmg":
        return {}
    name = record_key(record["name"])
    if name == "bag of tricks":
        return {215: [line for block in wide if block.page == 215 and 125 <= block.y <= 435
                      for line in block.lines]}
    if name == "ioun stones":
        return {229: [line for block in wide if block.page == 229 and block.y >= 460
                      for line in block.lines]}
    return {}


def _cursed_scroll_1e(blocks):
    for block in blocks:
        if block.page != 127:
            continue
        paragraph = wrapped_text(line.text for line in block.lines)
        if paragraph.startswith("Each scroll is written") and "specially triggered curse" in paragraph:
            return _as_sections(block.page, block.lines)
    return []


def _bag_table(sections, record):
    variant = re.search(r"·\s*Type\s+(I|II|III|IV)$", record["name"], re.I)
    if not variant:
        return
    index = ("I", "II", "III", "IV").index(variant.group(1).upper())
    for section in sections:
        table = section.get("table")
        if not table:
            continue
        rows = table["rows"]
        if len(rows) == 4 and all(len(row) == 4 for row in rows):
            table["rows"] = [rows[index]]
            return


def _entry_index(book_id, doc, offset, context):
    cache = context.setdefault("adnd_entry_indexes", {})
    if book_id not in cache:
        cache[book_id] = _build_index(book_id, doc, offset, context)
    return cache[book_id]


def extract(book_id, doc, record, offset, context=None):
    """Extract a run of item prose and printed table cells, with actual page numbers."""
    if book_id not in EDITIONS:
        return {"sections": [], "incomplete": True}
    context = context if context is not None else {}
    blocks, wide, names, table_names = _entry_index(book_id, doc, offset, context)
    entry = _match(record, names, blocks)
    if entry is None:
        if book_id == "adnd1-dmg" and record_key(record["name"]) == "cursed scroll":
            return {"sections": _cursed_scroll_1e(blocks)}
        return {"sections": [], "incomplete": True}
    stop, incomplete = _next_heading(blocks, entry, table_names)
    selected = blocks[entry:stop]
    page_lines = {}
    for block in selected:
        page_lines.setdefault((block.page, block.column), []).extend(block.lines)
    sections = [section for (page, _), lines in page_lines.items() for section in _as_sections(page, lines)]
    for page, lines in _detached_tables(book_id, record, wide).items():
        sections.extend(_as_sections(page, lines))
    sections.sort(key=lambda section: section["page"])
    if record_key(record["name"]) == "wand of wonder":
        tables = [section for section in sections if "table" in section]
        if len(tables) == 2:
            first, second = tables
            first["table"]["rows"].extend(second["table"]["rows"])
            sections.remove(second)
    _bag_table(sections, record)
    result = {"sections": sections}
    if incomplete:
        result["incomplete"] = True
    return result


def _reference_sections(page, blocks, column, first, last="", title=None):
    blocks = [block for block in blocks if block.page == page and block.column == column]
    start = next((i for i, block in enumerate(blocks) if block.lines[0].text.startswith(first)), None)
    if start is None:
        return []
    stop = next((i for i in range(start + 1, len(blocks))
                 if last and blocks[i].lines[0].text.startswith(last)), len(blocks))
    lines = [line for block in blocks[start:stop] for line in block.lines]
    return _as_sections(page, lines, title)


def _scroll_sections(book_id, doc, offset, context):
    blocks, _, _, _ = _entry_index(book_id, doc, offset, context)
    if book_id == "adnd1-dmg":
        return (
            _reference_sections(127, blocks, 1, "Scrolls will generally", title="SCROLLS (III.B.)")
            + _reference_sections(128, blocks, 0, "Spell Level of Scroll Spells:", "Protection Scrolls:")
        )
    return (
        _reference_sections(195, blocks, 1, "Scrolls are generally", "Scrolls", "Scrolls")
        + _reference_sections(196, blocks, 0, "Reading a scroll")
        + _reference_sections(196, blocks, 1, "Use of Scroll Spells", "Protection Scroll Effects")
        + _reference_sections(196, blocks, 1, "Who Can Use Scroll Spells?", "Cursed Scrolls")
    )


def general_sections(book_id, doc, record, offset, context=None):
    """Provide the shared printed rule for a treasure-table-only item variant."""
    base = record["page"]
    kind = record["type"]
    context = context if context is not None else {}
    if kind == "scrolls" and record["name"].startswith("Spell Scroll ("):
        return _scroll_sections(book_id, doc, offset, context)
    if record["name"] == "Treasure Map":
        if book_id == "adnd1-dmg":
            _, _, title_font, y_min, y_max = EDITIONS[book_id]
            blocks = _read_blocks(doc, offset, 120, title_font, y_min, y_max, book_id, set())
            blocks = sorted(blocks, key=lambda block: (block.column, block.y, block.x))
            return _reference_sections(120, blocks, 0, "If a map is indicated", title="II. MAP TABLE")
        blocks, _, _, _ = _entry_index(book_id, doc, offset, context)
        return _reference_sections(197, blocks, 0, "While not magical, maps", "List of Protection Scrolls", "Maps")
    rules = None
    is_armor = kind in {"armor", "shield", "shields"}
    if book_id == "adnd1-dmg" and base in (124, 125):
        if is_armor:
            rules = (164, "Armor and Shield (III.F.)", "As Dungeon Master you must", "")
        elif kind == "weapons":
            rules = ((165, "Swords (III.G.)", "All magic swords receive", "")
                     if record_key(record["name"]).startswith("sword ")
                     else (168, "Miscellaneous Weapons (III.H.)", "The various items listed", ""))
    if book_id == "adnd2-dmg" and base == 189:
        if is_armor:
            rules = (240, "Armor and Shields", "For each +1 bonus to armor", "When adding magical armor")
        elif kind == "weapons":
            rules = (241, "Magical Weapons", "Magical weapons normally apply", "Most weapons are of")
    if rules is None:
        return []
    blocks, _, _, _ = _entry_index(book_id, doc, offset, context)
    page, section, first, next_paragraph = rules
    for block in blocks:
        if block.page != page:
            continue
        lines = sorted(block.lines, key=lambda line: (line.y, line.x))
        for index, line in enumerate(lines):
            if not line.text.startswith(first):
                continue
            stop = next((i for i in range(index + 1, len(lines))
                         if next_paragraph and lines[i].text.startswith(next_paragraph)), len(lines))
            selected = lines[index:stop]
            text = wrapped_text(line.text for line in selected)
            if book_id == "adnd1-dmg" and is_armor:
                weight = next((b for b in blocks if b.page == page
                               and b.lines[0].text.startswith("For game purposes all magical armor")), None)
                if weight:
                    text += "\n\n" + wrapped_text(line.text for line in weight.lines)
            return [{"page": page, "title": section, "text": text}]
    return []
