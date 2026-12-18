# H1 P4 r1: how to know it works

Nothing here has been built. This is the plan to find out, cheapest check first.

## Before ordering

1. **Validate the firmware on Espressif hardware first.** Buy an ESP32-P4-Function-EV-Board (P4 + C6 + SD + MIPI-DSI).
   Boot the Arclet engine, ESP-Hosted over SDIO, PSRAM and the display there. This proves the chip pair; our board then
   only has to match a known-good design.
2. **Run the automatic checks** (all must pass):
   - `python3 tools/check_p4.py`: every P4 supply pin on the right rail, decoupling counts, strapping pins, SDIO
     pairing and pull-ups, flash series resistors, DC-DC chain.
   - KiCad ERC and DRC with schematic parity: `kicad-cli sch erc`, `kicad-cli pcb drc --refill-zones --schematic-parity`.
   - Compare the netlist with the EV-board schematic for the P4 power, flash, crystal and C6 blocks (manual diff).
3. **Check the order pack** in the JLCPCB preview: component rotation of every IC, polarity of D1/D2, pin 1 of
   U1/U9/U10/U11, via size option (0.45/0.2 mm needs the smaller-via option), and that the C6 antenna keep-out is clear.
4. **Check the case** against the exported STEP before printing.
5. Expect **at least one respin**: the first board with a bare P4 is the riskiest part of H1.

## Bring-up order (first board)

Use a bench supply limited to 100 mA, then raise it. Measure with the board unpowered first (no shorts to GND).

| Step | Check | Expected |
| --- | --- | --- |
| 1 | resistance VSYS, +3V3, VDD_HP to GND | no short |
| 2 | 5 V on USB-C, no battery | VBUS 5 V, PGOOD LED on |
| 3 | +3V3 (TP1) | 3.3 V, idle < 50 mA |
| 4 | VDD_HP (probe C47) | about 1.2 V (feedback divider is 499 k / 499 k on a 0.6 V reference; verify against the P4 datasheet) |
| 5 | 40 MHz crystal (Y1) | oscillates, no more than +-10 ppm |
| 6 | UART0 (TP3/TP4) after pressing BOOT+RST | ROM boot message on 115200 |
| 7 | flash and boot a hello-world | PSRAM size reported, flash ID W25Q128 |
| 8 | C6 over its own UART pads (TP7..TP10) | flash the ESP-Hosted slave firmware |
| 9 | Wi-Fi scan from the P4 | networks found over SDIO |
| 10 | microSD, speakers, sticks, buttons, fuel gauge | one at a time |

Split the rails with 0 R links only where the schematic provides them (flash series resistors R40..R45); there are no
other cut links in rev 1.

## Known open items

- Display: connector J6 is still the S3 placeholder (SPI header). The display decision (OLED/AMOLED, MIPI) is open.
- **Unrouted (8 connections, all at P4 pads):** AMP_SD (pin 6), I2S_LRCLK (13), C6_D2 (17), C6_CLK (19), LY (23), USB_DP (53), LCD_DC (61), LCD_RST (63). The autorouter could not escape these 0.35 mm pitch pads past the decoupling ring (DRC: 0 errors otherwise, schematic parity clean). Finish them by hand in KiCad, then run `tools/export_fab.py`; no fab pack has been exported for p4.
- ADC2 (GPIO49/50) carries VBAT_SENSE and HW_ID: confirm in the P4 TRM that ADC2 is free with Wi-Fi on the C6.
- TLV62569 (U9) feedback and pin order were taken from its datasheet pin names; verify against the datasheet.
