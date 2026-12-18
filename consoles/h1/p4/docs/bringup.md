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
- Routed with Freerouting after a hand-designed fan-out of every P4 pad (alternating via rows); DRC with schematic parity is clean, but nobody has reviewed the layout by eye yet. Review the 0.35 mm pitch breakout, the VDD_HP, SDIO and USB routes in KiCad before ordering.
- ADC2 (GPIO49/50) carries VBAT_SENSE and HW_ID: confirm in the P4 TRM that ADC2 is free with Wi-Fi on the C6.
- TLV62569 (U9) feedback and pin order were taken from its datasheet pin names; verify against the datasheet.

## Order pack settings (JLCPCB)

Rules used: track 0.1 mm minimum, clearance 0.125 mm, vias 0.45/0.2 mm (P4 fan-out vias 0.35/0.2 mm), 4 layers.
JLCPCB lists 0.09 mm track/space for 4-layer boards and a 0.2 mm minimum via hole for multilayer; check the quote
form's via option and run the JLCPCB DFM check on the Gerbers before paying. Via-in-pad is used under the P4
exposed pad: choose the tented/filled via option or accept solder wicking.
`tools/export_fab.py consoles/h1/p4` writes the pack to `fab/`; CPL rotations still need a look in the JLCPCB preview.

## How this board was checked (and what that does not prove)

ERC and DRC with schematic parity only prove the rules you enabled. They do not prove that a pin is wired to what the
datasheet asks (an ERC accepts a reset pin tied to the wrong net). So `tools/check_p4.py` compares the P4 supply pins,
decoupling, strapping, SDIO and flash chain against the Espressif checklist, and the firmware is validated on an
Espressif board first. An AI-assisted design still needs a human read of the datasheets for the P4, C6 and TLV62569.

## Open review items (found by the pre-order checks, not fixed)

- **VDD_HP (1.2 V core)**: 36 mm of the ≈97 mm of track is 0.3 mm, 14 mm is 0.2 mm, 47 mm stays 0.1-0.15 mm. A 4-piece F.Cu pour on /VDD_HP (about 87 mm2, x 72-91.5, y 29-46 around the P4 core pins and caps) now fills the free copper next to them. Not measured: check in KiCad that every VDD_HP pin and capacitor really touches the pour, and add more pour if a pin is still fed by a thin stub.
- P4 decoupling distances (pad to nearest 100 nF): 2.3-4.5 mm on the 3V3 pins, 3.6-6.9 mm on VDD_HP, 5-9 mm on the VDDO rails. Espressif asks for caps "near" each pin; check on the layout.
- Not verified against datasheets: TLV62569 pinout was checked (SOT23-5: EN1 GND2 SW3 VIN4 FB5, matches), 0.6 V feedback divider (499k/499k gives 1.2 V), C6 ADC2/Wi-Fi conflict for VBAT_SENSE and HW_ID, USB-C and microSD footprints.
- Silkscreen: 178 silk-over-copper and 95 silk-overlap warnings, 2 silk clipped at the board edge. JLCPCB clips silk on pads; cosmetic.
- `python3 tools/check_all.py consoles/h1/p4` runs ERC, DRC with parity, parts-outside-outline, the unrouted count and `check_p4.py`.
- `python3 tools/tests/gym.py consoles/h1/p4` checks the checks: it damages a copy of the board 13 ways (deleted track, short, thin track, tiny via, overlapping or off-board parts, missing part, truncated file, removed decoupling, renamed power net, removed pull-ups, removed PWR_FLAGs) and requires each to fail. It found two blind spots (a part off the board, and a part missing from the board) and both are fixed. It cannot find faults nobody thought of, and its baseline is our own board.
