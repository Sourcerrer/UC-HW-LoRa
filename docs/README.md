# Design spec

To be written when this module's design starts. Until then, the decided design is in the umbrella PRD (LORA-1 to LORA-8, D-31, D-43, D-48 to D-53) and the schematic in `../lora/`.

## Alternatives under study (proposals, not decided)

- [alternatives-nrf54l-stm32wle.md](alternatives-nrf54l-stm32wle.md) — full comparison and specs, 2026-12-25:
  - **(A) STM32WLE5CCU6 chip-down** instead of the RAK3172-T module: module BOM ≈ INR 2,296 (vs 1,895). No saving at the owner's RAK price of INR 500. Block diagram: [alt-a-stm32wle5-block.svg](alt-a-stm32wle5-block.svg).
  - **(B) one board with BLE 6 + Wi-Fi 6 + LoRa:** nRF54L15 + nRF7001 (nRF7002 for 5 GHz) + SX1262 + one IO expander. Module BOM ≈ INR 3,155, against 3,854 for today's Wi-Fi + BLE module plus LoRa module. Built for the lowest energy (Wi-Fi 6 TWT): ≈ 15× the battery life of the ESP32-C6 module. Block diagram: [alt-b-nrf54l-wifi-lora-block.svg](alt-b-nrf54l-wifi-lora-block.svg).
  - The document also covers the owner's protection rules (protected outputs and inputs, isolated RS-485; isolated CAN on its own line), pin maps, rails and power budget, link budgets, security, certification, open points and a proposal for the owner.
