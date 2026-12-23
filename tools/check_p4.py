#!/usr/bin/env python3
"""Netlist audit for consoles/h1/p4: power pins, decoupling counts, strapping, floating inputs.

Usage: python3 tools/check_p4.py [consoles/h1/p4/kicad/arclet_h1.kicad_sch]
Needs kicad-cli. Exit code 1 when any check fails. It audits the netlist against the Espressif
ESP32-P4 schematic checklist; it does not replace reading that checklist or a review.
"""
import collections, os, re, shutil, subprocess, sys, tempfile

KICAD = os.environ.get("KICAD_CLI") or shutil.which("kicad-cli") or "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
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
P4 = {"+3V3": [9, 21, 51, 62, 75, 77, 85, 96, 101, 102], "VDD_HP": [26, 54, 76, 91], "VDDO_FLASH": [30, 71],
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
check(pin_net.get(("U1", "66")) == "BOOT" and any(r == "R50" for r, _ in nets.get("BOOT", [])), "GPIO35 (BOOT) has pull-up R50")
check(pin_net.get(("SW4", "1")) == "BOOT", "HOME button is on GPIO35: held during a reset it starts the download mode")
check(pin_net.get(("U1", "65"), "").startswith("unconnected"), "GPIO34 left unused")


def pulled(net, rail):
    """a resistor goes from net to rail"""
    return any(r.startswith("R") and pin_net.get((r, "1" if p == "2" else "2")) == rail for r, p in nets.get(net, []))


# Joint Download boot (USB and UART flashing) needs GPIO35 = 0 AND GPIO36 = 1; GPIO36 floats inside the chip
check(pulled(pin_net.get(("U1", "68"), "?"), "+3V3"), "GPIO36 has a pull-up (needed for download boot)")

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

# 6. USB: serial/JTAG by default, high speed when the firmware raises USB_SEL
def pair(a, b):
    """same net, or joined by one series resistor"""
    na, nb = pin_net.get(a), pin_net.get(b)
    return na and (na == nb or any(r.startswith("R") and nb in (pin_net.get((r, "1")), pin_net.get((r, "2"))) for r, _ in nets[na]))


# FSUSB42 channel A = pins 3 (common), 7 (SEL low), 9 (SEL high); channel B = 4, 6, 8. The channels are identical
# analog switches, so D- runs through the pins the datasheet calls D+ (planar routing). Both must be swapped together.
for name, usb, common, low, high, fs, hs in (("D-", "USB_DM", 3, 7, 9, 52, 49), ("D+", "USB_DP", 4, 6, 8, 53, 50)):
    check(pin_net.get(("U12", str(common))) == usb, f"USB switch common {name} on {usb}")
    check(pair(("U1", str(fs)), ("U12", str(low))), f"USB {name}: P4 pin {fs} (serial/JTAG) on the SEL-low side")
    check(pair(("U1", str(hs)), ("U12", str(high))), f"USB {name}: P4 pin {hs} (high speed) on the SEL-high side")
check({p: pin_net.get(("J1", p)) for p in ("A6", "B6", "A7", "B7")} == {"A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DM", "B7": "USB_DM"}, "USB-C data pins")
check(pin_net.get(("U12", "10")) == "GND" and pulled("USB_SEL", "GND"), "USB switch enabled, SEL pulled low: flashing works without firmware")

# 7. LEDs: cathode on the open-drain charger outputs
for d, n in (("D1", "CHG_N"), ("D2", "PGOOD_N")):
    check(pin_net.get((d, "1")) == n, f"{d} cathode on {n}")

# 8. C6 stays off unless the P4 drives its enable
check(pulled("C6_EN", "GND"), "C6_EN pulled low")

check(pin_net.get(("U1", "10")) == "C6_EN", "C6_EN on GPIO9, an LP pin that can hold its level in deep sleep")

# 9. power button: wakes the P4 (GPIO0..15 are LP pins), and a long press resets it through U13
check(pin_net.get(("SW3", "1")) == "POWER" and pin_net.get(("U1", "2")) == "POWER", "POWER button on GPIO2 (LP pin, can wake from deep sleep)")
check({p: pin_net.get(("U13", p)) for p in ("1", "3")} == {"1": "EN", "3": "POWER"}, "long-press reset: U13 PB1 on POWER, RST on EN")

# 10. the charger reads a thermistor on the battery, not a fixed resistor
check(pin_net.get(("TH1", "1")) == "TS" and not any(r.startswith("R") for r, _ in nets.get("TS", [])), "charger TS goes to the thermistor pads only")

# 11. Joy-Con 2 stick flex: 1 = X, 2 = supply, 3 = GND, 4 = switch, 5 = Y (each stick is mounted turned)
for j, s in (("J3", "L"), ("J4", "R")):
    want = {"1": s + "Y_RAW", "2": "STICK_VCC", "3": "GND", "4": s + "SW", "5": s + "X_RAW"}
    check({p: pin_net.get((j, p)) for p in want} == want, f"{j}: stick flex pins")

# 12. face buttons: A bottom, B right, X left, Y top
for sw, n in (("SW10", "BTN_A"), ("SW9", "BTN_B"), ("SW12", "BTN_X"), ("SW11", "BTN_Y")):
    check(pin_net.get((sw, "1")) == n, f"{sw} is {n}")

# 13. nets with a single pin (floating stubs), ignoring declared no-connects
single = [n for n, nodes in nets.items() if len(nodes) == 1 and not n.startswith("unconnected")]
check(not single, f"no single-pin nets {single if single else ''}")
print(f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
