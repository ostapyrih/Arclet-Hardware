#!/usr/bin/env python3
"""Netlist audit for consoles/h1/p4: power pins, decoupling counts, strapping, floating inputs.

Usage: python3 tools/check_p4.py [consoles/h1/p4/kicad/arclet_h1.kicad_sch]
Needs kicad-cli. Exit code 1 when any check fails. It audits the netlist against the Espressif
ESP32-P4 schematic checklist; it does not replace reading that checklist or a review.
"""
import re, subprocess, sys, tempfile, os, collections

KICAD = os.environ.get("KICAD_CLI", "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")
sch = sys.argv[1] if len(sys.argv) > 1 else "consoles/h1/p4/kicad/arclet_h1.kicad_sch"
out = tempfile.mktemp(suffix=".xml")
subprocess.run([KICAD, "sch", "export", "netlist", "--format", "kicadxml", "-o", out, sch], check=True, capture_output=True)
xml = open(out).read()
nets = {}
for m in re.finditer(r'<net code="\d+" name="([^"]+)"[^>]*>(.*?)</net>', xml, re.S):
    nets[m.group(1).lstrip("/")] = re.findall(r'<node ref="([^"]+)" pin="([^"]+)"', m.group(2))
vals = dict(re.findall(r'<comp ref="([^"]+)">\s*<value>([^<]*)</value>', xml))
pin_net = {}
for n, nodes in nets.items():
    for ref, pin in nodes:
        pin_net[(ref, pin)] = n
fails = []
def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok: fails.append(msg)

# 1. every P4 supply pin on the right rail (Espressif checklist)
P4 = {"+3V3": [9, 21, 62, 75, 77, 85, 96, 101, 102], "VDD_HP": [26, 54, 76, 91], "VDDO_FLASH": [30, 71],
      "VDDO_PSRAM": [59, 67, 72], "VDDO_3": [73], "VDDO_4": [74], "VDD_MIPI": [41]}
for rail, pins in P4.items():
    bad = [p for p in pins if pin_net.get(("U1", str(p))) != rail]
    check(not bad, f"U1 {rail} pins {pins} -> {'ok' if not bad else 'wrong: ' + str(bad)}")

# 2. decoupling: caps per rail (min count, min total uF)
def cap_uF(v):
    m = re.match(r"([\d.]+)\s*(p|n|u|µ)?F?", v.strip(), re.I)
    return float(m.group(1)) * {"p": 1e-6, "n": 1e-3, "u": 1, "µ": 1}.get((m.group(2) or "u").lower(), 1) if m else 0
need = {"+3V3": (13, 1.0), "VDD_HP": (5, 20.0), "VDDO_FLASH": (4, 2.0), "VDDO_PSRAM": (5, 3.0), "VDD_MIPI": (3, 1.0)}
for rail, (cnt, uf) in need.items():
    caps = [r for r, _ in nets.get(rail, []) if r.startswith("C")]
    total = sum(cap_uF(vals.get(r, "0")) for r in set(caps))
    check(len(set(caps)) >= cnt and total >= uf, f"{rail}: {len(set(caps))} caps, {total:.1f} uF (need >= {cnt}, >= {uf} uF)")

# 3. strapping GPIO34..38 (pins 65,66,68,69,70): only GPIO35 BOOT is used, with a pull-up
check(pin_net.get(("U1", "66")) == "BOOT" and any(r == "R50" for r, _ in nets.get("BOOT", [])), "GPIO35 (BOOT) has pull-up R50 and button")
for p, g in ((65, 34), (68, 36)):
    check(pin_net.get(("U1", str(p)), "").startswith("unconnected"), f"GPIO{g} left unused")

# 4. every ESP-Hosted SDIO line to the C6 has a pull-up and a matching pin
sdio = {"C6_CLK": (19, 25), "C6_CMD": (20, 24), "C6_D0": (15, 26), "C6_D1": (16, 27), "C6_D2": (17, 28), "C6_D3": (18, 29)}
for n, (p4, c6) in sdio.items():
    ok = pin_net.get(("U1", str(p4))) == n and pin_net.get(("U11", str(c6))) == n
    check(ok, f"{n}: P4 pin {p4} <-> C6 pin {c6}")
for n in ("C6_CMD", "C6_D0", "C6_D1", "C6_D2", "C6_D3"):
    check(any(r.startswith("R") for r, _ in nets.get(n, [])), f"{n} has a pull-up")

# 5. flash chain and DCDC feedback
for n in ("FLASH_CS", "FLASH_CK", "FLASH_D", "FLASH_Q", "FLASH_WP", "FLASH_HOLD"):
    check(any(r.startswith("R") for r, _ in nets.get(n, [])), f"{n} has its series 0R")
check(any(r == "R47" for r, _ in nets.get("DCDC_FB", [])) and any(r == "R48" for r, _ in nets.get("DCDC_FB", [])), "DCDC_FB divider R47/R48")
check(pin_net.get(("U9", "3")) == "DCDC_SW" and pin_net.get(("L2", "2")) == "VDD_HP", "DCDC: U9 SW -> L2 -> VDD_HP")

# 6. nets with a single pin (floating stubs), ignoring declared no-connects
single = [n for n, nodes in nets.items() if len(nodes) == 1 and not n.startswith("unconnected")]
check(not single, f"no single-pin nets {single if single else ''}")
print(f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
