# Licensing

Arclet Hardware is open. Everything is under one share-alike licence except the scripts:

| Path | Licence | Why |
| --- | --- | --- |
| everything not listed below: KiCad projects, libraries, notes, case briefs, STEP/DXF, fab packs | [CC BY-SA 4.0](LICENSE) | you may use, build, sell and modify it; give credit and keep derivatives under the same licence |
| `tools/` | [MIT](tools/LICENSE) | the export scripts are plain tools, free to copy into any project |
| `common/kicad/footprints/arclet.pretty/PS5_Hall_Stick.kicad_mod` | CC BY-SA 4.0 (upstream) | derived from [dbenoy/thumbstick-breakout](https://github.com/dbenoy/thumbstick-breakout) by Daniel Benoy; keep the notice in that folder's README |

Why CC BY-SA 4.0 and not a hardware licence such as CERN-OHL-S: the PS5 stick footprint is CC BY-SA 4.0
and is embedded in the board file, and CC BY-SA 4.0 is not compatible with CERN-OHL. One licence for all design
files avoids that clash. If the footprint is redrawn from the vendor drawing, the design files can move to
CERN-OHL-S-2.0 (the hardware counterpart of the GPL used by the Arclet firmware).

The firmware, [Arclet](https://github.com/ostapyrih/Arclet), is GPL-3.0 / MIT; its
[LICENSING.md](https://github.com/ostapyrih/Arclet/blob/main/LICENSING.md) lists the split.

Parts use KiCad's standard libraries and 3D models by reference (not copied here). Datasheets and vendor drawings used as
sources are not redistributed. The pictures in `docs/images/` also show vendor part models; the models themselves are not
included, and the H1 S3 case source names the ones it needs. Trademarks and part numbers belong to their owners.

## Espressif symbols and footprints

`common/kicad/symbols/arclet_esp.kicad_sym` (ESP32-P4X, ESP32-C6-MINI-1/U) and the `ESP32-P4` and `ESP32-C6-MINI-1`
footprints in `arclet.pretty` come from [espressif/kicad-libraries](https://github.com/espressif/kicad-libraries)
(CC BY-SA 4.0 with the library's design-use exception). Keep that attribution when copying them.
