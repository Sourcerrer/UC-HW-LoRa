# LoRa module — two chip-down alternatives

Draft 0.1, 2026-12-25. Status: **proposal for the owner, nothing decided.**

Owner requests (2026-12-25):
- "update the architecture diagram for the lorawan alternative design now with nrf54l as well as stm32wle ic … give the full architecture comparison and specs in the lorawan docs folder"
- "for the nrf version add the nordic wifi module on the board. this will get us a module with ble wifi and lora on the single board with at least 4 in 4 outs, rs485"
- "for nrf give me comparison in price between 2.4 and 5 ghz options. wifi 6 is a must. the nrf board has to be the most efficient one" / "that is the real power of the nrf board"
- "long battery life. reliable performance and range. no compromise on security"
- For all modules: "all outputs must be protected" / "short circuit protection must" / "sufficient protection on the inputs" / "no compromise on the device safety, performance delivered in the best value for money" / isolated RS-485 / isolated CAN, with the isolated CAN cost on its own BOM line.

Block diagrams: [alt-a-stm32wle5-block.svg](alt-a-stm32wle5-block.svg) · [alt-b-nrf54l-wifi-lora-block.svg](alt-b-nrf54l-wifi-lora-block.svg)

Rules used:
- All prices are INR at 100 units.
- LCSC prices are converted at USD 1 = INR 93.9 (the rate in R04 / R34) and multiplied by 1.3 (`docs/arch/CLAUDE.md`, until real 100-unit quotes exist).
- **ESTIMATE** = no distributor price seen. **TBC** = check against the datasheet at schematic capture.
- Price after profit = (BOM × 1.5 + royalty 200) × 1.3, the PRD §4.16 build-up.

---

## 1. The answer in short

| | Baseline (today) | (A) STM32WLE5 chip-down | (B) nRF54L15 + Wi-Fi 6 + LoRa, one board |
|---|---|---|---|
| What it is | RAK3172-T module (STM32WLE5CC inside) | Same chip, soldered by us, with TCXO, RF switch and matching | nRF54L15 (MCU + BLE 6) + nRF7001 (Wi-Fi 6) + SX1262 (LoRa) |
| Radios | LoRa | LoRa | LoRa + Wi-Fi 6 + BLE 6 |
| Radio chips | 1 module | 1 IC | **3 ICs: 1 processor + 2 radio companions** |
| IO | 4 DI, 2 AI, 4 DO, RS-485 | same; RS-485 isolated | same; RS-485 isolated; one I²C IO expander (§6.4) |
| Radio + MCU block | 501 | 723 (+222) | 1,582 (+1,081) |
| Owner protection + isolation rules (§5) | not applied | +179 | +179 |
| **Module BOM** | **1,895** | **2,296** | **3,155**; with nRF7002 (5 GHz): 3,245 |
| Price after profit | 3,955 | 4,737 | 6,412 (nRF7002: 6,588) |
| One-off RF certification work | none (module has WPC ETA) | own RF layout + ETA test ≈ INR 1.5–3 lakh (ESTIMATE) | three radios ≈ INR 3–5 lakh (ESTIMATE) |
| Battery sleep floor (board) | ≈ 10 µA | ≈ 9 µA | ≈ 14 µA (three radios asleep) |

Headlines:
1. **(A) no longer saves money.** At the owner's RAK3172-T price of INR 500, the chip-down radio block costs about INR 222 more. The bare STM32WLE5CCU6 alone is USD 3.98 at LCSC (INR 486 in BOM terms). D-31 lever (1) ("−555") was priced against the old LCSC module price of ≈ 856. Add the one-off RF and WPC work, and (A) only pays at volume, with an ST quote near USD 2.5.
2. **(B) is a new kind of module, not a cheaper LoRa.** Its radio block costs about INR 1,081 more than the RAK3172-T. But it does the work of the Wi-Fi + BLE module and the LoRa module together. Those cost 1,959 + 1,895 = **3,854** today; (B) costs **3,155**, ≈ 700 less. It needs one housing, one power stage and one battery board. Against the new low-cost Wi-Fi + BLE design (1,285), the two-module set is 3,180, about the same as (B).
3. **(B) runs far longer on a battery than the ESP32-C6.** With Wi-Fi 6 target wake time (TWT), the nRF board stays connected to Wi-Fi at about 55 µA average. The ESP32-C6 board needs about 0.3–1 mA for the same job. That is **5–15 times longer battery life** (§8).
4. **Pins are the tight spot on (B).** Three radios use most of the nRF54L15's 31 GPIO. The 4 DI + 2 AI + 4 DO + isolated RS-485 fit only with one small IO expander (TI TCA6416A, +INR 67). Without it, (B) still meets the owner's floor of 4 DI + 4 DO + RS-485, but it loses the 2 AI and some of the power saving (§6.4). **CAN fits on neither (A) nor (B):** neither chip has a CAN controller, and no pins are left for an SPI one. Its cost is shown on its own line (§5.2).

---

## 2. Baseline — what both alternatives must match

From PRD LORA-1 to LORA-8, D-31, D-48 to D-51 and the schematic `lora/lora.kicad_sch` (2026-12-08):

- **Radio:** IN865 band (865–867 MHz), +22 dBm, external whip on a board SMA, 50 Ω coplanar trace with a π-match.
- **IO:** 4 DI 24 V (LTV-217 optocouplers, 2 × 3.9 k 1206 series resistors, reverse diode), 2 AI 0–10 V / 4–20 mA (range set by solder jumper; TVS, PTC, clamps, 25 mA limiter), 4 DO 24 V high-side (TPS4H160B: current limit and thermal shutdown per channel), field RS-485 (THVD1420, non-isolated).
- **System:** stack bus (2 × Micro-Fit, THVD1420), battery socket (VCHG / VSYS to the BQ25185 battery board), I²C accessory port (JST SH), USB-C 5 V, 16 MB SPI NOR (OTA slot + LittleFS log).
- **Power:** DC IN 5–32 V → Schottky → BUS_V → LMR51420 buck → VCHG 4.68 V → battery board → VSYS → RT9080 → 3V3. No 5 V loads.
- **Firmware:** our own Zephyr image, LoRaWAN 1.0.4 Class A, FUOTA, relay role (LORA-8, TS011).
- **Pins:** the RAK3172 carries 24 signals on 20 pads. SWD is shared with DO3 / DO4, and BOOT0 drives RS485_DE. No pin is spare.

Today's module BOM: board 1,369 + module items (PCB, antenna, housing, jumper, fixings, labels, packing) ≈ 526 = **1,895** (architecture C.36).

The module repo's `bom-src/lora-full-bom.csv` has since moved to board 1,369 + module items 416 = 1,785, because the antenna line dropped from 247 to 100. The architecture still shows 1,895. All deltas below are against the radio block (501), so they hold either way.

---

## 3. Alternative (A) — STM32WLE5CCU6 chip-down

### 3.1 Idea

Use the same chip as inside the RAK3172, soldered by us. Firmware stays almost the same: same SoC, same Zephyr radio driver, same pins. We take on the RF design, RF test and certification.

### 3.2 Block diagram (ASCII)

```
           ┌──────────────── LoRa module, alternative (A) ────────────────┐
 DC IN ──► │ PTC─TVS─Schottky─► BUS_V ─► LMR51420 ─► VCHG 4.68 V ──┐       │
 USB-C ──► │ Schottky ─────────────────────────────► VCHG          │       │
           │                                       battery socket ◄┘       │
           │                         VSYS ◄── BQ25185 (battery board)      │
           │                         VSYS ─► RT9080 ─► 3V3                 │
           │                                                              │
           │   ┌─────────────────────────────┐   PB0  ┌──────────┐        │
           │   │ STM32WLE5CCU6  UFQFPN48 7×7 │──VDD──►│ TCXO 32M │        │
           │   │ Cortex-M4 48 MHz · 256 KB   │◄─clk───│ ±2 ppm   │        │
           │   │ SubGHz radio (SX126x core)  │        └──────────┘        │
           │   │                             │ RFO_HP ─► match + LPF ─┐   │
           │   │  PC14/15 ── 32.768 kHz      │ RFI_P/N ◄─ balun ──────┤   │
           │   │  SMPS ── 15 µH              │ PB8 ─► PE4259 SPDT ◄───┘   │
           │   └──┬──────┬──────┬──────┬─────┘           │                │
           │      │SPI1  │UART1 │UART2 │GPIO / ADC       π-match ─► SMA ──┼──► 868 MHz whip
           │   NOR 16MB  │      │      │                                  │
           │     CA-IS2092W  THVD1420  4 DI opto+TVS · 2 AI · 4 DO TPS4H160B│
           │   isolated 485  stack bus  (PC13 gates the isolated supply)   │
           └──────────────────────────────────────────────────────────────┘
```

### 3.3 Radio block BOM (replaces the RAK3172-T line, 501)

| # | Part | Price basis | BOM INR |
|---|---|---|---|
| A1 | ST STM32WLE5CCU6, UFQFPN48 | LCSC C2888218, USD 3.98 at 100, 2,484 in stock (2026-12-25) | 486 |
| A2 | TCXO 32 MHz, 2016, clipped sine: YXC OW2EL89CENUXFMYLC-32M (stability TBC). Fallback ECS-TXO-20CSMV4 ±0.5 ppm, ≈ INR 178 | LCSC C22434888, USD 0.61 | 74 |
| A3 | 32.768 kHz crystal (Abracon ABS07 class) + 2 caps | ESTIMATE | 10 |
| A4 | RF switch pSemi PE4259-63, SC-70-6 (ST's BGS12SN6 is obsolete, R34) | LCSC C470892, USD 0.70, 45,794 in stock | 85 |
| A5 | TX match + harmonic low-pass + RX balun, ≈ 18 C0G / wire-wound parts. Or the ST IPD BALFHB-WL-03D3 (2-layer); its datasheet table lists it for 22 dBm / 915 MHz, so the 868 MHz fit is TBC | ESTIMATE | 45 |
| A6 | SMPS 15 µH (TDK MLZ2012), 600 Ω bead, ≈ 12 decoupling caps | ESTIMATE | 20 |
| A7 | π-match 0 Ω + DC-ground shunt inductor at the SMA (ESD) | ESTIMATE | 3 |
| | **Radio block** | | **723** |
| | vs RAK3172-T block (owner price 500 + π-match 1) | | **+222** |

Without the ×1.3 factor (LCSC landed price only) the block is ≈ 557, still above 501. (A) breaks even with the RAK3172-T only if ST quotes the chip at ≈ USD 2.5 (INR ≈ 235). That is the owner's INR 250 target from D-13.

**Module BOM (A): 1,895 + 222 + 179 (protection and isolation, §5) = 2,296** → 4,737 after profit.

One-off cost (not in the BOM): RF layout and tuning, conducted and radiated RF tests at an accredited lab, WPC ETA (self-declaration with a test report). ≈ **INR 1.5–3 lakh, ESTIMATE**. At 100 units that adds INR 1,500–3,000 per module before profit (PRD §4.16: NRE ÷ volume).

### 3.4 Pin map proposal (A)

The UFQFPN48 has 29 GPIO (datasheet DS13105 Rev 12, Figure 10): PA0–PA15, PB2–PB8, PB12, PB0-VDD_TCXO, PC13–PC15, PH3-BOOT0.

The RAK3172 brings out pins of the same chip, so **(A) keeps today's net names pin for pin**. The firmware board file barely changes.

| STM32 pin | Net (same as today) | | STM32 pin | Net |
|---|---|---|---|---|
| PA2 / PA3 | SB_TX / SB_RX (USART2) | | PA4–PA7 | NOR_CS / SCK / MISO / MOSI (SPI1) |
| PA1 / PA0 | SB_DE / SB_RE | | PA8 / PA9 / PB2 / PB5 | DI1 / DI2 / DI3 / DI4 |
| PB6 / PB7 | RS485_TX / RS485_RX (USART1), now to the CA-IS2092W | | PA10 / PA15 | DO1 / DO2 |
| PH3-BOOT0 | RS485_DE (10 k pull-down: boots from flash) | | PA13 / PA14 | SWDIO / SWCLK, shared with DO3 / DO4 (as today) |
| PB12 | RS485_RE | | PB3 / PB4 | AI1 / AI2 (ADC) |
| PA11 / PA12 | I2C_SDA / I2C_SCL | | NRST | reset |
| **PB0** | **VDD_TCXO (new, chip-down only)** | | **PC14 / PC15** | **32.768 kHz crystal (new)** |
| **PB8** | **RF switch control (new; the RAK3172 uses PB8 / PC13 inside it, TBC from its Zephyr board file)** | | **PC13** | **RS485_ISO_EN: gates the isolated transceiver's supply (new)** |

All 29 pins are used. The DO fault line still has no pin (as today).

### 3.5 What (A) gains and loses

- **Gains:**
  - possibly lower cost at volume, with an ST quote;
  - one supplier fewer (no RAKwireless);
  - free choice of TCXO grade.
- **Loses:**
  - pre-certification and the module's WPC ETA (ETA-SD-20240707058);
  - a proven RF layout and RAK's tested TX harmonics;
  - easy hand-soldering: the UFQFPN48 (0.5 mm pitch, exposed pad) needs hot air or a CM.
- **Risks:**
  - the TCXO and RF passives have long lead times (R34: 25–30 weeks for some TCXOs);
  - harmonic and spurious tests at +22 dBm need RF test gear we don't have;
  - a second RF spin is likely.

---

## 4. Alternative (B) — one board with BLE 6, Wi-Fi 6 and LoRa

### 4.1 Idea

- The nRF54L15 runs our Zephyr firmware and gives BLE 6, for commissioning from a phone.
- A Nordic Wi-Fi 6 companion chip (nRF7001, or nRF7002 for 5 GHz) gives Wi-Fi. A Semtech SX1262 gives LoRa. The nRF54L15 drives both companions over SPI.
- The board keeps the LoRa module's IO, stack bus, battery socket, I²C port and power scheme.

**Consequence, stated up front (never add parts silently):**
- This is a **three-chip radio design** (one processor + two radio companion chips) plus one IO expander.
- That is **3 extra ICs** against today's single RAK3172 module: the nRF7001, the SX1262 and the TCA6416A (the nRF54L15 replaces the module).
- It also adds a TCXO, 2 crystals, 2 RF switches, a second antenna and a 4-layer PCB.
- The radio block costs **≈ INR 1,081** more than the LoRa module's. The module BOM is **≈ 700 less** than buying the Wi-Fi + BLE module and the LoRa module together.

### 4.2 Why these chips

| Function | Chosen | Why | Not chosen |
|---|---|---|---|
| MCU + BLE | **nRF54L15**: Cortex-M33 128 MHz + RISC-V core, 1.5 MB RRAM, 256 KB RAM, BLE 6, QFN48 6 × 6 | The Wi-Fi host stack (WPA supplicant, IP, TLS) needs ≈ 150–200 KB RAM and ≈ 600–800 KB of code. Only the L15 has the room | nRF54L10 (192 KB RAM, tight for Wi-Fi); nRF54L05 (96 KB, too small); nRF54LM20A (2 MB / 512 KB, QFN52 with 32 GPIO): only one pin more, new and not stocked, so it is the upgrade path |
| Wi-Fi 6 | **nRF7001** (2.4 GHz, Wi-Fi 6 with TWT and OFDMA) as standard; **nRF7002** (2.4 + 5 GHz) as the option | Nordic calls the nRF7001 a drop-in, single-band alternative to the nRF7002 (same QFN48 footprint; pinout TBC) | nRF7000 (scan only; ruled out by the owner) |
| LoRa | **Semtech SX1262** (QFN24 4 × 4, +22 dBm, 150–960 MHz) | Zephyr's reference LoRa radio; LoRa Basics Modem (TS011 relay) is built around it | LLCC68 (USD 1.28 instead of 1.89, but no SF12 at 125 kHz, so LoRaWAN DR0 is lost); LR1121 (adds 2.4 GHz LoRa we don't need) |
| IO expander | **TI TCA6416A**: 16-bit I²C, 1.65–5.5 V, standby ≈ 1 µA (TBC); TSSOP-24 for hand soldering, WQFN-24 for the CM | Frees 8 MCU pins for the three radios | 74HC165 / 595 (they need more pins); a larger MCU (none in QFN) |

### 4.3 Block diagram (ASCII)

```
          ┌──────────── Combined BLE + Wi-Fi 6 + LoRa board, alternative (B) ─────────────┐
DC IN ──► │ PTC─TVS─Schottky─► BUS_V ─► LMR51420 ─► VCHG 4.68 V ─► battery socket          │
USB-C ──► │ Schottky ─► VCHG               VSYS ◄─ BQ25185 (battery board) ─► RT9080 ─► 3V3 │
          │                                                                               │
          │  32 MHz xtal ┐  ┌───────────────────────────────┐  SPIM00 + IRQ + BUCKEN       │
          │  32.768 kHz ─┼─►│ nRF54L15  QFN48 6×6           │◄────────────────►┌─────────┐ │
          │              │  │ M33 128 MHz · 1.5 MB · 256 KB │  COEX REQ/ST/GNT │ nRF7001 │ │
          │              │  │ BLE 6 radio ─┐                │◄────────────────►│ Wi-Fi 6 │ │
          │              │  │ TrustZone·KMU│CRACEN·tamper   │                  │ 40 MHz  │ │
          │              │  └──┬───┬───┬───┼───┬──────┬────┘                  └────┬────┘ │
          │                    │   │   │   │   │      │ 2.4 GHz BLE                │ Wi-Fi│
          │                    │   │   │   │   │      └──────► SPDT ◄──────────────┘      │
          │                    │   │   │   │   │               └─► U.FL ─► SMA ──────────┼──► 2.4 GHz whip
          │      SPI + BUSY/DIO1   │   │   │   I²C ─► TCA6416A ─► 4 DI · 4 DO EN · /RE ×2  │
          │     ┌──────────────┐   │   │   │          SX NRESET · ISO_EN · BAT_INT/DET    │
          │     │ SX1262 LoRa  │◄──┘   │   │   I²C ─► battery board · I²C port (JST SH)  │
          │     │ TCXO via DIO3│ NOR 16 MB (same SPI bus, own CS)                       │
          │     └──────┬───────┘       │   │                                          │
          │      PE4259 (DIO2) ─► LPF ─► π-match ─► SMA ──────────────────────────────┼──► 868 MHz whip
          │                        UART  UART                                          │
          │                  CA-IS2092W THVD1420   2 AI (SAADC) · TPS4H160B 4 DO · DI TVS │
          │               isolated 485  stack bus                                       │
          └───────────────────────────────────────────────────────────────────────────────┘
```

### 4.4 Radio and MCU block BOM (replaces the RAK3172-T line, 501)

| # | Part | Price basis | BOM INR |
|---|---|---|---|
| B1 | Nordic nRF54L15-QFAA-R, QFN48 | LCSC C42458750, USD 3.22 at 100, **0 in stock** (a search snapshot showed ≈ 6,400 at Mouser) | 394 |
| B2 | 32 MHz crystal (HFXO) + 32.768 kHz crystal (internal load caps) | ESTIMATE | 25 |
| B3 | nRF54L15 DC/DC inductor, decoupling, 2.4 GHz match | ESTIMATE | 25 |
| B4 | **Nordic nRF7001-QFAA-R7** (2.4 GHz Wi-Fi 6) | LCSC C20010662, USD 3.13, 996 in stock | 382 |
| B5 | 40 MHz crystal for the nRF7001 | ESTIMATE | 20 |
| B6 | nRF7001 buck inductor, ≈ 20 decoupling caps, 2.4 GHz match | ESTIMATE | 35 |
| B7 | SPDT switch so BLE and Wi-Fi share one 2.4 GHz antenna | ESTIMATE | 25 |
| B8 | Semtech SX1262IMLTRT, QFN24 | LCSC C191341, USD 1.89, 28,343 in stock | 230 |
| B9 | TCXO 32 MHz (as A2), powered from DIO3 | LCSC C22434888 | 74 |
| B10 | RF switch PE4259, driven by DIO2 | LCSC C470892 | 85 |
| B11 | SX1262 match + harmonic low-pass, DC-DC inductor, decoupling | ESTIMATE | 50 |
| B12 | IO expander TI TCA6416A | LCSC C182336 (WQFN), USD 0.55; the TSSOP TCA6416APWR is similar (TBC) | 67 |
| B13 | Second antenna path for the metal housing (D-37): U.FL + pigtail + SMA bulkhead + 2.4 GHz whip. The Wi-Fi + BLE spec has the same line at +80–150 | ESTIMATE | 120 |
| B14 | PCB 4-layer instead of 2-layer (Nordic's nRF70 reference layouts are 4-layer) | ESTIMATE | +50 |
| | **Radio + MCU block** | | **1,582** |
| | vs RAK3172-T block | | **+1,081** |

**Module BOM (B, nRF7001): 1,895 + 1,081 + 179 (protection and isolation, §5) = 3,155** → 6,412 after profit.

Everything else stays: power stage, NOR, stack bus, 4 DI, 2 AI, 4 DO, terminals, housing (one more SMA hole), labels.

### 4.5 2.4 GHz (nRF7001) vs 5 GHz (nRF7002) — both Wi-Fi 6

| | nRF7001 (2.4 GHz) | nRF7002 (2.4 + 5 GHz) |
|---|---|---|
| Chip at LCSC, 100 pcs | USD 3.13 (C20010662, 996 in stock) → **382** | USD 3.30 (-R, C5702018, 0 in stock) → **402**. Also: -R7 USD 2.77 (0 in stock); DigiKey US USD 2.59 (514 in stock, search snapshot) |
| 5 GHz match + diplexer | — | +40 (ESTIMATE) |
| Antenna | 2.4 GHz whip | dual-band whip: +30 (ESTIMATE) |
| **Board BOM** | **3,155** | **3,245 (+90)** |
| Price after profit | 6,412 | 6,588 (+176) |
| Wi-Fi 6 features | TWT, OFDMA, WPA3 | same |
| TWT average current (1-minute wake, datasheet) | 29.5 µA | 28.9 µA at 5 GHz (29.5 µA at 2.4 GHz) |
| TX power, typical maximum | higher at 2.4 GHz | 5 GHz ≈ 4–6 dB lower, plus 2 dB more back-off below VBAT 3.1 V |
| Range | reference | at 5 GHz ≈ half (≈ 7 dB more free-space loss, more loss through walls) |
| What 5 GHz buys | — | a clear channel where 2.4 GHz is crowded; works with 5 GHz-only APs |

**Proposal:** fit the nRF7001 as standard. Keep the nRF7002 as a same-footprint assembly option (+90 BOM) for sites that need 5 GHz. For a low-rate IO node, 2.4 GHz gives more range for the same energy.

### 4.6 Pre-certified module route for (B), for comparison

No pre-certified module combines the nRF54L15 and the nRF7002 today. Nordic offers a v0.6 "nRF54L15 + nRF7002 compact reference design", and a combined module is only announced as "future". Single-function modules exist:

| Function | Module | Price seen (qty 1) | BOM INR (×1.3) | vs chip-down |
|---|---|---|---|---|
| nRF54L15 | Raytac AN54LQ-15 | ≈ EUR 3.65 (DigiKey EU) | ≈ 482 | +38 (replaces B1–B3) |
| nRF7002 Wi-Fi 6 | Raytac AN7002Q (-P PCB antenna, -U U.FL) | USD 6.30 (DigiKey US) | ≈ 769 | +272 (replaces B4–B6) |
| SX1262 LoRa | Ebyte E22-900M22S (Chinese vendor, WPC unknown) | ≈ USD 5.67 at 10 (LCSC C411293) | ≈ 692 | +253 (replaces B8–B11) |

The module route adds ≈ **INR 560** to the BOM. It saves RF design time, but the WPC ETA status of these modules in India is not known (TBC).

**Proposal:** chip-down for (B), with the first prototype on Nordic dev kits (nRF54L15 DK + nRF7002 EBII + an SX1262 shield) before the PCB.

### 4.7 What (B) adds and loses

- **Adds:**
  - BLE 6 commissioning from a phone, so no RS-485 laptop is needed (this closes the "no BLE on the LoRa module" note in D-53);
  - a Wi-Fi 6 uplink with TWT;
  - 1.5 MB RRAM + 256 KB RAM (the STM32WLE5 has 256 KB / 64 KB);
  - the strongest on-chip security of all options (§10);
  - one MCU controls all three radios, so it schedules them and they never clash (§9.3);
  - Zephyr is Nordic's own SDK;
  - TS011 relay through LoRa Basics Modem on the SX1262.
- **Loses:**
  - three radio chips instead of one module;
  - our own RF certification for LoRa, Wi-Fi and BLE;
  - 0.4 mm-pitch QFNs, hard to hand-solder, so prototypes go to a CM;
  - no spare MCU pins and no CAN (the Wi-Fi + BLE module has isolated CAN, 2 relays and more IO).
- **Supply:** LCSC shows 0 stock today for the nRF54L15 and the nRF7002, 996 for the nRF7001 and 28k for the SX1262. Mouser and DigiKey show stock. Order through a Nordic franchise distributor in India (quote needed).

---

## 5. Protection and isolation (owner rules, 2026-12-25)

### 5.1 What changes on (A) and (B)

The same blocks as the low-cost Wi-Fi + BLE design, where they fit:

| Block | Today on the LoRa module | (A) and (B) | BOM delta |
|---|---|---|---|
| **Outputs (4 DO)** | TI TPS4H160B high-side: adjustable current limit, thermal shutdown with auto-retry, open-load / short diagnostics, inductive clamp; TVS on the field supply | **Kept.** It already meets "all outputs protected, short-circuit protection a must". The low-side ZXMS6004FF of the Wi-Fi design sinks current instead of sourcing it, and would change the LoRa's wiring | 0 |
| **Digital inputs (4 DI)** | 2 × 3.9 k 1206 series resistors, reverse diode across the opto LED | **Add one TVS per input** (SMAJ33CA class), as in the Wi-Fi design | +20 (4 × ≈ 5, ESTIMATE) |
| **Analog inputs (2 AI)** | TVS, PTC, BAT54S clamps, 25 mA limiter, 0.1 % shunt | Kept (already protected against 24 V miswiring) | 0 |
| **Field RS-485** | THVD1420, non-isolated, SM712 TVS, 2 PTCs | **Isolated: Chipanalog CA-IS2092W** (integrated isolated DC-DC), SM712 and PTCs kept on the bus side. Replaces the THVD1420 | +154 (LCSC C5121950, USD 1.67 → 204, minus 50) |
| Isolated-supply gate | — | P-FET load switch + 2 resistors on the CA-IS2092W supply, so it draws nothing when idle (§7.1) | +5 (ESTIMATE) |
| Stack bus | THVD1420, non-isolated | unchanged (02_Specifications §1: the stack bus is not isolated) | 0 |
| **Total** | | | **+179** |

The baseline LoRa module would also need these +179 if the owner applies the same rules to it.

### 5.2 Isolated CAN — separate line, not fitted

Neither the STM32WLE5 nor the nRF54L15 has a CAN controller. Isolated CAN would need:

| Part | BOM INR |
|---|---|
| SPI CAN controller (e.g. Microchip MCP2515, classic CAN; MCP2518FD for CAN-FD) | ≈ 120 (ESTIMATE) |
| Isolated CAN transceiver Chipanalog CA-IS2062A (LCSC C22438481, ≈ USD 1.0–1.2) | ≈ 134 |
| CAN TVS, 120 Ω termination jumper, 3-pole terminal | ≈ 40 (ESTIMATE) |
| **Isolated CAN option** | **≈ 294** |

It also needs 2 MCU pins (chip select and interrupt). (A) has none left; (B) has none left either (§6). **Not proposed for (A) or (B).** Customers who need CAN use the Wi-Fi + BLE module (ESP32-C6 has a built-in CAN controller).

---

## 6. Pin budgets

### 6.1 (A) STM32WLE5CCU6
29 GPIO in use:
- 25 as today;
- PB0 TCXO supply;
- PC14 / PC15 32.768 kHz crystal;
- PB8 RF switch;
- PC13 isolated RS-485 supply enable.

SWD stays shared with DO3 / DO4. **Fits, with no spare.**

### 6.2 (B) what the radios and IO need

| Group | Signals | Pins |
|---|---|---|
| nRF7001 host | SPI SCK / MOSI / MISO / CS (SPIM00), HOST_IRQ, BUCKEN. IOVDD tied to 3V3 (`iovdd-regulator`, TBC) | 6 |
| Wi-Fi / BLE coexistence (PTA) | COEX_REQ, COEX_STATUS0, COEX_GRANT (3-wire) | 3 |
| Shared 2.4 GHz antenna | SR RF switch control (`srrf-switch-gpios`) | 1 |
| SX1262 | SPI SCK / MOSI / MISO / NSS, BUSY, DIO1 (NRESET on the expander) | 6 |
| NOR flash | CS, on the SX1262 SPI bus | 1 |
| Low-frequency crystal | XL1 / XL2 | 2 |
| Field RS-485 (isolated) | TX, RX, DE (/RE and ISO_EN on the expander) | 3 |
| Stack bus | TX, RX, DE (/RE on the expander) | 3 |
| I²C | SDA, SCL (battery board, I²C port, expander) | 2 |
| Expander | /INT, /RESET | 2 |
| Analog inputs | AI1, AI2 (SAADC pins on port P1) | 2 |
| **Total** | | **31 of 31** |

- The nRF54L15 QFN48 has 31 GPIO on ports P0, P1 and P2 (exact split TBC). SWD and reset have their own pins, so they cost nothing.
- Serial peripherals: the nRF54L15 has 5 serial instances, and (B) uses all 5:
  - SERIAL00 (P2, high speed) → nRF7001 SPI;
  - SERIAL20 → field UART;
  - SERIAL21 → SX1262 + NOR SPI;
  - SERIAL22 → I²C;
  - SERIAL30 (P0) → stack-bus UART.

### 6.3 Expander map (TCA6416A)

| Port | Use | Note |
|---|---|---|
| P0.0–P0.3 | DI1–DI4 (inputs, /INT to the MCU) | Edges are seen through the interrupt plus one I²C read (≈ 100 µs). Fine for switches and alarms; pulse counting up to ≈ 100 Hz |
| P0.4–P0.7 | DO1–DO4 EN to the TPS4H160B | 100 k pull-downs keep the outputs off while the expander is in reset |
| P1.0 / P1.1 | field /RE, stack /RE | Set once on wake and on sleep; DE stays on a native pin for fast turnaround |
| P1.2 | SX1262 NRESET | |
| P1.3 | RS485_ISO_EN | Gates the CA-IS2092W supply |
| P1.4 / P1.5 | BAT_INT_N, BAT_DET_N | Today these have no pin, and firmware polls |
| P1.6 | DO fault (TPS4H160B FLT) | New; today it has no pin |
| P1.7 | spare | |

The expander's /RESET comes from an MCU pin with a pull-down. While the MCU is in reset, the expander is held in reset too, and every DO is off (fail-safe).

### 6.4 Does the IO fit?

| IO set | (B) with TCA6416A | (B) without expander |
|---|---|---|
| 4 DI + 4 DO + RS-485 (owner floor) | yes | yes, with three trade-offs: (1) no 32 kHz crystal (internal RC, ≈ +0.5–1 µA); (2) the nRF7001 shares one SPI bus with the SX1262 and the NOR (slower Wi-Fi, bus contention); (3) DE and /RE tied on both transceivers, and the isolated supply runs whenever the MCU is awake |
| + 2 AI | yes | no: no pins left |
| + isolated CAN | no (§5.2) | no |

**Proposal:** (B) with the TCA6416A. It is one small IC (+67), and it keeps the full LoRa IO and the lowest sleep current.

---

## 7. Rails and power budget

### 7.1 Rails (both alternatives keep D-51)

| Rail | Source | Loads (A) | Loads (B) | Peak |
|---|---|---|---|---|
| BUS_V | DC IN / stack | buck | buck | — |
| VCHG 4.68 V | LMR51420 (external power only) | battery-board charger | same | — |
| VSYS 3.0–4.5 V | BQ25185 SYS | RT9080 | RT9080 | — |
| 3V3 | RT9080, 600 mA, 2 µA Iq | STM32WL (120 mA TX at +22 dBm), NOR, transceivers | nRF54L15, nRF7001 (VBAT + IOVDD), SX1262 (118 mA TX), NOR, expander, transceivers | (A) ≈ 130 mA + RS-485 isolation; (B) ≈ 300 mA during Wi-Fi TX, ≈ 400 mA if LoRa TX overlapped (firmware keeps them apart) |
| 3V3_ISO (gated) | P-FET from 3V3 | CA-IS2092W | CA-IS2092W | ≈ 20–40 mA while the field RS-485 is in use (ESTIMATE; datasheet value TBC) |
| Field 24 V | separate terminal | TPS4H160B, AI loops | same | — |

Checks for (B):
- **nRF7001 supply:** VBAT 2.9–4.5 V, with TX back-off below 3.1 V (−1 dB at 2.4 GHz, −2 dB at 5 GHz). 3V3 is inside that range. Do not feed it from VSYS: VSYS can reach ≈ 4.5 V, the nRF70's absolute maximum.
- **RT9080 headroom:** 600 mA rating against ≈ 300–400 mA peak. Dissipation at VSYS 4.5 V and 300 mA is 0.36 W, but only in millisecond bursts. Add 47–100 µF of bulk capacitance next to the nRF7001.
- **Buck instead of the LDO for 3V3?** A nano-Iq buck (TI TPS62840, 60 nA Iq, 750 mA) would save ≈ 1.9 µA of sleep current and ≈ 10 % of TX energy from the cell. But LCSC lists it at USD 3.20 (≈ INR 390 in BOM terms), against ≈ INR 10–30 for the RT9080.
  - **Not worth it at that price. Keep the RT9080 (D-50).** Re-check if TI or DigiKey quote it near USD 1.
  - The LMR51420 rule (PWR-10) covers the input buck only. That buck runs only on external power, so its quiescent current does not drain the cell.
- **Low-Iq protection:** keep the Schottky on DC IN (zero quiescent current). The AP74700Q option (D-49) draws 80 µA, but only from DC IN, so it doesn't change battery life either. TVS and PTC sit on DC IN only.
- **IO at idle:**
  - DI: the optocouplers draw from the field side. The 220 k pull-up draws ≈ 15 µA only while an input is ON. The new TVS adds only leakage.
  - DO: the TPS4H160B runs from the field 24 V and is in standby with EN low.
  - AI: the dividers sit on the field side, and the ADC samples briefly.
  - RS-485: the isolated transceiver is gated off when not polling. The stack THVD1420 with DE low and /RE high draws < 1 µA.
  - NOR in deep power-down: ≈ 1 µA.
- **Isolated RS-485 on a battery:** left on, its DC-DC (≈ 20–40 mA, ESTIMATE) would empty an 18650 in days. So firmware switches it on only for a Modbus poll. Example: a 2-second poll every 15 minutes at 30 mA adds ≈ 67 µA on average. On external power it can stay on.

### 7.2 Current per state (from the cell, 3.7 V, typical; ESTIMATE where marked)

| State | Baseline / (A) | (B) | Source |
|---|---|---|---|
| Sleep floor, whole board | ≈ 10 µA: RAK3172 1.7 (or STM32WL Stop 2 ≈ 1), NOR 1, transceivers ≈ 1, BQ25185 4, RT9080 2 | ≈ 14 µA: nRF54L15 System ON idle 3.0, nRF7001 shutdown 1.7, SX1262 sleep 0.6, NOR 1, expander ≈ 1, transceivers ≈ 1, BQ25185 4, RT9080 2 | datasheets; D-51 |
| LoRa TX +22 dBm | 120 mA (STM32WL, DS13105) | 118 mA (SX1262) | datasheets |
| LoRa TX +14 dBm (India 25 mW tier) | 45.5 mA | ≈ 45 mA | datasheets |
| LoRa RX | ≈ 5 mA | ≈ 5 mA | datasheets |
| BLE advertising, 1 s, 0 dBm | — | ≈ 8 µA average (ESTIMATE) | — |
| Wi-Fi connected, TWT with 1-minute wake | — | 29.5 µA (nRF70 datasheet) + host ≈ 1 µA | Nordic PS |
| Wi-Fi TX at full power | — | ≈ 170–260 mA (DevZone quote of the PS; TBC) | Nordic |
| Wi-Fi RX | — | ≈ 60 mA (ESTIMATE) | — |
| Isolated RS-485 on | ≈ 20–40 mA (ESTIMATE) | same | — |

### 7.3 Typical duty cycles and battery life (18650, 3,000 mAh, 80 % usable = 2,400 mAh)

Assumptions:
- LoRa: one 20-byte uplink every 15 minutes. At SF10 / 125 kHz that is 0.45 s on air (own calculation, 33-byte PHY payload), ≈ 56 mAs per uplink with the RX windows → 62 µA average. At SF7 it is 0.07 s → 12 µA.
- Wi-Fi: one MQTT publish every 15 minutes on a kept TLS session ≈ 10 mAs → 11 µA.
- No Modbus polling on the battery profiles. Add ≈ 67 µA per 2-second poll every 15 minutes (§7.1).
- Li-ion self-discharge (≈ 2–3 % a month) caps any 18650 at about 2–3 years, whatever the load.

| Profile | Average | Battery life (calc.) | Realistic |
|---|---|---|---|
| (A) / baseline, LoRa SF10 every 15 min | 10 + 62 = 72 µA | 3.8 years | ≈ 2–3 years (self-discharge) |
| (A) / baseline, LoRa SF7 every 15 min | 22 µA | > 10 years | ≈ 2–3 years |
| (B) LoRa only, SF10 every 15 min | 14 + 62 = 76 µA | 3.6 years | ≈ 2–3 years |
| (B) Wi-Fi 6 only, TWT, publish every 15 min | 14 + 30 + 11 = 55 µA | 5 years | ≈ 2–3 years |
| (B) everything: Wi-Fi TWT + LoRa SF10 + BLE advertising | 14 + 30 + 11 + 62 + 8 = 125 µA | 2.2 years | ≈ 2 years |
| (B) everything + Modbus poll every 15 min | ≈ 190 µA | 1.4 years | ≈ 1.4 years |
| ESP32-C6 Wi-Fi + BLE module, Wi-Fi connected (light sleep, DTIM 3) | ≈ 0.8 mA (light-sleep floor 180 µA + ≈ 650 µA of beacon wake-ups, ESTIMATE) | ≈ 4 months | ≈ 4 months |
| ESP32-C6 module, same, with its isolated RS-485 + CAN DC-DCs left on | ≈ 40+ mA (ESTIMATE) | ≈ 2–3 days | — |

---

## 8. The efficiency case for (B)

Why the nRF board wins, part by part:

| Where | nRF board (B) | ESP32-C6 module | Factor |
|---|---|---|---|
| MCU asleep, RAM kept | 3.0 µA (nRF54L15 System ON idle) | 180 µA light sleep (35 µA with peripherals off); deep sleep (7 µA) drops the Wi-Fi link | ≈ 10–60× |
| Wi-Fi associated, idle | 29.5 µA average with TWT (1-minute wake) | ≈ 0.3–1 mA (light sleep + DTIM; with TWT it still sits on the 35–180 µA floor) | ≈ 10–30× |
| BLE TX at 0 dBm | ≈ 5 mA class (ESTIMATE) | 130 mA peak (datasheet table 5-8) | large |
| Wi-Fi TX at full power | ≈ 170–260 mA (TBC) | 252–354 mA (datasheet table 5-7) | ≈ 1.3× |
| Board idle | isolated RS-485 gated; DI / DO / AI draw nothing at idle | isolated RS-485 + CAN with integrated DC-DCs must be gated, or they dominate | — |
| Result, Wi-Fi node publishing every 15 min | ≈ 55 µA → years on one 18650 | ≈ 0.8 mA → months | **≈ 15×** |

Caveats:
- TWT needs a Wi-Fi 6 access point that supports it. On a Wi-Fi 4 or Wi-Fi 5 AP, the nRF70 falls back to legacy power save. That costs more (hundreds of µA, TBC), but is still well below the ESP32-C6.
- All numbers come from datasheets or estimates. Measure them on the first board with a power profiler.

---

## 9. Reliable performance and range

### 9.1 Link budgets (typical, TBC on the first boards)

**LoRa, 866 MHz** (same RF for baseline, (A) and (B)):
- TX +22 dBm; node antenna 2 dBi; gateway antenna 3 dBi; 1 dB cable and connector loss on each side.
- Gateway sensitivity (SX1302 class) at 125 kHz: SF7 −125, SF8 −128, SF9 −130.5, SF10 −133, SF11 −135.5, SF12 −138 dBm.

| SF | Max path loss | With 10 dB fade margin | Expected range (ESTIMATE) |
|---|---|---|---|
| SF7 | 150 dB | 140 dB | urban 1–2 km, open 5 km |
| SF10 | 158 dB | 148 dB | urban 2–5 km, open 10 km |
| SF12 | 163 dB | 153 dB | urban 3–7 km, open 15 km |

The India 25 mW / 1 % tier (no adaptive power control) is about 8 dB lower, which gives roughly 60 % of these distances. Even then, SF7–SF8 meets the owner's target of 3 km line of sight.

**Wi-Fi 2.4 GHz (nRF7001):**
- TX ≈ +18 dBm (Zephyr default caps: DSSS 18 dBm, MCS0 14 dBm; datasheet maximum TBC).
- Sensitivity ≈ −92 to −97 dBm (MCS0 / 1 Mbit/s, TBC). External 2 dBi antenna.
- Uplink path loss ≈ 110 dB → **indoor 30–60 m through walls, outdoor line of sight 200–300 m** (ESTIMATE).

**Wi-Fi 5 GHz (nRF7002):** TX ≈ 4–6 dB lower and ≈ 7 dB more path loss → **about half the 2.4 GHz range**.

**BLE (nRF54L15):**
- TX up to +8 dBm; sensitivity ≈ −96 dBm on 1M PHY, ≈ −104 dBm on Coded PHY S8 (TBC).
- The phone limits the link (≈ +5 dBm, ≈ −95 dBm) → **indoor 20–40 m, outdoor ≈ 100 m**. Coded PHY gives ≈ 2× that, with phones that support it.

All three are far above the owner's ESP32-C6 targets (Wi-Fi ≥ 5 m, BLE ≥ 20 m).

### 9.2 Antennas in the metal housing (D-37)

A metal housing blocks PCB and chip antennas, so every radio needs an external antenna:
- **868 MHz:** the existing board SMA + whip (no change).
- **2.4 GHz (Wi-Fi + BLE):** one external whip on a second SMA, via U.FL and a short pigtail. BLE and Wi-Fi share it through an SPDT switch that the coexistence logic controls (nRF70 `srrf-switch`). With the nRF7002: a dual-band whip and a diplexer.
- **Placement:**
  - put the two SMAs at opposite ends of the top wall, ≥ 10 cm apart if possible (≈ 20 dB isolation);
  - run the 868 MHz trace away from the 2.4 GHz section;
  - use ground-via fences, and a 4-layer stack-up with a solid ground plane.

### 9.3 Coexistence

- **Wi-Fi and BLE (same band):** Nordic's 3-wire PTA (REQ / STATUS0 / GRANT) between the nRF7001 and the nRF54L15 radio, handled in the nRF Connect SDK.
- **LoRa 866 MHz and 2.4 GHz:**
  - LoRa's 3rd harmonic (2,598 MHz) sits just above the 2.4 GHz band. The LoRa low-pass filter (> 40 dB) plus the antenna spacing keep it out of the Wi-Fi and BLE receivers.
  - 2.4 GHz TX hardly affects the SX1262 receiver, whose blocking far from its channel is high.
- **One host schedules all three radios.** The nRF54L15 never starts a LoRa TX during a Wi-Fi TWT service period, or the other way round. Two separate modules (ESP32-C6 + LoRa) can't coordinate like this.

### 9.4 Clocks

| Clock | (A) | (B) | Why |
|---|---|---|---|
| LoRa reference | TCXO 32 MHz ±2 ppm or better (PB0-VDD_TCXO) | TCXO 32 MHz, powered from SX1262 DIO3 | SF11 / SF12 and +22 dBm over −40…85 °C need a TCXO (ST AN5646) |
| MCU / BLE | — | 32 MHz crystal ±20 ppm (internal load caps) | BLE needs ±50 ppm |
| Wi-Fi | — | 40 MHz crystal (Nordic tolerance spec TBC, ±10 ppm class) | 802.11 needs ±20 ppm |
| Low-frequency | 32.768 kHz ±20 ppm | 32.768 kHz ±20 ppm | lowest sleep current; accurate RTC for LoRaWAN, TWT and the TS011 relay |

### 9.5 Brown-out and watchdog

- **nRF54L15 (B):**
  - a power-fail comparator warns before brown-out, so firmware stops RRAM and NOR writes;
  - brown-out reset;
  - a watchdog that keeps running in sleep;
  - a reset-reason register (it includes tamper).
  - The expander is held in reset with the MCU, so the DO go off.
- **nRF7001:** firmware stops Wi-Fi TX below a cell voltage of 3.2 V (the same cut-off as LORA-4).
- **SX1262:** works down to 1.8 V. A stuck radio is reset from the expander (NRESET).
- **STM32WLE5 (A and baseline):** programmable brown-out levels and an independent watchdog. DO3 / DO4 on the SWD pins have 10 k pull-ups at reset (as today).
- The owner removed the external watchdog from the LoRa module on 2026-12-03. Both alternatives rely on the on-chip watchdog.

---

## 10. Security

| Feature | nRF54L15 (B) | STM32WLE5 (A, baseline RAK3172) | ESP32-C6 (Wi-Fi + BLE module) |
|---|---|---|---|
| Isolation | Arm TrustZone (Cortex-M33), TF-M secure partitions | none (Cortex-M4, no TrustZone) | PMP / ESP-TEE |
| Crypto engine | CRACEN: AES, ECC (P-256, Ed25519), SHA-2/3, TRNG, with side-channel protection | AES-256, PKA, TRNG | AES, SHA, RSA, ECC, HMAC, digital signature |
| Key storage | KMU: keys in RRAM, pushed into CRACEN without the CPU seeing them | flash with RDP / PCROP | eFuse keys |
| Secure boot | immutable boot region + MCUboot / NSIB, anti-rollback | SBSFU (ST) or MCUboot, no hardware root-key store | Secure Boot v2 |
| Tamper | tamper controller: active shield, glitch detectors, CRACEN tamper reset | none | none |
| Debug lock | APPROTECT / SECUREAPPROTECT | RDP level 2 | eFuse JTAG disable |
| PSA Certified | Level 3 as Nordic's design target (no certificate found; TBC) | not found (TBC) | Level 2 (TBC) |

What the companion chips add or expose in (B):
- **nRF7001 / nRF7002:**
  - runs no application code, and supports WPA3-SAE;
  - the supplicant and the keys live on the nRF54L15;
  - its firmware patch is part of our signed host image, so MCUboot covers it;
  - the SPI bus is open to anyone with the board in hand, but it carries already-encrypted Wi-Fi frames and no long-term keys.
- **SX1262:** a radio only. LoRaWAN AES and the keys are on the host. Today Zephyr's LoRaMac-node keeps the keys in its own software crypto; moving them into the KMU / PSA crypto needs firmware work (TBC).
- **Secure element:** not needed for (B). The KMU, TF-M and tamper detection cover key storage. An NXP SE050 (D-16) stays possible on the I²C bus at no pin cost, if a customer asks for a certified secure element.

**OTA and key chain (B):**
- Signed images (ECDSA P-256 or Ed25519). The public-key hash and the anti-rollback counter sit in the KMU / RRAM.
- The MCUboot secondary slot is in the external NOR. Image encryption is optional (MCUboot ECIES).
- Three update paths feed the same signed-image chain: LoRaWAN FUOTA, Wi-Fi HTTPS and BLE (mcumgr / SMP).
- (A) and the baseline keep MCUboot with a software root of trust.

---

## 11. Firmware and stack support

| | Baseline / (A) | (B) |
|---|---|---|
| SoC in upstream Zephyr | STM32WLE5: yes (boards `lora_e5_dev_board`, `nucleo_wl55jc`; RAK3172 via a `rak3272s`-based board file, D-43) | nRF54L15: yes (`nrf54l15dk`); Nordic's nRF Connect SDK is built on Zephyr |
| LoRa driver | `st,stm32wl-subghz-radio` (SX126x core) | `semtech,sx1262`, Zephyr's reference radio |
| LoRaWAN | LoRaMac-node backend, all regions incl. IN865 | same |
| TS011 relay (LORA-8, D-53) | LoRa Basics Modem on the STM32WL: TBC | LoRa Basics Modem supports the SX126x; Zephyr integration via Semtech `usp_zephyr` (TBC) |
| Wi-Fi | — | `nrf_wifi` driver (upstream Zephyr and NCS), Wi-Fi 6 TWT in NCS; the nRF54L15 DK + nRF7002 EBII is a supported NCS setup |
| Known risk | — | nRF54L15 + nRF70 over plain SPI on custom boards: DevZone reports bring-up problems. Soft-QSPI (sQSPI on the RISC-V core) exists for memory since NCS 3.0; its use for the nRF70 is TBC. SPI is slower than QSPI, but a few Mbit/s is plenty for telemetry (measure it) |

---

## 12. Certification (India first, PRD §4.12)

| | Baseline | (A) | (B) |
|---|---|---|---|
| WPC ETA | covered by the RAK3172 ETA (ETA-SD-20240707058) | our own ETA (self-declaration) with an RF test report for 865–867 MHz | our own ETA for 865–867 MHz and 2.4 GHz (Wi-Fi + BLE); plus 5 GHz with the nRF7002 |
| TEC MTCTE | not expected for LoRa (TBC) | same | Wi-Fi devices may fall under MTCTE (TBC) |
| RF engineering | none | one sub-GHz radio | three radios on one board, plus coexistence tests |
| One-off cost (ESTIMATE) | — | ≈ INR 1.5–3 lakh | ≈ INR 3–5 lakh |

---

## 13. Comparison table

| Item | Baseline RAK3172-T | (A) STM32WLE5CCU6 | (B) nRF54L15 + nRF7001 + SX1262 |
|---|---|---|---|
| Module BOM (INR, 100 pcs) | 1,895 | 2,296 | 3,155 (nRF7002: 3,245) |
| Price after profit | 3,955 | 4,737 | 6,412 (6,588) |
| vs ≤ 1,000 BOM target (D-31) | +895 | +1,296 | +2,155 |
| Radio ICs / modules | 1 module | 1 IC | 3 ICs + IO expander |
| Board part count change | — | ≈ +45 (RF passives, TCXO, LSE, switch, DI TVS) | ≈ +95 (three radios, two antennas, expander, DI TVS) |
| Package pitch | stamp module, hand-solderable | QFN 0.5 mm | QFN 0.4 mm (nRF54L15, nRF7001) + QFN 0.5 mm (SX1262) |
| PCB | 2-layer | 2-layer (ST MB1791 reference) | 4-layer |
| Spare pins | 0 | 0 | 0–1 (gains DO fault, BAT_INT / BAT_DET) |
| Outputs | protected (TPS4H160B) | same | same |
| Field RS-485 | non-isolated | isolated (CA-IS2092W) | isolated (CA-IS2092W) |
| CAN | no | no (option line ≈ 294, needs pins it doesn't have) | no (same) |
| Sleep floor (board) | ≈ 10 µA | ≈ 9 µA | ≈ 14 µA |
| LoRa link | +22 dBm, TCXO | same | same |
| Wi-Fi / BLE | — | — | Wi-Fi 6 (TWT) + BLE 6 |
| Security | M4, no TrustZone | same | TrustZone, KMU, tamper, PSA L3 target |
| Certification | done (module) | own ETA | own ETA for 2–3 bands |
| Supply (LCSC, 2026-12-25) | RAK via the owner / India distributor | STM32WLE5CCU6: 2,484 in stock | SX1262 28k; nRF7001 996; nRF54L15 0; nRF7002 0 (Mouser / DigiKey have stock) |
| Longevity | no RAK commitment | ST 10-year rolling programme | Nordic: current generation (2024–2025 launches); Semtech: no public programme |
| Second source | none | none (single-source SoC) | none per chip; LLCC68 is a cheaper SX126x-family fallback, with SF12 limits |

---

## 14. Proposal for the owner (not a decision)

1. **LoRa-only module: stay on the RAK3172-T.** At the owner price of INR 500, chip-down (A) costs ≈ 222 more in BOM and needs ≈ INR 1.5–3 lakh of one-off RF and WPC work. Revisit (A) only for volumes of 1,000 or more, with an ST quote of about USD 2.5, or if the RAK3172-T price rises above ≈ INR 700.
2. **Combined board (B): the efficient Wi-Fi 6 + BLE 6 + LoRa node.** nRF54L15 + nRF7001 + SX1262 + TCA6416A, with protected IO and isolated RS-485, BOM ≈ INR 3,155.
   - It is ≈ 700 cheaper than buying today's Wi-Fi + BLE and LoRa modules separately (3,854).
   - It runs for years on one 18650 with Wi-Fi connected, ≈ 15× the ESP32-C6 module.
   - It has the best security of all options.
   - It does not meet the ≤ INR 1,000 LoRa target. It brings three radio chips and our own certification for three bands, and it has no CAN.
3. **5 GHz:** nRF7001 (2.4 GHz Wi-Fi 6) as standard; nRF7002 as a same-footprint option at +90 BOM.
4. **Protection rules:** applied to (A) and (B) at +179 (isolated RS-485, DI TVS; the outputs were already short-circuit protected). The same +179 would apply to today's LoRa module if the rules extend to it.
5. **Line-up — your call:**
   - (i) keep four modules, and offer (B) as an extra "low-power wireless node";
   - (ii) let (B) replace the Wi-Fi + BLE module in the line-up. It loses the ESP32-C6 module's relays, CAN and part of its IO;
   - (iii) let (B) replace both the Wi-Fi + BLE and the LoRa modules: one radio module instead of two, but the LoRa price target is then not met.
6. **Next step if (B) goes ahead:** a dev-kit prototype first (nRF54L15 DK + nRF7002 EBII + SX1262 shield, ≈ INR 15–20 k, ESTIMATE). Check SPI Wi-Fi throughput, TWT current with our access points and LoRa + Wi-Fi coexistence, then do the PCB.

---

## 15. Open points

1. nRF7001 / nRF7002 pin compatibility, VBAT range and TX current: read the product specification pages (the PDF was not downloadable from this session).
2. nRF54L15 QFN48 port split (P0 / P1 / P2), which pins are SAADC inputs, and which can carry SPIM00: check at capture.
3. TCXO stability of the YXC OW2EL89CENUXFMYLC-32M (needs ±2 ppm or better), or use the ECS ±0.5 ppm part.
4. The ST IPD BALFHB-WL-03D3 for 868 MHz at 22 dBm: its table lists it for 915 MHz.
5. TCA6416A standby current and the TSSOP part's price.
6. CA-IS2092W supply current with no load at 3.3 V (sets the battery cost of each Modbus poll), and its start-up time after the supply gate.
7. Real 100-unit quotes for the nRF54L15, nRF7001 / nRF7002 and SX1262 from an Indian franchise distributor (LCSC shows 0 stock for two of them).
8. WPC ETA status of the Raytac and Ebyte modules (module route for (B)).
9. MTCTE scope for a Wi-Fi + LoRa IO node.
10. LoRaWAN keys in the nRF54L15 KMU (LoRaMac-node soft crypto → PSA); TS011 relay with LoRa Basics Modem under Zephyr.
11. The architecture's LoRa basis (1,895) vs the module repo's current BOM (1,785): align them when the LoRa BOM is next issued.

## 16. Sources (prices and stock 2026-12-25 unless noted)

- LCSC product data, 100-pcs tier (https://www.lcsc.com/product-detail/<code>.html):
  - MCUs and SoCs: STM32WLE5CCU6 C2888218; STM32WLE5CCU6TR C6689612 (USD 4.90); STM32WLE5CBU6 C1121847 (USD 6.64); NRF54L15-QFAA-R C42458750.
  - Radios: SX1262IMLTRT C191341; LLCC68IMLTRT C5120261; NRF7002-QFAA-R C5702018; NRF7002-QFAA-R7 C5370744; NRF7001-QFAA-R7 C20010662.
  - Support parts: PE4259-63 C470892; YXC OW2EL89CENUXFMYLC-32M C22434888; TCA6416ARTWR C182336; TPS62840DLCR C2071859; RT9080-33GJ5 C841192.
  - Isolated transceivers: CA-IS2092W C5121950 and CA-IS2062A C22438481 (prices as in the low-cost Wi-Fi + BLE design).
- ST DS13105 Rev 12, STM32WLE5/E4xx datasheet (Figure 10 UFQFPN48 pinout, Table 7 IPDs, TX current table): `docs/arch/docs/datasheets/lora/ST_STM32WLE5CC_datasheet.pdf`
- Nordic nRF7002 product specification:
  - electrical specification (shutdown 1.70 µA, sleep 15 µA, TWT 29.5 / 18.4 µA, VBAT back-off): https://docs.nordicsemi.com/bundle/ps_nrf7002/page/chapters/elspec/doc/electrical_specification.html
  - host connection: https://docs.nordicsemi.com/r/bundle/ps_nrf7002/page/chapters/functional/doc/host_connection.html
- nRF7001 announcement ("drop-in, single band alternative"): https://www.nordicsemi.com/News/2023/06/Nordic-Semiconductor-expands-nRF70-Series-with-nRF7001-Wi-Fi-6-Companion-IC
- Zephyr binding `nordic,nrf7002-spi`: https://docs.zephyrproject.org/latest/build/dts/api/bindings/wifi/nordic%2Cnrf7002-spi.html
- nRF54L15 sleep current (2.9–3.0 µA System ON idle with 256 KB RAM): https://devzone.nordicsemi.com/nordic/nordic-blog/b/blog/posts/next-level-nrf54l-series-cutting-power-consumption-even-further
- nRF54L15 security (tamper controller, CRACEN, KMU, immutable boot): https://docs.nordicsemi.com/r/bundle/ps_nrf54l15/page/chapters/security.html ; https://www.nordicsemi.com/Products/Technologies/Security/Features
- nRF54L15 + nRF70 over SPI: https://devzone.nordicsemi.com/f/nordic-q-a/124077/nrf54l15dk-with-nrf7002ek-on-spi ; sQSPI: https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrfxlib/softperipheral/doc/sQSPI/sqspi_nrf54L_series_porting_v1_2_1.html
- nRF7002 downloads (nRF54L15 + nRF7002 compact reference design v0.6): https://www.nordicsemi.com/Products/nRF7002/Downloads
- Modules:
  - Raytac AN7002Q (DigiKey, USD 6.30 qty 1): https://www.digikey.com/en/products/detail/raytac/AN7002Q-P/25271278
  - Raytac AN54LQ-15: https://www.digikey.fr/en/products/detail/raytac/AN54LQ-15/25855461
  - Ebyte E22-900M22S: https://www.lcsc.com/product-detail/C411293.html
- nRF54LM20A (QFN52, 32 GPIO): https://docs.nordicsemi.com/bundle/ps_nrf54LM20A/page/keyfeatures_html5.html
- ESP32-C6 datasheet v1.6, tables 5-7, 5-8, 5-11: `docs/arch/docs/datasheets/wifi_ble/Espressif_ESP32-C6_datasheet.pdf`
- Low-cost Wi-Fi + BLE design (protection blocks): `modules/wifi-ble/esp32-c6/docs/low-cost/UC_WiFi_BLE_LowCost.html`
- Earlier research: R04 (option B costing, 2026-11-14), R27 (nRF54), R32, R34 (chip-down parts), R36–R38 (modules).
