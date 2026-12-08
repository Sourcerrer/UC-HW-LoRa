"""BOM documents from bom-src/lora-full-bom.csv, each as Excel + PDF, A4 landscape,
written to bom/V<VERSION>/ (nothing else goes in bom/):

  lora-assembly-bom.*  UC-LORA assembly BOM: board components WITH reference designators (for the assembler)
  lora-bom.*           UC-LORA BOM (purchase): board components + module items + power source, no reference designators

Alternates: 3 per resistor and capacitor from bom-src/descriptions.csv, plus the Alternate column of the BOM.

Descriptions and short values for the board parts come from bom-src/descriptions.csv (keyed by MPN).
Excel: Ext, subtotals and totals are formulas.
Run after tools/bom_cost.py:  python3 tools/bom_page.py
Needs google-chrome (headless) for the PDF and openpyxl for Excel.
"""
import csv
import datetime
import html
import os
import subprocess
import sys
import tempfile

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

VERSION = "0.1"   # BOM version: bump when the list changes
PREPARED_BY = "Anup Thakar"
TODAY = datetime.date.today().isoformat()
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SRCDIR = os.path.join(REPO, "bom-src")
OUT = os.path.join(REPO, "bom", "V" + VERSION)   # only the four deliverables live here
SRC = os.path.join(SRCDIR, "lora-full-bom.csv")
DESC = os.path.join(SRCDIR, "descriptions.csv")
PCB_MPN = "PCB-LORA-2L"

# key, heading, align, width in mm (PDF); Value is held under 0.8 inch (20.3 mm)
COLS = [("sr", "Sr", "r", 7), ("desc", "Description", "", 80), ("value", "Value", "", 19), ("mfr", "Manufacturer", "", 27),
        ("mpn", "Part number", "", 37), ("alt", "Alternates", "", 60), ("qty", "Qty", "r", 9), ("unit", "Unit INR", "r", 15),
        ("ext", "Ext INR", "r", 17)]
ASM_COLS = [("sr", "Sr", "r", 7), ("refs", "Ref des", "", 30), ("desc", "Description", "", 66), ("value", "Value", "", 19),
            ("mfr", "Manufacturer", "", 24), ("mpn", "Part number", "", 34), ("alt", "Alternates", "", 52), ("qty", "Qty", "r", 8),
            ("unit", "Unit INR", "r", 14), ("ext", "Ext INR", "r", 15)]
XL_WIDTH = {"sr": 4, "refs": 18, "desc": 48, "value": 10, "mfr": 16, "mpn": 22, "alt": 36, "qty": 5, "unit": 10, "ext": 11}  # value 10 = 0.78 in


def num(v):
    v = (v or "").strip()
    return float(v) if v else 0.0


desc = {r["MPN"]: r for r in csv.DictReader(open(DESC, newline=""))}
rows = [r for r in csv.DictReader(open(SRC, newline="")) if r["Sr No"].strip()]
missing = [r["MPN"] for r in rows if r["Section"].startswith("A.") and r["MPN"] not in desc]
if missing:
    sys.exit("no description in bom-src/descriptions.csv for: " + ", ".join(missing))


def item(r):
    d = desc.get(r["MPN"])
    alts = [a for a in ((d or {}).get("Alternates") or "").split(" | ") if a] + ([r["Alternate"].strip()] if r["Alternate"].strip() not in ("", "-") else [])
    return {"desc": d["Description"] if d else r["Description / Value"], "value": d["Value"] if d else "",
            "refs": r["Item / Refs"] if r["Section"].startswith("A.") else "", "mfr": r["Manufacturer"], "mpn": r["MPN"],
            "alt": "\n".join(alts), "qty": num(r["Qty"]), "unit": num(r["Unit_INR_100"])}


board = [item(r) for r in rows if r["Section"].startswith("A.")]
module = [item(r) for r in rows if r["Section"].startswith("B.")]
power = [item(r) for r in rows if r["Section"].startswith("C.")]

DOCS = [
    ("lora-assembly-bom", "UC-LORA - Assembly BOM", ASM_COLS,
     "For the board assembly: every component on the LoRa board with its reference designators (standard build, not-fitted parts left out). "
     "INR at 100 units, excl. GST and freight.",
     [("Components on the board", board)], "TOTAL - LoRa board components"),
    ("lora-bom", "UC-LORA - Bill of materials", COLS,
     "For purchasing: every part of the LoRa module, no reference designators. A = board components, B = module items (PCB, antenna, housing, "
     "jumper, fixings, labels, packaging), C = power source (battery build; the adapter is the alternative, Qty 0, not added). "
     "INR at 100 units, excl. GST and freight.",
     [("A. LoRa board components", board), ("B. Module items", module), ("C. Power source (battery build)", power)],
     "TOTAL - LoRa module, battery build"),
]


def fmt(x):
    return "{:,.2f}".format(x)


def write_html_pdf(base, title, COLS, sub, sections, total_label):
    out, sr, grand = [], 0, 0.0
    for name, items in sections:
        out.append('<tr class="sec"><td colspan="%d">%s</td></tr>' % (len(COLS), html.escape(name)))
        st = 0.0
        for i in items:
            sr += 1
            ext = i["qty"] * i["unit"]
            st += ext
            cells = {"sr": str(sr), "qty": "%g" % i["qty"], "unit": fmt(i["unit"]) if i["unit"] else "", "ext": fmt(ext) if i["qty"] else ""}
            out.append("<tr>" + "".join('<td class="%s">%s</td>' % (a, html.escape(cells.get(k, i.get(k, ""))).replace("\n", "<br>")) for k, _, a, _w in COLS) + "</tr>")
        grand += st
        out.append('<tr class="sub"><td colspan="%d">Subtotal %s</td><td class="r">%s</td></tr>' % (len(COLS) - 1, html.escape(name), fmt(st)))
    out.append('<tr class="total"><td colspan="%d">%s</td><td class="r">%s</td></tr>' % (len(COLS) - 1, html.escape(total_label), fmt(grand)))
    page = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>{title} - BOM version {version}</title><style>
@page {{ size: A4 landscape; margin: 8mm; }}
body {{ font-family: "DejaVu Sans", Arial, sans-serif; font-size: 6.5pt; margin: 0; color: #111; }}
h1 {{ font-size: 11pt; margin: 0 0 1mm 0; }} p.sub {{ margin: 0 0 1.5mm 0; color: #444; }}
table {{ border-collapse: collapse; table-layout: fixed; width: {width}mm; }}
thead {{ display: table-header-group; }} tr {{ page-break-inside: avoid; }}
th {{ background: #1f3a68; color: #fff; text-align: left; padding: 0.6mm 1mm; }}
td {{ padding: 0.3mm 1mm; border-bottom: 0.2mm solid #ddd; vertical-align: top; overflow-wrap: anywhere; }}
td.r, th.r {{ text-align: right; }}
tr.sec td {{ background: #e8eef7; font-weight: bold; padding-top: 0.5mm; }}
tr.sub td {{ font-weight: bold; border-top: 0.3mm solid #888; }}
tr.total td {{ font-weight: bold; font-size: 8pt; border-top: 0.5mm solid #111; background: #f3f3f3; }}
</style></head><body>
<h1>{title} - BOM version {version} - {date}</h1>
<p class="sub"><b>Prepared by:</b> {prepared}</p>
<p class="sub">{sub} Generated from bom-src/lora-full-bom.csv.</p>
<table><colgroup>{cols}</colgroup><thead><tr>{head}</tr></thead>
{body}
</table></body></html>""".format(title=html.escape(title), version=VERSION, date=TODAY, prepared=html.escape(PREPARED_BY), sub=html.escape(sub),
                                   width=sum(w for *_, w in COLS), cols="".join('<col style="width:%dmm">' % w for *_, w in COLS),
                                   head="".join('<th class="%s">%s</th>' % (a, t) for _, t, a, _w in COLS), body="\n".join(out))
    h, p = os.path.join(tempfile.mkdtemp(), base + ".html"), os.path.join(OUT, base + ".pdf")
    open(h, "w", encoding="utf-8").write(page)
    subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + p, "file://" + h],
                   check=True, capture_output=True)
    return grand


def write_xlsx(base, title, COLS, sub, sections, total_label):
    wb = Workbook()
    ws = wb.active
    ws.title = title.replace("UC-LORA - ", "UC-LORA ")[:31]
    wb.properties.title = "%s - BOM version %s" % (title, VERSION)
    wb.properties.creator = PREPARED_BY
    L = {k: get_column_letter(n + 1) for n, (k, *_r) in enumerate(COLS)}
    ncol = len(COLS)
    ws.append(["%s - BOM version %s - %s" % (title, VERSION, TODAY)])
    ws["A1"].font = Font(bold=True, size=13)
    ws.append(["Prepared by: " + PREPARED_BY])
    ws["A2"].font = Font(bold=True)
    ws.append([sub + " Generated from bom-src/lora-full-bom.csv."])
    ws.append([t for _, t, _a, _w in COLS])
    head = ws.max_row
    for c in ws[head]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F3A68")
    ws.freeze_panes = "A%d" % (head + 1)
    subs, sr = [], 0
    for name, items in sections:
        ws.append([name])
        for c in ws[ws.max_row][:ncol]:
            c.font, c.fill = Font(bold=True), PatternFill("solid", fgColor="E8EEF7")
        first = ws.max_row + 1
        for i in items:
            sr += 1
            cells = dict(i, sr=sr, qty=i["qty"] if i["qty"] % 1 else int(i["qty"]), unit=i["unit"] or None, ext=None)
            ws.append([cells[k] for k, *_r in COLS])
            n = ws.max_row
            ws["%s%d" % (L["ext"], n)] = "=%s%d*%s%d" % (L["qty"], n, L["unit"], n) if i["qty"] else None
        ws.append(["Subtotal " + name] + [None] * (ncol - 2) + ["=SUM(%s%d:%s%d)" % (L["ext"], first, L["ext"], ws.max_row)])
        subs.append(ws.max_row)
        for c in ws[ws.max_row]:
            c.font, c.border = Font(bold=True), Border(top=Side("thin"))
    ws.append([total_label] + [None] * (ncol - 2) + ["=" + "+".join("%s%d" % (L["ext"], n) for n in subs)])
    for c in ws[ws.max_row]:
        c.font, c.fill, c.border = Font(bold=True, size=11), PatternFill("solid", fgColor="F3F3F3"), Border(top=Side("medium"))
    for row in ws.iter_rows(min_row=head + 1):
        for c in row:
            c.alignment = Alignment(vertical="top", wrap_text=True)
    for k in ("unit", "ext"):
        for c in ws[L[k]][head:]:
            c.number_format = "#,##0.00"
    for k in L:
        ws.column_dimensions[L[k]].width = XL_WIDTH[k]
    ws.page_setup.paperSize, ws.page_setup.orientation = ws.PAPERSIZE_A4, "landscape"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "%d:%d" % (head, head)
    ws.page_margins.left = ws.page_margins.right = 0.3
    wb.save(os.path.join(OUT, base + ".xlsx"))


os.makedirs(OUT, exist_ok=True)
for base, title, cols, sub, sections, total_label in DOCS:
    t = write_html_pdf(base, title, cols, sub, sections, total_label)
    write_xlsx(base, title, cols, sub, sections, total_label)
    print("wrote %s/%s.xlsx and .pdf - total INR %s" % (os.path.relpath(OUT, REPO), base, fmt(t)))
