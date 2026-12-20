# Radio redesign: nRF54L15 + SX1262 (+ SKY66122 front-end)

Status: plan, 2026-12-20. Replaces the RAK3172-T radio module (owner, 2026-12-20: "Nrf + high power lora it is"). Nothing in the schematic has changed yet.

## Why

- The product needs its own WPC ETA even with a pre-certified module (owner), so the module saves little certification work in India.
- The nRF54L15 adds BLE 5.4 (phone setup, BLE scanning, Channel Sounding distance measurement) and has 31 GPIO, against the RAK3172's 21 pads, which are all in use.
- Nordic's SDK is built on Zephyr. The nRF54L15 also has dedicated SWD and reset pins, so DO3 and DO4 no longer share pins with programming.
- The STM32WBA was rejected: no Channel Sounding (ST, 2026), about USD 5.3, and its BLE controller is a closed binary.

## Blocks

| Block | Part | Notes |
|---|---|---|
| MCU + BLE | nRF54L15-QFAA (QFN48) | nRF54L10 / nRF54L05 fit the same footprint (stock fallback). 32 MHz crystal (BLE), 32.768 kHz crystal (RTC for LoRaWAN timing), DC/DC inductor, decoupling per Nordic circuit configuration 1 |
| BLE antenna | PCB antenna per the Nordic reference layout, pi-match | Board edge, keep-out on all layers |
| LoRa transceiver | Semtech SX1262IMLTRT (QFN24) | +22 dBm, DC-DC mode (15 uH), 32 MHz TCXO powered from DIO3, DIO2 drives the front-end TX/RX control |
| High-power front-end | Skyworks SKY66122-11 (6 x 6 MCM) | +30 dBm (1 W) PA, LNA (NF 2.5 dB), TX/RX switch; replaces the discrete RF switch. VCC 3.0-5.0 V from VSYS (not the 600 mA RT9080). Sleep < 1 uA |
| RF out | Existing SMA J1, 50 ohm coplanar trace, pi-match before the SMA | 865-867 MHz (IN865); EU868 by firmware power limit |
| PCB | 4 layers | Solid ground under both radios; 2-layer was enough for the module |

India 865-867 MHz allows 1 W conducted / 4 W ERP (Exemption from Licence Rules, 2021). Firmware caps power per region. At 1 W the PA draws roughly 0.8 A peak, so the battery board's VSYS path has to carry it (to check against the BQ25185).

## Pin map (draft)

nRF54L15 port rules that drive this map: P2 is the high-speed port (SPIM00) and has no GPIOTE, so it can't take interrupts. P0 is the low-power domain (wake-up pins, UARTE30). Analog inputs AIN0-AIN7 are P1.04-P1.07 and P1.11-P1.14. Clock lines (SCK, SCL, UART pins) must sit on the pins Nordic's pin-planning guide allows. Check every row against that guide before the schematic.

| Port pin | QFN48 pin | Net | Reason |
|---|---|---|---|
| P1.00 / P1.01 | 1 / 2 | XL1 / XL2 | 32.768 kHz crystal |
| P2.01 | 12 | SPI_SCK | SPIM00, shared by NOR and SX1262 |
| P2.02 | 13 | SPI_MOSI | SPIM00 |
| P2.04 | 15 | SPI_MISO | SPIM00 |
| P2.05 | 16 | NOR_CS | |
| P2.00 | 11 | LORA_NSS | |
| P2.03 | 14 | LORA_BUSY | polled |
| P2.06 | 17 | LORA_NRST | |
| P2.07 | 18 | FEM_CSD | front-end shutdown (sleep < 1 uA) |
| P2.08 | 19 | DO1 | outputs need no interrupt |
| P2.09 | 20 | DO2 | |
| P2.10 | 21 | DO3 | |
| P0.00 | 23 | LORA_DIO1 | radio interrupt, wakes from sleep |
| P0.01 | 24 | DI1 | interrupt |
| P0.02 | 27 | DI2 | interrupt |
| P0.03 | 28 | DI3 | interrupt |
| P0.04 | 29 | DI4 | interrupt |
| P1.04 | 5 | AI1 | AIN0 |
| P1.05 | 6 | AI2 | AIN1 |
| P1.06 / P1.07 | 7 / 8 | RS485_TX / RS485_RX | UARTE20 (field RS-485) |
| P1.08 | 9 | RS485_DE | |
| P1.09 | 37 | RS485_RE | receiver off in sleep |
| P1.10 / P1.11 | 38 / 39 | SB_TX / SB_RX | UARTE21 (stack bus) |
| P1.12 | 40 | SB_DE | |
| P1.13 | 41 | SB_RE | |
| P1.02 / P1.03 | 3 / 4 | I2C_SDA / I2C_SCL | NFC pins used as GPIO (UICR setting) |
| P1.14 | 42 | DO4 | |
| SWDIO / SWDCLK / nRESET | 25 / 26 / 30 | Tag-Connect | dedicated, no sharing |

That's 31 of 31 GPIO, with none spare. The front-end's other controls (CPS, CHL, ANT_SEL) are strapped. If a pin is needed later, the 32.768 kHz crystal can go (LFRC, ±500 ppm calibrated) to free P1.00 / P1.01.

## Open items

1. Nordic circuit configuration 1 (QFN48) component values and the reference layout: download blocked from the cloud session (nsscprodmedia.blob.core.windows.net). Values not yet copied.
2. SX1262 868 MHz matching values (Semtech reference design) and the SKY66122-11 pin map, truth table and application circuit (Skyworks datasheet / SKY66122-11EK1).
3. TCXO part: 32 MHz, ±2 ppm or better, clipped sine, runs from DIO3 (1.6-3.3 V).
4. Check every pin against Nordic's nRF54L pin-planning guide (clock pins, P2 high-speed rules).
5. Battery board: VSYS peak current at 1 W TX.
6. BOM: remove RAK3172 (INR 500). Add about INR 800 (ESTIMATE): nRF54L15 ~250, SX1262 ~145, SKY66122 ~200, TCXO ~40, crystals + passives ~65, 4-layer PCB step-up ~100. Net about +INR 300.
7. Certification: WPC ETA, plus CE RED (EN 300 220 for 868 MHz, EN 300 328 for BLE) if exported.
8. Gateway role: one SX1262 hears one channel / SF at a time. It's a private-network or relay gateway, not a full LoRaWAN gateway (that needs an SX1302 / SX1303).
