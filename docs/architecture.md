# Repository architecture

This repository will hold several consoles, their revisions and cartridges. The layout answers three
questions up front: **what is shared, what belongs to one console, and what is just a version of it.**

## Vocabulary

| Term | Meaning | Example | Where it lives |
| --- | --- | --- | --- |
| **Model** | a console product line with its own form factor and spec | H1 | `consoles/h1/` |
| **Platform** | the SoC family a board design is built around; a different platform is a different PCB | `s3` (ESP32-S3) | `consoles/h1/s3/` |
| **Revision** | a respin of the *same* board design, numbered | `r1`, `r2` | git tag + `releases/` snapshot |
| **Assembly variant** | the same PCB populated differently (parts left off or swapped) | without microSD | KiCad variant / DNP flags, not a folder |
| **Profile ID** | `<model>_<platform>_r<N>`, the one key shared with the firmware | `h1_s3_r1` | firmware repo `os/boards/h1_s3_r1.cpp` |
| **Cartridge type** | one cartridge design (board + shell), numbered like a board | not started | `cartridges/<type>/` |
| **Interface** | a contract two products must both follow, versioned | cartridge connector | `common/interfaces/` |

A change that needs a new PCB layout *for the same platform* is a new **revision**. A change of SoC (for example an
ESP32-P4 H1) is a new **platform** folder: schematic and layout would be rewritten anyway, so sharing the project
would only tie the two together.

## What is shared and what is not

```
common/                       shared: the rule is "used by two products, or a contract between them"
consoles/<model>/             what makes this console this console (spec, form factor, controls, case language)
consoles/<model>/<platform>/  one concrete board: project, pin map, BOM, fab pack, case hand-off
cartridges/<type>/            independent products with their own revisions
```

| Thing | Level | Why |
| --- | --- | --- |
| KiCad symbols and footprints (`arclet`, `arclet_conn`) | `common/kicad/` | one stick or speaker footprint for every board; fixing it fixes all of them |
| Reusable circuit blocks (power path, stereo audio, switched stick supply, ...) | `common/blocks/` | the notes and the lessons are shared; the drawn schematic is copied into the board that uses it (see below) |
| Cartridge connector, slot mechanics, any dock or link between products | `common/interfaces/` | both sides must agree; owned by neither |
| Export and maintenance scripts | `tools/` | same JLCPCB flow for every board |
| Console spec, controls, form factor, case brief | `consoles/<model>/` and `<platform>/docs/` | specific to the product |
| Schematic, PCB, pin map, BOM, fab pack, board STEP | `consoles/<model>/<platform>/` | specific to the board |

**Promotion rule.** A part, block or file stays inside the product that created it until a second product needs it
(or until it becomes a contract). Then it moves to `common/` in its own commit. Do not pre-share things "because
the next console might use them": the first user gets the wrong abstraction.

**Why blocks are notes, not shared KiCad sheets (for now).** Hierarchical sheets shared between projects would make
a change to one block silently alter every released board. Until there are at least two boards that really reuse a
block, the H1 schematic stays flat and `common/blocks/` records what each block is and what was learned. When a
block is reused, it is extracted into a sheet in `common/` and pinned per board by git tag.

## Revisions: one working copy, frozen releases

- The variant folder always holds the **head** of that board's design. A revision is not a copy of the folder.
- A revision is **cut when a board is ordered**: tag `<profile-id>` (for example `h1_s3_r1`) and copy the exact order
  pack to `releases/<profile-id>/` (see [releases.md](releases.md)). Anything older is reproducible from the tag.
- The next respin continues in the same folder; the changes live in git history. The firmware profile
  `h1_s3_r2` appears in the firmware repo only when `r2` exists.
- A bug fix for a revision that is already built, while the next one is in progress, goes on a branch
  `<profile-id>-fixes` made from its tag.

## Cartridges and consoles evolve separately

A cartridge fits a console only through an **interface** in `common/interfaces/`. Each interface has a version;
a console lists the versions it supports and a cartridge the version it implements. A compatibility table in that
folder is the single place to see what fits what. Neither side may change the interface without bumping it.

## Firmware relationship

The firmware repository does not need this one to build. The link is the **profile ID** and the pin map:

- the pin map of a board (`<platform>/docs/*pinmap*.md`) is the source of truth for the firmware's board file;
- when a board revision changes a pin, the firmware profile is updated in the same change set (two commits, two repos);
- dev boards and third-party boards (breadboard, Heltec, Kodeck, ...) are **not** our designs: they stay as
  firmware profiles only and have no folder here. If we ever derive our own board from one, it gets a model here.

## Conventions

- **Naming.** Folders: lower case, `h1`, `s3`. KiCad projects are named by model (`arclet_h1`); revision lives in git
  and in the board's silkscreen text, not in the file name.
- **Libraries.** Projects use `${KIPRJMOD}`-relative paths into `common/kicad/`; no absolute paths anywhere. The
  libraries are referenced by nickname (`arclet`, `arclet_conn`), so a board keeps working if a file is moved.
- **Generated files.** `fab/` is generated by `tools/export_fab.py` and committed (small, and it is the order
  record). The unpacked `fab/gerbers/` is ignored. KiCad locks, local history, MCP backups and `.kicad_prl` are ignored.
- **Every assembled symbol has an `LCSC` field.** The export fails loudly if one is missing.
- **Third-party material.** Datasheets and vendor drawings are not copied in; keep the source URL in the notes. A file
  derived from someone else's work keeps their licence notice next to it (see `LICENSING.md`).
- **Language.** New documents in English; the existing H1 board notes are Ukrainian and will be translated as they
  are revised.
