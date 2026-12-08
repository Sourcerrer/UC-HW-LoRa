"""LoRa module BOM: board BOM (KiCad) + module BOM + prices -> one full BOM with one total.

Run:  python3 tools/bom_cost.py              re-export bom-src/lora-board-bom.csv from the schematic and price it from prices.csv
      python3 tools/bom_cost.py --no-export  keep bom-src/lora-board-bom.csv exactly as it is (hand-edited prices included)
Writes:
  bom-src/lora-board-bom.csv   board parts with Unit_INR_100 / Ext_INR_100 and a TOTAL row (only without --no-export)
  bom-src/module-bom.csv       board line + module items + power source (battery board + cell), one TOTAL
  bom-src/lora-full-bom.csv    everything in one list: LoRa board parts, then module items, then power source and accessories
Prices are INR at 100 units, excl. GST and freight. Power source: battery board + cell in the total; the adapter is their
alternative (either one, never both - owner, 2026-12-07) and is shown below without being added.
"""
import csv
import fnmatch
import os
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
BOM = os.path.join(REPO, "bom-src")   # working files; the deliverables go to bom/V<version>/ (tools/bom_page.py)
SCH = os.path.join(REPO, "lora", "lora.kicad_sch")
BOARD = os.path.join(BOM, "lora-board-bom.csv")
MODULE = os.path.join(BOM, "module-bom.csv")
FULL = os.path.join(BOM, "lora-full-bom.csv")
BATTERY_PRICES = os.path.join(REPO, "..", "battery-board", "bom", "prices.csv")
BATTERY_TOTAL = sum(float(r["Price_INR_100"]) for r in csv.DictReader(open(BATTERY_PRICES, newline="")) if r["Price_INR_100"])
ADAPTER = "ADAPTER-12V-18W"
POWER = {"BATTERY-BOARD", "CELL-18650"}
MFG, ROYALTY, PROFIT = 0.50, 200, 0.30          # docs/arch/CLAUDE.md cost rules; LoRa royalty INR 200 (ROY_FIXED)
EXPORT = "--no-export" not in sys.argv[1:]

prices = list(csv.DictReader(open(os.path.join(BOM, "prices.csv"), newline="")))


def price(mpn):
    """prices.csv row for an MPN: exact match first, then wildcard rows (RC0603FR-07*)."""
    for p in prices:
        if p["MPN"] == mpn:
            return p
    for p in prices:
        if "*" in p["MPN"] and fnmatch.fnmatch(mpn, p["MPN"]):
            return p
    return None


def unit(mpn):
    """(unit price or None, source) for a part number."""
    if mpn == "BATTERY-BOARD" and price(mpn) is None:   # an owner price in prices.csv overrides the battery-board repo sum
        return BATTERY_TOTAL, "sum of UC-HW-Battery-Board bom/prices.csv"
    p = price(mpn)
    if p is None:
        return None, "NOT IN prices.csv"
    if not p["Price_INR_100"]:
        return None, p["Source"]
    return float(p["Price_INR_100"]), p["Source"] + (" (ESTIMATE)" if "ESTIMATE" in p["Notes"] else "")


def num(x):
    return float(x) if x not in ("", None) else 0.0


# ---------------------------------------------------------------- board BOM
if EXPORT:
    subprocess.run(["kicad-cli", "sch", "export", "bom", SCH, "-o", BOARD,
                    "--fields", "Reference,Value,Footprint,MPN,Manufacturer,MPN_Alt,${QUANTITY},Notes",
                    "--labels", "Refs,Value,Footprint,MPN,Manufacturer,MPN_Alt,Qty,Notes",
                    "--group-by", "MPN,Value,Footprint", "--sort-field", "Reference", "--exclude-dnp"],
                   check=True, capture_output=True)
board = [r for r in csv.DictReader(open(BOARD, newline="")) if r["Refs"] and r["Refs"] != "TOTAL"]
if EXPORT:                                       # price the fresh export from prices.csv
    for r in board:
        u, src = unit(r["MPN"])
        r["Unit_INR_100"] = "" if u is None else "%.2f" % u
        r["Ext_INR_100"] = "" if u is None else "%.2f" % (u * num(r["Qty"]))
        r["Price_Source"] = src
    cols = [c for c in board[0] if c not in ("Unit_INR_100", "Ext_INR_100", "Price_Source")] + \
        ["Unit_INR_100", "Ext_INR_100", "Price_Source"]
    with open(BOARD, "w", newline="") as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        w.writerows(board)
        w.writerow(dict({c: "" for c in cols}, Refs="TOTAL",
                        Ext_INR_100="%.2f" % sum(num(r["Ext_INR_100"]) for r in board),
                        Price_Source="INR at 100 units, excl. GST and freight"))
board_total = sum(num(r["Ext_INR_100"]) for r in board)
unpriced = [r["Refs"] for r in board if not r["Unit_INR_100"]]

# ---------------------------------------------------------------- module BOM (one total, battery build)
module = [r for r in csv.DictReader(open(MODULE, newline="")) if r["Item"] and not r["Item"].startswith("TOTAL")]
mcols = list(module[0])
for c in ("Unit_INR_100", "Ext_INR_100", "Price_Source"):
    if c not in mcols:
        mcols.append(c)
for r in module:
    if r["MPN"] == "LORA-BOARD":
        u, src = board_total, "sum of lora-board-bom.csv"
    else:
        u, src = unit(r["MPN"])
    if u is None:
        unpriced.append(r["MPN"])
    r.update(Unit_INR_100="" if u is None else "%.2f" % u,
             Ext_INR_100="" if u is None else "%.2f" % (u * num(r["Qty"])), Price_Source=src)
total = sum(num(r["Ext_INR_100"]) for r in module)
with open(MODULE, "w", newline="") as f:
    w = csv.DictWriter(f, mcols)
    w.writeheader()
    w.writerows(module)
    w.writerow(dict({c: "" for c in mcols}, **{mcols[0]: "TOTAL", "Ext_INR_100": "%.2f" % total,
               "Price_Source": "INR at 100 units, excl. GST and freight; battery build (adapter build: replace B2 + B3 by the adapter)"}))

# ---------------------------------------------------------------- full BOM: board, module, power source and accessories
FCOLS = ["Sr No", "Section", "Item / Refs", "Description / Value", "Footprint", "Manufacturer", "MPN", "Qty",
         "Unit_INR_100", "Ext_INR_100", "Alternate", "Notes", "Price_Source"]
items = [r for r in module if r["MPN"] != "LORA-BOARD" and r["MPN"] not in POWER]
power = [r for r in module if r["MPN"] in POWER]
items_total = sum(num(r["Ext_INR_100"]) for r in items)
power_total = sum(num(r["Ext_INR_100"]) for r in power)
ad_u, ad_src = unit(ADAPTER)


def mrow(section, r):
    return {"Section": section, "Item / Refs": r["Item"], "Description / Value": r["Description"], "Footprint": "",
            "Manufacturer": r["Manufacturer"], "MPN": r["MPN"], "Qty": r["Qty"], "Unit_INR_100": r["Unit_INR_100"],
            "Ext_INR_100": r["Ext_INR_100"], "Alternate": r["Alternate"], "Notes": r["Notes"],
            "Price_Source": r["Price_Source"]}


def sub(label, value, note=""):
    return {"Section": label, "Ext_INR_100": "%.2f" % value, "Notes": note}


class Numbered:
    """Writes the full BOM with a running Sr No on every part line (subtotal / total rows stay unnumbered)."""
    def __init__(self, f):
        self.w, self.n = csv.DictWriter(f, FCOLS, restval=""), 0
        self.w.writeheader()

    def writerow(self, row):
        if row.get("MPN"):
            self.n += 1
            row = dict(row, **{"Sr No": str(self.n)})
        self.w.writerow(row)


with open(FULL, "w", newline="") as f:
    w = Numbered(f)
    for r in board:
        w.writerow({"Section": "A. LoRa board", "Item / Refs": r["Refs"], "Description / Value": r["Value"],
                    "Footprint": r["Footprint"], "Manufacturer": r["Manufacturer"], "MPN": r["MPN"], "Qty": r["Qty"],
                    "Unit_INR_100": r["Unit_INR_100"], "Ext_INR_100": r["Ext_INR_100"],
                    "Alternate": r.get("MPN_Alt", ""), "Notes": r.get("Notes", ""),
                    "Price_Source": r.get("Price_Source") or "lora-board-bom.csv"})
    w.writerow(sub("Subtotal A. LoRa board", board_total))
    for r in items:
        w.writerow(mrow("B. Module", r))
    w.writerow(sub("Subtotal B. Module", items_total))
    for r in power:
        w.writerow(mrow("C. Power source and accessories", r))
    if ad_u is not None:
        w.writerow({"Section": "C. Power source and accessories", "Item / Refs": "B4",
                    "Description / Value": "Adapter 12 V 18 W, certified, bought in - adapter build instead of B2 + B3",
                    "Manufacturer": "TBC (bought in)", "MPN": ADAPTER, "Qty": "0", "Unit_INR_100": "%.2f" % ad_u,
                    "Ext_INR_100": "", "Alternate": "5 V USB-C adapter (USB-only build)",
                    "Notes": "Not in the TOTAL: either battery (B2 + B3) or adapter. Adapter build total INR %.2f"
                             % (total - power_total + ad_u), "Price_Source": ad_src})
    w.writerow(sub("Subtotal C. Power source (battery build)", power_total))
    w.writerow(sub("TOTAL", total, "LoRa module, battery build, INR at 100 units, excl. GST and freight"))

old = os.path.join(BOM, "lora-bom-costed.csv")     # replaced by lora-full-bom.csv
if os.path.exists(old):
    os.remove(old)

before = total * (1 + MFG) + ROYALTY
print("board INR %.2f + module items INR %.2f + battery board and cell INR %.2f = TOTAL INR %.2f (battery build)"
      % (board_total, items_total, power_total, total))
if ad_u is not None:
    print("adapter build INR %.2f" % (total - power_total + ad_u))
print("before profit INR %.0f  after profit INR %.0f  (target selling price 1,600; BOM target 1,000)"
      % (before, before * (1 + PROFIT)))
print("unpriced:", ", ".join(unpriced) or "none")
