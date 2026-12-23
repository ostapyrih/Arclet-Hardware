# Arclet Hardware

Board design work for the [Arclet](https://github.com/ostapyrih/Arclet) handheld consoles:
schematics, PCB layouts, order packs, case briefs and, later, cartridges.

> **Status: work in progress, notes only.** Nothing here has been ordered, built or tried on real
> hardware. The first board, **Arclet H1 (rev 1)**, is drawn and routed in KiCad (ERC without errors, DRC clean,
> 0 unrouted nets) but not reviewed against every datasheet; the open items are listed in
> [its order checklist](consoles/h1/s3/docs/h1_order_checklist.md). Treat every file as a draft that may change
> without notice. Board notes are still in Ukrainian; new documents are written in English.

[Українською](README.uk.md)

## How it looks

| H1 S3 case, front | H1 S3 case, back |
| --- | --- |
| ![H1 S3 case, front](docs/images/h1-s3-case-front.png) | ![H1 S3 case, back](docs/images/h1-s3-case-back.png) |

![H1 S3 board](docs/images/h1-s3-board.png)

What is inside, from the bottom up: screws, bottom shell, battery, board, display and sticks, top shell, screen frame, buttons.

![H1 S3, exploded view](docs/images/h1-s3-exploded.png)

These are renders, not photos. Some parts have no 3D model and are drawn as simple blocks, and the sticks are
left out of the board picture; the display is soldered straight into its row of 14 holes. More in [consoles/h1](consoles/h1/README.md).

## What is where

```
common/                  shared by every product: change it once, all products see it
  kicad/                 symbols and footprints (libraries `arclet`, `arclet_conn`)
  blocks/                reusable circuit blocks: what they are, which parts, what went wrong
  interfaces/            contracts between products (cartridge connector, ...), versioned
consoles/<model>/        one folder per console model
  <platform>/            one board design per platform (h1/s3 = ESP32-S3)
    kicad/               the KiCad project (head of the design)
    docs/                spec, pin map, schematic notes, parts, BOM, order checklist
    case/                the case: brief, board STEP, outlines, print files (`print/`), CAD source (`source/`)
    fab/                 generated JLCPCB pack (gerbers.zip, BOM, CPL)
    releases/<id>/       frozen copy of what was actually ordered
cartridges/<type>/       cartridge designs (not started)
tools/                   export and maintenance scripts
docs/                    architecture and release process
```

The reasoning (what counts as shared, what is a variant and what is a revision) is in
[docs/architecture.md](docs/architecture.md); how a revision is cut and ordered is in
[docs/releases.md](docs/releases.md).

## Products

| Model | Platform | Revision | Status | Firmware profile |
| --- | --- | --- | --- | --- |
| [Arclet H1](consoles/h1/) | ESP32-S3 (`s3`) | r1 | board and case designed, not ordered or printed | `h1_s3_r1` |

## Working with it

You need KiCad 10 (the projects were made with 10.0.8) and, for orders, a JLCPCB account.

```bash
open consoles/h1/s3/kicad/arclet_h1.kicad_pro          # edit
python3 tools/export_fab.py consoles/h1/s3             # regenerate the order pack in fab/
```

Refill the zones before exporting (`tools/refill_zones.py`, see [tools/README.md](tools/README.md)).
The CPL file is not corrected for JLCPCB's part rotations: check them in the placement preview.

## Licence

[CC BY-SA 4.0](LICENSE) for the designs and documents, [MIT](tools/LICENSE) for the scripts in `tools/`. Details and the reason are in [LICENSING.md](LICENSING.md).
