# Interfaces

Contracts between products: whatever two sides (console and cartridge, console and dock, ...) must both follow.
An interface is owned by neither side, has a **version**, and is changed only by bumping it.

**Nothing is defined yet.** The first one will be the cartridge connector (pinout, voltage levels, insertion
mechanics, keying, shell envelope). It must exist before the first cartridge design or the first console with a slot.

## Layout (when there is something to put)

```
interfaces/<name>/
  README.md            what it is, versions, change log
  v1.md                the contract: pinout, electrical limits, timing, mechanical envelope
  footprints/          shared connector footprints (and the symbol) for both sides
```

## Compatibility table

| Interface | Version | Implemented by | Supported by |
| --- | --- | --- | --- |
| (none yet) | | | |
