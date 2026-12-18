# SPDX-License-Identifier: MIT
"""Fault injection for tools/tests/gym.py. Run with KiCad's own Python:

    python3 mutate_pcb.py <board.kicad_pcb> <mutation>

Each mutation damages a copy of the board in one specific way that a check must catch.
"""
import sys
import pcbnew

path, kind = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(path)
mm, fm = pcbnew.ToMM, pcbnew.FromMM
tracks = [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"]
vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]

if kind == "delete_track":          # break one routed connection
    t = next(t for t in tracks if t.GetNetname() == "/SD_CLK" and mm(t.GetLength()) > 3)
    b.Remove(t)
elif kind == "short_nets":          # a track between two pads of different nets
    a, c = b.FindFootprintByReference("C30"), b.FindFootprintByReference("C60")
    pa, pc = a.Pads()[0], c.Pads()[0]
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(pa.GetPosition()); t.SetEnd(pc.GetPosition())
    t.SetLayer(pcbnew.F_Cu); t.SetWidth(fm(0.2)); t.SetNetCode(pa.GetNetCode()); b.Add(t)
elif kind == "thin_track":          # below the fab minimum of 0.1 mm
    next(t for t in tracks if t.GetNetname() == "/SD_CMD").SetWidth(fm(0.05))
elif kind == "tiny_via":            # drill below the fab minimum
    v = vias[0]; v.SetWidth(fm(0.35)); v.SetDrill(fm(0.1))
elif kind == "overlap_parts":       # two parts on top of each other
    b.FindFootprintByReference("C31").SetPosition(b.FindFootprintByReference("C30").GetPosition())
elif kind == "off_board":           # part outside the board outline
    b.FindFootprintByReference("C32").SetPosition(pcbnew.VECTOR2I(fm(300), fm(300)))
elif kind == "missing_part":        # on the schematic but not on the board
    b.Remove(b.FindFootprintByReference("C33"))
else:
    sys.exit("unknown mutation " + kind)
b.Save(path)
