# Arclet H1

A horizontal handheld in the PSP / Switch class: one board, no ribbon between boards. The first Arclet console
designed from scratch for the colour engine; the firmware profile is `h1_s3_r1`
(`os/boards/h1_s3_r1.cpp` in the [Arclet](https://github.com/ostapyrih/Arclet) repository).

> **Status: rev 1 is drawn and routed, not ordered, not built, not tried on hardware.**

## At a glance (rev 1)

| | |
| --- | --- |
| SoC | ESP32-S3-WROOM-1-N16R8 (16 MB flash, 8 MB octal PSRAM), Wi-Fi and BLE; no Bluetooth Classic |
| Display | 2.8" 320×240 ST7789 SPI module (HS280S010B) on a 1×14 header |
| Controls | 2 Hall analog sticks (PS5-style) with press, d-pad, A/B/X/Y, 4 shoulder buttons, START, SELECT, HOME |
| Audio | stereo: 2× MAX98357A, 2× SMD speaker |
| Storage | microSD on its own SPI host |
| Power | USB-C (power, charge, native USB flashing), 1S LiPo 3000 mAh, BQ24074 power path ≈1 A, MAX17048 fuel gauge, no power switch (firmware sleep) |
| Board | 160 × 90 mm, 4 layers, all SMT on one side (JLCPCB Standard PCBA; the ESP32 module rules out Economic) |
| Case | 3D printed, designed in Fusion; expected about 166 × 95 × 25–27 mm |

Cost: the JLCPCB quote of 2026-12-11 for 5 boards with assembly was about **$207 without shipping** (PCB $35 + assembly
$172), before the stereo, stick-supply switch and series resistor were added (roughly +$6–10). Display, sticks,
battery and standoffs are bought separately, about $40–65 per console.

## Platforms and revisions

| Platform | Revision | Folder | Notes |
| --- | --- | --- | --- |
| `s3` (ESP32-S3) | r1 (in design) | [s3/](s3/) | `releases/` is empty until the first order |
| `p4` (ESP32-P4 + C6 radio) | r1 (drawn, 8 pad connections unrouted) | [p4/](p4/) | bare P4 chip, display undecided; see [p4/docs/pinmap.md](p4/docs/pinmap.md) and [p4/docs/bringup.md](p4/docs/bringup.md); the other p4 docs and the case brief are not written yet |

## Where to read

| Document | What |
| --- | --- |
| [s3/docs/arclet_h1_spec.md](s3/docs/arclet_h1_spec.md) | hardware requirements (Ukrainian) |
| [s3/docs/h1_pinmap.md](s3/docs/h1_pinmap.md) | GPIO and expander assignment, the source for the firmware board file |
| [s3/docs/h1_schematic_notes.md](s3/docs/h1_schematic_notes.md) | design notes, decisions, checks, open items |
| [s3/docs/h1_parts_list.md](s3/docs/h1_parts_list.md) | parts bought outside the PCB order (display, sticks, battery) |
| [s3/docs/h1_bom_draft.md](s3/docs/h1_bom_draft.md) | first BOM draft; the current BOM is `s3/fab/arclet_h1_bom_jlcpcb.csv` |
| [s3/docs/h1_order_checklist.md](s3/docs/h1_order_checklist.md) | what to check before ordering |
| [s3/case/case_brief.md](s3/case/case_brief.md) | hand-off for the case: coordinates, cut-outs, constraints |

## Known open items before an order

- Datasheet check of the charger and regulator values and of the USB-C, microSD, JST and inductor footprints.
- The speaker footprint comes from a ±0.5 mm drawing; compare it in the JLCPCB preview.
- Part rotations in the JLCPCB placement preview.
- The PS5 Hall stick: 3.3 V supply and current are unconfirmed; test one on a bench supply with a current limit.
- A few short VSYS neck-downs (0.13–0.2 mm, under 3.3 mm each) remain; they can be widened by hand.
