# Cutting a revision

A revision exists when a board is **ordered**. Until then the variant folder is a draft.

## Before ordering

1. ERC has no errors; DRC has no errors, no unrouted nets and no schematic-parity differences
   (`kicad-cli pcb drc --schematic-parity --severity-error`).
2. Zones refilled and the board saved (`tools/refill_zones.py`).
3. Every assembled part has an `LCSC` field; check stock and Basic/Extended status in the JLCPCB parts library.
4. `python3 tools/export_fab.py consoles/<model>/<platform>` ran without "missing LCSC" and the BOM/CPL counts are as expected.
5. The order checklist in `<platform>/docs/` is walked through, including **part rotations in the JLCPCB placement preview**
   (the CPL is not corrected for their conventions). Fix a wrong rotation in the footprint or the export config, not by hand in the CSV.

## Freezing

```bash
ID=h1_s3_r1
cp -R consoles/h1/s3/fab consoles/h1/s3/releases/$ID        # gerbers.zip, BOM, CPL
cp consoles/h1/s3/case/arclet_h1_board.step consoles/h1/s3/releases/$ID/
( cd consoles/h1/s3/releases/$ID && shasum -a 256 * > SHA256SUMS )
```

Add `releases/<ID>/ORDER.md` with: date, vendor, order number, quantity, assembly options chosen, the quoted price, the
KiCad version, and anything that was changed in the vendor's preview. Commit, then tag: `git tag h1_s3_r1`.

## After the boards arrive

Record what was actually found in `releases/<ID>/ERRATA.md` (wrong footprint, swapped pin, missing part). Errata feed the
next revision's change list and, when they affect pins, the firmware profile.
