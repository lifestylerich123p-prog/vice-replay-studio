"""Tables. On phones each row becomes a block: name and answer first, then the rest. Codes, prices and other short answers sit on
plates, and no word is cut in half. The words of a table stay as they are.

Which column holds the answer: site/tables.json, one line per table of every guide, read by hand once. A table without a line
gets a choice made by rule (choose() below) and a line in the build log. See them all: python -m studio.skin.tables <built site>
Styles: site/assets/skin/tables.css."""
import html
import json
import re
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "site" / "tables.json"
TABLE = re.compile(r"(?s)<table([^>]*)>(.*?)</table>")
ROW = re.compile(r"(?s)<tr[^>]*>(.*?)</tr>")
CELL = re.compile(r"(?s)<t([hd])([^>]*)>(.*?)</t\1>")
LAYOUTS = ("row", "pair", "lines", "table")
SHORT = 20   # characters that fit on a plate beside a name on a small phone


def plain(cell):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", cell)).split())


def parse(inner):
    """(header cells, rows): cells are (html, columns it covers)."""
    rows = [[(c[2], int((re.search(r'colspan="(\d+)"', c[1]) or [0, 1])[1]), c[0]) for c in CELL.findall(r)] for r in ROW.findall(inner)]
    head = rows.pop(0) if rows and all(c[2] == "h" for c in rows[0]) else []
    return [c[0] for c in head], [[c[:2] for c in r] for r in rows]


def choose(heads, rows):
    """By rule: the first column after the name whose cells are mostly short and carry a digit goes on plates."""
    for i in range(1, len(heads)):
        cells = [plain(r[i][0]) for r in rows if len(r) == len(heads)]
        if cells and sum(len(c) <= SHORT and bool(re.search(r"\d", c)) for c in cells) >= .6 * len(cells):
            return {"layout": "row", "plates": [plain(heads[i])]}
    return {"layout": "table" if len(heads) == 2 and all(len(plain(c)) <= 32 for r in rows for c, _ in r) else "lines"}


def on_plate(cell, every):
    """The cell with its value on a plate. A value too long for one, or without a digit, stays bold text."""
    text = plain(cell)
    if not text or len(text) > SHORT or not (every or re.search(r"\d", text)):
        return cell if "<b" in cell.replace("<br", "") or not text else f"<b>{cell}</b>"
    return re.sub(r"<b>", '<b class="pl">', cell, count=1) if "<b>" in cell else f'<b class="pl">{cell}</b>'


def build(inner, spec, links, where):
    heads, rows = parse(inner)
    names = [plain(h) for h in heads]
    layout, plates, labels = spec["layout"], spec.get("plates", []), spec.get("labels", [])
    lead = spec.get("name", names[0] if names else "")
    unknown = [x for x in (*plates, *labels, lead) if x not in names]
    if layout not in LAYOUTS or unknown:
        raise ValueError(f"{where}: site/tables.json names {unknown or layout}, the table has the columns {names}")
    out = '<thead role="rowgroup"><tr role="row">' + "".join(f'<th role="columnheader" scope="col">{h}</th>' for h in heads) + '</tr></thead><tbody role="rowgroup">'
    for r in rows:
        out, at = out + '<tr role="row">', 0
        value = next((plain(c) for (c, _), n in zip(r, names) if n in plates), "")
        for cell, span in r:
            col = names[at]
            wide = f' colspan="{span}"' if span > 1 else ""
            cell_plate = on_plate(cell, spec.get("all")) if col in plates and span == 1 else cell
            if col == lead:
                if value in links and "<a " not in cell and col not in plates:
                    cell_plate = f'<a href="#{links[value]}">{cell}</a>'
                marked = ' class="m"' if "<b" in cell.replace("<br", "") or col in plates else ""
                out += f'<th scope="row" role="rowheader"{marked}>{cell_plate}</th>'
            else:
                v = "n" if at < names.index(lead) else "v" if layout == "row" and col in plates else ""
                if v == "v" and len(plain(cell)) > SHORT + 4:
                    v = "v w"   # too long to stand beside the name
                label = f' data-l="{html.escape(col if col.endswith("?") else col + ":")}"' if (col in labels or layout == "pair") and span == 1 and cell else ""
                cls = f' class="{v}"' if v else ""
                out += f'<td role="cell"{wide}{cls}{label}>{cell_plate}</td>'
            at += span
        out += "</tr>"
    return f'<table class="t t-{layout}" role="table">{out}</tbody></table>'


def code_links(doc):
    """code -> the heading that explains it: "Red Apple Orchard garage: 360782"."""
    links = {}
    for hid, text in re.findall(r'(?s)<h2 id="([^"]+)"[^>]*>(.*?)</h2>', doc):
        for code in re.findall(r"\b\d{4,7}\b", (plain(text).rsplit(": ", 1) + [""])[1]):
            links.setdefault(code, hid)
    return links


def key(rel):
    return rel.removesuffix("index.html").strip("/")


def apply(doc, rel, lang, ctx):
    if "<table" not in doc:
        return doc
    data = json.loads(DATA.read_text(encoding="utf-8"))
    lines, links, n = data["tables"].get(key(rel), []), code_links(doc), [0]

    def one(m):
        if "vrme-table" in m[1] or "data-h=" in m[2] or 'class="t t-' in m[1]:
            return m.group(0)   # the progress page's totals and the night page's list have a layout of their own
        n[0] += 1
        heads, rows = parse(m[2])
        if not heads or any(sum(s for _, s in r) != len(heads) for r in rows):
            raise ValueError(f"{rel}: table {n[0]} has no header row, or a row with another number of columns")
        if n[0] <= len(lines):
            spec = lines[n[0] - 1]
        else:
            spec = choose(heads, rows)
            ctx.note("tables", f"{key(rel)} table {n[0]}: chose {json.dumps(spec, ensure_ascii=False)}; look at it on a phone and add its line to site/tables.json")
        return build(m[2], spec, links, f"{rel} table {n[0]}")
    new = TABLE.sub(one, doc)
    if n[0] < len(lines):
        raise ValueError(f"{rel}: site/tables.json has {len(lines)} lines, the page has {n[0]} tables")
    return new


if __name__ == "__main__":   # the choice for every table of a built site, to read
    import sys
    for f in sorted(Path(sys.argv[1]).rglob("index.html")):
        page = f.read_text(encoding="utf-8")
        for a, t in re.findall(r'(?s)<table class="t t-(\w+)"[^>]*>(.*?)</table>', page):
            rows = parse(t)[1]
            print(f"{f.relative_to(sys.argv[1]).parent} [{a}]", " | ".join(plain(h) + ("*" if any('class="pl"' in r[i][0] for r in rows if len(r) > i) else "") for i, h in enumerate(parse(t)[0])),
                  "| plates:", ", ".join(re.findall(r'class="pl">([^<]*)', t)[:6]))
