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
   U1/U9/U10/U11/U12, via size option (0.45/0.2 mm needs the smaller-via option), and that the C6 antenna keep-out is clear.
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
| 6 | UART0 (TP3/TP4) after a reset with HOME held (tap RST, or hold POWER for 6-9 s) | ROM download message on 115200 |
| 7 | flash and boot a hello-world | PSRAM size reported, flash ID W25Q128 |
| 8 | C6 over its own UART pads (TP7..TP10); drive GPIO9 high from the P4 or tie C6_EN to 3.3 V first | flash the ESP-Hosted slave firmware |
| 9 | Wi-Fi scan from the P4 | networks found over SDIO |
| 10 | USB High-Speed: raise GPIO27, start a TinyUSB device on the HS port | the PC lists a 480 Mbit/s device; with GPIO27 low Serial/JTAG is back |
| 11 | microSD, speakers, sticks, buttons, fuel gauge | one at a time |

Split the rails with 0 R links only where the schematic provides them (flash series resistors R40..R45); there are no
other cut links in rev 1.

## Known open items

- Display: connector J6 is still the S3 placeholder (SPI header). The display decision (OLED/AMOLED, MIPI) is open.
- USB High-Speed: the pair is about 53 mm long, 0.25 mm wide with a 0.15 mm gap (0.2/0.15 mm between U12 and the P4),
  sized for 90 Ω over an assumed 0.21 mm prepreg. Order with impedance control and have JLCPCB confirm the stack-up.
- USB is a device port only. Host mode (flash drives, pads plugged into the console) needs a 5 V source on VBUS and
  CC role control, which this board does not have.
- 3.3 V budget: TPS63001 gives about 0.8 A when the battery is below 3.3 V. Measure P4 + Wi-Fi + display + SD together.
- The amplifiers can deliver about 1 W into 0.5 W speakers: limit the volume in firmware.
- The sticks are Joy-Con 2 Hall modules. Their pinout comes from one forum post, and 3.3 V is unconfirmed: test one
  stick on a current-limited supply first. First-generation Joy-Con sticks have another pin order and must not be used.
- The charger needs the thermistor TH1 (103AT-2, 10 k) glued to the battery and soldered to its pads. Without it charging does not start.
- POWER only sleeps and wakes the board; sleep has to be written in firmware. U13 resets the board after 6-9 s of holding POWER.
- microSD lines are 56-71 mm long with 2-4 vias: start the card at a low clock and raise it only after testing.
- RST (SW2) stands at the top edge right of the radio. The case for this board is not designed; S3 case parts may not fit.
- Footprint of the speakers was drawn from a drawing (±0.5 mm).

## Order pack settings (JLCPCB)

Rules used: track 0.1 mm minimum, clearance 0.125 mm, vias 0.45/0.2 mm (P4 fan-out vias 0.35/0.2 mm), 4 layers.
JLCPCB lists 0.09 mm track/space for 4-layer boards and a 0.2 mm minimum via hole for multilayer; check the quote
form's via option and run the JLCPCB DFM check on the Gerbers before paying. Vias in solder
pads exist only in the thermal pads of U2, U3, U7 and U8 and in pin 5 (VBUS) of U6; under the P4 and the C6 they sit between the pads. Order tented vias.
Choose impedance control for the USB pair.
`tools/export_fab.py consoles/h1/p4` writes the pack to `fab/`. Rotations and origins are corrected
from `cpl_fix` in `fab.json`, derived by matching our pads to the JLCPCB library parts; check them in the preview anyway.

## How this board was checked (and what that does not prove)

ERC and DRC with schematic parity only prove the rules you enabled. They do not prove that a pin is wired to what the
datasheet asks (an ERC accepts a reset pin tied to the wrong net). So `tools/check_p4.py` compares the P4 supply pins,
decoupling, strapping, SDIO and flash chain against the Espressif checklist, and the firmware is validated on an
Espressif board first. An AI-assisted design still needs a human read of the datasheets for the P4, C6 and TLV62569.

## Open review items

- Copper resistance, computed from the layout (planes and pours included, not measured): VBUS to charger 4 mΩ, battery to
  charger and VSYS to the 3.3 V converter under 1 mΩ, battery to the fuel gauge 4 mΩ, 3.3 V to the P4 4 mΩ, VDD_HP to the P4 core pins 3-6 mΩ,
  VSYS to the amplifiers about 100 and 120 mΩ.
- P4 decoupling distances: Espressif asks for caps "near" each pin; most are 2-7 mm away because of the fan-out.
- Silkscreen: 164 silk-over-copper and 103 silk-overlap warnings, 4 silk clipped at the board edge. JLCPCB clips silk on pads; cosmetic.
- `python3 tools/check_all.py consoles/h1/p4` runs ERC, DRC with parity, parts-outside-outline, the unrouted count and `check_p4.py`.
- `python3 tools/tests/gym.py consoles/h1/p4` checks the checks: it damages a copy of the board 13 ways (deleted track, short, thin track, tiny via, overlapping or off-board parts, missing part, truncated file, removed decoupling, renamed power net, removed pull-ups, removed PWR_FLAGs) and requires each to fail. It found two blind spots (a part off the board, and a part missing from the board) and both are fixed. It cannot find faults nobody thought of, and its baseline is our own board.
