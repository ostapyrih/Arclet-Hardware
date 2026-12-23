# tools/

| Script | What | Needs |
| --- | --- | --- |
| `export_fab.py <variant>` | Gerbers + drill (zip), JLCPCB BOM and CPL into `<variant>/fab/`; reads `<variant>/fab.json` | `kicad-cli` (`KICAD_CLI` env var, else `PATH`, else the macOS app path), Python 3 |
| `refill_zones.py <board.kicad_pcb>` | refill all zones and save the board | KiCad's own Python (has `pcbnew`) |

```bash
KP=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
$KP tools/refill_zones.py consoles/h1/s3/kicad/arclet_h1.kicad_pcb
python3 tools/export_fab.py consoles/h1/s3
```

`fab.json` (per board variant): `project` (KiCad project name), `skip_refs` (regex of designators that are not placed by
the factory: hand-soldered parts, test points, holes), `names` (optional LCSC number → BOM comment). Close the board in
KiCad before running the scripts, and check part rotations in the JLCPCB preview after uploading.
