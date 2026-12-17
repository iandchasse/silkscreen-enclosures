# Handoff: the Silkscreen Oasis cases (5.76" and 7.5")

For the next agent. This file is the map: what the project is, how it is built and checked, why the design is the way
it is, and what is still open. `README.md` is the full record (every round, every number, newest first); read the
section of a round before you touch what it changed. This folder is `enclosures/oasis/` of the silkscreen-enclosures
repo (until 2026-12-16 it was a separate folder outside any repository). It is its own design family, AI-assisted, its
current round unprinted: the repo's `enclosures/make_plates.py` supplies the plate writer and the repo's root `CLAUDE.md` the house
rules (its line on `enclosures/oasis` says which of them differ here).

State (2026-12-14): **v6 round 8**: Ian printed round 7 and SW5 / SW7 would not go down; round 8 moves their rods
(README "v6 round 8"). Built, checked and sliced on both sizes, **not yet printed**; round 8 had no separate verifier.
Round 7's verifier and its one fix round are README "The verifier, and the fix round".

## 1. What it is

Two cases, one code base, for the unmodified Silkscreen PCBA (ESP32 e-paper hub, ~60 x 100 mm board) behind a 5.76" or
a 7.5" e-paper panel. The board stands across the panel's short axis; its four bottom-edge switches (SW9 Back, SW8 OK,
SW3, SW2) become the four chin keys; the case is held by its side like a Kindle Oasis: a thin plate over the screen, a
spine over the board, a hump (the grip) along the chin. USB-C (J1) is reached through the +X side with no extension
cable; the board's five edge switches (SW1, SW4, SW10, SW5, SW7) become side keys in the spine's edges.

The owner is Ian (idc LLC). His rules, which hold for every change:
- Parts fit as printed: no sanding, no tuning prints, and never ask him to measure anything.
- No supports. Bought hardware is screws only: M2 socket head (ISO 4762); a pan head must fit too.
- Pictures first for anything visible outside. He judges by pictures and by printing.
- Verify with OrcaSlicer-CLI G-code read-backs (what the slicer lays), not only CAD. Use his real G-code when it exists.
- A new check must FAIL on the old design and PASS on the new one, shown both ways.
- One verifier, at most one fix round. Never present a hypothesis as the cause; give him the one cheap test or photo
  that decides it.
- He prints on an Elegoo Centauri Carbon 2 (CC2) from `print/cc2-local/*.3mf`; the public files are OrcaSlicer generic.

## 2. Hardware per case (round 7)

- **5 x M2 x 12** socket head: three through the grip (its two ends and the middle, x 30) into the tub's bosses, two at
  the board's H3 / H4 holes (through the grip, the T cover's posts and the board into the tub's locating bores).
- **2 x M2 x 8** socket head at the spine's far corners: through the T cover's bosses into the tub's pillars.
- Nothing else. The panel, board, 503035 cell (or a thicker one: the room is 7.2 deep) and a USB-C cable are Ian's.
- **SW6 (BOOT)** is DNP on the board but Ian fits it from his next 160 boards (2026-12-14): `params.FITTED_DNP` gives
  it its midplate holes and `checks.fitted_dnp` its body. Its legs are trimmed like J5's and J6's.

## 3. Parts and plates

| Plate | Part(s) | Module | Prints |
|---|---|---|---|
| 1 | tub (the front: Ian's Onshape "Top Plate", the window, the four key tabs and their rods, the seam's tongue) + 4 key caps | `tub.py`, `keycaps.py` | tub face down; caps face down (icons on the bed, two-colour inlays) |
| 2 | back shell ("midframe": the thin plates over the screen, the spine's and hump's walls, the coves, the USB runway, the side keys' slots, the seam's groove) | `back.py` | **inverted**, seam face on the bed |
| 3 | T cover (the spine's and hump's roof; the five side keys print in it as tabs on living springs; latch arms; board posts) + grip (the hump's outer piece; screw counterbores) | `cover.py`, `sidekeys.py`, `grip.py` | cover outside down; grip cover-side down |
| 4 | midplate (between glass and board: springs, pins) | `midplate.py` | face down |
| 5 | slide cover (front shield that folds into an easel, printed in place on its pin hinge) | `slidecover.py` | outer face down |
| 6 | **in place of plate 1** for the light strip: tub-ls (the tub with notches for silkscreen-light-strip's LEDs) + 4 caps | `lightstrip.py` | as plate 1 |

Frames: the **board frame** (`params.py` header) for all CAD: x along the board's width, y from its bottom edge toward
the far end, z toward the front. Heights that matter: `Z_FRONT` (the face, 5.1 / 5.45), `Z_SEAM` (tub / back shell,
1.5 / 1.45), `LID_FLOOR_IN` (-5.5, the T cover's inner face), `Z_BACK` (-6.7), `Z_HUMP` (the grip's top). Every part
designs its heights in **whole 0.2 layers from its own bed** (tub from `Z_FRONT` down, back shell from `Z_SEAM`, T cover
from `Z_BACK`): `tub.tz`, `back.bz`, `lid.lid_z`. A height on a layer's mid-plane flips between slices; don't.

## 4. Environment and the build

- Python: a 3.11 venv made from `requirements.txt` (on Ian's machine, the shared 4.26 venv named in the repo's
  `CLAUDE.local.md`). Always `-B`. Set `OASIS_SIZE=576` or `750` per run; run from this folder (`enclosures/oasis`).
- OrcaSlicer CLI: `C:\Program Files\OrcaSlicer\orca-slicer.exe` (`slice.ORCA`), CC2 presets from its profiles folder.
- `plates3mf.py` imports `make_plates.py` from `$SILKSCREEN_ENCLOSURES` (default: the repo's root, two levels up from this
  folder, so `enclosures/make_plates.py`); it is used as a library and never edited. The plate files it writes go to the
  repo's `print/` (public) and `print/cc2-local/` (Ian's, git-ignored), not into this folder.
- One heavy process (CAD build or slicer) at a time. Write long runs to a log file; never pipe them into
  `Select-Object -First` (it kills the process).

The chain, per size (times on this machine):

| Step | Command | Writes | Time |
|---|---|---|---|
| 1 | `src/build.py` (`--no-build` reuses the STLs: checks and pictures only) | `out/<size>/stl`, `print`, `step`, `checks.json`, `report.json`, `pictures/` | 2 min |
| 2 | `src/lightstrip.py` (tub-ls is cut from `tub.build()`: re-run after any tub change) | `out/<size>/light-strip`, `lightstrip.json`, `print/tub-ls.stl` | 2 min |
| 3 | `src/slidecover.py` | the slide cover's STLs, `slidecover.json`, pictures | 2 min |
| 4 | `src/slice.py` (all parts; `--readback-only`, or name parts) | `out/<size>/slice/*.gcode`, `slice.json` | 6 min |
| 5 | `src/plates3mf.py` (both sizes, both printers; slices every plate) | the repo's `print/silkscreen-oasis-*-plates.3mf` and `print/cc2-local/silkscreen-oasis-*-plates.3mf`; the slices in `out/plates/` | 1.5 min |
| 6 | `src/inlay_switch.py` (both sizes, both printers) | `out/<size>/inlay_switch.json` | 4 min |
| - | `src/rigidity.py` (Pass 3 numbers, run when the shell or cover's structure changes) | `rigidity.json` | |

`build.py` prints `all checks pass` or the failing checks. `slice.json`'s per-part `readback.ok`, `as_printed.*_ok` and
`support_read` must all be true. Run 3 after 1 even if the slide cover didn't change: its checks run against the new
device. **The slide cover must stay byte-identical unless Ian asks** (he called round 6 "amazing"): hash
`out/<size>/stl/slidecover*.stl` and `print/slidecover*.stl` before and after.

## 5. How it is checked (what to keep green)

CAD (`checks.py`, on the exported meshes with manifold3d; the table in README "How it was checked"):
`static` (no part in another outside `designed_zones`), `corridor`, `seam_press`, `front_keys`, `keycaps`,
`keycap_icons`, `caps_either_way`, `fpc`, `usb`, `sidekeys`, `board_screws`, `board_held`, `cover_holds`, `far_screws`,
`thin_walls`, `battery_room`, `lead_tips`; plus `slidecover.json` and `lightstrip.json`.

G-code (`slice.py`, the CC2 presets, every part sliced alone, read back in the board frame via `_bed_offset` /
`_print_xy`): per part `readback` rows (tub: rim, slits, hinge layers, noses and shoulders, rod ends, sockets, far
pillars, seam ribs; back shell: walls, plate, key pockets and stops; T cover: posts, far seats and bosses, logo, side
keys, USB hole; grip: seats; caps: icon recess, ribs and guide, reach; slide cover: fold gap, stop, click), the
`as_printed` stack (the cover's home, every screw's thread as laid, the far bosses on the pillars, the caps' rib fit),
and `support_read` (what every bead stands on).

Plate files: `plates3mf.py` slices every plate (exit 0, filament 1 only); `inlay_switch.py` reads the two-colour switch
(OFF = the no-inlay control; ON = filament 2 only in the inlays, covering them; round 7: each key cap's icon at least
83 % on both layers; the CAD rule `checks.keycap_icons` is the real gate for thin strokes, since a stroke laid as one
collapsed loop still covers well).

Tools for evidence: `thin.py` (thin-wall scan of any STL, layer by layer), `nose_read.py` (the noses from any tub
G-code), `plate_fit.py` (where a part sits in one of Ian's multi-part G-codes), `inlay_switch.tool_lines` (any G-code's
extrusion by tool, role, width), `compare_plate.py` (Ian's plate against the tub), `support_read.py`.

**Ian's real G-code** is in `out/ian-prints/` (copied from ElegooSlicer's `%TEMP%\elegooslicer_model\...` before the
window closes: see the repo's `CLAUDE.local.md`). The newest: Dec 13 10:51 (`.0` the round-6 slide cover,
`.1` sixteen two-colour key caps). Read them before diagnosing anything he reports.

## 6. Why the design is the way it is (by area)

**Shape (v2-v3).** A sculpted back can't print in one piece without supports, so the back is two parts: the back shell
(printed inverted so every outside surface is a top surface) and the T cover (printed outside down). The thin zones over
the screen are THIN_T plates; the spine and hump stand behind them with R_COVE coves (Ian's sketch: hump, flat, fillet).
Plan corners R5; the front's edge a bed chamfer rounded R2.5 (round 5).

**Seam (v2, round 5, round 7).** The tub's walls carry a tongue (`SEAM_TONGUE`) into a groove in the back shell's bed
face (a 45-degree gable: inverted, its floor is a roof). Round 5 put crush ribs (`SEAM_RIB`, 0.12 proud) on the
tongue so the shell presses on. Round 7 stops the tongue and groove short of the device's corners (`_corner_trim`):
round 6's groove left a 0.16 sliver at the far corners and, on the 5.76, ran within 0.1 of the R5 round. Shorter runs
drop ribs without any rib failing, so `seam_press` also holds the count (`SEAM_RIB['min_ribs']`, 21 / 23).

**Front keys (v4-v6, round 7).** Ian's design: each key is a tab in the skin (a U slit) that hinges at its screen-side
root (a 0.6 flexure, `HINGE`), with a rod hanging behind it whose nose swings +Y into the switch's plunger (a lever:
no crank, no rod through the case). v5: the nose rests on the TS365ZJ's plunger ("grazing"), with the tolerances
shared by the flexure (`checks._rest`). Round 4: slits 0.8 (Ian: keys caught). Round 7 (Ian: "the rod itself gets
stuck on the switches"): the nose is 3.0 wide on the plunger's middle (it was the rod's 5.2, landing on the switch's
housing beside the plunger as a hard stop and scrubbing down it), the rod's body steps back 0.6 below the cap's socket,
the stroke ends on the switch's own stop, and the tabs grow 0.2 into the slit (0.6). The caps' width follows Ian's
`KEY_HALF`, not the grown tab. Round 9 (keys still stuck under force): the hinge line moved toward the chin (`KEY_CUT`
4.2 / 1.5), the flexure shortened (4.0 / 3.5), the nose 0.1 off the plunger (`FRONT_GAP`), the 5.76's caps 1.4 shorter.
The slide cover's pockets no longer follow the caps: they are cut from `keycaps.plan_pockets` (round 8's plan, frozen in
`params.SLIDE_CAPS`), which round 9's caps lie inside.

**Key caps (v4, v6 rounds 1-3, round 7).** A plate over the tab with an icon inlay, on a solid post (v4's tines
snapped) in a socket in the rod, held by four crush ribs. Reversible (round 3: symmetric about the post, for either
hand; arrows up / down). Round 7: the ribs only on the post's last 2.0 (it goes 2.0 in on its clearance first), 0.8 x
0.25; icons with 1.1 strokes, up to 3.9 tall (Ian's two-colour caps printed 0.7 strokes as single lines).

**Side keys (v6).** Tabs of the T cover's spine edge on printed living springs (`sidekeys.py`, `sidekey_mech.py`),
pressed straight or diagonally; no rails, no loose parts. Notches in the back shell's walls, ledges as stops.

**Screws (v3, v4, v6, round 7).** Grip screws (M2 x 12) through the grip and T cover into the tub's bosses with the
4.26's relief (THREAD_TARGET 3.6 of thread, the rest clearance). v6: two more at H3 / H4 locate the board. Round 7:
the grip's mid screws at x 1 / 59 (5.76) and -10 / 70 (7.5) removed (Ian: redundant beside H3 / H4). Far screws
(v4, M2 x 8): Ian's v3 back lifted at the far end, so two screws at the spine's far corners. Round 7 (Ian: "too tight",
"break off the posts"): the T cover's boss now bears on the tub's pillar end (a compression column; v4-v6 left a gap
and the screw pulled the pillar across its layers), the pillar is 4.2 (3.7), the bores 0.35 / 0.3 a side (0.2). The
7.5's pillar is cut flat on its glass side: `FAR_Y` is frozen at v4's d3.7 rule (`FAR_PILLAR_AXIS_D`) because on the
7.5 it sets `OUT_Y1`, the outline, which the slide cover fits.

**T cover hold (v4, v6).** Latch arms on the cover catch pockets in the back shell's walls (`joint.cover_latches`,
SNAP), every free stretch, the far wall too (v6: the cover bowed between the far screws).

**USB-C (v3, v6).** A runway in the +X plate and a notch in the wall; v6 frames the port in a bezel all round
(`checks.usb`: both board revisions, the plug's slide and lift, the longest overmold).

**Slide cover (v4-v6 round 6).** A front shield that slides on from the far end and snaps at the chin corners (10 / 14
N to pull off), and folds on a printed-in-place pin hinge into an easel (stops at 87 degrees on a catch, released by
pushing its top; stops just past flat). Everything about it is in README rounds 5 and 6; leave it alone unless asked.

**Light strip (2026-12-13).** `tub-ls`: the tub with notches in the screen's left border for silkscreen-light-strip's
LEDs, one-layer pockets over their pads, a drop corridor on the 5.76; cuts only, nothing thicker. Its geometry comes
from `lightstrip.py`'s PAD/strip numbers; the strip itself is a separate repo.

**Branding (v4).** The wordmark and icon on the T cover and the slide cover, and the caps' icons, are recesses two
layers deep with inlay bodies that the plate files carry as modifier parts with no setting (one colour as shipped; two
clicks per inlay in OrcaSlicer make them filament 2).

## 7. Round 7 in one table

| Ian (2026-12-13) | Found | Changed | Check (fails round 6, passes round 7) |
|---|---|---|---|
| M2 x 8 holes too tight; screws break the posts | bores 0.2 a side; the pillar stopped 0.2 short of the boss, so the screw pulled it in tension (8.5 mm2 of layer bond) | boss on pillar end; pillar 4.2; bores 0.35 / 0.3; slivers dropped | `far_screws.column` (measured), `thin_walls`, `as_printed.far_screws` |
| midframe corners too thin | thin.py: 0.16 slivers at the seam's far corners | tongue / groove stop short of the corners | `thin_walls` |
| keys stick on the switches; bigger tabs; full force | 5.2 nose wider than the 3.7 plunger, a designed stop on the housing | 3.0 nose on the plunger, body stepped back, tabs +0.2 | `front_keys` (nose inside the plunger, sweep to the switch's stop), tub read-back (nose, shoulders, slits) |
| caps don't snap consistently, arrows worse | his tub's four sockets and his 16 caps' posts laid alike: no per-key cause in the G-code (unproven) | ribs only on the last 2.0; bigger ribs | keycap read-back (ribs and guide as laid), `as_printed.key_caps` |
| icons too small for two colours | his caps: every icon laid as one closed loop one bead wide (0.7 strokes collapsed, arrowheads hollow) | 1.1 strokes, larger icons | `keycap_icons` (all four round-6 icons fail), `inlay_switch` per-icon 83 % (round 6's arrows 77 %) |
| remove the redundant screw posts (5 x M2 x 12) | - | mids at x 1 / 59 (-10 / 70) removed | `far_screws.grip_screws` count 3 (+ H3 / H4) |
| (after the build) the two-key side's keys don't press | the drawing, his printed T cover and back shell, and the key model (on the MJTP1117) showed nothing on that side | round 8, below | - |

Round 8 (2026-12-14, "won't go down"; "the rod sits on the top of the plunger"): the side keys had only ever been drawn
on the MJTP1117; Ian's TS365ZJ stands 0.28 +-0.2 further out and the -X rods had 0.48 of room. SW5 / SW7's rods and
noses are 0.6 further out in a wall pocket, their 5.76 stops 0.8; SW1 / SW4 / SW10 got 0.6 pockets too (their rods had
0.4 to the wall for a long TS365ZJ to push them); `checks.side_keys` now runs every key on both
switches (README "v6 round 8"). `archive/v6r7-src/` to diff against.

Round 7 did not change the slide cover (byte-identical), the midplate, the side keys or the light strip's cuts.

Round 9 (2026-12-14; front keys stick under force, side keys too, the board shifts): shorter, stiffer front tabs, and
the T cover's H5 pin with crush ribs (`lid.h5_pin`). New checks, both failing on round 8: `front_keys.against_sticking`
and `board_held` (and the cover's `board_pin` read-back). Changed parts: tub, tub-ls, T cover, key caps (README "v6 round
9"). `archive/v6r8-src/` to diff against. No separate verifier ran on round 9.

## 8. Open risks and unproven causes

- **Round 9 is unprinted, and both its causes are unproven.** Front keys: if they still stick, the deciding photo is the
  rod and switch from the chin side, back shell off, key held in. The next lever is four layers (`HINGE['t']` 0.8, which
  needs `FRONT_GAP` about 0.25 to pass the rest rule: a click near 5.5 N). Too stiff: `HINGE['L']` longer by 0.5.
- **The H5 pin's ribs** (0.075 a side into the hole, as drawn). If the T cover won't seat flat there: `H5_PIN['rib_d']`
  2.35 -> 2.3. If the side keys still move the board, the next step is loose plugs as the V50's.

- **The two-key side (SW5, SW7), round 8, unprinted.** The cause given (the TS365ZJ's plunger) rests on the 4.26's spec
  for that switch and was not measured on Ian's board; at its nominal length round 7's rod would have cleared by 0.2,
  so it took a long plunger or a shifted board too. If they still don't go down: a photo from the back with the cover
  just off, showing each rod against its plunger. If they stand in too far or read held: say how far the edge stands
  proud (modelled 0.2-0.8). If they swing without clicking, the plunger is shorter than the TS365ZJ's spec:
  `params.SIDE_G0['SW5'/'SW7']` more negative.
- **Side keys under a hard press on the TS365ZJ** strain their hinges 2.25-2.4 % at 10 N (over 2.2; reported in
  `checks.json`, not gated). If a hinge whitens: a longer flexure (`flex_L`), or a lower stop (`ledge_gap`).
- **Why the keys stuck is unproven.** Round 7 removes the one CAD mechanism found (the nose's sides on the switch's
  housing and bracket, which the board model doesn't carry). If a key still sticks, the deciding photo is the rod and
  switch from the chin side with the back shell off, the key held in.
- **Why caps seated inconsistently is unproven.** No per-key difference in the G-code. The deciding observation: for
  a cap that fails, did it stop part way (too tight) or come off (too loose)? Round 7 guides the post before the ribs
  bite, which addresses jamming against the tab's turn, the likeliest cause of stopping part way. Mind the slicer:
  Ian's ElegooSlicer job laid round 6's ribs 0.14 proud of 0.2 (0.04 a side), where the OrcaSlicer CLI lays them as
  drawn (0.10). Round 7's 0.15 a side in the CLI may be about 0.09 on his printer. Loose caps: raise
  `KEY_CAP['post']['rib_h']`; tight: lower it (the slide cover's pockets don't depend on it).
- **The TS365ZJ's real body.** The datasheet PDF couldn't be read; the envelope (`checks.SWITCH['T']`) is the 4.26's
  spec. The nose's 0.25 margin a side assumes its plunger is 3.7 wide.
- **The far corners** keep 0.5-0.6 of the spine's skin round the far bosses' bores over the top 1.4-1.8, both sizes (as
  round 6; the cell and the board leave the screws no room inward).
- **A corner case of the 5.76's noses:** with the plunger 0.2 short, the lower flank can reach the TS365ZJ's housing at
  0.33-0.43 of its 0.45 stroke, after the click. It assumes the housing opens only as wide as the plunger (datasheet
  unread). If a key feels like it stops short, ease the lower flank in `tub.rod`.
- **The 7.5's far corners** stand 0.05 proud until the far screws draw them (its grids don't meet at the boss's end).
- **J6 (dev header)**: audited, not built (README "The dev header (J6)").
- OrcaSlicer's CLI is not bit-repeatable (about 1 % internal infill run to run); `inlay_switch.off_vs_control`
  re-slices before calling a difference real.

## 9. How to make a change safely

1. Read the README round that last touched the area, and Ian's own G-code if he printed it.
2. Change `params.py` first; every number lives there with the reason beside it (keep that habit: quote Ian).
3. Write the check before the geometry, run it on the old build (`out/` or a copy) and show it fails.
4. Build, re-run lightstrip and slidecover, slice, read back; then plates and the inlay switch if the caps, the logo
   or any plate's parts changed. Keep the slide cover byte-identical.
5. Pictures for anything visible outside (`pictures.py`; `section_plot` takes an `overlay`).
6. Update README (a dated round section at the top, the summary, the tables) and this file.

Gotchas:
- `FAR_Y` and `OUT_Y1` (7.5) derive from `FAR_PILLAR_AXIS_D`: don't tie them to the pillar's real size.
- `keycaps.plan` must not follow the tub's tab (`KEY_TAB_GROW`): it would move the caps. The slide cover's pockets are
  cut from `plan_pockets`; keep new caps inside them or the cover changes.
- `rigid_y` is the cap's frame, not the grown tab's; the flexure's width (`tub.tab_half`) is the grown one.
- The board model carries the MJTP1117; Ian's boards have the TS365ZJ. Check every switch-facing feature on both
  (`checks.SWITCH`, `sidekey_mech.SW`): the side keys missed this until round 8.
- The slicer drops partial layers: design heights on the part's own grid (see section 3).
- `make_plates` turns a small part 90 degrees when it is wider than long (the 5.76's caps since round 9) and refuses its
  inlays; `plates3mf.keep_unturned` puts them back. Turned, the generic Back icon read 82.8 % (the floor is 83).
- A keep-out cut can free a scrap that still passes every width check (the 5.76's far post, round 8): `one_piece`
  counts bodies.
- `keycap_icons` passes shapes that don't read (round 7's first Back arrowhead was a knob). After any glyph change,
  look at `grip_keys.png`: rounding (`buffer(-r).buffer(r)`) swallows a head not much bigger than r.
- `trimesh` polygons need `rtree` for `polygons_full`, which isn't installed: use the even-odd XOR as `slice._section_poly`.

## 10. Where things are

- `src/` (all code; `params.py` first), `out/<size>/` (build output: regenerate it; git-ignored), `out/plates/` (plate
  slices), `out/ian-prints/` (Ian's real jobs), `out/concepts/` (concept pictures), `hardware/` (board STEP, the
  panels' plate STEPs and `panel-576.json`, the strip's geometry; the vendor drawings `GDEH0576T81.pdf` and
  `GDEY075T7.pdf` and `board/cache/` are not in git), `archive/` (retired versions and their sources: v1 block, v3
  crank and side keys, v4 slide cover round 1, v5 and v6 rounds 3, 5, 6 and 7 sources, the J6 audit). The plate files
  are in the repo's `print/`, not here (`silkscreen-oasis-<size>-plates.3mf`; `cc2-local/` is Ian's).
  **In the repo only `archive/v6r3-src/slidecover_shield.py` is kept** (`slidecover.shield_size` imports it for the
  size comparison); the rest of `archive/` stayed in Ian's original folder. `archive/v6r6-src/` is round 6 whole, `archive/v6r7-src/` round 7's, `archive/v6r8-src/` round 8's.
