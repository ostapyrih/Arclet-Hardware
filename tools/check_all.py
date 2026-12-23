#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Run every automatic check on one board variant and exit non-zero on any failure.

    python3 tools/check_all.py consoles/h1/p4

ERC, DRC (zones refilled, schematic parity, all track errors), unrouted nets, then the
variant's own netlist audit (check_<platform>.py if it exists). A clean run is a milestone,
not sign-off: pin functions still need a human read of the datasheets, and the Gerbers a
look in the JLCPCB preview and DFM check.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

CLI = os.environ.get("KICAD_CLI") or shutil.which("kicad-cli") or "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"


def balanced(text, start):
    depth, i = 0, start
    while True:
        depth += (text[i] == "(") - (text[i] == ")")
        i += 1
        if depth == 0:
            return text[start:i]


def outside_outline(pcb):
    """References of footprints whose origin lies outside the Edge.Cuts bounding box.
    KiCad's DRC does not flag a part that sits entirely off the board."""
    text = pcb.read_text()
    xs, ys = [], []
    for m in re.finditer(r"\n\t\(gr_(?:line|rect|arc|circle|poly)\b", text):
        g = balanced(text, m.start() + 2)
        if '(layer "Edge.Cuts")' in g:
            for x, y in re.findall(r"\((?:start|end|mid|center|xy)\s+(-?[\d.]+)\s+(-?[\d.]+)\)", g):
                xs.append(float(x)); ys.append(float(y))
    if not xs:
        return ["no board outline found"]
    out = []
    for m in re.finditer(r"\n\t\(footprint\b", text):
        f = balanced(text, m.start() + 2)
        at = re.search(r"\(at\s+(-?[\d.]+)\s+(-?[\d.]+)", f)
        ref = re.search(r'\(property "Reference" "([^"]*)"', f)
        x, y = float(at.group(1)), float(at.group(2))
        if not (min(xs) <= x <= max(xs) and min(ys) <= y <= max(ys)):
            out.append(ref.group(1) if ref else "?")
    return out


def main(variant):
    v = Path(variant)
    pcb = next((v / "kicad").glob("*.kicad_pcb"))
    sch = pcb.with_suffix(".kicad_sch")
    bad = 0
    with tempfile.TemporaryDirectory() as t:
        e, d = Path(t) / "erc.json", Path(t) / "drc.json"
        subprocess.run([CLI, "sch", "erc", "--severity-error", "--format", "json", "-o", str(e), str(sch)], capture_output=True)
        subprocess.run([CLI, "pcb", "drc", "--refill-zones", "--severity-all", "--schematic-parity",
                        "--all-track-errors", "--format", "json", "-o", str(d), str(pcb)], capture_output=True)
        if not e.exists() or not d.exists():  # fail closed: no report means no pass
            sys.exit("kicad-cli produced no ERC/DRC report; treating the board as failed")
        erc = [x for s in json.loads(e.read_text())["sheets"] for x in s["violations"]]
        drc = json.loads(d.read_text())
    errors = [x for x in drc["violations"] if x["severity"] == "error"]
    items = [("ERC errors", len(erc)), ("DRC errors", len(errors)),
             ("parts outside the board outline", len(outside_outline(pcb))),
             ("unrouted connections", len(drc["unconnected_items"])),
             ("schematic/board mismatches", len(drc.get("schematic_parity", [])))]
    for name, n in items:
        print(f"{'ok  ' if n == 0 else 'FAIL'} {name}: {n}")
        bad += n != 0
    script = Path(__file__).parent / f"check_{v.name}.py"
    if script.exists():
        r = subprocess.run([sys.executable, str(script), str(sch)], capture_output=True, text=True)
        for line in r.stdout.splitlines():
            if line.startswith("FAIL"):
                print(line)
        print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "no output from " + script.name)
        bad += r.returncode != 0
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1]) else 0)
