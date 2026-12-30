"""Part specs (symbol, value, footprint, fields) for the LoRa module, following the draft BOM (bom/draft-bom.csv, removed 2026-12-08, in git history; item numbers in Notes)."""

FPR = {"0402": "Resistor_SMD:R_0402_1005Metric", "0603": "Resistor_SMD:R_0603_1608Metric",
       "1206": "Resistor_SMD:R_1206_3216Metric"}
FPC = {"0402": "Capacitor_SMD:C_0402_1005Metric", "0603": "Capacitor_SMD:C_0603_1608Metric",
       "0805": "Capacitor_SMD:C_0805_2012Metric", "1210": "Capacitor_SMD:C_1210_3225Metric",
       "CP6x7": "Capacitor_SMD:CP_Elec_6.3x7.7"}
SOT23 = "Package_TO_SOT_SMD:SOT-23"


def S(lib, val, fp, mpn="", mfr="", alt="", notes="", dnp=False, in_bom=True):
    return {"lib": lib, "val": val, "fp": fp, "dnp": dnp, "in_bom": in_bom,
            "f": {"MPN": mpn, "Manufacturer": mfr, "MPN_Alt": alt, "Notes": notes}}


def rcode(val):
    """Yageo value code: the multiplier letter replaces the decimal point (4.7k -> 4K7, 10k -> 10K, 100 -> 100R)."""
    v = val.upper()
    if v[-1] not in "KM":
        return v.replace(".", "R") if "." in v else v + "R"
    return v[:-1].replace(".", v[-1]) if "." in v else v


def R(val, size="0603", mpn=None, mfr="Yageo", notes="", dnp=False):
    if mpn is None:
        code = rcode(val)
        mpn = {"0402": "RC0402FR-07%sL", "0603": "RC0603FR-07%sL", "1206": "RC1206FR-07%sL"}[size] % code
    return S("Device:R", val, FPR[size], mpn, mfr, notes=notes, dnp=dnp)


def R01(val, notes=""):
    """0.1 % 25 ppm thin film, 0603 (BOM item 32)."""
    return R(val, mpn="RT0603BRD07%sL" % rcode(val), notes=notes)


def C(val, size="0402", mpn=None, mfr=None, notes="", dnp=False):
    lib = "Device:C_Polarized" if size.startswith("CP") else "Device:C"
    d = {("100n", "0402"): ("GRM155R71C104KA88D", "Murata"), ("1u", "0603"): ("CC0603KRX7R8BB105", "Yageo"),
         ("4.7u", "0805"): ("CL21B475KOFNNNE", "Samsung"), ("10u", "0805"): ("CL21B106KOQNNNE", "Samsung"),
         ("4.7u", "1210"): ("C3225X7R1H475K250AB", "TDK"), ("47u", "CP6x7"): ("EEE-FK1H470P", "Panasonic"),
         ("10n", "0402"): ("GRM155R71H103KA88D", "Murata"), ("1n", "0402"): ("GRM155R71H102KA01D", "Murata"),
         ("22n", "0402"): ("GRM155R71H223KA12D", "Murata"), ("4.7n", "0402"): ("GRM155R71H472KA01D", "Murata")}
    if mpn is None:
        mpn, mfr = d.get((val, size), ("", ""))
    sp = S(lib, val, FPC[size], mpn, mfr or "", notes=notes, dnp=dnp)
    return sp


RAK = S("RF_Module:RAK3172-xx-8-SM-xI", "RAK3172-T-8-SM-NI", "RF_Module:RAK3172", "RAK3172-T-8-SM-NI", "RAKwireless",
        alt="RAK3172-8-SM-NI (no TCXO, -20 to 85 C)",
        notes="item 1; India 8XX band (IN865), TCXO +/-2.5 ppm, RF on pad 12 (-NI); footprint: extend the pads for hand soldering")
NOR = S("Memory_Flash:W25Q128JVS", "W25Q128JVSIQ", "Package_SO:SOIC-8_5.3x5.3mm_P1.27mm", "W25Q128JVSIQ", "Winbond",
        notes="item 8")
THVD = S("Interface_UART:THVD1420D", "THVD1420DR", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "THVD1420DR",
         "Texas Instruments", alt="ST ST3485EBDR", notes="item 21")
SM712 = S("Diode:SM712_SOT23", "SM712", SOT23, "SM712.TCT", "Semtech", notes="item 22; -7 V / +12 V RS-485 TVS")
RSURGE_56 = S("Device:R", "56", FPR["1206"], "ERJ-P08F56R0V", "Panasonic", "Vishay CRCW120656R0FKEAHP (pulse-proof, drop-in)",
              notes="half of the 120 R termination, 0.66 W pulse-proof: stands 24 V until the PTCs trip")
PTC50 = S("Device:Polyfuse", "50mA", "Fuse:Fuse_1206_3216Metric", "MF-NSMF005/60X-2", "Bourns",
          notes="item 23; 60 V, 50 mA hold - footprint to check (1206)")
PTC750 = S("Device:Polyfuse", "0.75A", "Fuse:Fuse_1812_4532Metric", "MF-MSMF075/33X-2", "Bourns", notes="item 12")
DIP2 = S("Switch:SW_DIP_x02", "TERM", "Button_Switch_SMD:SW_DIP_SPSTx02_Slide_6.7x6.64mm_W8.61mm_P2.54mm_LowProfile",
         "219-2MST", "CTS", notes="item 24; pole 1 field termination, pole 2 stack-bus termination; footprint to check")
OPTO = S("Isolator:LTV-817S", "LTV-217-C-G", "Package_SO:SOP-4_3.8x4.1mm_P2.54mm", "LTV-217-C-G", "Lite-On",
         notes="item 25; symbol LTV-817S (same pinout); footprint to check against LTV-217")
D4148 = S("Device:D", "1N4148W", "Diode_SMD:D_SOD-123", "1N4148W-7-F", "Diodes Inc", notes="item 27")
OPAMP = S("Amplifier_Operational:LM358", "TLV9042IDR", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "TLV9042IDR",
          "Texas Instruments", alt="ST TSV622IDT (TBC)", notes="item 28; symbol LM358 (standard dual pinout)")
SHUNT = R("100", "1206", mpn="RT1206BRD07100RL", notes="item 31; 4-20 mA shunt, 0.1 %")
SMF12 = S("Device:D_TVS", "SMF12CA", "Diode_SMD:D_SOD-123F", "SMF12CA", "Littelfuse", notes="item 33")
BAT54S = S("Diode:BAT54S", "BAT54S", SOT23, "BAT54S,215", "Nexperia", notes="item 34")
BCX56 = S("Transistor_BJT:BCX56", "BCX56-16", "Package_TO_SOT_SMD:SOT-89-3", "BCX56-16,115", "Nexperia",
          notes="item 35; pass element of the 25 mA limiter")
BC847 = S("Transistor_BJT:BC847", "BC847B", SOT23, "BC847B,215", "Nexperia", notes="item 36; limiter sense")
TPS274 = S("UC:TPS4H160B", "TPS4H160BQPWPRQ1", "Package_SO:HTSSOP-28-1EP_4.4x9.7mm_P0.65mm_EP2.85x5.4mm_ThermalVias",
           "TPS4H160BQPWPRQ1", "Texas Instruments", alt="TI TPS274160BRLHR (same functions, WQFN, not pin-compatible)",
           notes="item 37; quad 40 V 160 mOhm, adjustable current limit, current sense (version B); TI thermal pad 2.94 x 5.62 mm - footprint EP to check")
TVS33 = S("Device:D_Zener", "SMBJ33A", "Diode_SMD:D_SMB", "SMBJ33A", "Littelfuse", notes="items 9 / 38")
PFET = S("Transistor_FET:ZXMP4A16G", "DMP6023LE-13", "Package_TO_SOT_SMD:SOT-223-3_TabPin2", "DMP6023LE-13",
         "Diodes Inc", notes="item 10; reverse-polarity P-FET; symbol ZXMP4A16G (same G-D-S pinout)")
ZENER12 = S("Device:D_Zener", "BZT52C12", "Diode_SMD:D_SOD-123", "BZT52C12-7-F", "Diodes Inc", notes="item 11; gate clamp")
SCHOTTKY = S("Device:D_Schottky", "B360A", "Diode_SMD:D_SMA", "B360A-13-F", "Diodes Inc", alt="ST STPS2L60A",
             notes="item 13")
BUCK = S("Regulator_Switching:LMR51430", "LMR51420YDDCR", "Package_TO_SOT_SMD:TSOT-23-6", "LMR51420YDDCR",
         "Texas Instruments", notes="item 14; symbol LMR51430 (same SOT-23-6 pinout); PFM at light load; VFB 0.6 V")
L47 = S("Device:L", "4.7uH", "Inductor_SMD:L_Wuerth_MAPI-4030", "74438357047", "Wurth Elektronik",
        notes="item 15; footprint to check against 74438357047")
LDO = S("UC:TPS7A25xxDRV", "TPS7A2533DRVR", "Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm", "TPS7A2533DRVR",
        "Texas Instruments", notes="item 16; 2 uA Iq; WSON-6 2 x 2 mm - hard to hand-solder")
USBC = S("Connector:USB_C_Receptacle_USB2.0_16P", "USB-C", "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal",
         "USB4105-GF-A", "GCT", notes="item 19")
USBLC6 = S("Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6", "USBLC6-2SC6",
           "STMicroelectronics", notes="item 20")
FB600 = S("Device:FerriteBead", "600R@100MHz", "Inductor_SMD:L_0402_1005Metric", "BLM15AG601SN1D", "Murata",
          notes="item 57")
SMA = S("Connector:Conn_Coaxial", "SMA", "Connector_Coaxial:SMA_Amphenol_901-143_Horizontal", "KH-SMA-K513-G",
        "Kinghelm", notes="item 42; right-angle THT through the housing wall; footprint to check against the Kinghelm drawing")
MICROFIT = S("Connector_Generic:Conn_01x04", "STACK BUS",
             "Connector_Molex:Molex_Micro-Fit_3.0_43650-0400_1x04_P3.00mm_Horizontal", "43650-0400", "Molex",
             notes="item 40; pin 1 BUS_V, 2 GND, 3 A, 4 B (02_Specifications 1.2)")
BATSOCK = S("Connector_Generic:Conn_02x04_Odd_Even", "BATTERY", "Connector_PinSocket_2.54mm:PinSocket_2x04_P2.54mm_Vertical",
            "A2541HWV-2x4P", "CJT (Changjiang Connectors)", alt="Samtec SSW-104-01-G-D",
            notes="item 41; pin map per 02_Specifications 3.2")
I2CPORT = S("Connector_Generic:Conn_01x04", "I2C PORT", "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal",
            "SM04B-SRSS-TB(LF)(SN)", "JST", alt="any SH 1.0 mm 4-pin right-angle (LCSC clones)",
            notes="item 82; I2C accessory port, Qwiic / STEMMA QT order: 1 GND, 2 3V3, 3 SDA, 4 SCL (02_Specifications 3.4)")
TAG = S("Connector:Conn_ARM_SWD_TagConnect_TC2030-NL", "SWD", "Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical",
        notes="pads only (Tag-Connect TC2030-NL cable), no part fitted", in_bom=False)
SJ = S("Jumper:SolderJumper_2_Open", "4-20mA", "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm",
       notes="open = 0-10 V, closed = 4-20 mA", in_bom=False)
TB = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1-%d-3.81_1x%02d_P3.81mm_Horizontal"


def TERM_ALT(n):
    """Backups for the Phoenix MKDS 1/n-3.81 fixed terminal (owner, 2026-12-08): same 3.81 mm pitch, through hole."""
    return ("DEGSON DG381S-3.81-%02dP-14-00A(H); Wurth WR-TBL 2213 691221320%03d (TBC: check Wurth catalogue for the "
            "horizontal fixed variant)" % (n, n))


def TERM(n, val, mpn, notes=""):
    return S("Connector:Screw_Terminal_01x%02d" % n, val, TB % (n, n), mpn, "Phoenix Contact", alt=TERM_ALT(n), notes=notes)
