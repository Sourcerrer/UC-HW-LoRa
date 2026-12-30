"""LoRa module - one schematic file, one board (lora/lora.kicad_sch), each function a framed, wired block.

Run:  python3 tools/schgen/lora.py <KiCad share/kicad/symbols dir>
Regenerating overwrites the sheet: edit this generator, or take the sheet over in KiCad and stop regenerating.
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

import mksym                                                         # noqa: E402
from schgen import Design                                            # noqa: E402
from symlib import SymLib                                            # noqa: E402
from draw import Block, G                                            # noqa: E402
from pack import make_page                                           # noqa: E402
from parts import (S, R, R01, C, RAK, NOR, THVD, SM712, PTC50, RSURGE_56, PTC750, DIP2, OPTO, D4148, SHUNT, SMF12,  # noqa: E402
                   BAT54S, BCX56, BC847, TPS274, TVS33, SCHOTTKY, BUCK, L47, USBC, FB600,
                   SMA, MICROFIT, BATSOCK, I2CPORT, TAG, SJ, TERM)

TVS33CA = S("Device:D_TVS", "SMBJ33CA", "Diode_SMD:D_SMB", "SMBJ33CA", "Littelfuse",
            notes="item 9; bidirectional: a reversed input (up to 32 V) does not make it conduct")
LDO = S("Regulator_Linear:AP2112K-3.3", "RT9080-33GJ5", "Package_TO_SOT_SMD:TSOT-23-5", "RT9080-33GJ5", "Richtek",
        alt="Microchip MCP1700T-3302E/TT on U3 (own SOT-23-3 footprint)",
        notes="item 16; 600 mA, 2 uA Iq, 1.2-5.5 V in; symbol AP2112K-3.3 (same pins: VIN, GND, EN, NC, VOUT)")
LDO_ALT = S("UC:MCP1700-33_ALT", "MCP1700T-3302E/TT", "Package_TO_SOT_SMD:SOT-23", "MCP1700T-3302E/TT",
            "Microchip", notes="item 16 backup (owner, 2026-12-05): fit U3 instead of U2 when the RT9080 is short; "
            "1.6 uA, 250 mA, 6 V max in; different pinout, so its own footprint", dnp=True)

# ---------------------------------------------------------------------- UC library: MCP1700 as an unfitted alternate
mksym.merge([mksym.build("MCP1700-33_ALT", {"1": ("GND", "power_in"), "2": ("VO", "passive"), "3": ("VI", "power_in")},
                         {"left": ["3"], "right": ["2"], "bottom": ["1"]},
                         footprint="Package_TO_SOT_SMD:SOT-23",
                         datasheet="https://ww1.microchip.com/downloads/en/DeviceDoc/MCP1700-Low-Quiescent-Current-LDO-20001826E.pdf",
                         desc="MCP1700 3.3 V LDO, SOT-23-3 (1 GND, 2 VO, 3 VI), drawn as an unfitted alternate: VO is passive so it can "
                              "share the output net with the fitted LDO without an ERC power-output conflict",
                         fields={"MPN": "MCP1700T-3302E/TT", "Manufacturer": "Microchip"})],
            os.path.join(REPO, "lib", "symbols", "UC.kicad_sym"))

# ---------------------------------------------------------------------- UC library: TPS4H160B (PWP, version B)
HS_PINS = {"1": ("GND", "power_in"), "2": ("NC", "passive"), "3": ("IN1", "input"), "4": ("IN2", "input"),
           "5": ("IN3", "input"), "6": ("IN4", "input"), "7": ("SEH", "input"), "8": ("SEL", "input"),
           "9": ("~{FAULT}", "open_collector"), "10": ("CS", "output"), "11": ("CL", "passive"), "12": ("GND", "power_in"),
           "13": ("THER", "input"), "14": ("DIAG_EN", "input"), "15": ("OUT4", "passive"), "16": ("OUT4", "output"),
           "17": ("OUT3", "passive"), "18": ("OUT3", "output"), "19": ("NC", "passive"), "20": ("VS", "power_in"),
           "21": ("VS", "power_in"), "22": ("VS", "power_in"), "23": ("VS", "power_in"), "24": ("NC", "passive"),
           "25": ("OUT2", "passive"), "26": ("OUT2", "output"), "27": ("OUT1", "passive"), "28": ("OUT1", "output"),
           "29": ("EP", "passive")}
mksym.merge([mksym.build("TPS4H160B", HS_PINS, {
    "left": ["3", "4", "5", "6", "7", "8", "14", "9", "10"],
    "right": ["28", "27", "26", "25", "18", "17", "16", "15"],
    "top": [None, "20", "21", "22", "23", None, None, None, "2", "19", "24", None, None],
    "bottom": [None, None, "13", None, None, "11", None, None, "1", "12", "29", None, None]},
    footprint="Package_SO:HTSSOP-28-1EP_4.4x9.7mm_P0.65mm_EP2.85x5.4mm_ThermalVias",
    datasheet="https://www.ti.com/lit/ds/symlink/tps4h160-q1.pdf",
    desc="Quad 40 V 160 mOhm smart high-side switch, adjustable current limit, current-sense mux (version B), HTSSOP-28 (PWP); EP to GND",
    fields={"MPN": "TPS4H160BQPWPRQ1", "Manufacturer": "Texas Instruments"})],
    os.path.join(REPO, "lib", "symbols", "UC.kicad_sym"))

SYMDIRS = sys.argv[1:] + [os.path.join(REPO, "lib", "symbols")]
D = Design("lora", SymLib(SYMDIRS), root_uuid="7a0c3e61-2d4b-4b8e-9f13-5c2a9e4d6b70")
D.repo_name = "UC-HW-LoRa"
D.date = "2026-12-03"

# ---------------------------------------------------------------------- pin map (RAK3172 pad, net, STM32WLE5 function)
PINS = [
    ("22", "NRST", "NRST"), ("21", "RS485_DE", "PH3 GPIO (BOOT0 pad)"),
    ("26", "DI3", "PB2 EXTI2"), ("32", "AI1", "PB3 ADC_IN2"), ("31", "AI2", "PB4 ADC_IN3"), ("30", "DI4", "PB5 EXTI5"),
    ("4", "RS485_TX", "PB6 USART1_TX"), ("5", "RS485_RX", "PB7 USART1_RX"), ("27", "RS485_RE", "PB12"),
    ("29", "SB_RE", "PA0"), ("6", "SB_DE", "PA1 USART2_DE"), ("2", "SB_TX", "PA2 USART2_TX"), ("1", "SB_RX", "PA3 USART2_RX"),
    ("16", "NOR_CS", "PA4 (GPIO chip select)"), ("15", "NOR_SCK", "PA5 SPI1_SCK"), ("14", "NOR_MISO", "PA6 SPI1_MISO"),
    ("13", "NOR_MOSI", "PA7 SPI1_MOSI"), ("19", "DI1", "PA8 EXTI8"), ("20", "DI2", "PA9 EXTI9"), ("25", "DO1", "PA10"),
    ("10", "I2C_SDA", "PA11 I2C2_SDA"), ("9", "I2C_SCL", "PA12 I2C2_SCL"), ("7", "SWDIO_DO3", "PA13 SWDIO (development) / DO3 (production)"),
    ("8", "SWCLK_DO4", "PA14 SWCLK (development) / DO4 (production)"),
    ("3", "DO2", "PA15"),
]
FUNC = {n: f for _, n, f in PINS}


def mcu(*nets):
    return "CONNECTS TO THE RADIO MODULE: " + ", ".join("%s %s" % (n, FUNC[n].split()[0]) for n in nets)


def conn_fields(b, c):
    """Reference above and value below the pin column of a connector (keeps them off the pin numbers)."""
    ys = [b.P(c, p["num"])[1] for p in c.pins()]
    c.field_at = {"Reference": (0, min(ys) - c.y - 3.81, None), "Value": (0, max(ys) - c.y + 3.81, None)}
    return c


def pull(b, net, ref, x, y, val="10k", rail="+3V3", note=""):
    """Stand-alone pull-up (rail given) or pull-down (rail=None) with the net label on its free end."""
    r = b.add(R(val, notes=note), ref, x, y)
    if rail:
        b.rail(rail, b.P(r, "1"), "u")
        b.lab(net, b.w(b.P(r, "2"), (b.P(r, "2")[0], b.P(r, "2")[1] + G)), "d")
    else:
        b.lab(net, b.w(b.P(r, "1"), (b.P(r, "1")[0], b.P(r, "1")[1] - G)), "u")
        b.gnd(b.P(r, "2"))
    return r


# ====================================================================== radio module
def radio(D):
    b = Block(D, "radio", "Radio module RAK3172-T (STM32WLE5) - pi-match to the SMA, SWD, reset")
    u = b.add(RAK, "U1", 63.5, 50.8)
    u.field_at = {"Value": (0, 12.7, None)}
    for pad, net, _ in PINS:
        b.pin_lab(u, pad, net, 2)
    b.pin_rail(u, "24", "+3V3", 1)
    b.gnd(b.stub(u, "11", 1))
    # RF: 50 ohm trace, pi-match (series 0 R fitted, two shunt positions unfitted), SMA
    rf = b.P(u, "12")
    yr = rf[1] - 6 * G
    a = b.w(rf, (rf[0] + 2 * G, rf[1]), (rf[0] + 2 * G, yr), (rf[0] + 5 * G, yr))
    b.shunt(C("DNP", notes="item 6 position; pi-match shunt, value from tuning", dnp=True), "C1", a)
    _, e = b.series(R("0", "0402", mpn="RC0402JR-070RL", notes="item 6; pi-match series element"), "R1", a, gap=2 * G)
    e = b.w(e, (e[0] + 2 * G, yr))
    b.shunt(C("DNP", notes="pi-match shunt, value from tuning", dnp=True), "C2", e)
    j = b.add_at(SMA, "J1", "1", (e[0] + 4 * G, yr))
    j.field_at = {"Reference": (3.81, -3.81, "left"), "Value": (3.81, 3.81, "left")}
    b.w(e, b.P(j, "1"))
    b.gnd(b.P(j, "2"))
    # supply decoupling
    for i, (ref, spec) in enumerate((("C3", C("4.7u", "0805", notes="item 53")), ("C4", C("4.7u", "0805")),
                                     ("C5", C("100n")))):
        b.decap(spec, ref, 20.32 + i * 4 * G, 7.62)
    # BOOT0, reset, SWD
    c = b.add(C("100n"), "C6", 22.86, 91.44)
    b.lab("NRST", b.w(b.P(c, "1"), (b.P(c, "1")[0], b.P(c, "1")[1] - G)), "u")
    b.gnd(b.P(c, "2"))
    t = b.add(TAG, "J2", 43.18, 96.52)
    t.field_at = {"Value": (-5.08, 13.97, "left")}
    b.pin_rail(t, "1", "+3V3", 1)
    b.gnd(b.stub(t, "5", 1))
    b.pin_lab(t, "2", "SWDIO_DO3", 2)
    b.pin_lab(t, "3", "NRST", 2)
    b.pin_lab(t, "4", "SWCLK_DO4", 2)
    b.nc(t, "6")
    b.explain('HOW IT WORKS',
              'U1 is the pre-certified RAK3172-T (STM32WLE5CC, TCXO, RF switch and matching inside), India 8XX band. Our own firmware',
              '(STM32CubeWL + ThreadX or Zephyr) is flashed over SWD: Tag-Connect pads J2, no connector fitted. No AT firmware.',
              'RF pad 12 -> 50 ohm grounded coplanar trace -> pi-match (R1 0 R fitted; C1, C2 unfitted, tuned on the first boards) -> SMA J1.',
              'Pad 21 (PH3 / BOOT0) carries RS485_DE: its pull-down (RS-485 block) keeps BOOT0 low at reset, so U1 boots from flash.',
              'Pads 9 / 10 are the RAK3172 I2C pins (I2C2) for the battery board and the accessory port. No spare pin.',
              'SWD pads 7 / 8 (owner, 2026-12-08): development boards use them only for SWD (live debugging, J2). Production boards',
              'fit the two 0 R links in the output block, and the firmware drives DO3 from PA13 and DO4 from PA14. The RS-485',
              '~RE lines moved to PB12 / PA0. Firmware updates: LoRaWAN FUOTA or RS-485 (field port or stack bus) - no USB data.',
              '', 'PIN MAP (pad, net, function):')
    for i in range(0, len(PINS), 5):
        b.explain("   " + " | ".join("%s %s %s" % p for p in PINS[i:i + 5]))
    return b.finish()


# ====================================================================== power input
def power_input(D):
    b = Block(D, "power_input", "Power input - DC IN 5-32 V onto BUS_V (stack bus, buck input); USB-C 5 V onto the charge node VCHG")
    y = 20.32
    j = conn_fields(b, b.add_at(TERM(2, "DC IN 5-32V", "1727010", "item 43; pin 1 = 0 V, pin 2 = +"), "J1", "2",
                                 (15.24, y), rot=180))
    p1 = b.P(j, "1")
    b.gnd(b.w(p1, (p1[0] + G, p1[1])))
    _, a = b.series(PTC750, "F1", b.P(j, "2"), gap=3 * G)
    xt = a[0] + 3 * G
    b.shunt(TVS33CA, "D2", (xt, y), top="A2", bot="A1", rot=90)
    b.shunt(C("4.7u", "1210", notes="item 55; 50 V"), "C1", (xt + 7 * G, y))
    xd = xt + 12 * G
    d1 = b.add_at(SCHOTTKY, "D1", "A", (xd, y), rot=180)
    b.w(a, b.P(d1, "A"))
    k = b.P(d1, "K")
    xn = k[0] + 3 * G                                    # USB joins here
    xe = xn + 10 * G
    b.w(k, (xe, y))
    b.rail("BUS_V", (xe, y), "u")
    b.flag((xn + 3 * G, y), "u")
    b.shunt(C("47u", "CP6x7", notes="item 56; behind the diode, so a reversed input never reaches it"), "C2", (xn + 6 * G, y))
    y3 = y + 6 * G
    b.lab("VBUS_USB", (xd - 6 * G, y3), "l")
    d3 = b.add_at(SCHOTTKY, "D3", "A", (xd, y3), rot=180)
    b.w((xd - 6 * G, y3), b.P(d3, "A"))
    b.lab("VCHG", b.w(b.P(d3, "K"), (xn + 3 * G, y3)), "r")
    b.gnd((5.08, y + 12 * G))
    b.flag((5.08, y + 12 * G), "u")
    b.explain('HOW IT WORKS',
              'DC IN 5-32 V (J1) -> F1 PTC 0.75 A -> D2 bidirectional TVS and C1 -> D1 -> BUS_V. BUS_V is both the stack bus and the buck',
              'input. One Schottky per source, no P-FET (owner, 2026-12-05); D1 also blocks a reversed input, which does not make D2 conduct.',
              'C2 (47 uF) damps hot-plug ringing behind D1. USB-C 5 V -> D3 -> VCHG (charge node, power block), not onto BUS_V: a USB-powered',
              'LoRa does not feed the stack, and a 5 V-adapter build runs with the buck and this DC IN path unfitted (owner, 2026-12-05).')
    return b.finish()


# ====================================================================== charge supply (buck) and 3.3 V LDO
def power_rails(D):
    b = Block(D, "power_rails", "Charge supply VCHG 4.7 V (LMR51420, external power only) and 3.3 V LDO (RT9080, 2 uA) from VSYS")
    ux, uy = 76.2, 30.48
    u = b.add(BUCK, "U1", ux, uy)
    vin = b.P(u, "VIN")
    x_in0 = vin[0] - 45.72
    b.w(vin, (x_in0, vin[1]))
    b.rail("BUS_V", (x_in0, vin[1]), "u")
    for i, (ref, spec) in enumerate((("C1", C("4.7u", "1210", notes="item 55; 50 V")), ("C2", C("4.7u", "1210")),
                                     ("C3", C("100n")))):
        b.shunt(spec, ref, (x_in0 + (3 + 3 * i) * G, vin[1]))
    x_en = vin[0] - 5 * G
    r1 = b.add_at(R("1M", notes="start about 4.0 V (DC IN 5 V through D1), stop 3.5 V; 3 uA at 4.5 V, 17 uA at 24 V"),
                  "R1", "1", (x_en, vin[1]))
    # 442 k split into 2 x 220 k in series = 440 k (owner, 2026-12-08: no odd value; 220 k is already on the board)
    r2 = b.add_at(R("220k", notes="2 x 220 k in series = 440 k (was 442 k); start 4.0 V, stop 3.5 V"), "R2", "1", b.P(r1, "2"))
    r5 = b.add_at(R("220k", notes="second half of the 440 k (R2 + this)"), "R5", "1", b.P(r2, "2"))
    b.gnd(b.P(r5, "2"))
    en = b.P(u, "EN")
    tap = b.P(r1, "2")
    b.w(tap, (en[0] - G, tap[1]), (en[0] - G, en[1]), en)
    b.gnd(b.P(u, "GND"))
    cb, sw, fb = b.P(u, "CB"), b.P(u, "SW"), b.P(u, "FB")
    c4 = b.add_at(C("100n"), "C4", "2", (cb[0] + 2 * G, cb[1]))
    b.w(cb, b.P(c4, "2"))
    c4t = b.P(c4, "1")
    b.w(c4t, (c4t[0] + 2 * G, c4t[1]), (c4t[0] + 2 * G, sw[1]))
    l1 = b.add_at(L47, "L1", "1", (sw[0] + 6 * G, sw[1]), rot=90)
    b.w(sw, b.P(l1, "1"))
    out = b.P(l1, "2")
    x1 = out[0] + 2 * G
    for i, ref in enumerate(("C5", "C6")):
        b.shunt(C("10u", "0805", notes="item 54; TI: 2 x 10 uF at the buck output; 16 V"), ref, (x1 + 3 * i * G, out[1]))
    xl = x1 + 6 * G
    b.w(out, (xl, out[1]))
    _, e2 = b.series(SCHOTTKY, "D2", (xl, out[1]), gap=2 * G, a="A", b="K", rot=180)
    x_fb = e2[0] + 3 * G
    b.w(e2, (x_fb, out[1]))
    r3 = b.add_at(R("1M", notes="TI maximum for RFBT: keep R3 / R4 next to FB, short FB trace"), "R3", "1", (x_fb, out[1]))
    r4 = b.add_at(R("147k", notes="VCHG = 0.6 x (1 + 1M / 147k) = 4.68 V after D2; 4 uA"), "R4", "1", b.P(r3, "2"))
    b.gnd(b.P(r4, "2"))
    fbn = b.P(r3, "2")
    ylow = out[1] + 7 * G
    b.w(fb, (fb[0] + G, fb[1]), (fb[0] + G, ylow), (x_fb - G, ylow), (x_fb - G, fbn[1]), fbn)
    x_end = x_fb + 8 * G
    b.w((x_fb, out[1]), (x_end, out[1]))
    b.shunt(C("10u", "0805", notes="item 54; 16 V"), "C10", (x_fb + 4 * G, out[1]))
    b.lab("VCHG", (x_end, out[1]), "r")
    # 3.3 V LDO from VSYS (charger SYS on the battery board, or VCHG through D1 when there is no battery board)
    lx, ly = ux + 5 * G, uy + 30.48
    u2 = b.add(LDO, "U2", lx, ly)
    u2.field_at = {"Value": (2.54, -6.35, "left")}
    pin = b.P(u2, "VIN")
    xi = pin[0] - 16 * G
    b.lab("VSYS", (xi, pin[1]), "l")
    b.w((xi, pin[1]), pin)
    b.flag((xi + 2 * G, pin[1]), "u")
    pe = b.P(u2, "EN")
    b.w((pin[0] - G, pin[1]), (pin[0] - G, pe[1]), pe)
    b.shunt(C("10u", "0805"), "C7", (xi + 10 * G, pin[1]))
    y3 = pin[1] + 6 * G
    xj = xi + 6 * G
    d1 = b.add_at(SCHOTTKY, "D1", "A", (xi - 2 * G, y3), rot=180)
    b.w((xi - 6 * G, y3), b.P(d1, "A"))
    b.lab("VCHG", (xi - 6 * G, y3), "l")
    b.w(b.P(d1, "K"), (xj, y3), (xj, pin[1]))
    po = b.P(u2, "VOUT")
    xo = po[0] + 10 * G
    b.w(po, (xo, po[1]))
    b.shunt(C("10u", "0805"), "C8", (po[0] + 3 * G, po[1]))
    b.shunt(C("100n"), "C9", (po[0] + 6 * G, po[1]))
    b.rail("+3V3", (xo, po[1]), "u")
    b.nc(u2, "NC")
    b.gnd(b.P(u2, "GND"))
    # backup LDO footprint (owner: MCP1700 kept for availability), not fitted
    u3 = b.add(LDO_ALT, "U3", lx, ly + 16 * G)
    u3.field_at = {"Value": (8.89, 6.35, "left")}
    b.pin_lab(u3, "VI", "VSYS", 2)
    b.pin_rail(u3, "VO", "+3V3", 2)
    b.gnd(b.P(u3, "GND"))
    b.explain('HOW IT WORKS (owner, 2026-12-05: DPPM charger, LMR + RT9080; PRD D-50, D-51)',
              'U1 buck: BUS_V (4-32 V: DC IN or the stack bus) -> D2 -> VCHG = 4.68 V (R3 / R4 sense after D2). VCHG is the charge supply',
              'for the BQ25185 power-path charger on the battery board ({battery:J1} pin 1); it exists only on external power. USB-C feeds VCHG through',
              'its own diode (power-input block); D2 stops USB back-feeding BUS_V through the buck. Start about 4.0 V (R1 / R2), PFM at light load.',
              'VSYS = the charger\'s SYS output ({battery:J1} pin 2): 4.5 V on external power, the cell voltage on battery; the charger cuts the cell',
              'off at 3.0 V. With no battery board D1 feeds VSYS from VCHG (about 4.3-4.45 V); with one, SYS sits higher and D1 idles.',
              'VCHG is kept at 4.68 V so D1 cannot lift SYS into the charger\'s SYS over-voltage trip (104-106 % of 4.5 V).',
              'U2 RT9080: VSYS -> +3V3, 2 uA, 600 mA. +3V3 holds 3.3 V down to a cell of about 3.4 V, then follows the cell. Firmware',
              'cut-off at 3.2 V: read VDD with VREFINT (no extra pin) and sleep when it falls below 3.2 V. U3 (MCP1700, not fitted) is the',
              'backup on its own footprint: fit U3 instead of U2. 5 V-adapter build (USB only): U1, L1, D2, C1-C6, C10, R1-R4 and the DC IN',
              'parts can be left unfitted; the module then does not power the stack bus.')
    return b.finish()


# ====================================================================== USB-C
def usb_c(D):
    b = Block(D, "usb_c", "USB-C - 5 V power input only, no PD, no data (PWR-9)")
    j = b.add(USBC, "J1", 30.48, 45.72)
    j.field_at = {"Value": (-12.7, -26.67, "left")}
    vb = b.P(j, "A4")
    xv = vb[0] + 24 * G
    f = b.add_at(FB600, "FB1", "1", (vb[0] + 14 * G, vb[1]), rot=90)
    b.w(vb, b.P(f, "1"))
    b.w(b.P(f, "2"), (xv, vb[1]))
    b.lab("VBUS_USB", (xv, vb[1]), "r")
    b.shunt(C("10u", "0805"), "C2", (vb[0] + 20 * G, vb[1]))
    b.pin_lab(j, "A5", "CC1", 2)
    b.pin_lab(j, "B5", "CC2", 6)
    for i, (net, ref) in enumerate((("CC1", "R1"), ("CC2", "R2"))):
        pull(b, net, ref, 96.52 + i * 6 * G, 76.2, val="5.1k", rail=None, note="Rd: sink, plain 5 V" if not i else "")
    for p in ("A6", "A7", "B6", "B7", "A8", "B8"):
        b.nc(j, p)
    b.gnd(b.P(j, "A1"))
    sh = b.stub(j, "SH", 1)
    n = b.w(sh, (sh[0], sh[1] + 2 * G))
    b.shunt(C("4.7n"), "C1", n)
    b.shunt(R("1M"), "R4", b.w(n, (n[0] - 4 * G, n[1])))
    b.explain('HOW IT WORKS',
              'J1 USB-C: 5.1 k on CC1/CC2 asks the charger for plain 5 V (no PD). VBUS -> FB1 -> VBUS_USB -> D3 (power input) -> VCHG,',
              'the charge node: the BQ25185 on the battery board and, without one, the LDO. The STM32WLE5 has no USB, so D+ / D- are not',
              'connected and the ESD array is dropped (owner, 2026-12-05: no 5 V parts). ESD on VBUS goes into C2 and the input capacitors. The shield goes to ground through 1 M // 4.7 nF.',
              'USB-C is power only (owner, 2026-12-08). Firmware updates go over LoRaWAN (FUOTA) or RS-485; SWD on J2 during development.')
    return b.finish()


# ====================================================================== battery socket
def battery(D):
    b = Block(D, "battery", "Battery-board socket (02_Specifications 3) and I2C accessory port (display)")
    j = b.add(BATSOCK, "J1", 30.48, 25.4)
    b.lab("VCHG", b.stub(j, "1", 2), "u")
    b.lab("VSYS", b.stub(j, "2", 2), "u")
    b.rail("GND", b.stub(j, "3", 2), "l")
    b.rail("GND", b.stub(j, "4", 2), "r")
    for pin, net, dx in (("5", "I2C_SDA", -G), ("6", "I2C_SCL", G)):
        p = b.P(j, pin)
        b.lab(net, b.w(p, (p[0] + dx, p[1]), (p[0] + dx, p[1] + 4 * G)), "d")
    for p in ("7", "8"):
        b.nc(j, p)
    q = conn_fields(b, b.add(I2CPORT, "J2", 96.52, 25.4))
    p1, p2 = b.P(q, "1"), b.P(q, "2")
    b.gnd(b.w(p1, (p1[0] - 2 * G, p1[1]), (p1[0] - 2 * G, p1[1] - 2 * G)), "u")
    b.rail("+3V3", b.w(p2, (p2[0] - 5 * G, p2[1]), (p2[0] - 5 * G, p1[1] - 3 * G)), "u")
    b.pin_lab(q, "3", "I2C_SDA", 2)
    b.pin_lab(q, "4", "I2C_SCL", 2)
    for i, (net, ref, note) in enumerate((("I2C_SDA", "R1", "I2C pull-up (one pair for the bus)"), ("I2C_SCL", "R2", ""))):
        pull(b, net, ref, 53.34 + i * 5 * G, 30.48, val="4.7k", note=note)
    for i in range(1, 5):
        h = b.add(S("Mechanical:MountingHole_Pad", "M3", "MountingHole:MountingHole_3.2mm_M3_Pad_Via",
                    notes="battery-board standoff (item 64)", in_bom=False), "H%d" % i, 10.16 + i * 10.16, 50.8)
        b.gnd(b.P(h, "1"))
    b.explain('HOW IT WORKS', 'The optional battery board plugs onto J1 (4 M3 standoffs). Pin 1 = VCHG (4.68 V, present only on external power) into',
              'the BQ25185 power-path charger (DPPM, 4 uA from the cell, cut-off 3.0 V) on the battery board; no booster (owner, 2026-12-05).',
              'Pin 2 = VSYS: the charger\'s SYS output (4.5 V on external power, the cell voltage on battery) into the 3.3 V LDO (power block).',
              'I2C on J1 pins 5 / 6 is free for the battery board (the BQ25185 has none). J2 brings the bus out for a small I2C display (accessory):',
              'Qwiic / STEMMA QT pin order (GND, 3V3, SDA, SCL), JST SH 1.0 mm. R1 / R2 are the only pull-ups on the bus.',
              'BAT_INT_N and BAT_DET_N (J1 pins 7 / 8) are not connected - no free pin. The cell is watched through VDD (power block).')
    return b.finish()


# ====================================================================== NOR flash
def nor_flash(D):
    b = Block(D, "nor_flash", "16 MB SPI NOR - OTA image (LoRaWAN FUOTA) and data log, own pins")
    u = b.add(NOR, "U1", 40.64, 30.48)
    for num, net in (("1", "NOR_CS"), ("6", "NOR_SCK"), ("5", "NOR_MOSI"), ("2", "NOR_MISO"), ("3", "NOR_WP"),
                     ("7", "NOR_HOLD")):
        b.pin_lab(u, num, net, 2)
    b.pin_rail(u, "8", "+3V3")
    b.gnd(b.P(u, "4"))
    b.decap(C("100n"), "C1", 60.96, 25.4)
    for i, (net, ref, note) in enumerate((("NOR_CS", "R1", "deselected while the MCU is in reset"),
                                          ("NOR_WP", "R2", "write-protect inactive"), ("NOR_HOLD", "R3", "HOLD inactive"))):
        pull(b, net, ref, 20.32 + i * 7 * G, 60.96, note=note)
    b.explain('HOW IT WORKS', 'W25Q128 on SPI1 (single-bit SPI): MCUboot update slot for firmware updates over LoRaWAN (FUOTA) or RS-485, and the LittleFS data log.',
              'Pull-ups keep the chip deselected and WP/HOLD inactive. Firmware puts it in deep power-down (about 1 uA) between uses.',
              '', mcu("NOR_CS", "NOR_SCK", "NOR_MISO", "NOR_MOSI"))
    return b.finish()


# ====================================================================== field RS-485
def rs485_field(D):
    b = Block(D, "rs485", "Field RS-485 (protocol set by configuration) - THVD1420, PTCs, TVS, switchable termination")
    u = b.add(THVD, "U1", 45.72, 30.48)
    b.pin_lab(u, "RO", "RS485_RX", 2)
    b.pin_lab(u, "~{RE}", "RS485_RE", 2)
    b.pin_lab(u, "DE", "RS485_DE", 2)
    b.pin_lab(u, "DI", "RS485_TX", 2)
    b.pin_rail(u, "VCC", "+3V3")
    b.gnd(b.P(u, "GND"))
    b.decap(C("100n"), "C1", 25.4, 10.16)
    b.pin_lab(u, "A", "485_A", 2)
    b.pin_lab(u, "B", "485_B", 2)
    # bus side: PTCs at the terminal, TVS and termination behind them, so a 24 V miswire trips the PTCs before anything burns
    for net, ref, out, y, gap in (("485_A", "F1", "RS485_A", 20.32, G), ("485_B", "F2", "RS485_B", 25.4, 5 * G)):
        b.lab(net, (86.36, y), "l")
        _, e = b.series(PTC50, ref, (86.36, y), gap=gap)
        b.lab(out, b.w(e, (86.36 + 11 * G, y)), "r")
    pull(b, "RS485_DE", "R1", 20.32, 58.42, rail=None, note="driver off in reset; also holds BOOT0 low (boot from flash)")
    pull(b, "RS485_RE", "R4", 33.02, 58.42, val="100k", note="receiver off in reset (PB12 floats until firmware sets it)")
    t = conn_fields(b, b.add_at(TERM(3, "A B GND", "1727023", "item 44"), "J1", "1", (154.94, 22.86)))
    b.pin_lab(t, "1", "RS485_A", 2)
    b.pin_lab(t, "2", "RS485_B", 2)
    b.gnd(b.stub(t, "3", 2))
    tv = b.add(SM712, "D1", 88.9, 50.8)
    b.pin_lab(tv, "1", "485_A", 1)
    b.pin_lab(tv, "2", "485_B", 1)
    b.gnd(b.P(tv, "3"))
    # termination DIP: pole 1 field, pole 2 stack bus
    sw = b.add(DIP2, "SW1", 129.54, 60.96)
    p4, p3 = b.P(sw, "4"), b.P(sw, "3")
    r2 = b.add_at(RSURGE_56, "R2", "2", (p4[0] + 2 * G, p4[1] - G))
    b.w(p4, (p4[0] + 2 * G, p4[1]), b.P(r2, "2"))
    r5 = b.add_at(RSURGE_56, "R5", "2", b.P(r2, "1"))
    b.lab("485_B", b.w(b.P(r5, "1"), (b.P(r5, "1")[0], b.P(r5, "1")[1] - G)), "u")
    r3 = b.add_at(R("120", "0603", notes="stack-bus termination"), "R3", "1", (p3[0] + 6 * G, p3[1] + 2 * G))
    b.w(p3, (p3[0] + 6 * G, p3[1]), b.P(r3, "1"))
    b.lab("SB_B", b.w(b.P(r3, "2"), (b.P(r3, "2")[0], b.P(r3, "2")[1] + G)), "d")
    b.lab("485_A", b.w(b.P(sw, "1"), (b.P(sw, "1")[0] - G, b.P(sw, "1")[1])), "l")
    b.lab("SB_A", b.w(b.P(sw, "2"), (b.P(sw, "2")[0] - G, b.P(sw, "2")[1])), "l")
    b.explain('HOW IT WORKS', 'Half-duplex RS-485 to field devices on USART1, protocol set by configuration (PRD FB-5). DE is a GPIO on PH3 (BOOT0 pad), switched by firmware;',
              'R1 keeps it low (driver off) in reset and keeps BOOT0 low. ~RE on PB12 (R4 holds it off in reset). As a bus master, firmware turns the',
              'receiver on only while it waits for a reply; DE low + ~RE high = shutdown, under 1 uA instead of about 0.7 mA (LORA-4).',
              'Protocols that have to listen all the time (Modbus slave, BACnet MS/TP) keep the receiver on and shorten battery life.',
              'F1/F2 (60 V PTCs) sit at the terminal, D1 (SM712, -7/+12 V) and the termination behind them: a 24 V miswire trips the PTCs before',
              'anything burns. SW1 pole 1 switches the 120 R field termination (R2 + R5, pulse-proof);',
              'pole 2 switches the stack-bus termination (SB_A/SB_B). No bias resistors: the THVD1420 receiver is failsafe. Not isolated.',
              '', mcu("RS485_TX", "RS485_RX", "RS485_DE", "RS485_RE"))
    return b.finish()


# ====================================================================== stack bus
def stack_bus(D):
    b = Block(D, "stack_bus", "Stack bus - 2 x Micro-Fit 3.0, non-isolated RS-485 (02_Specifications 1)")
    u = b.add(THVD, "U1", 45.72, 30.48)
    b.pin_lab(u, "RO", "SB_RX", 2)
    b.pin_lab(u, "~{RE}", "SB_RE", 2)
    b.pin_lab(u, "DE", "SB_DE", 2)
    b.pin_lab(u, "DI", "SB_TX", 2)
    b.pin_lab(u, "A", "SB_A", 2)
    b.pin_lab(u, "B", "SB_B", 2)
    b.pin_rail(u, "VCC", "+3V3")
    b.gnd(b.P(u, "GND"))
    b.decap(C("100n"), "C1", 25.4, 10.16)
    pull(b, "SB_DE", "R1", 20.32, 58.42, rail=None, note="driver off in reset")
    pull(b, "SB_RE", "R2", 33.02, 58.42, val="100k", note="receiver off in reset (PA0 floats until firmware sets it)")
    tv = b.add(SM712, "D1", 81.28, 53.34)
    b.pin_lab(tv, "1", "SB_A", 1)
    b.pin_lab(tv, "2", "SB_B", 1)
    b.gnd(b.P(tv, "3"))
    for i, ref in enumerate(("J1", "J2")):
        j = conn_fields(b, b.add(MICROFIT, ref, 116.84 + i * 40.64, 30.48))
        b.rail("BUS_V", b.stub(j, "1", 2), "u")
        g2 = b.stub(j, "2", 7)
        b.gnd(b.w(g2, (g2[0], g2[1] + 4 * G)))
        b.pin_lab(j, "3", "SB_A", 2)
        b.pin_lab(j, "4", "SB_B", 2)
    b.explain('HOW IT WORKS', 'Non-isolated RS-485 between modules at 115,200 baud, USART2 with hardware DE.',
              '~RE on PA0 (R2 holds it off in reset): listening in a stack, shut down (under 1 uA) when the node runs on its own (LORA-4).',
              'J1 and J2 pass BUS_V, GND, A, B straight through, so modules stack in any order. D1 clamps surges on the bus pair.',
              'Termination: pole 2 of the DIP switch in the field RS-485 block.',
              'Only modules connect here, never field devices (owner, 2026-12-28). Token passing, encrypted (02_Specifications 1.4, 1.5).', '', mcu("SB_TX", "SB_RX", "SB_DE", "SB_RE"))
    return b.finish()


# ====================================================================== digital inputs
def di_row(b, k, x, y):
    n = 10 * k
    ya = y - G
    b.lab("DI%d_IN" % k, (x, ya), "l")
    r_ = R("3.9k", "1206", mpn="RC1206FR-073K9L", notes="item 26; 2 in series")
    _, n1 = b.series(r_, "R%d" % (n + 1), (x, ya), gap=G)
    _, n2 = b.series(r_, "R%d" % (n + 2), n1, gap=G)
    u = b.add(OPTO, "U%d" % (n + 1), n2[0] + 17 * G, y)
    pa, pk, pc, pe = b.P(u, "1"), b.P(u, "2"), b.P(u, "4"), b.P(u, "3")
    b.w(n2, pa)
    yb = ya + 3 * G
    u.field_at = {"Value": (-7.62, 6.35, "left top")}
    xr = pa[0] - 5 * G
    r3 = b.add_at(R("2.2k", notes="OFF threshold - value to confirm"), "R%d" % (n + 3), "1", (xr, ya))
    d = b.add_at(D4148, "D%d" % (n + 1), "K", (xr - 6 * G, ya), rot=270)
    b.w(pk, (pk[0] - G, pk[1]), (pk[0] - G, yb), b.P(r3, "2"), b.P(d, "A"))
    b.lab("DI_COM", b.w(b.P(d, "A"), (b.P(d, "A")[0], yb + G)), "d")
    b.gnd(b.w(pe, (pe[0], pe[1] + G)))
    node = b.w(pc, (pc[0] + 2 * G, pc[1]))
    b.pullup(R("220k", notes="input ON reads low; 15 uA while ON (10 k drew 330 uA, LORA-4)"), "R%d" % (n + 4), node)
    b.shunt(C("1n"), "C%d" % (n + 1), (node[0] + 2 * G, node[1]))
    b.lab("DI%d" % k, b.w(node, (node[0] + 5 * G, node[1])), "r")


def digital_inputs(D):
    b = Block(D, "digital_inputs", "Digital inputs DI1-DI4 - 24 V, opto-isolated, direct to the radio module")
    t = conn_fields(b, b.add(TERM(5, "DI1-DI4 COM", "1727049", "item 47"), "J1", 20.32, 40.64))
    for i in range(1, 5):
        b.pin_lab(t, str(i), "DI%d_IN" % i, 2)
    b.pin_lab(t, "5", "DI_COM", 2)
    for k in range(1, 5):
        col, row = (k - 1) // 2, (k - 1) % 2
        di_row(b, k, 45.72 + col * 109.22, 25.4 + row * 30.48)
    b.explain('HOW IT WORKS (one channel)', '24 V input: two 3.9 k (1206) in series limit the current to about 3 mA; the optocoupler isolates it from the module.',
              'The 2.2 k across the opto LED sets the OFF threshold; the 1N4148W takes the current if the input is wired in reverse.',
              'Output: open collector, 220 k pull-up to 3V3 and 1 nF filter (0.22 ms) - input ON reads low. Each input is its own EXTI line (wake-up).',
              'The 220 k pull-up draws 15 uA from the 3V3 rail while an input is ON (10 k drew 330 uA); good for pulses up to about 200 Hz.',
              'No LEDs (owner, 2026-12-03: they leak power).', '', mcu("DI1", "DI2", "DI3", "DI4"))
    return b.finish()


# ====================================================================== analog inputs
def ai_row(b, k, x, y):
    """Input -> PTC -> TVS -> 0-10 V divider to node T, or (both jumpers closed) 4-20 mA through the 25 mA limiter
    and the 100 R shunt, read at T. Ends at label AIk (the ADC pin)."""
    n = 20 * k
    b.lab("AI%d_IN" % k, (x, y), "l")
    _, ap = b.series(PTC50, "F%d" % (n + 1), (x, y), gap=G)
    b.shunt(SMF12, "D%d" % (n + 1), (ap[0] + 2 * G, y), top="A2", bot="A1", rot=90)
    x0 = ap[0] + 5 * G                                   # node N
    b.w(ap, (x0, y))
    r1 = b.add_at(R01("31.6k", notes="item 32; 10 V -> 2.40 V"), "R%d" % (n + 1), "1", (x0 + 2 * G, y), rot=90)
    b.w((x0, y), b.P(r1, "1"))
    xt = x0 + 8 * G                                      # node T
    b.w(b.P(r1, "2"), (xt, y))
    b.shunt(R01("10k", notes="item 32"), "R%d" % (n + 2), (xt, y))
    # 4-20 mA column under N
    j2 = b.add_at(SJ, "JP%d" % (n + 2), "A", (x0, y + 2 * G), rot=270)
    b.w((x0, y), b.P(j2, "A"))
    q1 = b.add_at(BCX56, "Q%d" % (n + 1), "C", (x0, y + 7 * G))
    b.w(b.P(j2, "B"), b.P(q1, "C"))
    rb = b.add_at(R("4.7k", notes="base bias of Q1"), "R%d" % (n + 3), "2", b.P(q1, "B"))
    rb.field_at = {"Reference": (-2.54, -1.27, "right"), "Value": (-2.54, 1.27, "right")}
    b.w(b.P(rb, "1"), (x0, b.P(rb, "1")[1]))
    rs = b.add_at(R("24", notes="limit about 0.6 V / 24 R = 25 mA"), "R%d" % (n + 4), "1", (x0, y + 14 * G))
    b.w(b.P(q1, "E"), b.P(rs, "1"))
    m = b.P(rs, "2")                                     # node M
    q2 = b.add_at(BC847, "Q%d" % (n + 2), "B", (x0 - G, y + 14 * G), mirror="y")
    b.w(b.P(q2, "B"), b.P(rs, "1"))
    b.w(b.P(q2, "C"), (b.P(q2, "C")[0], b.P(q1, "B")[1]), b.P(q1, "B"))
    b.w(b.P(q2, "E"), (b.P(q2, "E")[0], m[1]), m)
    sh = b.add_at(SHUNT, "R%d" % (n + 5), "1", (x0, m[1] + 2 * G))
    b.w(m, b.P(sh, "1"))
    b.gnd(b.P(sh, "2"))
    j1 = b.add_at(SJ, "JP%d" % (n + 1), "A", (x0 + 3 * G, m[1]))
    b.w(m, b.P(j1, "A"))
    xj = xt + 2 * G
    b.w(b.P(j1, "B"), (xj, m[1]), (xj, y))
    # filter, clamp, out
    b.shunt(C("10n"), "C%d" % (n + 1), (xt + 5 * G, y))
    xn = xt + 10 * G
    cl = b.add_at(BAT54S, "D%d" % (n + 2), "COM", (xn, y + 8 * G), rot=90)
    b.w((xn, y), b.P(cl, "COM"))
    b.rail("+3V3", b.P(cl, "K"), "u")
    b.gnd(b.P(cl, "A"))
    end = (xn + 3 * G, y)
    b.w((xt, y), end)
    b.lab("AI%d" % k, end, "r")


def analog_inputs(D):
    b = Block(D, "analog_inputs", "Analog inputs AI1-AI2 - 0-10 V or 4-20 mA by solder jumpers, straight to the ADC")
    t = conn_fields(b, b.add(TERM(3, "AI1 AI2 GND", "1727023", "item 45"), "J1", 15.24, 30.48))
    b.pin_lab(t, "1", "AI1_IN", 2)
    b.pin_lab(t, "2", "AI2_IN", 2)
    b.gnd(b.stub(t, "3", 2))
    for k in range(1, 3):
        yk = 20.32 + (k - 1) * 66.04
        ai_row(b, k, 40.64, yk)
    b.explain('HOW IT WORKS (one channel)',
              '0-10 V (both solder jumpers open): 31.6 k / 10 k scale 10 V to 2.40 V at node T.',
              '4-20 mA (close both jumpers): the loop current flows through the BCX56 and the 100 R shunt; the BC847 turns it down above 25 mA',
              '(0.6 V across 24 R), so a 24 V mis-wiring cannot burn the shunt. T reads I x (100 R // 10 k) = 99 R x I: 20 mA -> 1.98 V.',
              'The 60 V PTC, the SMF12CA TVS and the BAT54S clamp protect the input. No op-amp (owner, 2026-12-05, LORA-4: -20 uA):',
              'the ADC reads T directly; the 10 nF at T holds the sample (source 7.6 k on 0-10 V, 99 R on 4-20 mA).',
              'ADC full scale = 3V3 (VREF+ inside the module); 0-10 V uses 0-2.4 V, leaving room for 12 V over-range.',
              '', mcu("AI1", "AI2"))
    return b.finish()


# ====================================================================== digital outputs
def do_outputs(D):
    b = Block(D, "do_outputs", "Digital outputs DO1-DO4 - TPS4H160B high-side (40 V, current limit), 24 V field supply")
    ux, uy = 71.12, 50.8
    u = b.add(TPS274, "U1", ux, uy)
    u.field_at = {"Value": (0, 2.54, None), "Reference": (-17.78, -15.24, "left bottom")}
    rows = [("3", "DO1", "R1"), ("4", "DO2", "R2"), ("5", "DO3", "R3"), ("6", "DO4", "R4"),
            ("7", "GND", None), ("8", "GND", None), ("14", "GND", None)]
    starts = b.fanout([b.P(u, r[0]) for r in rows], "l", pitch=3 * G, anchor="bottom")
    xc = min(s[0] for s in starts) - G
    for (pin, net, ref), st in zip(rows, starts):
        st = b.w(st, (xc, st[1]))
        if net == "GND":
            b.gnd(b.w(st, (st[0] - 4 * G, st[1])), "l")
            continue
        nt = "diagnostics on (see note)" if net == "+3V3" else ("TI: 10 k series in every MCU line" if ref == "R1" else "")
        _, e = b.series(R("10k", notes=nt), ref, st, gap=G, d="l", a="2", b="1")
        e = b.w(e, (e[0] - 2 * G, e[1]))
        if net == "+3V3":
            b.rail("+3V3", e, "l")
        else:
            b.lab(net, e, "l")
    for i in range(4):
        pull(b, "DO%d" % (i + 1), "R%d" % (30 + i), 7.62 + i * 6 * G, 101.6, val="10k" if i == 2 else "100k", rail=None,
             note="10 k: PA13 has its pull-up on at reset - keeps DO3 off" if i == 2 else "output off while the MCU is in reset")
    for k, (src, dst) in enumerate((("SWDIO_DO3", "DO3"), ("SWCLK_DO4", "DO4"))):
        r = b.add(R("0", mpn="RC0603JR-070RL", notes="production only: leave out on development boards (SWD in use)"),
                  "R%d" % (40 + k), 7.62 + (4 + k) * 6 * G, 101.6)
        b.lab(src, b.w(b.P(r, "1"), (b.P(r, "1")[0], b.P(r, "1")[1] - G)), "u")
        b.lab(dst, b.w(b.P(r, "2"), (b.P(r, "2")[0], b.P(r, "2")[1] + G)), "d")
    b.nc(u, "9")
    cs = b.P(u, "10")
    n1 = b.w(cs, (cs[0] - 6 * G, cs[1]))
    r10 = b.shunt(R("1k", notes="current sense not read - keeps CS defined"), "R10", n1)
    r10.field_at = {"Reference": (-2.54, -1.27, "right"), "Value": (-2.54, 1.27, "right")}
    r8 = b.shunt(R("10k", notes="THER low = auto-retry after thermal shutdown"), "R8", b.P(u, "13"))
    r8.field_at = {"Reference": (-2.54, -1.27, "right"), "Value": (-2.54, 1.27, "right")}
    b.shunt(R("1k", notes="I_LIM = 2000 V / R_CL = 2.0 A per channel"), "R9", b.P(u, "11"), drop=2 * G)
    gp = [b.P(u, p) for p in ("1", "12", "29")]
    yb = gp[0][1] + G
    for p in gp:
        b.w(p, (p[0], yb))
    b.w((gp[0][0], yb), (gp[-1][0], yb))
    b.gnd((gp[-1][0], yb))
    for p in ("2", "19", "24"):
        b.nc(u, p)
    vs = [b.P(u, p) for p in ("20", "21", "22", "23")]
    top = vs[0][1] - G
    for p in vs:
        b.w(p, (p[0], top))
    b.w((vs[0][0], top), (vs[-1][0], top))
    b.rail("VS_DO", (vs[0][0], top), "u")
    b.decap(C("100n", mpn="GRM155R71H104KE14D", mfr="Murata", notes="50 V: on the field 24 V (VS_DO)"), "C3", ux + 40 * G, uy - 12 * G, rail="VS_DO")
    pairs = [("28", "27"), ("26", "25"), ("18", "17"), ("16", "15")]
    lane_y = [None, uy + 4 * G, uy + 10 * G, uy + 16 * G]
    xj = b.P(u, "28")[0] + G
    x_fan = [None, xj + 5 * G, xj + 3 * G, xj + G]
    for k, (pa, pb) in enumerate(pairs):
        p1, p2 = b.P(u, pa), b.P(u, pb)
        b.w(p1, (xj, p1[1]), (xj, p2[1]), p2)
        if k == 0:
            start, ly = (xj, p1[1]), p1[1]
        else:
            ly = lane_y[k]
            b.w((xj, p1[1]), (x_fan[k], p1[1]), (x_fan[k], ly))
            start = (x_fan[k], ly)
        x0 = xj + 8 * G
        end = (x0 + 12 * G, ly)
        b.w(start, end)
        b.shunt(TVS33, "D%d" % (10 + k + 1), (x0, ly), top="K", bot="A", rot=270)
        b.shunt(C("22n", notes="50 V"), "C%d" % (10 + k + 1), (x0 + 5 * G, ly))
        b.lab("DO%d_OUT" % (k + 1), end, "r")
    t = conn_fields(b, b.add(TERM(6, "DO1-DO4 24V 0V", "1727052", "item 46"), "J1", ux + 56 * G, uy))
    for i in range(1, 5):
        b.pin_lab(t, str(i), "DO%d_OUT" % i, 2)
    b.rail("VS_DO", b.stub(t, "5", 2), "l")
    b.gnd(b.stub(t, "6", 2))
    fx = ux + 40 * G
    b.rail("VS_DO", (fx, uy + 26 * G), "u")
    b.w((fx, uy + 26 * G), (fx + 10 * G, uy + 26 * G))
    b.shunt(TVS33, "D1", (fx + 2 * G, uy + 26 * G), top="K", bot="A", rot=270)
    b.shunt(C("4.7u", "1210", notes="item 55; 50 V"), "C1", (fx + 7 * G, uy + 26 * G))
    b.flag((fx + 10 * G, uy + 26 * G), "u")
    b.explain('HOW IT WORKS',
              'The field 24 V comes in on J1 pin 5 (0 V on pin 6 = module ground) and feeds VS of U1 only; D1 and C1 clamp and hold it.',
              'U1 switches it to four loads (current limit 2.0 A per channel, R9). IN1-IN4 come straight from the radio module through 10 k;',
              'pull-downs keep the outputs off in reset and the MCU IWDG resets a hang (no external watchdog). Each output: TVS + 22 nF.',
              'DO3 / DO4 come from the SWD pads PA13 / PA14 through R40 / R41 (0 R): fitted on production boards only; on development',
              'boards SWD is in use, the links stay open and DO3 / DO4 stay off (owner, 2026-12-08). R32 is 10 k because PA13 pulls up at reset.',
              'DIAG_EN, SEL, SEH tied low: diagnostics off, standby < 0.5 uA (TPS4H160-Q1 datasheet). Current limit and thermal shutdown',
              '(auto-retry, R8) still protect every channel. FAULT and CS are not read (no free pin). No LEDs. 4-40 V, 48 V for < 400 ms.',
              'OPEN: no reverse-polarity protection on the field 24 V input (not in the draft BOM).', '',
              mcu("DO1", "DO2", "SWDIO_DO3", "SWCLK_DO4"))
    return b.finish()


# ====================================================================== page
blocks = [radio(D), power_input(D), power_rails(D), usb_c(D), battery(D), nor_flash(D), rs485_field(D), stack_bus(D),
          digital_inputs(D), analog_inputs(D), do_outputs(D)]
OUT = os.path.join(REPO, "lora")
os.makedirs(OUT, exist_ok=True)
page, _ = make_page(D, "lora", "LoRa module - remote IO node on the RAK3172-T (one board)", blocks, 100)
refs, dup = D.write(OUT, page)
for f in glob.glob(os.path.join(OUT, "*.kicad_sch")):
    if os.path.basename(f) != "lora.kicad_sch":
        os.remove(f)
print("page (mm): %dx%d" % (page.page_w, page.page_h))
print("references:", len([r for r in refs if not r.startswith("#")]))
bad = {r: v for r, v in dup.items() if len({(p, u) for (_, p, u) in v}) != len(v)}
if bad:
    print("DUPLICATE REFERENCES:", sorted(bad)[:30])
