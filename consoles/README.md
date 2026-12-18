# Consoles

One folder per **model**; inside, one folder per **platform** (SoC family) with a complete board design.
Revisions of a board are git tags plus frozen snapshots in `releases/`, not folders
([../docs/architecture.md](../docs/architecture.md)).

| Model | Platforms | Status |
| --- | --- | --- |
| [h1](h1/) | `s3` | rev 1 designed, not ordered |

## Adding a model

```
consoles/<model>/
  README.md                what the model is
  <platform>/
    kicad/ docs/ case/ fab/ releases/
    fab.json               export settings for tools/export_fab.py
```

Start from the closest existing board by copying its folder, then fix the library paths if the depth changed.
Keep the firmware profile name in step: `<model>_<platform>_r<N>`.
