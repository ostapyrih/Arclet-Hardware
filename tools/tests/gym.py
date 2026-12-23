#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Gym for the checks: does tools/check_all.py really fail on broken boards?

    python3 tools/tests/gym.py [consoles/h1/p4]

It copies the board into a scratch tree, applies one fault at a time (a deleted track, a short, a
removed decoupling capacitor, a renamed power net, ...) and runs check_all.py on the damaged copy.
The baseline must pass and every mutant must fail with the failure it was built to cause.
A mutant that still passes means the check is blind to that kind of fault.

Limits: the baseline is our own board, not an independent known-good design (KiCad's stock
templates have unrouted nets, so they cannot serve), and the faults are ones we thought of.
"""
import os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_MAC_PY = "/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
KICAD_PY = os.environ.get("KICAD_PYTHON") or (_MAC_PY if os.path.exists(_MAC_PY) else "/usr/bin/python3")


def block(text, start):
    """Balanced (...) block that opens at text[start]."""
    depth, i = 0, start
    while True:
        c = text[i]
        depth += (c == "(") - (c == ")")
        i += 1
        if depth == 0:
            return start, i


def drop_symbol(sch, ref):
    t = sch.read_text()
    i = t.index(f'(property "Reference" "{ref}"')
    s, e = block(t, t.rindex("\n\t(symbol", 0, i) + 1 + 1)
    sch.write_text(t[:s] + t[e:])


def rename_label(sch, name, new):
    t = sch.read_text()
    m = re.search(r'\((?:global_)?label "%s"' % re.escape(name), t)
    sch.write_text(t[:m.start()] + m.group(0).replace(name, new) + t[m.end():])


def drop_power_flags(sch):
    t = sch.read_text()
    while '(lib_id "power:PWR_FLAG")' in t:
        i = t.index('(lib_id "power:PWR_FLAG")')
        s, e = block(t, t.rindex("\n\t(symbol", 0, i) + 2)
        t = t[:s] + t[e:]
    sch.write_text(t)


def corrupt(pcb):
    pcb.write_text(pcb.read_text()[:2000])


# name -> (what changes, how, text the check output must contain)
MUTANTS = {
    "unrouted":      ("a routed SD_CLK track deleted", ("pcb", "delete_track"), "FAIL unrouted"),
    "short":         ("a track joins two different nets", ("pcb", "short_nets"), "FAIL DRC errors"),
    "thin_track":    ("a 0.05 mm track", ("pcb", "thin_track"), "FAIL DRC errors"),
    "tiny_via":      ("a 0.1 mm via drill", ("pcb", "tiny_via"), "FAIL DRC errors"),
    "overlap":       ("two capacitors on top of each other", ("pcb", "overlap_parts"), "FAIL DRC errors"),
    "off_board":     ("a capacitor 300 mm away", ("pcb", "off_board"), "FAIL parts outside"),
    "missing_part":  ("C33 only on the schematic", ("pcb", "missing_part"), "FAIL schematic/board"),
    "corrupt_board": ("a truncated board file", ("fn", corrupt, "pcb"), None),
    "no_decoupling": ("VDD_HP caps C43-C47 removed", ("fn", lambda s: [drop_symbol(s, f"C{n}") for n in range(43, 48)], "sch"), "FAIL"),
    "bad_rail":      ("a VDD_HP label renamed", ("fn", lambda s: rename_label(s, "VDD_HP", "VDD_HPX"), "sch"), "FAIL"),
    "no_boot_pullup": ("R50 (BOOT pull-up) removed", ("fn", lambda s: drop_symbol(s, "R50"), "sch"), "FAIL"),
    "no_sdio_pullup": ("R40 (SDIO pull-up) removed", ("fn", lambda s: drop_symbol(s, "R40"), "sch"), "FAIL"),
    "no_power_flags": ("all PWR_FLAGs removed", ("fn", drop_power_flags, "sch"), "FAIL ERC"),
}


def make_tree(variant, tmp):
    dst = tmp / variant
    shutil.copytree(ROOT / variant / "kicad", dst / "kicad")
    shutil.copytree(ROOT / "common", tmp / "common")
    return dst


def run_check(dst):
    r = subprocess.run([sys.executable, str(ROOT / "tools/check_all.py"), str(dst)], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def one(args):
    variant, name = args
    with tempfile.TemporaryDirectory() as t:
        dst = make_tree(variant, Path(t))
        pcb = next((dst / "kicad").glob("*.kicad_pcb"))
        if name != "baseline":
            what, (kind, *rest), expect = MUTANTS[name]
            if kind == "pcb":
                subprocess.run([KICAD_PY, str(ROOT / "tools/tests/mutate_pcb.py"), str(pcb), rest[0]], capture_output=True, check=True)
            else:
                fn, which = rest
                fn(pcb.with_suffix(".kicad_sch") if which == "sch" else pcb) if fn is not corrupt else corrupt(pcb)
        code, out = run_check(dst)
    return name, code, out


def main(variant):
    names = ["baseline"] + list(MUTANTS)
    with ThreadPoolExecutor(3) as ex:
        results = list(ex.map(one, [(variant, n) for n in names]))
    bad = 0
    for name, code, out in results:
        if name == "baseline":
            ok = code == 0
            what = "unchanged board must pass"
        else:
            what, _, expect = MUTANTS[name]
            ok = code != 0 and (expect is None or expect in out)
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name:15} {what}")
        if not ok:
            print("     exit", code, "|", " / ".join(l for l in out.splitlines() if l.startswith(('FAIL', 'ok')))[:240])
    print(f"{len(results) - bad}/{len(results)} behave as expected")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1] if len(sys.argv) > 1 else "consoles/h1/p4") else 0)
