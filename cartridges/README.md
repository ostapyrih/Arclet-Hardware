# Cartridges

**Not started.** This is where cartridge designs will live: the board, the shell and the label/artwork, one folder per
cartridge type, with its own revisions (`<type>_r<N>`) cut the same way as a console board
([../docs/releases.md](../docs/releases.md)).

A cartridge fits a console only through a versioned interface in [`../common/interfaces/`](../common/interfaces/);
a cartridge lists the interface version it implements. Define that interface first.

```
cartridges/<type>/
  README.md
  kicad/  docs/  case/  fab/  releases/       same shape as consoles/<model>/<platform>/
```
