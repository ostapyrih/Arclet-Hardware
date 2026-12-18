# common/

Shared by every product. Rule: something lives here only if **two products use it, or it is a contract between
them** (see [../docs/architecture.md](../docs/architecture.md)). Changing a file here changes every board that uses it,
so such a change gets its own commit and a note about which boards it touches.

| Folder | What |
| --- | --- |
| [`kicad/`](kicad/) | KiCad libraries: symbols `arclet` (ICs) and `arclet_conn` (connectors, modules), footprints `arclet.pretty` |
| [`blocks/`](blocks/) | reusable circuit blocks: what they are, which parts, lessons learned |
| [`interfaces/`](interfaces/) | versioned contracts between products (cartridge connector, ...) |

## KiCad libraries

A board project points at them from its own `fp-lib-table` and `sym-lib-table` with `${KIPRJMOD}`-relative paths
(for `consoles/<model>/<platform>/kicad/` that is `../../../../common/kicad/...`). Symbols reference footprints by
nickname (`arclet:PS5_Hall_Stick`), and a board embeds the footprints it uses, so an old board still opens if a
library file later changes; re-sync deliberately, not by accident.

| Item | Library | Note |
| --- | --- | --- |
| `PS5_Hall_Stick` | `arclet_conn` / `arclet.pretty` | PS5-style Hall thumbstick, 8 THT pads; derived from a CC BY-SA 4.0 footprint, see its README |
| `SPK_GSPK1304S` | `arclet.pretty` | INGHAi GSPK1304S-8R0.5W SMD speaker, 13×13×4 mm; pads drawn from a ±0.5 mm vendor drawing, not yet checked on a board |
| `max17048` | `arclet` / `arclet.pretty` | MAX17048 fuel gauge; the board uses the standard DFN-8 footprint, this one is a spare drawn from the vendor land pattern |
