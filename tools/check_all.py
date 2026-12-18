#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Run every automatic check on one board variant and exit non-zero on any failure.

    python3 tools/check_all.py consoles/h1/p4

ERC, DRC (zones refilled, schematic parity, all track errors), unrouted nets, then the
variant's own netlist audit (check_<platform>.py if it exists). A clean run is a milestone,
not sign-off: pin functions still need a human read of the datasheets, and the Gerbers a
look in the JLCPCB preview and DFM check.
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

CLI = os.environ.get("KICAD_CLI", "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")


def main(variant):
    v = Path(variant)
    pcb = next((v / "kicad").glob("*.kicad_pcb"))
    sch = pcb.with_suffix(".kicad_sch")
    bad = 0
    with tempfile.TemporaryDirectory() as t:
        e, d = Path(t) / "erc.json", Path(t) / "drc.json"
        subprocess.run([CLI, "sch", "erc", "--severity-error", "--format", "json", "-o", str(e), str(sch)], capture_output=True)
        subprocess.run([CLI, "pcb", "drc", "--refill-zones", "--severity-error", "--schematic-parity",
                        "--all-track-errors", "--format", "json", "-o", str(d), str(pcb)], capture_output=True)
        erc = [x for s in json.loads(e.read_text())["sheets"] for x in s["violations"]]
        drc = json.loads(d.read_text())
    items = [("ERC errors", len(erc)), ("DRC errors", len(drc["violations"])),
             ("unrouted connections", len(drc["unconnected_items"])),
             ("schematic/board mismatches", len(drc.get("schematic_parity", [])))]
    for name, n in items:
        print(f"{'ok  ' if n == 0 else 'FAIL'} {name}: {n}")
        bad += n != 0
    script = Path(__file__).parent / f"check_{v.name}.py"
    if script.exists():
        r = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)
        print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "no output")
        bad += r.returncode != 0
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1]) else 0)
