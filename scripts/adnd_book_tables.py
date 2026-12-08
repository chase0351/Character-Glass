"""Find the printed treasure-roll rows related to an AD&D magic-item entry."""

from dataclasses import dataclass
import re
import unicodedata


ROLL_HEADER = re.compile(r"^(?:Dice|D(?:6|20|100) Roll|Roll)$", re.I)
ROLL = re.compile(r"^\d{1,3}(?:\s*[-–−]\s*\d{1,3})?[†*]*$")
TABLE_TITLE = re.compile(r"^(?:Table\s+(?:\d+|\([IVXE.]+\))[:.]?.*|III\.[A-H]\.\s+.+|II\. MAP TABLE)$", re.I)
BONUS = re.compile(r"^(.*?)(?:,)?\s+([+\-–−]\d+)\s*$")


@dataclass(frozen=True)
class Line:
    x: float
    y: float
    text: str


@dataclass(frozen=True)
class SourceTable:
    page: int
    headers: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]
    title: str = ""

    def section(self, rows):
        section = {"page": self.page, "table": {"headers": self.headers, "rows": rows}}
        if self.title:
            section["title"] = self.title
        return section


def normalize(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    text = text.replace("’", "'").replace("–", "-").replace("−", "-").replace("&", " and ")
    text = re.sub(r"\s*\((?:any|[cmft](?:[,/][cmft])*)\)\s*$", "", text)
    text = re.sub(r"\s*[*†]+\s*$", "", text)
    return " ".join(re.findall(r"\w+|[+-](?=\d)", text))


def page_lines(page):
    # Preserve the original characters and whitespace. The dict flags omit
    # images; each original table cell can be read by its printed position.
    return [
        Line(row["bbox"][0], row["bbox"][1], text)
        for block in page.get_text("dict", flags=3)["blocks"]
        for row in block.get("lines", ())
        if (text := "".join(span["text"] for span in row["spans"]).strip())
    ]


def horizontal_rows(lines):
    rows = []
    for line in sorted(lines, key=lambda value: value.y):
        if not rows or line.y - rows[-1][0].y > 1.8:
            rows.append([line])
        else:
            rows[-1].append(line)
    return [tuple(sorted(row, key=lambda value: value.x)) for row in rows]


def table_from_header(folio, rows, index):
    header = rows[index]
    if len(header) < 2 or not ROLL_HEADER.fullmatch(header[0].text):
        return None
    if any(ROLL_HEADER.fullmatch(line.text) for line in header[1:]):
        return None
    headers = [line.text for line in header]
    if index:
        previous = rows[index - 1]
        for i, label in enumerate(headers):
            if label.startswith(("Point Value", "Sale Value")):
                prefix = next((line.text for line in previous
                               if abs(line.x - header[i].x) < 23 and line.text in ("Experience", "G.P.")), "")
                if prefix:
                    headers[i] = f"{prefix} {label}"
    cuts = [right.x - min(11, (right.x - left.x) / 4) for left, right in zip(header, header[1:])]
    data = []
    last_y = header[0].y
    for row in rows[index + 1:]:
        if row[0].y - last_y > 19 or ROLL_HEADER.fullmatch(row[0].text):
            break
        cells = [""] * len(header)
        for line in row:
            column = sum(line.x >= cut for cut in cuts)
            cells[column] = " ".join(part for part in (cells[column], line.text) if part)
        if ROLL.fullmatch(cells[0]) and cells[1]:
            data.append(cells)
        elif data and not cells[0] and not row[0].text.startswith(("*", "†")):
            for column, cell in enumerate(cells):
                if cell:
                    data[-1][column] = " ".join(part for part in (data[-1][column], cell) if part)
        else:
            break
        last_y = row[0].y
    if not data:
        return None
    title = next(
        (line.text for row in reversed(rows[max(0, index - 7):index]) for line in row if TABLE_TITLE.fullmatch(line.text)),
        "",
    )
    return SourceTable(folio, tuple(headers), tuple(tuple(row) for row in data), title)


def index_tables(doc, offset, edition):
    printed = range(120, 126) if edition == "1e" else range(183, 191)
    tables = []
    for folio in printed:
        page = doc[folio + offset - 1]
        lines = page_lines(page)
        halves = ([line for line in lines if (line.x < page.rect.width / 2) == is_left] for is_left in (True, False))
        for is_left, half in zip((True, False), halves):
            rows = horizontal_rows(half)
            tables.extend(table for index in range(len(rows))
                          if (table := table_from_header(folio, rows, index)) is not None)
            if edition == "1e" and folio == 123 and is_left:
                previous = next((table for table in tables if table.page == 122 and table.title == "TABLE (III.E.) 2."), None)
                if previous:
                    header = tuple(Line(x, 22, value) for x, value in zip((35, 66, 181, 240), previous.headers))
                    continuation = table_from_header(folio, [header, *(row for row in rows if 25 < row[0].y < 220)], 0)
                    if continuation:
                        tables.append(SourceTable(folio, continuation.headers, continuation.rows, previous.title))
    return tables


def generated_weapon_tables(doc, offset):
    page = doc[189 + offset - 1]
    lines = page_lines(page)
    type_tables = []
    for lo, hi, subtable in ((300, 421, "Subtable A (1–2)"), (421, 560, "Subtable B (3–6)")):
        rows = horizontal_rows([line for line in lines if lo <= line.x < hi and 249 < line.y < 426])
        if rows and (table := table_from_header(189, rows, 0)):
            type_tables.append(SourceTable(189, table.headers, table.rows, "Table 108: Weapon Type (D6) · " + subtable))

    rows = horizontal_rows([line for line in lines if line.x >= 304 and 500 < line.y < 583])
    if len(rows) < 3 or len(rows[0]) != 5 or len(rows[1]) != 5:
        return type_tables, None
    headers = tuple(f"{top.text} {bottom.text}" for top, bottom in zip(rows[0], rows[1]))
    bonuses = tuple(tuple(line.text for line in row) for row in rows[2:] if len(row) == 5)
    return type_tables, SourceTable(189, headers, bonuses, "Table 109: Attack Roll Adjustment")


def generated_sections(record, tables, weapon_tables):
    name = BONUS.fullmatch(record["name"])
    if not name or record["page"] != 189:
        return []
    kind, adjustment = name.groups()
    amount = normalize(adjustment)
    base = normalize(kind)
    if record["type"] in ("armor", "shields"):
        armor = next((table for table in tables if table.page == 189 and table.headers == ("D20 Roll", "Armor")), None)
        bonus = next((table for table in tables if table.page == 189 and "AC Adj." in table.headers), None)
        base = {"leather armor": "leather", "studded leather armor": "studded leather"}.get(base, base)
        found = [(table, [row for row in table.rows if normalize(row[1]) == value])
                 for table, value in ((armor, base), (bonus, amount)) if table]
    elif record["type"] == "weapons":
        source_types, bonuses = weapon_tables
        base = {"sling bullet": "bullet sling"}.get(base, base)
        found = [(table, [row for row in table.rows
                         if normalize(re.sub(r"\s*\(\d+d\d+\)\s*$", "", row[1], flags=re.I)) == base])
                 for table in source_types]
        if bonuses:
            indexes = (0, 1, 2) if base == "sword" else (0, 3, 4)
            roll_rows = [tuple(row[index] for index in indexes) for row in bonuses.rows
                         if normalize(row[indexes[1]]) == amount]
            selected = SourceTable(189, tuple(bonuses.headers[index] for index in indexes), (), bonuses.title)
            found.append((selected, roll_rows))
    else:
        return []
    return [table.section(rows) for table, rows in found if rows]


def item_aliases(record):
    name = re.sub(r"\s+· Type (?:I|II|III|IV)$", "", record["name"])
    exact = normalize(name)
    if record["edition"] == "1e":
        exact = {
            "dagger + 1 + 2 vs smaller than human creatures": "dagger + 1 + 2 vs creatures smaller than man sized",
            "dagger + 2 + 3 vs larger than human creatures": "dagger + 2 + 3 vs creatures larger than man sized",
        }.get(exact, exact)
    if match := re.fullmatch(r"Spell Scroll \((\d+ spells?)\)", name):
        return {normalize(match[1])}, True
    is_treasure_map = exact == "treasure map"
    if is_treasure_map:
        return {exact, "treasure maps", "map"}, True
    return {exact}, False


def ordinary_sections(record, tables):
    names, scroll = item_aliases(record)
    sections = []
    edition = record["edition"]
    for table in tables:
        if edition == "1e" and record["name"] == "Treasure Map" and table.title == "II. MAP TABLE":
            sections.append(table.section(table.rows))
            continue
        if scroll and table.page != (121 if edition == "1e" else 184):
            continue
        rows = [row for row in table.rows
                if normalize(re.sub(r", \d+-\d+ in number$", "", row[1])) in names]
        if not rows:
            category = record["type"]
            if category == "potions" and table.page == (121 if edition == "1e" else 183):
                short = {name.removeprefix("potion of ") for name in names if name.startswith("potion of ")}
                rows = [row for row in table.rows if normalize(row[1]) in short]
            elif category == "rings" and table.page == (122 if edition == "1e" else 184):
                short = {name.removeprefix("ring of ") for name in names if name.startswith("ring of ")}
                rows = [row for row in table.rows if normalize(row[1]) in short]
        if rows:
            sections.append(table.section(rows))
    return sections


def supplement(doc, record, offset, context, result):
    if "adnd_treasure_tables" not in context:
        context["adnd_treasure_tables"] = index_tables(doc, offset, record["edition"])
    tables = context["adnd_treasure_tables"]
    generated = record["edition"] == "2e" and record["page"] == 189 and BONUS.fullmatch(record["name"])
    if generated:
        if "adnd_generated_tables" not in context:
            context["adnd_generated_tables"] = generated_weapon_tables(doc, offset)
        sections = generated_sections(record, tables, context["adnd_generated_tables"])
    else:
        sections = ordinary_sections(record, tables)
    if not sections:
        return result
    existing = result.get("sections", [])
    merged = [*existing, *(section for section in sections if section not in existing)]
    # A generated item has exactly two printed rows (type and adjustment).
    # Fixed treasure-table variants have no separate prose entry of their own.
    table_only = (len(sections) >= 2 if generated else
                  not existing and record["page"] <= (125 if record["edition"] == "1e" else 190))
    return {**result, "sections": merged, "incomplete": bool(result.get("incomplete")) and not table_only}
