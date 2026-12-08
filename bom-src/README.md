# BOM working files

The finished BOMs are in `../bom/V<version>/`, and only those four files go there:

- `lora-assembly-bom.xlsx` / `.pdf`: **UC-LORA Assembly BOM**. Every component on the board with its reference designators, for the assembler.
- `lora-bom.xlsx` / `.pdf`: **UC-LORA Bill of materials**, for purchasing, with no reference designators. It lists the board components, then module items (PCB, antenna, housing, stack-bus jumper, fixings, labels, packaging), then the power source (battery build; the adapter is shown as the alternative with Qty 0).

Both are A4 landscape, INR at 100 units excl. GST and freight. In the Excel files, Ext, subtotals and totals are formulas. The header carries the BOM version, the date and "Prepared by".

## Files here (inputs to the generators)

- `prices.csv`: INR at 100 units, keyed by MPN, with source and date. Ceramic capacitors are capped at INR 1. A `BATTERY-BOARD` line overrides the battery-board repo's parts sum (owner cost 150). Relays and fuses only from the owner's quotes; unquoted lines are marked ESTIMATE.
- `descriptions.csv`: purchase description, short value and, for resistors and capacitors, 3 alternates (manufacturer + part number; check against the datasheet before ordering) per board MPN. Every board part needs a line here, otherwise `bom_page.py` stops.
- `lora-board-bom.csv`: KiCad export of `lora/lora.kicad_sch` (standard build, DNP left out, grouped by MPN), priced.
- `module-bom.csv`: the board line plus module items and power source, hand-kept.
- `lora-full-bom.csv`: everything in one list (board parts with reference designators, module items, power source) with one TOTAL.

## Regenerate

1. `python3 tools/bom_cost.py` re-exports the board BOM from the schematic and prices it. Add `--no-export` to keep `lora-board-bom.csv` as it is (hand-edited prices).
2. `python3 tools/bom_page.py` writes the four deliverables into `bom/V<VERSION>/`. It needs google-chrome and openpyxl.
3. Bump `VERSION` in `tools/bom_page.py` for a new BOM version. A new version goes in a new folder, and earlier versions stay as issued.

The module total is checked against its PRD cost target. It replaces the LoRa estimate lines in the umbrella's `build_architecture.py`.
The draft BOM from before the schematics (`bom/draft-bom.csv`) was removed on 2026-12-08 and is in git history.
