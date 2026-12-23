#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Export a JLCPCB order pack (Gerbers+drill zip, BOM, CPL) for one board variant.

    python3 tools/export_fab.py consoles/h1/s3

Reads  <variant>/fab.json and <variant>/kicad/<project>.kicad_{pcb,sch}
Writes <variant>/fab/ (gerbers/, gerbers.zip, <project>_bom_jlcpcb.csv, <project>_cpl_jlcpcb.csv)

Needs only kicad-cli (KICAD_CLI env var, else PATH, else the macOS app bundle) and the Python
standard library. Refill the zones first (tools/refill_zones.py) or the plotted copper is stale.
Every symbol needs an `LCSC` field; parts that share an LCSC number are merged into one BOM
line (JLCPCB drops duplicate lines).

`cpl_fix` in fab.json maps a reference to [rotation, dx, dy]: how the JLCPCB library part must be turned
(degrees counter-clockwise) and where its origin sits in our footprint (mm, y up, before our rotation).
"""
import csv, json, math, os, re, shutil, subprocess, sys, zipfile
from pathlib import Path

CLI = os.environ.get("KICAD_CLI") or shutil.which("kicad-cli") or "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"


def run(args):
    r = subprocess.run([CLI] + args, capture_output=True, text=True)
    print(" ".join(args[:3]), r.returncode, r.stderr.strip()[-160:])
    if r.returncode:
        sys.exit("kicad-cli failed")


def natural(ref):
    return (ref.rstrip("0123456789"), int("".join(c for c in ref if c.isdigit()) or 0))


def main(variant):
    v = Path(variant).resolve()
    cfg = json.loads((v / "fab.json").read_text())
    name = cfg["project"]
    skip = re.compile(cfg.get("skip_refs", r"^(TP\d+|MH\d+)$"))
    pcb, sch = v / "kicad" / f"{name}.kicad_pcb", v / "kicad" / f"{name}.kicad_sch"
    fab = v / "fab"
    (fab / "gerbers").mkdir(parents=True, exist_ok=True)

    layers = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
    run(["pcb", "export", "gerbers", "--layers", layers, "--no-protel-ext", "--use-drill-file-origin",
         "-o", str(fab / "gerbers") + "/", str(pcb)])
    run(["pcb", "export", "drill", "--format", "excellon", "--drill-origin", "plot",
         "--excellon-separate-th", "-o", str(fab / "gerbers") + "/", str(pcb)])
    pos, bom = fab / "_pos.csv", fab / "_bom.csv"
    run(["pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "front", "--smd-only",
         "--use-drill-file-origin", "-o", str(pos), str(pcb)])
    run(["sch", "export", "bom", "--fields", "Reference,Value,Footprint,LCSC",
         "--labels", "Designator,Comment,Footprint,LCSC Part #", "--group-by", "Value,Footprint,LCSC",
         "--ref-range-delimiter", "", "-o", str(bom), str(sch)])

    # BOM: drop hand-soldered / unassembled refs, merge lines with the same LCSC part
    merged, missing, assembled = {}, [], set()
    for r in csv.DictReader(open(bom)):
        refs = [d.strip() for d in r["Designator"].split(",") if d.strip() and not skip.match(d.strip())]
        if not refs:
            continue
        assembled.update(refs)
        lcsc = r["LCSC Part #"].strip()
        if not lcsc:
            missing.append(refs)
        key = (lcsc, r["Footprint"].split(":")[-1])
        if key in merged:
            merged[key][1] += refs
        else:
            merged[key] = [cfg.get("names", {}).get(lcsc, r["Comment"]), refs]
    with open(fab / f"{name}_bom_jlcpcb.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (lcsc, fp), (comment, refs) in merged.items():
            w.writerow([comment, ",".join(sorted(refs, key=natural)), fp, lcsc])

    # CPL: only assembled parts, all on Top (single-sided SMT)
    fix, cpl = cfg.get("cpl_fix", {}), []
    if set(fix) - assembled:
        sys.exit(f"cpl_fix names parts that are not assembled: {sorted(set(fix) - assembled)}")
    for p in csv.DictReader(open(pos)):
        if p["Ref"] not in assembled:
            continue
        turn, dx, dy = fix.get(p["Ref"], (0, 0, 0))
        rot = float(p["Rot"])
        a = math.radians(rot)
        x = float(p["PosX"]) + dx * math.cos(a) - dy * math.sin(a)
        y = float(p["PosY"]) + dx * math.sin(a) + dy * math.cos(a)
        cpl.append([p["Ref"], f"{x:.4f}mm", f"{y:.4f}mm", "Top", f"{(rot + turn) % 360:.1f}"])
    with open(fab / f"{name}_cpl_jlcpcb.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        w.writerows(cpl)
    pos.unlink(); bom.unlink()

    with zipfile.ZipFile(fab / "gerbers.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted((fab / "gerbers").iterdir()):
            z.write(p, p.name)
    print(f"BOM lines {len(merged)}, CPL parts {len(cpl)}, missing LCSC: {missing}")
    print(f"CPL: {len(fix)} parts corrected from cpl_fix; still check every part in the JLCPCB placement preview.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
