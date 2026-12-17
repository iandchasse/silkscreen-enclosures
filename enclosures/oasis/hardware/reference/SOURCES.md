# Vendor reference files not in this repo

These are the panel maker's documents. They are not ours to redistribute, so they are not in git (`../../.gitignore`
excludes `hardware/reference/*.pdf`). The build does not read them: the numbers taken from them are in `src/params.py`
(`PANELS`) and `panel-576.json` (the 5.76's drawing, as vectors, extracted from the PDF).

| File (put it here, in `hardware/reference/`) | What | Where to get it | sha256 of the copy used |
|---|---|---|---|
| `GDEH0576T81.pdf` | Good Display's mechanical drawing of the 5.76" GDEH0576T81 e-paper panel | Good Display (good-display.com) or your panel's seller | `c94411ed2336e2664e6e756a053f4b7d33cf7e577747645d9dc4950c36a7827c` |
| `GDEY075T7.pdf` | Good Display's mechanical drawing of the 7.5" GDEY075T7 e-paper panel (`params.py` takes the outline, active area and tolerances from its page 7) | Good Display (good-display.com) or your panel's seller | `9c161c2cbdb70806875415a6456b0579201a4e1963f4b94edbce3afe7ca933ce` |

`hardware/board/cache/` (one solid per reference designator) is not in git either: `src/hw.py` rebuilds it from
`hardware/board/board.step` on the first build.
