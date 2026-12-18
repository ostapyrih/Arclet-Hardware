#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Refill all copper zones of a board and save it (needed before plotting Gerbers).

Run with the Python that ships with KiCad (it has pcbnew), from outside the repo's board folders:

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \\
        tools/refill_zones.py consoles/h1/s3/kicad/arclet_h1.kicad_pcb
"""
import sys
import pcbnew

if len(sys.argv) != 2:
    sys.exit(__doc__)
board = pcbnew.LoadBoard(sys.argv[1])
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(sys.argv[1], board)
print("zones filled:", [(z.GetNetname(), z.GetLayerName()) for z in board.Zones()])
