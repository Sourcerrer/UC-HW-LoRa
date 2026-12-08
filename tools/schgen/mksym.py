"""Build UC library symbols from datasheet pin tables (CSV: number,name,type,description).

Imported by lora.py: build() makes a symbol from a pin table, merge() writes it into lib/symbols/UC.kicad_sym.
"""
import csv
import os
import sys

from sexpr import Q, dump, parse, findall

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
LIBFILE = os.path.join(REPO, "lib", "symbols", "UC.kicad_sym")
PITCH = 2.54
PLEN = 2.54


def eff():
    return ["effects", ["font", ["size", 1.27, 1.27]]]


def prop(name, val, x, y, hide=False):
    p = ["property", Q(name), Q(val), ["at", x, y, 0]]
    if hide:
        p.append(["hide", "yes"])
    p.append(eff())
    return p


def build(name, pins, sides, ref="U", footprint="", datasheet="", desc="", fields=None):
    """pins: dict num -> (name, type). sides: dict side -> list of pin numbers (top to bottom / left to right)."""
    L, R_, T, B = (sides.get(k, []) for k in ("left", "right", "top", "bottom"))
    nmax = max([len(pins[n][0]) for n in L + R_ if n] + [4])
    w = max(2 * round((nmax * 1.27 * 0.75 * 2 + 5.08) / 2.54) * 2.54 / 2, (max(len(T), len(B)) + 1) * PITCH, 15.24)
    w = round(w / PITCH) * PITCH
    h = (max(len(L), len(R_)) + 1) * PITCH
    h = max(h, 10.16)
    h = round(h / PITCH) * PITCH
    x0, x1, y0, y1 = -w / 2, w / 2, h / 2, -h / 2
    x0, x1 = round(x0 / 1.27) * 1.27, round(x1 / 1.27) * 1.27
    y0, y1 = round(y0 / 1.27) * 1.27, round(y1 / 1.27) * 1.27
    body = ["symbol", Q(name + "_0_1"),
            ["rectangle", ["start", x0, y0], ["end", x1, y1], ["stroke", ["width", 0.254], ["type", "default"]],
             ["fill", ["type", "background"]]]]
    pl = ["symbol", Q(name + "_1_1")]

    def pin(num, x, y, ang):
        nm, typ = pins[num]
        pl.append(["pin", typ, "line", ["at", round(x, 2), round(y, 2), ang], ["length", PLEN],
                   ["name", Q(nm), eff()], ["number", Q(num), eff()]])

    for i, n in enumerate(L):
        if n:
            pin(n, x0 - PLEN, y0 - PITCH * (i + 1), 0)
    for i, n in enumerate(R_):
        if n:
            pin(n, x1 + PLEN, y0 - PITCH * (i + 1), 180)
    for i, n in enumerate(T):
        if n:
            pin(n, x0 + PITCH * (i + 1), y0 + PLEN, 270)
    for i, n in enumerate(B):
        if n:
            pin(n, x0 + PITCH * (i + 1), y1 - PLEN, 90)
    placed = set(n for n in L + R_ + T + B if n)
    missing = set(pins) - placed
    if missing:
        raise ValueError("%s: pins not placed: %s" % (name, sorted(missing)))
    sym = ["symbol", Q(name), ["pin_names", ["offset", 1.016]], ["exclude_from_sim", "no"], ["in_bom", "yes"],
           ["on_board", "yes"],
           prop("Reference", ref, x0, y0 + 1.27 + (PLEN if T else 0)),
           prop("Value", name, x0, y1 - 1.27 - (PLEN if B else 0)),
           prop("Footprint", footprint, 0, 0, True), prop("Datasheet", datasheet, 0, 0, True),
           prop("Description", desc, 0, 0, True)]
    for k, v in (fields or {}).items():
        sym.append(prop(k, v, 0, 0, True))
    sym += [body, pl, ["embedded_fonts", "no"]]
    return sym


def load_csv(path):
    out = {}
    for r in csv.DictReader(open(path)):
        out[r["number"]] = (r["name"], r["type"])
    return out


def merge(syms, libfile=LIBFILE):
    """Merge built symbols into the library file (other symbols in the file are kept)."""
    lib = parse(open(libfile, encoding="utf-8").read()) if os.path.exists(libfile) else ["kicad_symbol_lib"]
    names = {str(s[1]) for s in syms}
    others = [x for x in lib if isinstance(x, list) and x and x[0] == "symbol" and str(x[1]) not in names]
    out = ["kicad_symbol_lib", ["version", 20251024], ["generator", Q("kicad_symbol_editor")],
           ["generator_version", Q("10.0")]] + others + syms
    open(libfile, "w", encoding="utf-8").write(dump(out) + "\n")
