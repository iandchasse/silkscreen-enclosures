# Silkscreen Oasis cases: 5.76" and 7.5"

> **Where this is (2026-12-16).** This folder, `enclosures/oasis/`, is the **Oasis design family** inside the
> silkscreen-enclosures repo: two larger cases (5.76" and 7.5" panels) held by their side like a Kindle Oasis. It is
> **AI-assisted**, its current round (v6 round 9) **not yet printed** (Ian printed earlier ones), and it is a different design from the repo's two microreader cases
> (`enclosures/case-426`, the 4.26", and `enclosures/case-368`, the 3.68"): simply printed, no extra board, its own
> code, build and checks. It shares nothing with them but the plate writer (`enclosures/make_plates.py`, imported as a
> library) and the board and logo files, which are copies. The released 4.26 and 3.68 files, and the website's, do not
> include it. Its plate files are `print/silkscreen-oasis-576-plates.3mf` and `print/silkscreen-oasis-750-plates.3mf`
> (Ian's CC2 versions in the git-ignored `print/cc2-local/`). Run everything from this folder (`HANDOFF.md` section 4).
> Not in git, as in Ian's original folder: `out/` (build output), `hardware/board/cache/`, the vendor drawings
> (`hardware/reference/SOURCES.md`) and `archive/` (retired versions) except the one file the build imports,
> `archive/v6r3-src/slidecover_shield.py`; so the `archive/...` paths below point into that original folder.

Cases for the unmodified Silkscreen PCBA behind a 5.76" or a 7.5" e-paper panel, the board standing across the panel
and the four chin keys (SW9 / SW8 / SW3 / SW2) worked by Ian's own rod keys: a four-key reader held by its side like a
Kindle Oasis. The front plates are Ian's Onshape "Top Plate" geometry (checked against it: `src/compare_plate.py`).

This is **v6** (2026-12-12; round 6 of the slide cover 2026-12-13; round 7, 2026-12-13; round 8, 2026-12-14: the
two-key side's keys; **round 9, 2026-12-14: shorter, stiffer front keys and a pin that holds the board**: see "v6 round
9" and `HANDOFF.md`): v5 with every request Ian made since his last print (see "v6"). In short:
- the side keys are part of the T cover now: tabs of the spine's edge on a printed living spring, pressed down or
  diagonally on the edge (no rails, no loose pieces, nothing to tape in place);
- the T cover holds along its far wall (four more arms), and the USB port is framed by a bezel all round;
- the board's two holes beside the chin keys (H3 / H4) take screws, so the board sits the same every time;
- the slide cover is a front shield about half v5's depth that folds into an easel (round 5; round 3's OtterBox /
  Seidio tray stand took 130 / 142 mm of table, the easel 59 / 62 since round 6), on a captive pin hinge. Since round 6
  it stops at flat, catches standing until you push its top down, and holds on the device with 10 / 14 N (see "v6
  round 6");
- the key caps sit on solid posts with crush ribs (14 x stiffer than v4's tines), and since round 3 each goes on either
  way round, for a left or a right hand, with up / down arrows in place of left / right (item 6). Since round 7 the
  ribs bite only over the post's last 2 mm, and the icons have 1.1 strokes (two lines of filament 2);
- since round 4 the slit round each chin key is 0.8 wide (it was 0.5), more room for a key to go in without catching
  (item 6). Round 7 grows each tab 0.2 into it (0.6 slits) and narrows the rod's nose to 3.0, so it meets the switch's
  plunger and nothing else;
- since round 5 the front's edge is rounder (R2.5, was R1.6) and crush ribs on the tub's tongue press it into the back
  shell, which held only by its screws before. Round 7 stops the tongue and its groove short of the corners;
- round 7: the far M2 x 8 screws clamp a compression column (the T cover's boss bears on the tub's pillar) with
  looser holes, and the grip's two screws beside H3 / H4 are gone;
- the OK key: Ian's own G-code says the four keys printed alike (see item 7 for the one test that decides it).

Screws: **five M2 x 12** (the grip's three, and two more through the grip at H3 / H4; round 7, from seven) and **two
M2 x 8** (the far corners), socket head; a pan head fits too.

v5 (2026-12-11) made the rod keys rest on their switches, put a kickstand on a reversible slide cover and the full
logo on it. v4 (2026-12-11, below v5) was v3's rounded Oasis back with Ian's seven requests on it:
- five grip screws and two far-corner screws, and tighter, denser snaps;
- his rod keys in place of the cranks, with snap-on icon caps;
- an open battery room;
- outward side keys on midplate rails;
- the wordmark and icon in two colours;
- a first slide cover.

v3 is described below it, v1 is in `archive/v1-block/`, v3's crank in `archive/v3-crank/`.

Nothing here is pushed or released. The parts and plate files are ready to print. v6 changes the outside in three
places, so look at their pictures first: the side keys and the USB bezel (`out/<size>/pictures/flank_keys.png`,
`usb_face.png`, `cut_sidekey*.png`, `cut_usb*.png`) and the slide cover, since round 5 the easel (`slidecover_*.png`).
Round 4 also widens the chin keys' slits to 0.8 (`grip_keys_bare.png`, `grip_keys.png`); round 5 rounds the front's edge
(`iso_front.png`, `edge_*.png`). Round 6 puts the flat stop's tongues on the slide cover's outer face, across its hinge
(`slidecover_outer.png`), and on the table behind the stand (`slidecover_stand_back.png`). Round 7 changes the caps'
icons (`grip_keys.png`, `keycaps_iso.png`), the slits round the keys (`grip_keys_bare.png`) and takes two screw heads off
the grip (`back.png`); inside, the keys' noses (`cut_nose.png`), the far screws (`cut_farscrew.png`) and the seam's
corners (`cut_seam_corner.png`). Round 9 shortens the keys' slits and the 5.76's caps
(`round9_keys_before_after.png`, `round9_key_cut_before_after.png`).

**New (2026-12-13): a front plate for the light strip** (plate 6, `tub-ls`, both sizes): the tub with room for the
silkscreen-light-strip on the screen's left short border (seen from the front, keys down). Print plate 6 in place of
plate 1; every other part is unchanged and nothing is thicker. The LEDs stand in the open, in notches in the border, so
look at its pictures first: `ls_front.png`, `ls_device.png`, `ls_edge.png`, `ls_cut_led.png` (see "The light strip's
front plate").

## v6 round 9 (2026-12-14): shorter front keys and a held board

Ian, on his prints: the front keys still stick "when a lot of force is used" (at what he calls a normal amount of
force). "Could this be something that is aided maybe by a reduced range of motion, shorter \"tabs\"?" He pointed at the
V50 case, where he has not had it. The side keys "can also get stuck with force, and it seems like pressing either end
shifts positioning of the board enough to cause problems for the other side".

**What the V50 does** (read from its 3mf; it is built for the same board): each front button is a chunky block on a
short stiff beam (about 4 wide, 1.4 thick, 4.4 long: some nine times stiffer than ours); its side buttons are loose
plugs sliding straight through the wall; its board pins are d2.0, as ours were. By an estimate from its geometry it does
not slide less down the plunger than round 8's keys did, so what is taken from it is short and stiff.

**The front keys.** The likely cause, **not proven**: the nose slides down the plunger's face as it pushes (the 5.76:
0.87 mm per mm), and the long soft flexure can't pull it back once it catches.
- The hinge line moves toward the chin (5.76: 4.2; 7.5: 1.5) and the flexure shortens (6.0 -> 4.0; 4.9 -> 3.5). It stays
  three layers.
- The nose now stands 0.1 off the plunger (v5 had it grazing, at Ian's request). Grazing, the stiffer flexure rests too
  much load on the switch at the edge of tolerance.
- The 5.76's caps are 1.4 shorter (6.15, was 7.5) and its OK tick 3.8 wide (was 4.3). The 7.5's caps are 0.1 shorter:
  its round-8 caps fit the new plate. The 5.76's round-8 caps do not (they overhang the new tab).

| On the TS365ZJ, modelled | 5.76 round 8 | round 9 | 7.5 round 8 | round 9 |
| --- | --- | --- | --- | --- |
| tab | 14.8 | 10.6 | 14.8 | 13.3 |
| nose's slide per mm of push | 0.87 | 0.41 | 0.34 | 0.23 |
| flexure's pull on the nose from the switch's stop | 0.59 N | 1.07 N | 0.65 N | 1.11 N |
| click at the cap's middle, nominal | 3.0 N at 0.39 mm | 4.4 N at 0.32 mm | 3.0 N at 0.31 mm | 3.6 N at 0.35 mm |
| click at the cap's middle, worst case | 3.5 N | 5.5 N | 3.6 N | 4.5 N |
| `front_keys.against_sticking` | FAIL | pass | FAIL | pass |

**The cost: the keys are stiffer** (the 5.76 by about 1.5 N at the click). Four layers (t 0.8, about 2 N of pull-back)
was the first proposal; it fails the rest rule (`checks._rest`): a nose that the print's tolerance puts into its plunger
would rest the key on its switch. The limits of `against_sticking` (slide 0.5, pull 0.9 N) are set between round 8 and
round 9; no test shows at what figure a key stops sticking.

**The board** (the side keys). The T cover's H5 pin was a plain d2.0 in the board's 2.2 hole: 0.1 of play a side. It is
now a d1.9 core with three crush ribs out to d2.35, so the ribs hold the board and the core goes in free. The side keys
are part of the same T cover, so the pin holds the board straight to them. `checks.board_held` (read off the built cover)
and the cover's G-code read-back (`slice.py`, `board_pin`) both fail on round 8 and pass now. Unprinted: that this is
all of the side keys' sticking is not shown.

**Reprint:** the front plate (plate 1, or plate 6 with the light strip), the 5.76's key caps with it, and the T cover
(plate 3). The back shell, grip, midplate and slide cover are byte-identical. `archive/v6r8-src/` is round 8's `src/`.

## v6 round 8 (2026-12-14): the two-key side (SW5, SW7)

Ian, on round 7's print: the two-key side "won't go down"; "the functional side has plenty leighway to bend inwards,
with space between the switch's plunger. Not so much the case on the opposite side. It looks like the rod sits on the
top of the plunger rather than next to it".

**The cause.** His boards carry the SHOU HAN TS365ZJ (the board's BOM, JLC C557598), not the APEM MJTP1117 the board
model carries. The TS365ZJ's plunger stands 0.28 +-0.2 further out (the 4.26's spec, `params.KEY_NUB_Y`). v6 and v7 drew
and checked the side keys on the MJTP1117 alone. The spine's wall is 0.43 nearer the board on the -X side, so the -X
rods had 0.48 from the model's plunger tip against the +X rods' 0.91: exactly the TS365ZJ's longest plunger. The rod's
end caught on it, and the wall behind the rod (0.4) gave it nowhere to go. At its nominal 0.28 the rod would still
clear, so it also takes a long plunger or a board sitting that way. **Not measured on his board**: the new print is the
test.

**The change** (the back shell and the T cover only):
- SW5 and SW7's rods and noses stand 0.6 further out (room 1.08), in a pocket 1.0 into the back shell's wall (1.2 of
  wall left). The flexures, the tabs and the outside are where they were.
- The nose meets the plunger where SW4's does (`SIDE_G0`, round 7's values); its longer 45-degree flank is what slides
  the rod outboard over the plunger as the cover goes on.
- The 5.76's stops under SW5 / SW7 are 0.2 lower (0.8, was 0.6): the foot, further from the hinge, moves further.
- SW1, SW4 and SW10 get a 0.6 pocket behind their rods, nothing else. The new sweep on the TS365ZJ found that a plunger
  at its longest pushes their rods 0.54 outward with 0.4 to the wall: SW1 / SW4 would have gone 0.19 into the shell and
  leant on the switch, possibly holding it in. Ian's +X keys work, so his are not there.

**Modelled** (`checks.side_keys`, both sizes), a press on the edge with the TS365ZJ, short to long plunger: SW5 / SW7
click at 2.1 N (2.15 with board and print stacked against it), rest on the switch with 0.2 / 0.5 / 0.75 N (it takes
1.96 N or more to click), the edge standing 0.2 / 0.5 / 0.8 mm: SW4's numbers. With the MJTP1117 they click at 1.4 N.
Under a hard 10 N press the hinge strains 2.3-2.4 % on the TS365ZJ (SW10 2.25-2.33, SW1 up to 2.25), over the 2.2 the
MJTP1117 rows are held to; reported, not gated. It is the stronger switch pushing back, not a new shape.

| Check | Round 7 | Round 8 |
| --- | --- | --- |
| `sidekeys`: rod room past the longest TS365ZJ, the board's slack and the print (0.75) | FAIL: SW5 / SW7 0.48 | pass: 1.08 (+X keys 0.91-0.96) |
| `sidekeys`: each key on the TS365ZJ (new rows, and its housing in the sweep) | not checked | pass: every key, no collisions |
| the sweep on the TS365ZJ with the +X walls as they were | SW1 / SW4 0.19 into the shell | pass: 0.6 pockets |

**Print plates 2 and 3** (the back shell; the T cover and grip). `archive/v6r7-src/` is round 7's `src/`. The slide
cover is byte-identical.

### SW6 fitted (the midplate)

Ian is fitting SW6 (BOOT; marked DNP on the board) on his next 160 boards. The midplate now has its two lead holes
(d 3.25, the rule for every lead hole), from an explicit list, `params.FITTED_DNP`; `footprints.json` is generated and
not edited. Nothing else in the plate moves: the springs stay where they were, the nearest window 3.7 from a hole. The
switch's body clears the T cover by 1.1. **Trim its legs** like J5's and J6's: untrimmed they stand 1.9 proud of the
board and would reach the glass. New check, CAD (`checks.fitted_dnp`) and G-code (`slice.py`, the holes open on every
layer): both fail on the old midplates and pass now. Print plate 4 if your board has SW6 fitted.

### A loose scrap in the 5.76's back shell

Ian's print showed a tiny loose post beside the right far-corner screw's hole. The far post's ring (the back shell's
sleeve round the T cover's boss), cut back for the board and the cell, had left a 1.27 mm² piece, 5.4 tall, attached to
nothing. Only the 5.76 (both its back shells). It got through because no check counted bodies. Now only the ring's
pieces that reach the shell's wall are built (`back.far_post_ring`). New checks: `checks.one_piece` (every printed part
is one body) and `slice.py` (nothing laid at the scrap's spot); both fail on the old shell and pass now. A shell
already printed is usable: pull the scrap off.

## v6 round 7 (2026-12-13): Ian's last revision

Ian (2026-12-13), after printing round 6:
- "the holes for the m2x8 screws are too tight for a gentle fit with the midframe. The screws also will break off the
  posts very easily."
- "The corners of the midframe that snap to the front plate are too thin/small and don't print right as a result"
- "the stuck buttons still occurs. but I think it's because the rod itself gets stuck on the switches rather than the
  tabs getting stuck on the surrounding walls. Feel free to buff out the area of the tabs a bit more as a result. A
  weak press is not what I'm going for, I want as much force translation as possible with no hiccup/stuckage."
- "the button caps sometimes don't snap into place, it's inconsistent. I notice it more with the arrow keys than I do
  the back/select ones."
- "the button cap icons are too small to print right as the infill layer for multimaterial"
- "the slide cover is amazing"
- "remove the screw posts next to the ones added for the board's mounting holes, they're redundant now. Keep the one
  in the middle and the ends so that 5 m5x12 screws are needed instead of 7" (M2 x 12: the case has no M5).
- "This would be your last revision, so please leave a handoff document": `HANDOFF.md`.

What his own G-code says first (copied from ElegooSlicer into `out/ian-prints/`):
- His round-3 tub (Dec 12 13:49, `.1`): the four cap sockets all laid alike, 3.60 x 2.40 with the outer wall's seam
  in a corner. Nothing there sets the arrow keys apart.
- His sixteen two-colour caps (Dec 13 10:51, `.1`): all sixteen posts laid alike, the ribs 0.14 proud (0.2 drawn), so
  0.04 a side into a 3.60 x 2.40 socket. Every icon, on both of its layers, was one closed loop one bead wide (0.38-0.50):
  each 0.7 stroke collapsed into a black line, each arrowhead an outline (filament 2 covered 77 to 93 % of the icons in
  the CLI's read-back of the same files).
- The thin-wall scan (`src/thin.py`, new) on round 6's back shell: a 0.16-wide sliver over 7 layers at both far
  corners of the seam's groove on both sizes, and slivers of 0.21 and 0.34 beside the far posts.

### 1. The far screws: a compression column, looser holes

Round 4's far screws stopped the tub's pillar 0.2 short of the T cover's boss (0.1 drawn, rounded onto the tub's grid),
so the screw clamped the cover onto the back shell's walls and the walls onto the tub's rim, and the pillar carried the
screw's whole pull **in tension across its layers**: d3.7 round a 1.7 pilot is 8.5 mm² of layer bond, about 150 N,
against the 300 to 400 N an M2 makes by hand. That is the mechanism the CAD shows; it fits "break off the posts", but
nobody has seen a broken one's fracture, so it stays the likely cause, not a proven one. The bores round the pillar and
the boss were 0.2 a side.

Now:
- **The boss bears on the pillar's end.** The pillar ends at the boss's end (on the tub's grid at or just past it:
  -4.1 on the 5.76, -4.15 on the 7.5, whose grids don't meet there), so the screw pulls the pillar's threaded part
  toward its end, which the boss holds: the pillar is in compression and its root carries nothing. Both ends are top
  surfaces in their prints, flat. The cover's plate still sits on the shell's walls; any gap between the two contacts
  closes by the plate flexing round the boss, not by stretching the pillar. The 7.5's far corners stand 0.05 proud
  until the screws draw them (a designed contact, `checks.designed_zones`). As laid, the bosses meet the pillars at
  0.00 on both sizes (the 7.5's cover sits 0.05 back, as it always has).
- **Looser.** The pillar 4.2 (3.7) in a 4.9 bore (0.35 a side, was 0.2); the boss 5.2 (5.4) in a 5.8 bore (0.3 a
  side, was 0.2). The boss's bore runs 0.2 past its end, so the boss can never bottom on the shell.
- **No slivers.** Each zone of the shell's post (round the pillar, round the boss) is opened by 0.8 after its bore, so
  the 0.21 and 0.34 slivers beside the cell and J6 are gone: the bore opens into the room there.
- The 5.76's walls round the boss's bore stay 0.5-0.6 to the spine's faces over the top 1.4 (as round 6): the cell and
  the board leave the screws no room inward, and the boss 5.4 -> 5.2 keeps that wall where it was.
- The 7.5's pillar is cut flat on its glass side: `FAR_Y` keeps v4's d3.7 rule (`FAR_PILLAR_AXIS_D`), because on the
  7.5 it sets the outline (`OUT_Y1`), which the slide cover fits.
- The thread is unchanged: 3.6 mm (3.3 with the cover 0.3 open), the tip 1.0 / 1.4 short of the pilot's end.

### 2. The corners of the seam: solid

Round 6's tongue (tub) and groove (back shell) ran into the device's corners: the top wall's run reached 0.93 into the
side walls and the side walls' ran to the top wall's inner face, so the two grooves left a 0.16 sliver between them
(both sizes), and on the 5.76, whose top wall is 2.2 thick, the groove's mouth stood 0.0-0.1 inside the R5 corner.
Now each run stops where its groove's mouth keeps 0.8 of the shell to the outline (`SEAM_EDGE_WALL`; the straight top
wall keeps 0.82) and 1.25 short of the other wall's groove (`SEAM_CORNER_KEEP`): the 5.76's top runs lose 2.8 mm at
each end, the side runs 0.3 at the chin and 1.7 at the far end; the 7.5's 1.7 at the far ends. The corners are solid
shell (`cut_seam_corner.png`). The crush ribs follow the runs (none within 4 of an end); on the 5.76 they stand 13.75
apart (14.0), so the shorter runs still carry all 21 (see "The verifier, and the fix round").

### 3. The keys: the nose meets the plunger and nothing else

What the drawing showed: the rod's nose was the rod's whole 5.2 width, 0.75 a side wider than the TS365ZJ's 3.7
plunger, and by design (v4) it landed on the switch's housing beside the plunger as a hard stop when the plunger was
short or the board away, scrubbing down the housing's face as it went (the nose slides toward the back 0.95 x its push
on the 5.76). The TS365ZJ "with bracket" is not in the board model (it carries the APEM MJTP1117), so what the nose's
sides met there is unknown. That the rod caught there is the one mechanism the CAD offers for "the rod gets stuck on the
switches"; it is unproven.

Now:
- **The nose is 3.0 wide** (`ROD['nose_w']`) on the plunger's middle: 0.25 a side inside the plunger with the board's
  slack (`checks.front_keys`: `NOSE_IN_PLUNGER`; round 6's nose: -0.85). It follows the plunger into the housing's
  opening, and the switch's own stop takes a hard press: the full force of the press goes into the switch, with no
  intermediate stop on its housing. (On the MJTP1117, the board model's switch and not on Ian's boards, the nose is
  still 0.16 a side wider than that plunger, and its housing stays the stop, as before.) One corner case on the 5.76,
  found afterwards: with the plunger 0.2 short, the nose's lower flank can reach the housing's face at 0.33-0.43 of the
  switch's 0.45 stroke, after its click (0.25 nominal). It assumes the housing opens only as wide as the plunger. None
  on the 7.5.
- **The rod's body stands back**: 0.3 behind the nose's face beside the cap's socket and 0.6 below its floor
  (`ROD['shoulder']`): the sweep to the switch's own stop (now the stroke's end: 6.96 / 6.63 degrees on the TS365ZJ)
  first found the body's lower corners 0.003 mm³ into the housing at the extreme case, and they step back.
- **Bigger tabs** (`KEY_TAB_GROW`): each tab grows 0.2 into its slit at its sides and free end (7.08 wide), the opening
  where round 4 put it, so the slits are 0.6 (laid 0.595 above the first layer; the limit is now 0.50, round 3's,
  whose walls Ian clears). The flexure is 6 % wider. The caps keep their plan and place, 0.35 inside the tab's edges.
- The keys' numbers (5.76, TS365ZJ, nominal): the click at 3.0 N on the cap's middle, 0.39 mm of travel; at the stop
  3.8 N; the flexure 0.71 % at the click, 1.0 % at the stop (limits 1.2 and 2.2). The 7.5's are in `checks.json`.

### 4. The caps: lined up before they bite

No per-key difference in Ian's G-code (above), so why the arrows seated worse is unproven. What changed:
- **The ribs bite only over the post's last 2.0** (`KEY_CAP['post']['rib_len']`, their lower end a 45-degree lead): the
  post goes 2.0 into its socket on its 0.1 clearance, lined up with it, before they bite over the last 1.45. v6's ribs
  ran from 0.6 above the post's tip, so they bit while the tab turned under the press (the cap pushes the key): a cap a
  little off the socket's line could jam part way.
- **The ribs are bigger** (0.8 wide, 0.25 proud: 0.15 a side drawn) and the CLI lays them as drawn: 2.70 across
  (CAD 2.70), the plain post below them 2.20, the socket 2.40, so 0.15 a side as laid on all four caps (round 6: 0.10 in
  the CLI's slice; Ian's ElegooSlicer job laid round 6's ribs 0.14 proud of 0.2, so 0.04 a side. If his slicer again
  lays them 0.06 short, round 7's bite about 0.09 a side, still twice round 6's).
- Pressing the caps on is as before (Assembly, step 1).

### 5. The icons: two lines across every stroke

Strokes 1.1 (0.7), the icons up to 3.9 tall within the cap's 6.38 (Back 6.57 mm², OK 5.86, the arrows 6.86: 1.4 to
2.1 x round 6's), the arrows an arrowhead (rounded r 0.5, no sliver at its tips) on a 1.2 stem, Back's hook leaving 1.1
of filament 1 inside it, with a 2.7 arrowhead (see "The verifier, and the fix round"). `checks.keycap_icons`: every stroke at least 1.0 wide, every gap of filament 1
inside and round an icon at least 0.9, and at least 0.85 between it and the face's first layer (inside its chamfer).
`inlay_switch.py`: each cap's icon at least 83 % covered by filament 2 on both of its layers (`KEY_ICON_COVER`: round 6's
hollow arrowheads 77 %, round 7's worst icon 85 %: Back on the generic profile). Cover cannot see a stroke collapsed into one loop (round 6's OK
covered 93 %), so the CAD rule above is the gate for that; as laid, every round-7 icon is an outer loop with gap infill
or an inner wall inside it (CC2); the generic profile lays OK and Back as one loop each (Back's arrowhead keeps a small
gap in its middle, as the arrows' heads do). The
plate files now call the arrow caps Up (SW2) and Down (SW3).

### 6. Five M2 x 12

The grip's mid screws beside H3 / H4 (x 1 and 59 on the 5.76, -10 and 70 on the 7.5) are gone from the tub, the T cover
and the grip: the grip's two end screws, its middle one (x 30) and the two at H3 / H4 remain. The 5.76's latch arms
are where they were; the freed room gives the 7.5's two hump walls a third arm each (longest gap 21.2 -> 14.6).

### 7. The side keys on the two-key side (SW5, SW7)

Ian (2026-12-13): "the odd-end side buttons (on the back of the device) do not press on either model (5.76 and 7.5) The
side with the power button, they all function fine." Round 7 looked at the drawing, his printed T cover and back shell
and the key model, found the -X keys as good as SW4 on the board model's switch, and changed nothing. The model had the
wrong switch: see "v6 round 8".

### The slide cover

Unchanged: all 16 of its files are byte-identical to round 6, and its checks pass against round 7's device.

### What to reprint

Plate 1 (or 6), 2 and 3: the tub and caps, the back shell, the T cover and the grip. Plates 4 (midplate) and 5 (slide
cover) are unchanged.

### Shown both ways (round 7)

Each new or changed check run on round 6's build, G-code and plate read-backs (the session's copy of round 6), against
round 7's (5.76 / 7.5 where they differ):

| Check | Round 6 | Round 7 |
| --- | --- | --- |
| `thin_walls` (new) | FAIL: 0.16 at both far corners of the seam's groove (both sizes); beside the far posts 0.34 and 0.21 (5.76), 0.34 (7.5) | pass: nothing at the corners, no post wall under 0.45 |
| `far_screws`' column (new) | FAIL: the boss 0.20 / 0.15 short of the pillar; both bores 0.20 a side | pass: overlap 0.00 / 0.05; pillar 0.35, boss 0.30 a side |
| `front_keys`: the nose inside the TS365ZJ's plunger (new row) | FAIL: -0.85 (the 5.2 nose) | pass: 0.25 |
| `keycap_icons` (new) | FAIL, all four: Back 3.42 + 0.38 mm² of stroke under 1.0 and a 0.14 mm² gap under 0.9; OK 3.23 mm²; each arrowhead's tips 0.13 mm² | pass: no thin stroke or gap; edges 0.95-1.29 |
| `inlay_switch`: each cap's icon covered (new, 83 %) | FAIL: least 76.6 % (CC2), 74 % (generic) | pass: least 89.2 % (CC2), 84.6 % (generic) |
| tub read-back: the rod's body behind the nose (new) | FAIL: 0.0 (no step; -0.6 expected) | pass: -0.6 on every rod |
| cap read-back: the post's plain guide (new) | FAIL: 2.60 (the ribs run there; 2.20 expected) | pass: 2.20, the ribs 2.70 |
| as printed: the far bosses on the pillars (new, -0.10 to +0.15) | FAIL: -0.20 (both sizes) | pass: 0.00 (both sizes) |

The slits' limit went the other way: `SLIT_LAID_MIN` 0.75 -> 0.50 (round 3's; item 3), because round 7's tabs take
0.2 of round 6's 0.8 slit; round 7's lay 0.595.

### The verifier, and the fix round

One independent verifier re-derived the claims above with its own scripts. It stopped when the account's monthly quota
ran out, before writing its report (only the far screws' part was written); the next agent read its outputs and closed
the gaps (icon stroke widths, the code and shape diffs, the other checks' results).

- **Confirmed:** the far screws (the bosses on the pillars, both clearances); the seam's corners (rays through round 6's
  and round 7's meshes); the nose, the slits and, but for the corner case in item 3, the sweep to the switch's stop; the
  caps' ribs and guide as laid; the icons' coverage and stroke widths (at most 0.11 mm² of an icon under 1.0 wide, at its
  tips); five grip screws; the slide cover byte-identical.
- **Found, fixed:** the corner trim had cost the 5.76 four of its 21 crush ribs (17: its runs were 0.2 to 1.6 short of
  their last rib at 14.0 apart), and `seam_press` passed because every rib left still pressed. Its pitch is 13.75 now (9
  and 8 down the sides, 4 on the top), and `seam_press` also wants `SEAM_RIB['min_ribs']`: it fails the build with 17 and
  passes with 21. It changed the 5.76's `tub.stl` and `tub-ls.stl`.
- **Found, fixed (from the pictures):** Back's arrowhead had come out a knob: rounded 0.5 on a triangle only 2.1 tall,
  it kept no straight edge. The hook's upper stroke now stops short, which makes room for a 2.7 head (rounded 0.4).
  `keycap_icons` passed both shapes: it gates what prints, not what reads, so the picture is the evidence
  (`grip_keys.png`, `keycaps_iso.png`). It changed `keycap-SW9` on both sizes. All the changed parts were sliced, plated
  and read back again.
- **Found, left:** the corner case in item 3. It comes after the click and rests on a guess about the switch's housing.
- **Corrected above:** the 7.5's latch arms did move (item 6).

### Two cheap tests for Ian

- **Keys:** with the caps on, press each key slowly past its click, then let go: it must come back every time. If one
  sticks, a photo from the chin side with the back shell off, the key held in, shows what the rod is on.
- **Caps:** if a cap doesn't seat, say whether it stopped part way (too tight) or came off (too loose): that decides
  which way the ribs need to go.

## The light strip's front plate (tub-ls)

Ian (2026-12-13): "it would be nice to have versions of the front plate that holds the display to have room for the
light strip ... It would be on a short edge of the display interfaced with a long fpc cable ... Don't worry about it,
just as long as there's room for the light strip to sit and point up towards the screen (ideally with an angle towards
it but no big deal), only modify the front plate, ensure compatibilty, and try not to make anything thicker".

So: one new part per size, `tub-ls` on plate 6, made from the tub by cuts only (it removes 332 / 323 mm³ and adds
nothing). Print plate 6 in place of plate 1. The back shell, T cover, grip, midplate, key caps, slide cover, screws and
assembly are all unchanged. The strip is silkscreen-light-strip rev A (untested); its flat pattern is
`hardware/reference/light-strip/strip-geometry.json`, the same file the 4.26 and 3.68 carry, and its LEDs' pads come
from its KiCad footprint (XL-4008). Code: `src/lightstrip.py`; numbers from `out/<size>/lightstrip.json` and
`slice.json` ("5.76 / 7.5" gives both sizes).

**Where the strip sits.** On the glass's front, along its left short border (seen from the front with the keys down;
board -X). Held right-handed, with the chin on the right, that border is the bottom of the screen, so the side-view
LEDs shine up the page; held left-handed it is the top. The strip lies flat on the glass, so its light runs along the
screen rather than angling into it.
- **Across:** the bar's outer edge 0 to 0.2 mm inside the glass's left edge (aim for 0.1), as on the 4.26.
- **Along:** the foot (the strip's end with the neck) at the bottom-left corner, its bottom edge 1.1 / 5.5 mm above the
  glass's bottom edge (the edge toward the keys), within 0.5. The six LED pairs then sit centred on the screen (the
  7.5's 1 mm toward the keys, so its foot stays off the active area: at least 0.29 off it anywhere in that 0.5; at the
  worst corner its edge can show 0.2 in the window's margin, outside the active area).
- **The tail:** the neck goes over the glass's bottom edge and down into the chin, which is open there
  (`ls_cut_corner.png`); from there your extension takes it to J3 (not modelled).
- **On the 5.76 the strip is longer than the glass** (99.9 against 99.5 mm), so its top piece runs 1.0 to 2.0 past the
  glass's top edge into the top wall. tub-ls has an opening there, from the back up to the ceiling, so the glass goes in
  with the strip taped on (`ls_cut_top.png`). The 7.5's strip lies 5.3 or more inside its glass.

**Why the LEDs are in the open.** The space over the glass's border, from its front to the case's face, is 1.2 mm. The
strip stands 1.185 there to its LEDs' tops (tape 0.05, stiffener 0.225, flex 0.11, LED 0.8). Covering them would need
the face 0.6 higher (0.2 clear and 0.4 of skin), which makes the front thicker and the slide cover, whose plate rides
only 0.25 over the face, no longer fits. Sinking the bar beside the glass doesn't work either: the wall there is 3.0
from the glass's edge to the outside, round R2.5 at the face, and a 2.3 bar would leave about 0.3 of it. So the LEDs
stand in notches with their tops at the face: 0.015 under it as drawn. With the stack's and the LEDs' tolerances they
run from 0.165 under (where the lip holds the glass) to 0.05 over. The springs lift that border until the bar meets
the fingers, so along most of it they sit flush, within the LEDs' own ±0.05. The slide cover's plate clears them by at
least 0.2. The hidden alternative, **not built**,
is in `ls_concept_hidden.png`: the face 0.6 higher with 0.4 of skin over the LEDs, which needs a new, deeper slide
cover. Ask if you want it.

**What changed from the tub** (`ls_edge.png`, `ls_corner.png`, the sections `ls_cut_*.png`):
- **Ceiling.** Over the whole strip on the glass, the skin's underside goes up from the glass's front to 0.4 above it,
  leaving 4 layers (0.8) of skin. That covers the bar, the top pair's piece, the bare flex hinge between them (3.6 mm,
  the strip's `hinge_y`), the foot, the neck and its bend over the edge. The stack's top sits 0.015 under it. Where the
  strip can reach past the pocket (the 5.76's top piece runs 1.3 into the top wall; the bar can touch the left wall),
  the cut goes 0.4 below the glass's front, on the layer grid.
- **Way in (5.76 only).** Under the top piece's run past the glass, the top wall's last 0.6 below the ceiling is cut
  away (4.2 mm³) down to the cavity behind it. The opening spans 3.3 × 3.0 mm, the top piece at every placement and 0.2
  round it, kept inside the pocket's left wall.
- **Notches.** Six, one over each LED pair, 12.6 long and 1.4 wide, through the skin. Each starts 0.1 outside the LEDs'
  backs at their worst placement and runs 0.2 past the pair's ends.
- **Pads' pockets.** The LEDs' pads reach 0.65 past each LED's ends (and 0.05 behind its back), so at a corner
  placement up to 0.45 of pad would lie under a finger, with its solder. Over every pad at every placement, 0.1 round,
  the skin's underside goes up one more layer, to 0.6 over the glass (3 layers of skin left). The solder clears it by at
  least 0.1, and the face is unchanged.
- **Band.** The window is carried out along the strip to 0.1 behind the LEDs' faces at their outermost: the light's
  path to the screen.
- **Fingers.** The skin left between the pairs: five, 2.95 long (4.4 between the top pair and the next), 0.8 thick over
  their middle 1.85 (3.3) and 0.6 over the pads' pockets at their ends. They hold the bar down. The midplate's springs
  push the glass up at that border (one spring on the 5.76, two on the 7.5), so the bar's top settles at the fingers'
  underside instead of the glass on the lip.
- **Stops.** The glass's FPC-edge stops are opened over 8.75 mm where the neck goes over the glass's bottom edge.

**How it was checked.** The strip is tested at its nominal place and at the four corners of where it can sit: the glass
anywhere in its pocket (-0.25 to +0.35), the bar 0 to 0.2 inside the glass's edge, and ±0.5 along it. It is also tested
with the stack 0.1 thick or thin and the LEDs 0.05 tall or short.
- CAD (`lightstrip.check`, every row passes on both sizes):
  - **fit:** the pieces, the bare flex, the LEDs, their pads' solder (0.1 tall) and the neck's bend meet tub-ls nowhere.
    The LEDs stand at least 0.1 off it (0.45 as drawn), the pads 0.1.
  - **drop:** everything the strip passes through on its way in with the glass (straight from the back, its neck bent
    down round the glass's edge) meets no tub-ls.
  - **active_area:** nothing of the strip over the active area; the 7.5's foot stays at least 0.29 below it.
  - **peep:** through the notches and the band, nothing of the case's inside shows past the glass's edge at nominal,
    and at most 0.12 mm² at a corner placement (5.76; 0 on the 7.5).
  - **exposed:** nothing of tub-ls over any LED.
  - **light:** nothing of tub-ls in front of any LED's face out to the active area; tub-ls shades 0 % of each LED's
    ±60° fan on the 5.76 and at most 0.08 % on the 7.5.
  - **led_tops:** see "Why the LEDs are in the open".
  - **slide_cover:** it goes on from the far end, and nothing of it below its plate passes along the notches.
  - **case:** the strip against every other part: no overlap. The least gaps are 0.49 / 0.54 to the back shell, 0.21
    to the T cover, 0.05 to the midplate and 0.2 to the slide cover; the board and battery are 16 / 38 mm away.
  - **grid:** every height the cuts set lies on a layer boundary of the face-down tub.
  - **device:** the case's own 14 checks, with tub-ls in the tub's place.
- G-code (`slice.py tub-ls`: the OrcaSlicer CLI on the CC2 presets, read back):
  - **The tub's rows:** the tub's own read-back passes on tub-ls and comes out the same as the tub's within 0.02 (the
    keys' slits and hinges, the rods, the cap sockets, the rim, the board screws' bores, the crush ribs). So every
    as-printed fit (screws, caps, USB) carries over. OrcaSlicer re-plans some solid-infill lines; the walls are laid
    the same.
  - **open:** nothing laid in the notches or the band, on any layer.
  - **ceiling:** the skin's last layer over the strip is the 4th (its underside 4.30 / 4.65, as drawn), with nothing
    laid over the strip on any layer above it. That includes the 5.76's way in past the glass.
  - **pads:** over every pad at every placement, nothing laid on a layer reaching down to the solder's top (about 1,820
    points); the 3 layers over the pockets are laid.
  - **wrap:** nothing laid where the neck goes over the edge and on into the chin.
  - **fingers:** all five solid on all four layers between the pads' pockets.
  - **notches:** their edges as laid are where they are drawn: 0.1 outside the LEDs' backs and 0.2 past the pairs' ends
    at the worst placement.
  - **supports:** none needed; tub-ls bridges and overhangs no more than the tub does (longest bridge 3.05 / 4.17).
- Plate files: plate 6 slices in all four files. The two-colour switch passes 92 / 92 on each size; plate 6's caps carry
  their icons.

**What the checks and the verifier caught on the way.** Each new check failed on the design before it and passes on
this one.
- **The strip's bare hinge.** Between its top pair's piece and the bar, the flex is bare for 3.6 mm. The first tub-ls
  raised the skin only over the stiffened pieces, which left 1.6 mm of the hinge pinched under the lip. The G-code
  showed it first: that finger was laid 6 layers deep over the hinge. The fit check then modelled the strip's whole
  outline on the glass; it fails the first tub-ls at every placement (0.81 to 1.32 mm³) and passes this one.
- **The ceiling cut's floor** was first at 0.3 below the glass's front: a layer's mid-plane on both sizes, which can
  flip between slices. It is 0.4 now. The grid row fails the old floor (0.5 of a layer off) and passes the new one.
- **The 5.76's top piece couldn't go in** (the verifier). Every check had looked at the strip at home, none at how it
  gets there. Under the ceiling the top wall kept a 0.6 band right in the top piece's path, laid as layers 1.8 to 2.2.
  The drop row fails the old tub-ls (0.6 to 2.8 mm³ swept into the wall and the fingers); the ceiling read-back, now
  over every layer, fails its G-code (beads over the strip on layers 1.8 to 2.2). Both pass with the way in.
- **The pads under the fingers** (the verifier, from the strip's KiCad footprint). The fit row with the pads' solder
  fails the old tub-ls at the four corner placements (0.14 to 0.23 mm³). The pads row fails a slice of this tub-ls
  without the pockets (103 of 1,822 points under beads on layer 0.8). Both pass with the pockets.
- **Peeking through.** Lengthening the notches and the band over the pads instead (the first fix) left a slot past the
  5.76's glass, into the case: 0.36 mm² at nominal, 0.92 at a corner. The peep row fails it; the pockets keep the face
  as it was.
- The verifier also read the 7.5's foot as 0.11 into the active area at one corner. Recomputed from the strip's
  outline, that was its R1 fillet against the bar, left of the active area. The foot stays 0.29 off it; the
  active_area row now guards it.

**Putting it in.**
1. Tape the strip to the glass's front (its stiffeners carry the 3M 9077): the bar's outer edge 0 to 0.2 inside the
   glass's left edge, the foot's bottom edge 1.1 / 5.5 above the glass's bottom edge.
2. Bend the neck over the glass's bottom edge.
3. Lay tub-ls face down and drop the glass in as usual, the LEDs going into their notches. On the 5.76 the top piece
   goes past the glass's top edge through its own opening. Every notch has at least 0.1 round its LEDs at the worst
   placement.
4. Take the tail on to J3 with your extension; carry on with the tub's assembly. On the 7.5 a latch arm of the T cover
   comes up 0.2 under the neck's run into the chin: lay the tail clear of it before the T cover goes on.

**Risks.**
- **The strip is untested** (rev A), and so is this front.
- **The LEDs are visible.** At steep angles you see them, and in the dark they may glare from the border. Option B
  hides them.
- **The light is uneven along the screen.** The LEDs run 89.8 mm along the border. That reaches past both ends of the
  5.76's 87 mm active area, but falls 3.1 mm short of the 7.5's at the keys' end and 5.1 at the far end, so the 7.5's
  ends get less light.
- **The glass tilts a little at that border.** The springs push it up against the bar, so it sits up to 0.015 above
  where the lip holds the other three borders (0.115 with a stack 0.1 thin). With a stack 0.1 thick, the bar presses it
  0.085 down against the springs.
- **The LEDs can stand 0.05 proud** of the face, with a thick stack and tall LEDs. The slide cover still clears them by
  0.2, but laid face down on a table without it, they would touch the table.
- **The 5.76 panel's front film** starts 1.3 from the glass's left edge, 0.3 above the bare glass. So the bar's outer
  half, 1.2 of its 2.3, lies over bare glass: its tape holds on the film half, and the bar may tilt a little toward the
  edge. That only lowers the LEDs.
- **The tail's stiffened end** (with D13 / D14) must find room in the chin; the chin is open at the neck, and you route
  the rest.

## v6 round 6: the easel's catch, a stop at flat and a tighter snap

Ian (2026-12-13), after printing round 5's easel on the 5.76:
- "it would be nice if the flap didn't fall back further than the 180, with the travel only being inward to its L
  position. This would make it easier to use as a slide cover without finagling with it"
- "it seems to hit something when sliding on, I think the bottom bezel of the front panel"
- "the easel bend peg to keep it propped up isn't nearly strong enough to hold it up on its own. It might need something
  a bit stronger. Something that you need to manually dis-engage wouldn't be the worst thing in the world"
- "the slide cover when on fully isn't strong, slides off with gravity pretty easy"

Only the slide cover changed (`src/slidecover.py`, its read-backs in `src/slice.py`): reprint plate 5 alone. Round 5's
sources are in `archive/v6r5-src/`. Every number is from `out/<size>/slidecover.json` and `slice.json`, the print times
from the plate files' slices; "5.76 / 7.5" gives both sizes.

**What his print says.** His job (ElegooSlicer, 2026-12-12 22:48, kept in `out/ian-prints/`) is our plate 5 as laid:
its layers match our CLI slice, and his device's widths and chin corners match CAD within 0.02. The print did what the
files said, so two of round 5's numbers were wrong:
- **The snap.** Round 5's 18.3 / 19.8 N came from a formula (a 55-degree back face on a sharp corner). The ridges bear
  on the chin's R5 corners, which slope about 32 degrees where they sit. Read off the CAD (the ridges swept against the
  corners, `snap_profile`), round 5 holds 3.8 / 4.1 N at home.
- **The click.** Round 5 took the back's wall to give 20 N/mm at the window (a 1.0 plate with no window). An FE of the
  wall with its window cut out gives 9.7. The click was a wedge (a 45-degree bump into a window 0.1 narrower than it,
  0.6 of ride) near the wall's free corner, and the hinge's 0.3 play round its pin and the back's 0.4 float along it
  are the size of that ride. That this is why it held so little is likely, not proven.

**The catch** (in place of the click: `DET`, `detent`, `_bump`, `window_poly`; `slidecover_cut_catch.png`,
`_cut_catch_profile.png`, `_cut_click.png`):
- The bump on each spring strip has a steep face (58 degrees) toward the way the back goes when it is pushed flat, and
  a shallow lead-in (30 degrees) toward the way it comes up. The window in the back's wall is a clearance fit round it
  (0.05 on the catch side, 0.15 on the other, 0.2 across), not a wedge.
- It rides 0.9 (round 5: 0.6): the bump reaches 1.2 across a 0.3 gap and through the 0.9 wall (0.8). Its top is flush
  with the walls' inner faces, so it stands as far off the device's sides as the walls do. The back's float along the
  pin moves the ride +0.3 on one side and -0.3 on the other, so the two sides' sum stays.
- The strip is freed along 20 (round 5: 21.3), 15 to the bump: stiffer, 4.4 / 4.8 N/mm, 3.8 / 4.1 with the wall's give.
- It sits 125 degrees round the axis (round 5: 143), so its steep face prints at about 61 degrees from the bed, with the
  window in the wall's middle. The window's bars to the wall's free edges are 3.2 / 3.2 and 2.8 / 3.8 (round 5: 1.32
  and 1.11 / 2.09). The wall gives about 32 N/mm there (the same FE: 22.8 for a 0.8 wall, 42.8 for 1.0).
- **Folding up:** the lead-in meets the wall at 36.5 degrees, the strips ride 0.9 from 45 to 83.5, and the bumps drop
  into their windows by 86.75, before the back lands on the strips' ends at 87 (the stop: 86.95 / 86.96 as laid). It
  takes about 0.9 N at the back's top.
- **On the catch:** standing, the device's lean turns the back 0.3 degrees off its stop onto the catch, and the catch
  gives up to 0.7 / 0.9 more under the worst load. With the back there (86.0 / 85.75), the device reclines 18.9 / 19.2
  degrees (18.0 on the stop), still on the T cover between the side keys, in its seat, and clear of everything it was
  clear of.
- **To fold it down, push the back's top edge toward flat.** That takes 2.0 / 2.0 N at mu 0.2, 2.8 / 2.8 at mu 0.3 and
  5.6 / 5.5 at mu 0.45 (PLA on PLA: the friction is the unknown).
  - In torque, 171 / 184, 236 / 254 and 473 / 509 N mm, read off the CAD's fold.
  - The model, at the face's outer end, gives 189 / 203, 260 / 280 and 522 / 561.
- **Standing**, the device asks:
  - 14.8 / 24.5 N mm at rest;
  - 22.8 / 34.8 with a key pressed;
  - 24.8 / 36.9 with a cell that fills the battery room.

  The catch holds 6.9 / 5.0 x the worst of these at mu 0.2 (round 5 claimed 2.6 / 1.9 x). The strip bends 0.64 / 0.63 %
  (0.85 / 0.84 % at the float's end).

**The flat stop** (`FLAT`, `flat_tongues`; `slidecover_cut_flatstop.png`):
- **How it works.** Every base knuckle but the two at the walls carries a tongue 12 long past the axis, in the plate's
  outer 2.0. The back's plate over each tongue keeps a 1.2 shelf, 0.4 under it.
  - Turned back past flat, the shelves meet the tongues at 1.9 degrees, or 3.2 with the hinge's play (the pin's
    reaction pushes the back 0.3 off it).
  - Folding up, the shelves drop away.
- **As laid:** every tongue's top is layer 10 (2.0) and the shelf's first layer, a bridge, is 2.6: a 0.4 gap on all
  9 / 12.
- **It shows.** The tongues are flush with the cover's outer face, 9 / 12 bars across the hinge
  (`slidecover_outer.png`).
  - Standing, they lie on the table behind the back (`_stand_back.png`, `_stand_side.png`), so the stand is 58.7 / 62.2
    deep (round 5: 48.5 / 52.0; round 3's tray: 130.1 / 141.5).
  - They can only be on the outer face: whatever stops the back past flat has to sit outside its plate, and has to
    print from the bed.

**The snap** (`S`):
- **The prongs** are 1.5 / 1.8 thick (1.4) and 23 / 27 long. Their ridges go 1.5 / 1.8 into the device's sides (1.0).
- **Pull-off.** Read off the CAD as round 5's was, pulling the cover off takes 10.0 / 14.1 N at home (round 5: 3.8 / 4.1),
  and 11.2 / 24.0 from where it rests on the U wall.
- **Sliding on**, the ridges drag 2.8 / 3.6 N. The prongs bend 0.74 %.

**Where it might hit.** The CAD finds nothing along the whole slide (131 / 142 steps of 1 mm, as in round 5). Round 6
adds three sweeps that round 5 lacked, and all are clean:
- the prongs' ridges, which the slide sweep leaves out because they ride the sides, stand exactly 1.5 / 1.8 into the
  device from 3 mm off home to the far corners, so there is nothing along the sides for them to drop into and catch on;
- the key caps resting raised clear their pockets over the slide's last 20 mm, where they go in;
- the catch's bumps clear the device's sides along the whole slide by 0.16 / 0.03 even with the device pushed against
  that wall.

So the hit is unexplained. Round 6 still gives more lead-in wherever the cover meets the device going on:
- the plate's leading edge is R1.2 (R0.6);
- lip A starts 0.8 past the hump's cove (0.3), with a 1.8 lead-in;
- the key caps' pockets run 1.2 past the caps (0.6) and flare 0.8 at their mouths.

The likeliest cause left is the hinge folding while the cover is pushed by its far half, which pitches the base's
leading edge into the chin. The flat stop now keeps the back from folding outward, and pushing the base half avoids
it. This is unproven.

**Why it slid off** is unproven too. Read off the CAD, round 5's ridges held 3.8 N at home and dragged 1.8 N while
sliding, against the cover's 0.5 N weight. If the cover stopped short of home (the hit), its ridges never reached the
corners and only that drag held it. The test below tells the candidates apart.

**The one test.** Print plate 5 alone: 1 h 26 min, 52.5 g on the CC2 (7.5: 1 h 57 min, 74.9 g).
1. Slide it on pushing only the base half (the open end's), the hinge held flat. If it goes home without the hit, the
   hit was the hinge folding. If it still hits, photograph where.
2. At home, check that the open end sits flush with the chin's end and that it clicked. Hold the device chin up and
   shake it gently.
3. Fold the back up until it catches, stand the device and press each key; then push the back's top edge to fold it.
   Turned on past flat, it should swing freely and stop about 2 degrees past. If it sticks there, a shelf's first layer
   sagged onto its tongue in the print.

If the catch holds too hard to fold, or too little, the remedy is one number: `DET['catch_deg']` (58; lower lets go
more easily).

**Checked** (both sizes):
- **In CAD** (`check()`):
  - the cover on the front and along the slide;
  - the caps raised, and the USB plug;
  - the halves 0.30 apart as printed;
  - the fold free to 86.9 and on the stop at 87.0;
  - the catch, its slack (0.30, at most 0.5) and its bumps' clearance to the device; the flat stop and the snap (as
    above);
  - the pin captive;
  - the stand, on the stop and again on the catch (`stand_on_catch`).
- **As laid** (`slice.click_readback`, round 6):
  - the laps' gap 0.30, the bump's reach 1.20 and its ride 0.90 (limit 0.7 to 1.1);
  - the window's catch edge 0.00 off CAD (limit -0.10 to +0.12);
  - the strips' slits at least 0.39 open bead to bead on every 4th layer (at least 0.20);
  - every tongue's gap 0.40 (at least 0.35).
- **Shown failing on round 5.** On Ian's round-5 G-code the same read-back fails: there is no bump where round 6's
  stands (its ride reads -0.4), its window's catch edge is 0.91 off round 6's, and there is no gap over the tongues.
  The snap's 8 N floor fails round 5's 3.8 / 4.1.
- **The rest:** `support_read` finds no fails. The shelves' first layers bridge 5.3 mm; the 7.5's longest bridge, 6.7,
  closes the logo's engraving. The halves' laid gap is 0.302. The two-colour switch passes 70 / 70 on each size.

**The verifier, and the fix round.** One independent verifier re-derived round 6 with its own scripts, from the meshes
and the G-code, on both sizes. It checked:
- the flat stop (1.91 degrees, 3.24 with the pin's play, only the tongues touching);
- the catch (no overlap at 87, the strips' give through the fold, which face meets which way);
- the snap (the ridges' reach at home and along the whole slide);
- the as-laid gaps and slits, the plate files' cover, and 70 numbers in this section.

It refuted none. It found two things worth changing, and both were measured again independently before anything
changed:
- **The bump reached 1.4**, which put its top exactly on the device's side plane. It was 0.064 off the 7.5's side, and
  touched it with the device moved 0.2 toward that wall, which the walls' clearance allows. Pressed in, a bump could
  drop into a recess in the side and catch on the cover's way on. Now it reaches 1.2, flush with the walls' inner faces:
  0.16 / 0.03 off the device even when the device is pushed against that wall. The strip is freed along 20 (was 22),
  so the hold went up, not down.
- **The window's catch-side clearance** was 0.15, and 0.17 as built, because the faces came out 0.9 degrees steep. It
  let the back swing 1.0 degree off its stop before the catch took the device's lean. Now it is 0.05 with the faces
  exact: 0.30 degrees. The stand is checked again on the catch.

Both are now rows of `check()` (`click.slack_deg`, `click.bump_to_device_mm`, `stand_on_catch`). Its other notes are
answered above: the print times come from the plate files' slices, and the flat stop's angle is bisected (1.9, not the
0.25-degree step's 2.0). After the fix, everything above was rebuilt, re-sliced and read back on both sizes.

## v6 round 5: the easel, a tighter slide cover and a rounder front

Ian (2026-12-12), after the three stand proposals: "I say let's try out easel. My suggestion would be to improve grip
with the actual slide cover mechanism, it should be able to clip in/snap in with some security/tightness so it doesn't
slide off easy. And its corners should be rounded, at least the ones that hit human contact on the edges/brims. As a
matter of fact, I'd say we should change that about the existing front cover too, rounding out the corners a bit and try
to improve its snap fit to the intermediate plate too (the one with the usb runway). That is the only other part of the
design to change."

Read as: the slide cover (`src/slidecover.py`, rewritten) and the tub. "The existing front cover" is the tub; "the
intermediate plate (the one with the usb runway)" is the back shell. Only the tub changed for that fit: the back shell,
T cover, grip, midplate and key caps are round 4's, unchanged (their code is, and their meshes' volumes match their
round-4 slices). Every number is from `out/<size>/slidecover.json`, `checks.json` and `slice.json`; "5.76 / 7.5" gives
both sizes. Round 3's shield stand is kept in `archive/v6r3-src/`.

**The easel** (concept B of the three, `out/concepts/options_<size>.png`). The cover folds once, across:
- **The base**, the open end (46.7 / 50.2 long), lies outer face down. The device stands on it on its chin, screen toward
  you and the keys in a row along the table, its grip's round in round 3's seat (a groove with an 18-degree ramp).
- **The back**, the rest (84.2 / 92.1), folds up 87 degrees behind the device, 3 degrees back from upright. The device
  leans 18 degrees back onto the back's top rim, on the T cover between the side keys: the rim is notched 2 mm over each
  side's keys and slits, and the nearest key stays 1.7 / 2.3 clear of the whole cover.
- **Table:** 48.5 / 52.0 deep (round 3: 130.1 / 141.5).
- **The hinge** is round 3's captive pin hinge made the cover's whole width: 11 + 10 / 14 + 13 knuckles on one pin, fused
  in the base's knuckles and turning in the back's teardrop bores, 0.3 round the pin. It prints in place: the halves'
  least gap is 0.30 in CAD and 0.302 as laid (limit 0.05).
- **The click.** The device's lean pushes the back toward flat, so the back clicks up. Each side wall laps at the fold.
  The base keeps the wall's outer 1.2 as a spring strip, freed from it by a slit along 21 mm; like the prongs, it bends
  in the layers' plane. The back keeps the wall's inner 0.8, which swings inside the strip. A bump on the strip rides
  the back's wall from 59 degrees and drops into a window in it at 87, where the back's plate lands on the strip's end
  (the stop).
  - It takes a light push to click up and about 1 N at the back's top to fold it down. The turn that unclicks it is
    78.7 / 84.1 N mm, or 65.6 / 70.1 if the laps' gap prints 0.1 wider (72.0 / 77.0 read off the CAD's own fold).
    *(Round 6: the model took the back's wall to give 20 N/mm, and an FE with the window cut out gives 9.7. Printed, it
    held far less; see "v6 round 6".)*
  - The device puts 14.8 / 24.5 N mm on it standing, 22.8 / 34.8 with a key pressed (the TS365ZJ's click, 2.45 N), and
    24.8 / 36.9 with a cell that fills the battery room. That leaves 2.6 / 1.9 x at the wide-gap end. The strip bends
    0.42 % (0.49 % at the narrow end).
  - As laid (the CC2 slice, both sizes): the laps' gap 0.40, the bump's reach 1.00, its ride 0.60, the window 2.412
    along y (CAD 2.412). The stop as laid: 86.95 / 86.96 degrees (limit 85.5 to 88).
- **Balance.** The centre of mass is 66 / 72 up, 27.8 / 29.4 behind the open end and 20.7 / 22.6 ahead of the back's
  foot. A key press never tips it back. A press of 0.64 / 0.95 N (mu 0.3) slides the whole stand back on a smooth table,
  as round 3's did: steady it with a finger, or stand it on a mat.

**Its grip on the device.** In carry it is still round 3's front shield, slid on from the far end:
- **The prongs** are 1.4 thick (1.0), their ridges 1.0 into the chin corners (0.9) with a 55-degree back face (50).
  Pulling the cover off takes 18.3 / 19.8 N (round 3: 4.65 / 5.04), pushing it home 5.0 / 5.4 (1.7 / 1.8). They bend
  0.53 %. *(Round 6: those were a formula's. The ridges bear on the chin's R5 corners, and read off the CAD round 5 holds
  3.8 / 4.1 N; see "v6 round 6".)*
- **Lip A** sits 0.25 off the thin zones' back rounds (0.33).
- **The walls** are 2.4 thick (1.6) for the laps, so the cover is 136.6 / 182.2 wide (135.0 / 180.6), as deep as round
  3's (11.8 / 12.7). Lip A runs 12.5 / 10.9 on the base and 66.2 / 73.1 on the back; the laps take 10.4 / 11.4 each
  side of the fold.

**Rounded where hands go:** the outer face's edge (a 45-degree bed chamfer rounded R1.2), the rims (R1.0), the open
end's corners (R1.5: the prongs' tips are round) and the plate's leading edge (R0.6). The prongs still lay a 1.0 first
layer, the strips 0.8 (`support_read`: no fails).

**The tub**, round 4's with two changes:
- **The front edge** is R2.5 over its 45-degree bed chamfer (round 4: R1.6 over 0.6, now 0.8). The chamfer still starts
  past the round's 45-degree point, so the face-down print has no shallower overhang. The key slits, 2.4 / 2.45 in from
  the chin's edge, are untouched (the round reaches 0.8 in).
- **Crush ribs on its tongue.** The tongue ran 0.15 clear of the back shell's groove all round, so only the screws held
  the two together. Now 21 / 23 ribs, 3 mm long every 14 mm (none within 9 of the USB port), stand 0.12 into the
  groove's outer side over its straight part, so the back shell presses on and stays (`params.SEAM_RIB`).
  - `checks.seam_press`: every rib 0.12 into the back shell over 0.59 of its height. Round 4's tub has none and fails.
  - As laid (`slice.rib_readback`, the layer through the groove's straight side): every rib 0.12 past the groove's side.
    Round 4's G-code reads -0.15 there and fails.
  - How hard the press is, is unproven until printed. The one number is `SEAM_RIB['proud']` (0.12).

**Found and fixed on the way** (each check shown failing the first try and passing now):
- The 7.5's walls reach 10.94 below the hinge's axis (the 5.76's 9.96). With a 10.4 laps zone, its back's wall met the
  base's at 78 degrees. The zone now follows the walls (`lap_zone`, 0.45 past them): both fold free to 86.9 and stop at
  87.0.
- The window's leading bar, all that holds the click, ran down to 0.56 beside the back wall's edge. The window is turned
  5 degrees and shortened: `window_bar_mm` 1.32 at its start on both (the bar that holds the click), and 1.11 / 2.09
  toward the walls' rims (limit 1.0).
- The stop met the back's plate along the strip's whole end, 2.5 from the axis at its top, so a strip printed 0.1 long
  stopped the back 2.3 degrees early. Now only its last 3 mm toward the rim touches (relieved 0.5 above): 0.1 long costs
  0.7 degrees, 0.2 reaches the read-back's limit (85.5), 0.4 fails it (84.0).
- The click's read-back fails a print with the back's wall 0.3 out (a ride of 0.9; limit 0.4 to 0.8).

**The verifier.** One independent verifier re-derived the claims above with its own scripts, from the meshes and the
G-code, on both sizes: the halves' gap flat (0.2997) and as laid (0.302); the fold free outside the bumps until 86.99,
where the strips' last 3.3 mm meet the back's plate; the click's ride through the fold and the window's bars; the stand
(the device meets the back at 17.9995, on the T cover only, between x 5.1 and 55.3; the nearest side key 1.71 / 2.28
off the cover); every crush rib 0.120 into the back shell in CAD and 0.12 past the groove as laid (the bare tongue
-0.15), the tub touching the back shell nowhere else; and the section's numbers against the reports. It confirmed every
one and refuted none. Its one note, that this section gave only the window's start bar, is answered above.

**Pictures first** (`out/<size>/pictures/`):
- the stand: `slidecover_easel.png`, `_stand_side.png`, `_stand_front.png`, `_stand_back.png` (the lockup on the back);
- carry: `slidecover_on_front.png`, `_outer.png`, `_inner.png`;
- the fold's corner: `_fold_flat.png`, `_fold_up.png` (the strip and its slit, the back's wall and its window);
- true sections: `_cut_click.png` (the bump in the window, folded), `_cut_knuckle_base.png`, `_cut_knuckle_back.png`,
  `_cut_pin.png`, `_cut_stand_seat.png`, `_cut_stand_mid.png`, `_cut_lips.png`;
- the tub's edge: `iso_front.png`, `edge_*.png`.

**To print:** plate 1 (the tub) and plate 5 (the easel). On the CC2: 38 min, 14.2 g / 49 min, 19.8 g, and 1 h 21 min,
51.6 g / 1 h 50 min, 73.6 g. Your round 3 or round 4 key caps fit the new tub unchanged: if you have them, delete the
caps from plate 1.
- The first time, fold the back up and down a few times: the hinge printed in place may need a firm push to free it.

**The one test:** print plate 5 alone. Fold the back up until it clicks, stand the device in it and press each key. If
the back folds down under a key press, or won't click home, the remedy is one number: `DET['h']` (the bump's reach, 1.0).
*(Ian printed it: the click held too little and the cover slid off. Round 6 replaces the click with a catch, whose
numbers are `DET['reach']` and `DET['catch_deg']`; see "v6 round 6".)*

## v6: everything Ian asked for since his last print

Every number below is from `out/<size>/checks.json`, `slidecover.json` and `slice.json` (CAD, then the OrcaSlicer CLI on
the CC2 presets and the G-code read back). "5.76 / 7.5" gives both sizes. Each new check fails the old design (v5's,
or v6's first try where v5 had nothing to check) and passes v6. One independent verifier re-derived every claim; its
findings and the one fix round they took are at the end of this section ("The verifier's round").

**1. The side keys.** "I'd like if the pressing mechanism was reactive more to force on the edge of the device with a
hint of vertical force, more diagonal if anything ... a living spring printed in place ... avoid having to use those
rails to guide the separate button pieces."
- **What they are now.** Each key is a tab of the T cover's edge between two slits, over its switch: SW1, SW4 and SW10
  (power) on the spine's +X edge, SW5 and SW7 on its -X edge. The tab turns about a flexure inboard of the switch, two
  layers (0.4) on the cover's bed face, 5.0 long and the key's full width (6.5; the power key 5.5, harder to hit by
  accident, as the 4.26's). A rod hangs inside the wall to a nose on the plunger. A press down or diagonally on the
  edge turns the tab, so the nose swings in. The flexure is the spring; the switch's own spring helps it back. Nothing
  is a separate piece: the keys print with the T cover, and the midplate has no rails or cradles any more.
- **The press** (`checks.side_keys`, a beam model of the flexure solved exactly with the switch, the nose's friction
  and both case stops, each force bisected to 0.0001 N; MJTP1117, typical print):

  | press on the key | v5 | v6 (5.76 / 7.5, SW4) |
  |---|---|---|
  | straight down on the edge | cannot move it (it slid along X only) | clicks at 1.39 N |
  | diagonally on the edge (45 degrees) | 3.2 N | 1.96 N |
  | diagonally on the flank | | 1.46 N |
  | straight in on the flank (the red zone) | about 1.6 N (the only press it took) | 4.98 N |

  - The click comes 0.48 to 0.60 mm along the press, at 0.71 to 0.82 % strain in the flexure.
  - **At rest** the nose sits 0.05 to 0.06 into its plunger (SW1 grazes at +0.02 / 0.00), so the flexure gives and the
    key rests on the switch with at most 0.35 N (limit 0.38: 0.3 x the switch's least force), short of its click.
  - **Case stops.** A hard press anywhere ends on the switch's own stop and a ledge on the back shell under the rod's
    foot: the flexure strains at most 2.16 / 2.01 % under 10 N (limit 2.2). The ledge leaves the switch at least
    0.347 / 0.398 of its travel at the worst print (limit 0.34).
  - **The sweep.** Each key was moved through 355 states of the model (its most raised rest; every press, 0.5 to 10 N,
    with the board where it is drawn and where it lets the key go furthest) against every part and board component. It
    meets only its plunger, its ledge and its switch's stop, where the model says they bear.
- **SW10 on an old board.** Rev 1.03 moved SW10's plunger 0.22 in. No one nose suits both boards with a two-layer
  flexure, so SW10 is drawn for Rev 1.03 / 1.04, as on the 4.26. On a Rev 1.0 board it rests on its plunger with about
  0.6 N, never clicked at rest (0.105 of 0.15 pre-travel), its edge about 0.7 proud, and a hard 10 N press strains its
  flexure 2.25 / 2.01 % (the 5.76's just past the 2.2 limit).
- **Caught on the way.**
  - The ledges' and notch floors' heights now sit on whole layers of the back shell. The first heights (gaps 0.65 /
    0.75) would have printed 0.6 / 0.8, where SW5 and SW7 left the switch 0.337 of travel against 0.34. The noses were
    retuned for the gaps that print; `sidekeys.geometry` now refuses a height off the grid.
  - The model had a hole at the click (the switch's force jumps from its spring's 1.57 to 1.86 N), so some presses had
    no state; a click regime fills it.
  - A 0.3 rod-to-wall clearance let the stiffest rest touch the wall (0.08 on SW10); it is 0.4.
- **As laid** (both sizes): every flexure is two layers, every slit is open on every layer, every nose's face is within
  0.001 of CAD, and every notch floor and ledge top is on its CAD layer.

**2. The T cover between its far screws.** "It still has some bowing and protruding especially on the perimeter
between the two m2x8 screws."
- Four more latch arms catch the spine's far wall between the two far posts (the far wall is a fifth wall the cover's
  arms catch). The longest stretch of that edge with nothing holding it drops from 63.7 mm (v5: the two screws only)
  to 16.5 mm (`checks.cover_holds`, limit 25; v5 fails it).
- The check now holds every wall to 25 mm (the verifier found it gated the far wall only). The other walls' longest
  stretches are 20.5 / 21.2 mm, and one is 28.1: the +X band over the reset hole and the USB port, between the arms at
  y 25.0 and 53.1. It passes only because no arm fits there: its largest free run between the two openings' keepouts
  is 2.4 mm, and an arm needs 6.5. The check records it (`longer_no_room`); take an arm out of any wall with room for
  it and the check fails. If the cover bows there, the USB box would have to carry a catch.
- **The 5.76 grows 1.1 mm at its far end** (116.75 from the board's origin), to give those arms room past J6.
- The arms' lead-in tips stand 0.29 past the seam, into the tub's top wall, which sits on that wall: the tub has a
  relief over each arm (`tub.far_latch_reliefs`). The static check found the tips first (0.13 mm³ an arm).

**3. The USB port.** "I'd rather the port itself were surrounded professionally across its entire opening, even with
some imprecision."
- A **bezel** frames J1's mouth all round: a 0.5 plate 0.115 in front of the socket, its hole the plug's shell plus
  0.12 a side and the board's play, corners R1.2. Fins carry it to the wall's notch, and quarter rounds run the notch's
  sides out to the outer face. The plug's overmold stops on the bezel, 0.165 short of full depth (the 4.26's rule).
- **Fit, both boards** (`checks.usb`, the hole measured on the cover's mesh, the cover at its home as printed, the
  board anywhere in its play; flats in the order -y / +y / toward the back / toward the board):
  - 5.76: 0.12 / 0.12 / 0.13 / 0.47 (Rev 1.0) and 0.12 / 0.12 / 0.27 / 0.33 (Rev 1.02, its socket 0.14 nearer the
    board);
  - 7.5: 0.12 / 0.12 / 0.18 / 0.62 and 0.12 / 0.12 / 0.32 / 0.48.
  - Every flat must clear 0.10. The one toward the board must clear 0.30: it is the hole's top in print, the bezel's
    first layer over 6.8 mm of air, laid as one free bead that hangs round and sags (`USB_ROOF_ALLOW` 0.20).
- **As printed** (the hole as laid, the cover at its home as laid): the hole lies exactly on CAD, so the flats are those
  above. The 7.5's cover sits 0.05 behind CAD (its walls print 7.0 tall, drawn 6.95), so its hole is drawn for that
  home (`COVER_HOME_DZ`, as the 4.26's `LID_HOME_DZ`); drawn for CAD, the Rev 1.02 plug had cleared its top by 0.08.
- **What shows.** Rays through the opening meet only J1 and the case (`checks.usb_visible`). Through v5's open notch,
  84 of them met the board's edge and three more CR1 and U6.
- **Unplugging.** The cover now frames the port, so a plug slides out 10.8 mm along the runway before its shell clears
  the cover and it can lift away. The runway is 2 mm longer (28) so an 18 mm overmold can; at 26 only a 16.75 one
  could.

**4. The board's two holes by the chin keys.** "If there aren't already screws positioned for the board's two mounting
holes beside the 4-buttons at the bottom, I'd say take advantage of them so that positioning can become consistent."
- An **M2 x 12** at H3 and at H4, from a counterbore in the grip (as the grip's five), threads 3.6 mm into the T
  cover's post, passes through the board's 2.2 hole and ends in a 2.2 locating bore in the tub's boss: 1.0 / 1.35 short
  of the bore's end, 0.8 of plastic in front of that. `checks.board_screws` reads these off the built parts along each
  screw's axis (v5's parts fail it: the cover has no pilot there, and the tub's locating pin stands on the axis).
- The board now sits within +-0.10 at its switch row (the screws' 2.0 shanks in its 2.2 holes), where v5's tub pins
  left +-0.15 (`checks.board_screws`; v5 fails its 0.10 limit). H5's pin is d2.0 too. The screws don't clamp the
  board: its posts and the midplate's springs hold it front to back.
- **As printed:** the seats in the grip and the bores' floors in the tub are on their CAD layers, so each tip stops
  1.0 / 1.4 short of its bore's end, with 3.6 mm of thread in the post.

**5. The slide cover.** "The slide cover is so huge and the 'kickstand' just popped off. Let's drop the reversible
requirement and maybe just make it be one of those old otterbox tablet cases where it had a simple propping kickstand
mechanism inside the cover" (with Seidio's Dilex shield stand).
*(Round 5 replaced this stand with an easel and tightened the cover's grip: see "v6 round 5". Round 3's source is in
`archive/v6r3-src/slidecover_shield.py`.)*
- **Smaller.** It goes on the front only, so its walls stop at lip A: 11.9 / 12.9 mm deep, against v5's 22.2 / 22.6
  (46 / 43 % less). It still slides on from the far end and snaps into the chin corners. The prongs are 1.0 thick
  (v5 0.8), which gives back v5's snap with the shorter walls (about 1 N a prong, 4.6 / 5.0 N to pull it off).
- **The stand.** Lay the cover outer face down and flip up its prop. Stand the device in the cover's open end on its
  chin edge, screen out, keys along the table. It leans back 22 degrees onto the prop, which meets the spine's back
  51.5 / 55.6 mm up from its chin edge (an easel's height). Nothing stands in front of the keys.
  - **The seat.** The grip's chin-back round rests in a groove across the floor, whose front side is a ramp the chin
    face lies on. The prop's push needs the seat to push back at 19.8 / 20.2 degrees from vertical, and the round and
    the ramp offer 22, so it holds by its shape, not by friction. The first try met the spine 14 mm lower and needed 37,
    which only friction could give.
  - **A heavier cell** (Ian wants the option of a thicker one): the stand holds by shape while the device's centre of
    mass stays no further behind the round's centre, along the table, than the prop's contact's distance up the back
    times sin 22: about 2 degrees of margin with the stock cell.
    `slidecover.stand` swaps the stock cell for one that fills the battery room (7.2 thick over the 503035's footprint,
    18.3 g against the stock 10.5) and the seat then needs 21.1 degrees on both sizes: any cell that fits still holds
    by shape. The shape alone holds up to 14 / 18 g more than the stock cell at the cell's place.
  - **The prop** is a 46.7-wide panel of the plate, 76 / 82 long, hinged behind the device. It opens 40 degrees, where
    a heel on each of its knuckles lands on the plate's stop wall; the device's lean pushes it onto that stop (0.45 /
    0.68 N, 4.6 / 7.7 N on the heels). Its free end is cut back 18 degrees, so it lies flat on the spine.
  - **The hinge can't pop off.** Five prop knuckles turn on one continuous d1.4 pin, fused to the plate's four
    knuckles between them and to the plate past both ends; each bore is a teardrop, 0.3 clear of the pin. v5's leg hung
    on two 0.8 cones that went 0.3 into their sockets. Now the prop comes off only if the pin breaks
    (`slidecover.prop_captive`).
  - **Shut, it stays shut.** v5's two detent fingers in the plate hold the prop flush when the cover is carried: a
    0.35 bump on each sits in a groove in the prop's edge, and about 1.5 N at the nail notch in its free end flips it
    open (`slidecover_cut_detent.png`).
  - **Checked** (`slidecover.check`): the prop prints 0.30 clear of the cover everywhere and swings free to 39.5
    degrees, then lands on its stop at 40.0. The device settles at 22.0 degrees (designed 22), touching the prop only on
    the spine. It clears the side walls by 0.62 / 0.37, the prongs' ridges by 0.85 and everything else by 0.59. It
    lowers in from 15 mm above without touching anything.
  - **As laid:** the prop's beads stay at least 0.302 clear of the cover's in every layer (the pin in its bore, the
    tightest). Its heels land on the stop wall at 39.0 degrees at three knuckles on both sizes (CAD 40).
  - **One caveat.** The whole stand weighs 185 / 273 g. On a smooth desk a straight press on a chin key slides it once
    the press passes 0.7 to 1.2 N (5.76) or 1.0 to 1.8 N (7.5), and the keys click at 1.6 to 2.5 N. Press a little down
    as well as in, or steady it with a finger.
- **The logo** (wordmark and icon) stays on the outer face, behind the prop, in two colours.

**6. The key caps.** "The legs for the button caps are way too fragile, the mechanism likely needs something a bit
sturdier."
- Each cap stands on a **solid post** (3.4 x 2.2, 4.0 long) in a socket in the key's rod, held by four crush ribs 0.2
  proud (0.1 interference a side). Nothing on it flexes.
- Its weakest bending stiffness is 14.3 x v4's pair of tines (3.02 against 0.21 mm⁴). A 5 N knock 1.8 mm out puts
  3.3 MPa in it, against 23.5 MPa in v4's tines (`checks.keycaps`, limit 15: about half the bond between printed
  layers; v4 fails it).
- Press each cap straight on until its face meets the key's (a 0.6 seat gap stays below the post).
- **As laid:** the posts measure 2.600 across their ribs and the sockets 2.400, as drawn, so each rib bites 0.100 a
  side (`slice.py` as_printed, limits 0.03 to 0.20).

**6, rounds 2 and 3: the caps go on either way, and the arrows point up and down.**
- **Round 2.** "Can you make a slight modification to the front plate so that the buttons still have motion to push
  inward if the caps are on them? it acts as an obstacle when pushing in."
  - **What Ian printed** (his job of 2026-12-12, 10:40: plates 1 and 3 in one, kept in `out/ian-prints/`): read back
    against the CLI's slices, his tub's first layer matches within 0.0003 mm rms and his four caps within 0.002. Every
    key's slit is open on every layer of the skin (0.70 wide on the first, 0.50 above). His parts are as drawn.
  - **As drawn, a cap couldn't reach the plate:** `checks.caps_either_way` turns each key with its cap from its most
    raised rest to its worst stop, and the cap stayed at least 0.59 from the fixed plate.
  - **Turned round, it could.** The post wasn't under the cap's middle (0.42 toward the chin on the 5.76, 3.05 toward
    the hinge on the 7.5), and it went into its socket either way. Turned round, the 5.76's cap reached 0.18 past the
    slit onto the plate at the chin end, so a press drove it into the plate from the first degree; the 7.5's rested on
    the plate past the hinge line. The caps had gone on turned round, for Ian's left hand. Round 2 first keyed them to
    go on one way only (a tongue in the socket, a groove in the post).
- **Round 3.** "You gotta make em reversible so that someone can hold the device left or right handed", and "make the
  'left/right' caps up/down respectively with the arrows". The key is gone.
  - **Each cap is symmetric about its post**, so it lies the same either way round. The socket sits at the middle of
    the largest cap the tab's rigid part takes, where the rod lets it (`tub.cap_axis_y`):
    - 5.76: the socket can't move toward the hinge (its wall would run into the switch's side of the rod), so the cap
      is symmetric about it: 7.52 long (round 1: 8.35), 3.76 each way from its post, 1.13 short of the flexure;
    - 7.5: the socket moves 3.05 toward the chin, to the cap's middle, in a boss under the tab joined to the rod (the
      rod's width, 0.7 walls, its floor 0.6 under the socket's end). The cap keeps its 9.45, 4.725 each way.
  - **Either way round**, `checks.caps_either_way` puts the cap in and turns the key through its whole sweep: both ways
    go in and stay 0.59 from the plate, on both sizes. The 7.5's boss meets nothing (the static check, the key's sweep).
  - **The icons.** Back, OK and two arrows that point along the row of keys (`KEY_ICONS`). In the right hand (as drawn,
    `grip_keys.png`) the keys read ▲, ▼, OK, Back from the top. In the left hand (`grip_keys_left.png`) the device is
    the other way up: turn the Back and OK caps round so they read upright, and leave the arrows. They then read Back,
    OK, ▲, ▼: SW3 (Ian's Left) up, SW2 (Right) down. The two arrow caps are the same part; either goes on either way,
    to point up or down.
  - **The 5.76's press:** its cap's middle moved 0.42 toward the chin, so a press there clicks at 2.98 N (round 1:
    3.14), the flexure at 0.74 % (0.78).
  - **As laid** (both sizes): every socket on its CAD line (5.76: y -4.40; 7.5: -7.45, in its boss); each cap reaches
    3.76 / 4.72 from its post either way. Either way round it stays 0.65 from the plate past the slit (limit 0.3) and
    1.13 / 0.30 short of the rigid part's end (limit 0.15).
  - **To print:** plate 1 again, the tub and its four caps (38 / 49 min on the CC2), and on the 5.76 the slide cover
    too: its cap pockets got shorter with the caps (plate 5).

**6, round 4: more room round the chin keys.** "There is not much room for error on the front button tabs, maybe leave
some room so that they don't get stuck when pushed inward. I have not inserted the button caps yet, so maybe this only
happens without those."
- **What Ian printed** (his job of 2026-12-12, 13:49: the round-3 tub, kept in `out/ian-prints/`). Fitted to the CLI's
  slice by its first layer, every outer wall but the slits' outer edges (which round 4 moved) lies within 0.2 of it,
  rms 0.014. Every slit was 0.50 wide above the first layer (0.70 on it), as drawn. Every slit had an outer wall's
  seam in it on every one of the skin's six layers (SW3: five), most of them on the tab's own side about 1 mm from its
  free end, the part that moves most.
- **Why the keys caught is unproven.** In the CAD nothing touches: through its whole sweep the bare round-3 tab stayed
  at least 0.47 from the slit's walls (`checks.caps_either_way`'s `bare_tab`, run on round 3's tub). The candidates are
  a seam's blob on each of the facing walls, a press near one edge twisting the tab, and (with the tub face up on the
  table) the rods meeting the table 0.45 / 0.65 into the press. The bare tab's only spring is its own hinge; in the
  case, the switch's spring pushes it back out too.
- **The change:** the slit round every tab is 0.8 (`KEY_GAP`, was 0.5) on both sizes, at the sides and the free end.
  The tab, its rod and the caps are unchanged. The inner chin wall stays where it was (`BOT_IN` no longer follows
  `KEY_GAP`), so every part but the tub is byte for byte round 3's (the back shell, T cover, grip, midplate, caps and
  slide cover). In the tub:
  - the slit's outer 0.2 at the free end is blind, over the inner chin wall's top 1.4 behind the face;
  - the middle screw's boss (between SW8 and SW3) reaches 0.14 under the slits beside it, behind the skin;
  - the glass stop beside SW2 is 0.3 shorter.
- **Room through the sweep** (`checks.caps_either_way`, both sizes, every key, each cap as drawn and turned round): the
  bare tab now stays at least 0.77 from the slit's walls and a cap 0.89, both at the free-end corners (round 3: 0.47 /
  0.59). The nearest thing to either is now the inner chin wall: 0.62 from the tab's free end (its 0.6 at rest) and
  0.78 from a cap under a hard press (limit 0.3).
- **As laid** (both sizes, the per-part slice and the CC2 plate file itself): every slit is 0.795 to 0.80 wall to wall
  on every skin layer above the first and 1.00 on the first, on all four keys. `slit_width_laid` gates it at 0.75:
  Ian's printed round-3 tub reads 0.497 and fails, round 4 passes. Each cap stands 0.95 from the plate at the free end
  (`key_caps.to_plate_at_free_end`; round 3: 0.65). The CC2 plate files still put a seam in the slits: the seam's place
  is a near tie there, and the wider slit is the room for it.
- **To print:** plate 1 again (38 / 48 min on the CC2 with the caps). Round 3's caps fit the new tub unchanged, so if
  you have them, delete the caps from the plate.
- **The one test:** hold the bare tub in your hand, off the table, and press each key as you would in use, at its
  middle and then near one corner. If one still stays in, photograph its slit from the front, close up, with a light
  from the side: whether it is wedged against one wall, and which, tells the candidates apart.

**7. The OK key.** "I also notice the button rod for the 'okay' button needs a bit more pressing in than the others."
- The CAD is identical for all four keys. Ian's own job (the ElegooSlicer G-code of plate 1 from 2026-12-11) was read
  back (`src/plate_fit.py`, `src/nose_read.py`), fitted to the tub by its first layer. The four noses were laid alike:
  every face within -0.02 to -0.04 of CAD on every layer, no seam on any nose. **So the tub's print is not why the OK
  key differs.**
- Two candidates, neither proven:
  - the OK cap not fully seated on v4's tines;
  - SW8's plunger at the short end of the TS365ZJ's +-0.2 tolerance.
- **The one test that decides it:** pull the OK cap off and press the bare tab. If it still needs more travel than its
  neighbours, it is the switch (or the board under it). If not, it was the cap. v6's posts seat positively either way.
- **The spread across all four keys** ("overall inconsistent") comes from the stack each key's rest sits in: the board's
  place, the print and the switch's own plunger height. v6's H3 / H4 screws sit right beside the four keys and hold the
  board there to +-0.10 (v5's pins +-0.15), which narrows the stack from +-0.45 to +-0.40. The TS365ZJ's own +-0.20 is
  the biggest share left, and no case can take it out.

**The verifier's round.** One independent verifier re-derived every v6 claim above from the parts and the G-code with
its own scripts. It refuted none and found the following, all fixed in one round. Each changed gate was shown failing
the old design and passing the new one.
- **The USB hole's top (R1).** Over the hole, the bezel's first layer is one bead across 6.8 mm of air. Laid on nothing,
  it hangs round, about 0.30 across, so 0.10 below its layer, and it sags; the 5.76's Rev 1.02 plug cleared it by only
  0.13. The top in print now clears the plug by at least 0.30 (`USB_ROOF_ALLOW`), so the hole is 0.2 taller toward the
  board on both sizes. `checks.usb` and the as-printed read-back both gate it: the old holes fail (0.13 / 0.28), the new
  pass (0.33 / 0.48). How far the bead sags is still unproven; the deciding test is below (Risks).
- **`cover_holds` (B1)** held only the far wall to its limit. It now holds every wall (item 2).
- **Stale weights (B2).** `slidecover.py` had weighed a slide cover sliced before a change (57.8 g; the slice now says
  50.7). `slice.py` now records the volume of every mesh it slices. The stand takes a part's sliced grams only while its
  mesh still has that volume, and otherwise uses an estimate and says so (`grams_from`). The stand weighs 185 / 273 g
  (it said 190 / 280).
- **Read-back precision (B3).**
  - The read-backs walked in 0.005 steps, so an edge could read up to 0.005 off (the caps' ribs read 0.095, the USB
    hole's side 0.105). They now bisect to 0.0001.
  - The T cover's bed offset came from its first-layer fit 0.002 off. Every per-part slice keeps its STL's place, so
    the read-backs now take the G-code header's extruder offset, (0, -1.5). The fit only checks it, within 0.02.
  - Read exactly, the USB hole's sides sat on the 0.10 limit itself (0.098 and 0.102 with the fit's offset): they were
    drawn there. Every edge of the hole is now drawn 0.02 past its limit (`USB_EDGE_MARGIN`), so the sides read 0.12
    as laid.
- **The screw stack (B4).** `checks.board_screws` took the thread and the tip from the design's own numbers. It now
  reads them off the built parts (item 4).
- **Click forces (B5)** were read on 0.0625 N steps (1.44 for the model's 1.39). They are bisected now (item 1).
- **The 5.76's outputs (B6)** predated an edit to `params.py` and `cover.py`. After the rebuild, only this round's
  change to the T cover's hole differs, on both sizes, and every part has been sliced again.
- **The stand's margin (R2):** "A heavier cell", item 5.
- **Found on the way: OrcaSlicer is not deterministic.** The back shell sliced from a byte-identical STL with identical
  settings (all 622 keys) laid 206 mm more internal solid infill and 26 mm less gap fill: 20.70 g, against 20.52.
  Its walls and skins, which the read-backs measure, came out identical. A part's grams can move about 1 % between
  two slices of the same file.

## v5: Ian's three requests

Every number below is from `out/<size>/checks.json`, `slidecover.json`, `slice.json` and `inlay_switch.json` (CAD,
then the OrcaSlicer CLI on the CC2 presets and the G-code read back). "5.76 / 7.5" gives both sizes.

**1. "Please ensure the buttons are easy to press, no excessive straining or pushing in should occur. The rod should
rest grazing on the buttons for little dramatic impact when pressed."**
- **What changed.**
  - The rod's nose now rests on the TS365ZJ's plunger as drawn. v4 held it 0.34 off, so a press first moved the cap
    freely and then struck the switch.
  - The nose's flat moved to z -2.20 on both sizes (the 5.76's was -1.90), so it stays on the plunger from contact to
    the stop on both switch types.
  - The 7.5's flexure is 4.9 long (v4: 5.0), because its rod moved 0.34 toward the hinge.
- **Lighter and shorter.** At a nominal click on the TS365ZJ, pressed at the cap's middle (v4's table, like for like):

  | | v4 | v5 |
  |---|---|---|
  | force | 3.5 / 3.4 N | 3.14 / 2.96 N |
  | travel from rest | 0.80 / 0.68 mm | 0.39 / 0.32 mm |
  | flexure strain | 1.13 / 1.04 % | 0.78 / 0.66 % |

  - **At the cap's free end:** 1.99 / 1.79 N over 0.48 / 0.45 mm.
  - **At the switch's stop:** 1.09 / 0.96 % nominal, 1.44 / 1.38 % at the worst corner of either switch (limit
    2.2 %).
  - **Under a hard 10 N press:** 2.21 / 1.88 % nominal, at most 2.63 / 2.36 % (an MJTP1117 at its loosest corner).
- **Grazing, not pressing.** The stack is +-0.45: board 0.15, print 0.10, the TS365ZJ's tip 0.20. The rest rules are
  the 3.68's (`preload_window`).
  - **The tight corner** (the nose drawn 0.45 into the plunger). The flexure gives way, so the nose rests on the
    plunger:
    - with 0.52 / 0.57 N (limit 0.59: 0.3 x the switch's least operating force, 1.96 N);
    - having pushed it 0.061 / 0.067 in (limit 0.075: half its least click travel, 0.15).
    - It never clicks at rest. The cap then sits up to 0.71 mm proud at its free end and clicks at 2.62 / 2.36 N.
  - **The loose corner.** The nose rests 0.45 off and clicks at 3.66 / 3.57 N.
  - **MJTP1117 boards** (the other switch, 0.28 lower): the nose rests 0.28 off (0.03 to 0.53) and clicks at
    2.44 / 2.39 N.
  - **The cover's pockets** are deep enough for a cap resting raised (`slidecover.caps_raised`, the key turned
    -3.47 / -3.28 degrees).
  - **Thin margin on the 7.5.** Its tight-corner load (0.573 against 0.588) assumes a straight worst-case sum of the
    three tolerances.
- **The checks** (`checks.front_keys`).
  - New rows: the nose within 0.05 of the plunger at nominal (`REST_GRAZE`); the rest load and pretravel limits
    (`REST_LIMIT`).
  - The click and the travel are now measured from where the cap rests, and the sweep starts from the most-raised
    rest.
  - Both ways: the graze row fails v4's 0.34 gap; the load and pretravel limits fail a nose drawn 0.25 into the
    plunger; v5 passes them all.
  - As laid, every nose face is on its CAD layer (0.00 off).

**2. "Add a kickstand to the slide covers. Make it happen somehow someway, print in place."** Then: "I sort of meant a
kickstand propping it up so that the buttons are on the bottom end toward the table, horizontal rather than vertical."
This is round 3 of the cover (`src/slidecover.py`; round 1 is in `archive/v4-slidecover-r1/`). Round 2 stood the device
in portrait on its side, and its stop was not sound as printed (see "The stop"). v4 found the cover couldn't be the
stand. Two changes make it one:
- **It goes on either face**, as the 4.26's does ("it sits on the front or the back"). Both ways it slides on from the
  far end and snaps the same ridges into the same chin corners.
  - **On the front (over the screen):** round 1's fit. Lip A hooks the thin zones' back rounds; 0.70 of play off the
    face.
  - **On the back:** turned over about the long axis, so the plate lies behind the grip. Lip B hooks the corner of the
    front face's bed chamfer, and lip C sits under the thin zones' back faces. The device can lift 0.45 to lip B and
    sag 0.25 to lip C or the plate, no more.
  - **The prongs** (0.8 x 20, standing 22.2 / 22.6 tall): 1.6 N to push on, 4.5 N to pull off, about 0.6 N of drag
    sliding.
  - **In the back pose** the USB-C port faces the cover's -x wall, which has a notch: the plug and its cable clear it.
- **The kickstand is cut from the cover's plate**, which is 3.6 thick so that the hinge fits inside it.
  - **Where.** Centred across the plate, its hinge running along the chin, 63.5 / 83 up the plate from the chin edge.
    The leg folds toward the chin; its free end stops 5.5 / 5.4 short of the edge the device stands on.
  - **Size.** The leg is 58 long x 56 wide (5.76) or 77.6 x 70 (7.5).
  - **Hinge.** A barrel R 1.8 along its hinge edge turns on two 45-degree cone pins on the slot's walls. Each pin sits
    in a socket in the barrel's end, 0.35 off it normal to the cone. The slot is 0.5 all round.
  - **Stop.** Past the hinge, at the outer face, the leg has a heel with a flat end face, 2.25 from the axis and 1.6
    tall (8 layers). The plate's stop wall is that face's plane turned by 35 degrees, so at 35 degrees the heel lands
    on it. The face leans back 0.2 over its height, so its outer edge, which closes on the wall fastest, lands first.
  - **Detents.** Two fingers in the plate (12 x 0.9) hold the leg shut with 45-degree bumps, 0.35 into grooves in its
    sides: about 1.5 N to open, 0.33 % strain. A nail notch at its free end lets you start it.
  - **Key caps.** With the cover over the screen, the leg's free end lies over the key caps, so it carries their
    pockets (2 deep) in its inner face.
  - **Printing.** It all prints in place, the cover's outer face on the bed.
- **Standing** on the chin edge, the cover on the back, the leg at its stop. The four keys sit in a row just above
  the table:
  - **Recline:** 26.1 / 23.7 degrees, 63.9 / 66.3 from the table.
  - **Centre of mass:** 20.0 / 19.9 mm inside the edge on the table, 14.0 / 25.8 mm inside the leg's foot, and
    42.6 / 65.0 mm inside the sides of the support between them. The total is 191 / 281 g, with the printed parts at
    their sliced grams and the glass, board and cell at rough densities (`slidecover.stand`).
  - **Pressing a key while it stands.** The keys are low and in front of the edge it stands on, so a press can't tip
    it back over the leg (`key_press_tips_N`: none can). It can push it back across a smooth table:
    - with friction 0.3 to 0.5 at the edge and the foot, it slides at 0.73 to 1.38 N (5.76) or 1.04 to 1.93 N (7.5)
      (`key_press_slides_N`), and a click takes about 3 N;
    - it stays upright as it slides; a finger behind it, or a cloth under it, holds it.
- **Over the screen** the leg can't touch the device when opened: its heel stays inside the plate
  (`kick_front_safe`).
- **Checked in CAD** against the built device (`slidecover.check`), in both poses:
  - **At home:** nothing touches but the ridges' designed preload.
  - **Along the slide:** 130 / 142 steps of 1 mm, clean.
  - **Moved past its play:** caught each way.
  - **The leg:** at least 0.30 off the cover as printed (`kick_clear`). It swings free to 34.5 degrees and meets its
    stop at 35.0 (`kick_sweep`).
- **The stop as printed** (the verifier's find; a new read-back).
  - **Round 2 passed in CAD only.** Its heel's corner met a square wall almost edge-on. It reached only 0.08 mm past
    the wall, and only in the first layer, where the CC2's 0.1 elephant-foot compensation shortens the heel and moves
    the wall back.
    - The verifier's own read of round 2's G-code and the new read-back both put that stop at 44.5 degrees on the CC2
      (designed: 35).
    - A heel 0.09 short would never have stopped at all.
  - **The new read-back** (`slice.kick_stop_readback`) works at three stations along the hinge:
    - it reads where every layer's heel and stop wall were laid across the hinge;
    - it turns the heel's laid profile about the axis until it meets the laid wall;
    - the stop must land between 31 and 41 degrees.
  - **Shown three ways:**
    - **Round 2's G-code:** 44.5 (FAIL).
    - **Round 3 with the heel's face parallel to the wall:** 30.6 (FAIL). Near the axis the face closes on the wall
      slowly, and the wall's 0.2 layer steps stand up to 0.07 proud of its plane, so a step met the face's lower part
      early.
    - **Round 3 with the face leaning back 0.2:** 35.9 on the CC2 at every station on both sizes, and 34.9 in the
      generic plate files (PASS).
- **The rest, as printed** (`slice.kick_readback`, `support_read`):
  - **Laid gap:** in every layer through the leg, its beads stay at least 0.359 off the cover's, edge to edge, on both
    sizes (0.352 in the generic plate files). The tightest is at the barrel's mid-plane; the limit is 0.05.
  - **Shown both ways:** with the leg's beads moved 0.5 mm, the same read-back reads 0.0 and fails.
  - **Supports:** nothing prints over air (0 fails, longest bridge 11.0).
- **A fix found in the G-code.** The prongs' strips of plate were 0.2 wide in the first layer: the plate's 0.6 bed
  chamfer, then the slicer's 0.1 elephant-foot compensation, narrowed them, and OrcaSlicer dropped them.
  - Their second layer then lay 1.2 off any bead for 20 mm on each side (`support_read` FAIL).
  - The strips now keep a square bed edge and lay 38 mm of first-layer bead a side.
- **Size and print:** 135 x 129 x 22.2 (5.76) and 180.6 x 141.5 x 22.6 (7.5). Plate 5 on the CC2: 1 h 18 min, 56.8 g /
  1 h 43 min, 79.3 g.
- **Pictures** (`out/<size>/pictures/`):
  - `slidecover_stand_front.png`, `_stand_side.png`, `_stand_back.png`: standing;
  - `slidecover_leg_open.png`;
  - `slidecover_outer.png`, `_inner.png`;
  - `slidecover_on_front.png`, `_on_back.png` (the back pose seen from the front);
  - the true sections `slidecover_cut_hinge.png` (the heel, its lean and the slanted stop wall), `_cut_pin.png`,
    `_cut_detent.png` and `_cut_lips.png`.

**3. "Add the grander logo to the slide cover, not just the wordmark."**
- **The full lockup**, as on the spine: the wordmark with the book icon on its right. It is engraved two layers into
  the cover's outer face, centred across the plate above the kickstand's hinge:
  - 50 + 8 + 30 = 88 wide on the 5.76;
  - 62 + 10 + 37 = 109 wide on the 7.5.
- **Which way it reads (round 3).** Right way up with the chin down: from the front with the cover over the screen,
  and from behind with the device standing on it. Turning the cover over and looking at it from behind cancel out.
  Round 2 read in the right hand's portrait hold.
- **Two colours.** Its two inlay bodies are modifier parts in plate 5, so every plate file now carries 8 inlays
  (`inlay_switch.EXPECTED_INLAYS`).
  - **ON** lays filament 2 only in the logo's two layers, none of it outside the glyphs and no filament 1 inside them.
  - **Coverage:** 94.4 to 96.1 % of the logo on layer 1 and 93.1 to 95.8 % on layer 2, the least piece 84.6 % (limits
    80 / 85 / 65 %).
  - **First layer:** as on plate 3, plate 5 then starts in filament 2, so its skirt and purge line are laid in
    filament 2.
  - **`--wrong`** (the inlays moved 1 mm) fails all three placement rows on every plate of all four files.
- **One known FAIL, not fixed.** On the 5.76's generic file, plate 5 OFF is not quite the no-inlay control. The 5.76
  passes 69 of 70 rows; the 7.5 passes 70 of 70. (Round 2 had the same on the 7.5 instead.)
  - **What differs.** The logo's modifier parts are in the file, switched off. OrcaSlicer then lays layer 0.8's sparse
    infill a little differently: 9.6 mm less path out of 5,583 mm, and 33 mm² of its 2,508 mm² of beads in other
    places.
  - **Against the limit:** 0.318 mm of filament in that one bucket, where the 4.26's limit is 0.3. The whole plate is
    within 0.34 mm of filament (of 18,506) and 1 s.
  - **The other layers.** Layers 0.2, 0.4, 0.6 and 1.0 differ too, but their walls, bottom surface, solid infill and
    bridge lay the same material: the bead areas agree within 0.04 mm², and their symmetric differences are 0.07 to
    0.99 mm² against areas of 700 to 15,000 mm².
  - **It repeats:** a second slice of OFF and of the control each repeat move for move, so the parts' presence causes
    it.
  - **Correction:** this note's round-2 version claimed "every wall is identical" and "line ends move 0.01 to 0.3 mm",
    and gave layers 0.8 to 1.0 only. The verifier's read of that G-code found walls shifted up to 0.04 mm and
    sparse-infill ends moved up to 2.25 mm, over layers 0.2 to 1.0.
- **Fix to the read-back itself.** It used to compare plates3mf's G-code (the whole file sliced in one run) against a
  control sliced one plate at a time.
  - OrcaSlicer's CLI isn't repeatable run to run: one whole-file run in six of the same 3MF laid about 1 % more
    internal solid infill on plates 1 and 5, over 24 inner layers, with an identical config.
  - That made 8 rows fail that weren't about the inlays at all.
  - OFF is now sliced the way the control is. A difference counts only if a second slice of both repeats it (an inlay
    that changed the print would repeat).

## v4: Ian's seven requests

Every number below is from `out/<size>/checks.json` and `slice.json` (CAD, then the OrcaSlicer CLI on the CC2 presets
and the G-code read back). Both sizes pass every check. "5.76 / 7.5" gives both sizes.

**1. "Add more screws so that it sticks together, try to add more secure joints for snapping as well, do not be afraid
to use different sized screws at different points."**
- **Grip screws: five per size.** v3 had two (5.76) and three (7.5).
  - All are M2 x 12 socket head, at y -3 in the hump: the two end screws, plus three between the keys at x 1, 30, 59
    (5.76) or -10, 30, 70 (7.5).
  - Each forms 3.6 mm of thread (3.3 with the cover 0.3 open) as printed.
- **Far screws: two M2 x 8 socket head**, one at each far corner of the spine. v3 left that end unscrewed (its far end
  could lift about 0.2).
  - Each goes through a boss on the T cover into a pillar that hangs from the tub inside a post in the back shell.
  - The pillar stops short of the boss (0.2 on the 5.76; 0.15 in the 7.5's CAD, 0.2 as printed), so the screw clamps
    the cover onto the back shell's walls and the walls onto the tub: all three parts.
  - The head sits in the 4.26's counterbore (its two-layer stepped bridge), flush with the back. As laid, the seat lands
    at 2.0 and the boss end at 2.6, both on CAD.
  - As printed, each forms 3.6 mm of thread (3.3 with the cover 0.3 open), its tip 1.0 / 1.4 short of the pilot's end.
    In CAD the 7.5's are 3.65 and 1.35: its T cover prints 0.05 back (its walls lay on whole layers).
  - The posts are clipped clear of the board, J6 and the cell's whole room.
- **The 7.5 grows 2.53 mm** at its far edge (121.57 -> 124.10). Its cavity stops at the glass, so the pillars need tub
  material past it. The 5.76 doesn't grow.
- **Snaps.**
  - The T cover's latch arms are now about 16 mm apart (v3: 24): 14 arms on the 5.76 (v3: 13) and 18 on the 7.5.
  - Their pockets are 0.15 a side wider than the arm (v3: 0.3), so the arms also locate the cover along the walls.
- **Hardware, per case: 5 x M2 x 12 and 2 x M2 x 8**, socket head (ISO 4762); a pan head fits too.

**2. "Go with the original design for the front buttons with the long rod attached to the plate rather than doing the
crank + filament method ... caps that can snap onto the tabs to add a mm or so of height ... back, ok, left, right
indicators."**
- **Keys.** Each key is your tab with your 4.8 x 3.05 rod under its rigid part. A press turns the tab about its
  flexure, and the rod's nose pushes the switch's plunger: one piece, no crank, filament rod or gate.
- **The nose.**
  - **Rest gap.** It has 45-degree flanks and rests 0.34 off the TS365ZJ's plunger (JLC's switch), the side keys'
    budget (board slack 0.15, print 0.10, margin 0.09). An MJTP1117 board gets 0.28 more dead travel. *(v5: it now
    rests on the plunger, and its flat is at -2.20 on both sizes; see v5, item 1.)*
  - **Where it starts.** As it pushes, the nose slides toward the back: 0.95 x its push on the 5.76, 0.4 x on the 7.5.
    So its flat starts high (z -1.9 / -2.2), and at least 0.45 mm of it stays on the plunger from contact to the stop
    on both switch types.
  - **The rod's end.** It is wedged back at 45 degrees, so it can't swing into the TS365ZJ's housing. A full sweep of
    every key, rod and cap to the worst stop hits nothing.
- **The flexure, and the catch in this design.**
  - **Why it's loaded.** The switch pushes back sideways, so the tab's hinge carries the whole press as shear and
    bends twice over. v3's crank pad carried the press, and this lever has nothing that can.
  - **The real model.** `checks.front_keys` now counts both: the turn, theta t / 2L, and the shear, 3 P L / (E b t^2).
  - **The best balance.** A flexure 3 layers thick (0.6) and as long as the rod allows (6.0 / 5.0). At a nominal
    click on the TS365ZJ (v4's 0.34 rest gap; v5's numbers are in v5, item 1):

    | Pressed at | Strain | Force | Travel |
    |---|---|---|---|
    | the cap's middle | 1.13 / 1.04 % | 3.5 / 3.4 N | 0.80 / 0.68 mm |
    | the cap's free end | 0.81 / 0.76 % | 2.2 / 2.1 N | |

    At the worst stop it is 1.8 / 1.7 %. A hard 10 N press reaches 2.5 / 2.2 %.
  - **The first v4 flexure** (0.4 thick, v3's) ran 1.58 / 1.34 % at a click and about 6 % under a hard press. The
    check fails it.
  - **What can't be met.** The 4.26's limit of 0.95 % is out of reach for this lever: the best of 40 thickness,
    length and width combinations was 0.99 %.
  - **What to expect.** The hinge is the part that will wear. PLA should last thousands of presses, not years of page
    turns; a PETG tub would last far longer.
  - **The alternative.** If that's not acceptable, the crank (archived) carries the press on its pad.
- **Key caps.**
  - **Fit.** Snap-on, 1.2 thick, over each tab's rigid part: 0.15 inside its edges and 0.3 short of the flexure, so the
    hinge bends free.
  - **Icons.** Back, OK, Left, Right (the firmware's SW9 / SW8 / SW3 / SW2), upright in the right hand's portrait hold
    (`KEY_ICON_FRAME`), in two colours.
  - **The snap.** A two-tine stem goes into a socket in the rod. Its barbs stand 0.2 a side over the socket's neck and
    spring into an undercut. Estimated 4.8 N to press on and 7.4 N to pull off.
  - **As laid.** The barbs lay 3.195 wide (CAD 3.2), and every socket is open in every layer. The caps print face
    down with elephant-foot compensation 0.
  - **Bare tabs** work too: the socket shows as a 2.8 x 1.3 slot.

**3. "Remove the springs and slots for the battery ... the option of using a thicker battery as long as it fits with
the case shut."**
- The bay and the cover's ribs are gone. The cell lies on the midplate's back; foam or tape holds it.
- **Room with the case shut, behind the midplate** (`checks.battery_room`):
  - 7.2 mm thick over the board's whole notch, 38.6 x 32.1 (5.76) or 38.6 x 37.5 (7.5);
  - the stock 503035 is 5.18 thick;
  - the T cover sets the limit.

**4. "Make the side buttons press cap contour outward rather than inward ... press it by pressing the edge of the
rectangle where the board sits ... Ensure it can lay flat."**
- **The shape.** Each key is now the spine's edge over 8 mm.
  - Its face stands 0.6 proud of the wall at the key's sides and 1.1 at its middle (domed across).
  - It rounds over (R 0.8) into a top 0.3 under the spine's back face, through a notch in the T cover.
  - A finger along the spine's edge presses it. Lying on its back (or on the grip), the device never does.
- **Why domed across, not bulged at the top.** The back shell comes down over the keys. A face that bulged near its
  top couldn't pass the pocket's narrower lower part: `checks.assembly` failed it at 6.6 mm short of home. A face that
  is the same at every height passes.
- **Printing.** It prints standing on its bottom face.

**5. "Make the midplate have secure placements for the side button caps so that it can be assembled from front plate to
back plate, not necessitating flipping it."**
- **The rails.** Each key stands on a ski that rides a dovetail rail on the midplate's back. Slide the key on from
  outside until it touches its switch: it then stands upright and in place while the back shell comes down. The ski
  hides in a pocket in the shell's bed.
- **How tall the rail is.** The rail is 1.0 tall (five layers). A 0.5 rail held in CAD, but its G-code didn't:
  - the groove's mouth laid 2.55 wide over a rail top laid 2.2, so it held nothing;
  - the new read-back (`as_printed.rail_capture`) failed it at -0.175 a side;
  - the 1.0 rail holds by 0.425 a side as laid.
- **Along X** the key slides free over its whole travel (`checks.rails`).

**6. "Look into doing a slide cover similar to what we do for the 4.26"/3.68" designs, this can maybe be where we add a
kick-stand mechanism as well."** Round 1, pictures first (`src/slidecover.py`, `out/<size>/pictures/slidecover_*.png`).
*(v5: round 2, then round 3, replace it: both faces, the kickstand, the full logo, in the plate files. See v5, item 2. Round 1's code is
in `archive/v4-slidecover-r1/`.)*
- **Where it fits.** The Oasis back isn't flat, so the cover goes on the front only. It is the 4.26 cover's fit,
  redrawn:
  - a plate 0.25 off the front;
  - side channels whose 47-degree lips hook the thin zones' back rounds, so it can't lift off;
  - walls round the far corners as the stop;
  - at the chin end, free-standing 0.8 prongs whose ridges drop into the chin's R5 corners (0.9 engagement, 0.22
    preload: the 4.26's numbers).
- **Sliding on.** It slides on from the far end, and its slots let the key caps pass. The lips stop short of the grip.
- **Checked** against the built device, at home, along the whole slide in 1 mm steps, and lifted past its play: nothing
  touches but the snap ridges.
- **Numbers.** Estimated 1.5 N to push on and 4.3 N to pull off. The wordmark is on its face, in two colours.
- **The stand.** *(v4's verdict; v5 changed both premises: the cover now goes on the back too, and the leg is cut from
  its plate. See v5, item 2.)* The cover can't be the kickstand:
  - its channels hold the device flat against it, not standing;
  - the back isn't flat, so it can't go on behind as an easel;
  - a hinged cover can't slide in rigid channels.
- **The only integrated stand found** is still v3's: a leg in the grip, standing the device in portrait (Pass 4). v4's
  screws make its hinge simpler: an M2 x 8 as the pin. It needs pictures first.

**7. "Add branding similar to the 4.26"/3.68" design, and do the same thing with multi-filament printing setups."**
- **The marks.** The 4.26's back marks, its wordmark (40 wide) and its book icon (24 wide), are engraved two layers
  deep in the T cover's spine as one lockup, reading right in the portrait hold seen from behind (`src/logo.py`). As
  laid they are open for two layers and closed by the third.
- **Two colours, as on the 4.26.** The plate files carry the inlay bodies (the logo and the key caps' icons) as
  modifier parts with no settings, so they print nothing until you switch them on: in OrcaSlicer, select them ->
  Change type -> Part -> Change filament -> 2. The prime tower is off (`make_plates.INLAY_NAMES` says why).
- **Read back both ways from the plate files** (`src/inlay_switch.py`, the 4.26's `logo_switch`), for all four files
  (CC2 and generic, both sizes), on the two plates that carry inlays (plate 1: the caps; plate 3: the T cover; v5 adds
  plate 5, the slide cover):
  - **OFF**, as shipped, prints in filament 1 only, and is bucket for bucket the same file with the inlays removed
    (time within 4 s, filament within 0.1 mm).
  - **ON** slices with no prime tower:
    - filament 2 lays only in the first two layers (0.2 and 0.4);
    - of its lines on the parts, 0.0 mm fall outside the glyphs, and no filament-1 line falls inside one;
    - plate 3 then starts in filament 2 (the T cover's logo is in its first layer), so that plate's skirt and the
      start's purge line are laid in filament 2. Neither touches a part. Plate 1 starts in filament 1;
    - filament-2 lines cover the caps' icons 81.5 to 83.4 % on layer 1 and 87.3 to 90.6 % on layer 2 (the least icon
      74.1 %), and the T cover's logo 90.7 to 95.6 % (the 4.26's limits: 80 / 85 %, each piece 65 %).
  - **Moved 1 mm** (`--wrong`, the 5.76's CC2 file), the same G-code fails: 51 mm (the caps) and 658 mm (the logo) of
    filament-2 lines outside, coverage 21 and 41 %.

Pictures for v4 (out/<size>/pictures/):
- `back.png`: the back, with the five grip screws, the two far screws, the logo on the spine and the side keys;
- `grip_keys.png`, `keycaps_iso.png`: the four caps on their keys with their icons; `grip_keys_bare.png`: the bare tabs;
- `rails_close.png`, `midplate_back.png`: the side keys standing on their rails before the back shell goes on, and the
  midplate's back with the cell in its room;
- `section_sidekey.png` (SW10) and the true filled sections `cut_sidekey.png` (SW4), `cut_frontkey.png` (SW8's rod,
  nose and cap on its switch) and `cut_farscrew.png` (a far screw through the cover's boss into the tub's pillar);
- the slide cover's pictures are round 3's now (v5, item 2); round 1's `slidecover_sliding.png` and
  `slidecover_cut_lip.png` are gone with it.

## v3: Ian's four requests

**1. "Round out the design, fillet most things."**

| Where | v3 (v2 in brackets) |
|---|---|
| Plan corners (tub, shell, cover) | R 5 (R 1, Ian's plate) |
| The front edge | a 0.6 chamfer at the bed, then R 1.6: a round that prints with no overhang at the bed (R 1) |
| The thin zones' outer edges | R 1.6 (5.76), R 2.0 (7.5), top surfaces in the shell's print |
| The T's inside corners, where spine meets hump | R 4, the cove swept round them (square) |
| The grip's top edges | R 3.6 (a new part) |
| The USB runway | a rounded slot, R 4.5 at its far end, its lip R 1.0, its mouth rounded (a 45-degree ramp) |
| The side keys | R 2.5 corners on a face that follows the cove (small square caps) |

The T's outer ends, where the hump and the spine meet the device's edge, stay square in plan. A cove that meets the edge
tangentially makes OpenCascade's sweep and fillet fail, so the cove stops square where the plate's edge round begins.

**2. "Make the holding side's hump more pronounced than where the board is."** A fifth large part, the **grip**:
4.0 mm proud of the spine over the whole hump, with R 3.6 top edges. You can hold it anywhere along the edge, not just
at the top or the middle.

| | 5.76" | 7.5" |
|---|---|---|
| Thin zone / spine / grip | 5.6 / 11.8 / **15.8** mm | 6.4 / 12.15 / **16.15** mm |
| Grip, plan | 131.4 x 20.5 mm | 177.0 x 24.6 mm |

The grip is its own part for two reasons:
- A cover printed face down has only one outside level.
- The T cover's posts and gate cap can't hang from the inverted back shell.

The grip prints with its cover side on the bed, so every round is a top surface. The screws become **M2 x 12** and pass
through the grip and the cover into the tub. Their heads sit in d4.2 x 2.0 counterbores in the grip. A 0.8 chamfer
where the grip meets the cover's flanks leaves a deliberate reveal line.

**3. "Fit the USB shape more elegantly."** The runway is a rounded slot (R 4.5 far corners), the mouth in the shell and
the notch in the T cover are rounded to match, and the lip is rounded R 1.0. The plug's allowance is now measured: a
bisection of the overmold's length on the real parts, slid 7 mm out of J1 on both board revisions. Rigid overmolds up to
**21.1 mm (5.76) and 20.9 mm (7.5)** fit. v2 quoted 21.8 from a formula that ignores the runway's end; on v3's rounded
runway the same formula says 22.8, 1.7 mm too generous.

**4. "The side buttons part of the side's contour, like a Wii Remote's B button."** Each key's face *is* the flank
(the wall and its R 3 cove), standing 0.4 proud. It is 8 mm wide with R 2.5 corners. It runs from 1.6 mm beyond the switch plunger's axis (toward the back) to 0.1 mm off
the midplate, so a key reads as a patch of the slope that moves (`flank_keys.png`, `cut_sidekey.png`). Behind the face are:
- a 2.6 stem through the wall;
- a 4.4 collar inside it (the case stop is the head on the pocket's floor);
- a nub with a 45-degree underside.

The keys stand on the midplate, and their slots are open to the seam across the key's full width. The travel budget is
v2's (`sidekeys`: typical travel left 0.49, worst 0.34, the switch's own stop first).

**Found on the way: v2's side keys could not be assembled.** Their 6 mm heads rode in 3 mm slots, and the shell's cove
hit the heads' wings as the shell came down over them. The new check `checks.assembly` lowers the shell over the keys
standing in place, 0.2 mm at a time from 9 mm out. It FAILS v2 (contact 5.8 mm short of home on the 5.76, 5.6 on the
7.5) and passes v3 on all five keys of both sizes.

Pictures for v3 (out/<size>/pictures/):
- `grip_iso.png`: the grip;
- `flank_keys.png`: the keys in the cove;
- `usb_close.png`: the plug in the runway;
- `section_hump.png`;
- true filled sections `cut_sidekey.png`, `cut_grip.png` and `cut_profile.png` (across the device through SW4).

## The shape

| | 5.76" | 7.5" |
|---|---|---|
| Outline | 131.4 x 127.2 mm | 177.0 x 139.7 mm (v4: 2.53 longer at the far edge, for the far screws' pillars) |
| Thin zones (the "grey") | 5.6 mm, 30.4 mm wide each side | 6.4 mm, 53.2 mm wide each side |
| Spine (the "orange", over the board) and hump (the "red", the grip) | 11.8 mm, spine 70.5 mm wide | 12.15 mm, spine 70.5 mm wide |
| The grip on the hump (v3) | 15.8 mm, 4.0 proud of the spine | 16.15 mm, 4.0 proud |
| Coves, thin zone to spine and hump | R 3.0 | R 3.0 |
| USB-C runway (the "green") | 26 mm, 12.9 wide, rounded; plugs with rigid overmolds to 21.1 mm | same; to 20.9 mm |
| Screws (v4; socket head, a pan head fits) | 5 x M2 x 12 through the grip, 2 x M2 x 8 at the spine's far corners | the same |

- **Keys (v4).** The four grip keys are Ian's tabs in the front plate, each with a rod under it whose nose presses the
  switch, and a snap-on icon cap. The other five switches (SW1, SW4 and SW10 power on the +X edge, SW5 and SW7 on the
  -X edge) each get a key whose face is the spine's edge, domed outward, standing on a rail on the midplate. The reset
  (SW11) is a pinhole.
- **USB-C.** The plug goes straight into J1, with no extension cable. It slides 7 mm out along the runway, then lifts
  out through the notch in the T cover. Both board revisions are checked (Rev 1.0 and Rev 1.02, whose J1 sits 0.14
  nearer the board).

Pictures (out/<size>/pictures/):
- outside: `iso_back.png`, `iso_back_usb.png`, `back.png`, `front.png`, `edge_*.png`, and v3's `grip_iso.png`,
  `flank_keys.png`, `usb_close.png`;
- sections: `section_profile.png` (across, through SW4: the thin zones, coves, spine and keys), `section_grip.png`
  (along the grip: the hump to the thin zone), `section_hump.png`, and v3's true filled sections `cut_*.png`;
- inside: `exploded.png`, `inside_*.png`.

## Parts, print and plate files

v6's printed parts: the tub, the back shell, the T cover (its five side keys print in it), the grip, the midplate, four
key caps and the slide cover (since round 5 the easel: its back prints in place on its pin). Nothing needs supports or
a raft.

| Plate | Parts | Pose | 5.76 on the CC2 | 7.5 on the CC2 |
|---|---|---|---|---|
| 1 | tub and the 4 key caps (Back, OK and two arrows) | the tub face down; the caps face down beside it (icons on the bed, elephant-foot compensation 0) | 37 min, 14.0 g | 48 min, 19.5 g |
| 2 | back shell | **inverted**: its seam face on the bed, so the whole outside prints as top surfaces | 36 min, 20.4 g | 54 min, 35.1 g |
| 3 | T cover and grip | the cover outside face down (its logo and the side keys' two-layer flexures on the bed), its posts, skirt, latch arms, key rods and USB bezel up; the grip on its cover side, rounds up | 48 min, 23.1 g | 59 min, 30.6 g |
| 4 | midplate | face down | 27 min, 14.0 g | 38 min, 21.4 g |
| 5 | slide cover (round 6: the easel with its catch and flat stop) | flat, outer face down (its logo and the flat stop's tongues on the bed), the back beside the base on its pin, printed in place | 1 h 26 min, 52.5 g | 1 h 57 min, 74.9 g |
| 6 | **in place of plate 1, for the light strip:** tub-ls and the 4 key caps | as plate 1 | 37 min, 13.6 g | 48 min, 19.1 g |

On the CC2 the five plates come to 3 h 55 min and 124.0 g (5.76), and 5 h 15 min and 181.5 g (7.5) (round 7). The
OrcaSlicer generic profile is slower: 8 h 0 min (5.76) and 10 h 59 min (7.5). The CLI's times and grams vary by about 1 % from
run to run: OrcaSlicer lays the same file's internal solid infill a little differently each time (see "The verifier's
round", under v6). Plate 6 is the light strip's front (see "The light strip's front plate"): print it or plate 1,
not both.

The plate files:
- `print/cc2-local/silkscreen-oasis-<size>-plates.3mf` (the repo's `print/`): Ian's Elegoo CC2 presets (git-ignored).
- `print/silkscreen-oasis-<size>-plates.3mf` (the repo's `print/`): the OrcaSlicer generic project, every plate inside a
  220 x 210 bed.

They are written by `src/plates3mf.py` with the repo's plate writer (`enclosures/make_plates.py`), imported as a library and
not edited. Moved into the repo on 2026-12-16 (`plates3mf.REPO`), the script rewrote all four files byte for byte.
Each file carries 12 inlays as modifier parts with no settings: the T cover's wordmark and icon, the four caps' icons
(on plate 1, and again on plate 6), and the slide cover's wordmark and icon. The eight caps have elephant-foot
compensation 0. Every file is then sliced with the OrcaSlicer CLI: 6 of 6 plates, exit 0, filament 1 only, and nothing
but the parts themselves and the skirt in the first 0.5 mm.

`make_plates.load_inlays` first refused the T cover's inlays, 0.019 off the bed. The T cover prints as drawn, and its
print pose read the box of the shape that had just been exported: OCC builds a meshed shape's box from the mesh and
pads it by the mesh's deflection. `geom.tight_box` ignores the mesh, and every print STL now sits on the bed.

## Assembly

v6 goes together front to back with no flipping and no tape; the side keys are already in the T cover.

1. **Key caps first.** Lay the tub alone face up: it rests on its screw bosses and far pillars, with each key's rod end
   0.45 / 0.65 above the table. Press each cap straight onto its key until its face meets the key's (round 7: it slides
   the first 2 mm freely, then its ribs bite). The key moves its
   normal half-millimetre stroke, then its rod meets the table, which takes the rest of the press, not the key's hinge.
   - Each cap goes on either way round. For a right hand, as drawn: Back and OK read upright with the chin on the right.
     For a left hand, turn the Back and OK caps round so they read upright with the chin on the left, and leave the two
     arrows: the upper one then points up. Either arrow cap turns round to point the other way.
   - Try the keys with the tub off the table: on it, each rod meets the table 0.45 / 0.65 into the press.
2. **Tub.** Face down, its chin over the table's edge so the caps hang free. Put the panel in its pocket.
3. **Midplate.** Onto the glass.
4. **Trim J5's and J6's through-hole leads**, and SW6's legs if it is fitted, to stand no more than 0.75 mm proud of
   the board (the 4.26's `LEAD_TIP` rule). As modelled, J5's leads would touch the glass's back; `checks.lead_tips` fails untrimmed and passes trimmed.
5. **Board and cell.** The board drops onto the midplate's pins at H1, H2 and H6. Lay the cell on the midplate's back
   in the board's notch, with foam or tape (the room is 7.2 mm deep), and plug in J5.
6. **Back shell.** Lower it over the stack; the tub's tongue goes into the shell's groove. Since round 5 the tongue's
   crush ribs make it a press: push it home all round before the screws.
7. **T cover.** Lower it on: H5's pin enters the board's hole, and each side key's nose rides down over its plunger on
   its 45-degree lead-in (the flexure gives) and settles on it. The latch arms snap into the back shell's walls, the
   far wall's four too. Since round 9 the pin has crush ribs: press the cover down over H5 (over the upper side keys)
   until it seats. Opening a case, the board may come away with the cover: ease it off the pin.
8. **Screws.**
   - Fit the two **M2 x 8** at the spine's far corners, through the cover's bosses into the tub's pillars (round 7: the
     boss bears on the pillar's end; snug is enough).
   - Lay the grip on the cover's hump and fit the five **M2 x 12** through it: the three in its middle row (its ends and
     the middle), and the two at H3 / H4 beside the keys. Those two pass the cover's posts and the board's holes into the
     tub's locating bores, which centres the board.
9. **Slide cover.** Slide it onto the front from the far end, prong end first, until it snaps into the chin corners.
   Push it by its base half (the open end's), or hold it by its sides near the hinge: pushed by its far half, the
   hinge can fold. To take it off, pull it toward the far end: since round 6 that takes about 10 / 14 N.
   - **To stand it (the easel):** take it off and lay it outer face down. Fold the back up until it catches (87
     degrees). Stand the device on the base, screen toward you and keys along the table, its chin in the groove, and
     lean it back onto the back's top rim.
   - **To pack it:** push the back's top edge firmly toward flat, about 2 to 6 N, until the catch lets go. It stops just
     past flat (round 6), so it stays a flat cover to slide on.
   - The first time, the hinge printed in place may need a firm push to free it.

## How it was checked

Everything is run by `src/build.py` (CAD and checks), `src/slice.py` (the OrcaSlicer CLI on the CC2 presets, then the
G-code read back), `src/rigidity.py`, `src/slidecover.py` (the slide cover's build, checks, stand and pictures; round 5:
the easel),
`src/plates3mf.py` and `src/inlay_switch.py` (v4: the two-colour switch, read back from the plate files). Use the Python
in `requirements.txt` with `-B`, run from `enclosures/oasis`, and set `OASIS_SIZE=576` or `750`. Reports go to `out/<size>/` (`checks.json`,
`slice.json`, `rigidity.json`, `report.json`, `slidecover.json`, `inlay_switch.json`).

**CAD checks** (`checks.json`; every one passes on both sizes):

| Check | What it covers |
|---|---|
| `static` | no part in another, outside the designed contacts |
| `corridor` | the panel's straight path into its pocket from the back: nothing of the tub in it |
| `seam_press` (round 5) | each crush rib on the tub's tongue at least 0.08 into the back shell's groove wall over at least 0.25 of height (0.12 over 0.59, all 21 / 23); round 4's tub has none and fails |
| `front_keys` (v4) | Ian's rod keys, for both the TS365ZJ and the MJTP1117, with the board's slack, the print and the TS365's tip tolerance. It covers the rest gap (never pre-clicked), the press, travel and flexure strain (turn plus shear) at the click and the stop, the nose's flat on the plunger through the press, and each key (tab, rod, cap) swept to its switch's worst stop against everything but its own plunger. v5: the compliant rest (`_rest`): the nose within 0.05 of the plunger at nominal, and at the tight corner a rest load of at most 0.3 x the switch's least force and a pretravel of at most half its least click travel; the click and travel from where the cap rests, the sweep from the most-raised rest. Round 7: the nose at least 0.2 a side inside the TS365ZJ's plunger with the board's slack (0.25; round 6's -0.85 fails), and the sweep runs to the switch's own stop (no stop on its housing) with nothing but the nose meeting the switch (0 hits) |
| `keycaps` (v4) | each cap seated on its tab; the snap's fit, strain and forces; round 7: the ribs' interference (0.15 a side) over the last 2.0 only |
| `keycap_icons` (round 7) | every icon's strokes at least 1.0 wide, the gaps of filament 1 inside and round it at least 0.9, and at least 0.85 between it and the face's first layer; round 6's icons fail it (whole strokes of Back and OK, the arrows' tips) |
| `fpc` | the panel's FPC tail against every part, the other hardware and the board's components |
| `usb` | the plug's path, slide then lift, on Rev 1.0 and Rev 1.02; and (v3) the longest rigid overmold that still slides out, by bisection on the real parts |
| `sidekeys` | every key at rest and pressed, on both board revisions; the gap budget against Rev 1.03/1.04 |
| `rails` (v4) | each side key on its rail: lifted 0.3 or moved 0.3 sideways it meets the rail; along X it slides free over its travel |
| `assembly` | the back shell lowered over the five keys standing on their rails, 0.2 mm steps from 9 mm out: nothing touches. It fails v2's caps 5.8 / 5.6 mm short of home, and a v4 face that bulged at its top 6.6 mm short |
| `far_screws` (v4) | the far screws' thread, tip and pilot; the screws clear of the board and their heads of the cover. Round 7, measured on the parts: the T cover's boss's end meets the pillar's end (0.00 / 0.05; round 6's -0.20 gap fails) and the pillar's and the boss's least gaps to the back shell at least 0.3 (0.35 / 0.30; round 6's 0.20 fails) |
| `thin_walls` (round 7) | `thin.py` on the back shell (each layer's mid-plane opened by 0.8): nothing thin within 6 of a corner's round in the seam's first 1.6, nothing under 0.45 round the far posts; round 6 fails (0.16 at the corners, 0.21 / 0.34 at the posts) |
| `battery_room` (v4) | the room behind the midplate with the case shut, over the stock cell and the whole notch |
| `lead_tips` | J5/J6 leads, as modelled and trimmed |
| `fitted_dnp` | the DNP parts Ian fits (SW6): its trimmed legs miss the midplate, its body misses every part |
| `one_piece` | every printed part is one body: nothing stands loose |
| `slidecover` (round 6, the easel, `slidecover.json`) | on the front against the built device: at home only the ridges' preload; the whole slide in 1 mm steps; lifted past its play it is caught, within it free; the key caps resting raised clear the pockets, at home and (round 6) over the slide's last 20 mm; a USB-C plug and cable clear it. The fold: the halves at least 0.30 apart as printed (the pin in its bores); folded in steps, free to 86.9 and on the stop at 87.0; (round 6) the catch's give through the fold (from 36.5, a ride of 0.90, none at 87), the turn that pushes it down read off it at mu 0.2 / 0.3 / 0.45 (171 / 184 N mm at 0.2), the window's free bars at least 1.0 (3.2, 2.8 / 3.8), the slack from the stop to the catch at most 0.5 degrees (0.30), each bump clear of the device along the whole slide with the device moved 0.2 toward its wall (0.16 / 0.03); the flat stop met by the tongues at 1.9 degrees (3.2 with the hinge's play, limits 3 and 4); the snap's pull-off at home read off the CAD (10.0 / 14.1 N, at least 8), its drag (2.8 / 3.6, at most 4) and each ridge 1.5 / 1.8 into the sides from 3 mm off home to the far corners; the pin through every back knuckle and the back caught 0.5 any way from half folded. Standing: the device meets the back at 18.0 on the T cover between the side keys (each at least 1.0 off the cover), clears the walls, ridges and the rest (0.5), sits in its seat, goes in from above, keeps its centre of mass between the open end and the back's foot, and the catch holds 2 x the turn the device puts on it with a key pressed and a full-room cell (at mu 0.2); and all of that again with the back where the catch holds it under that turn (86.0 / 85.75: the device at 18.9 / 19.2) |
| `lightstrip` (the light strip's front, `lightstrip.json`) | tub-ls only cut from the tub; the strip (pieces, bare flex, LEDs, their pads' solder, the neck's bend; at every placement and stack) meets it nowhere, the LEDs and the pads 0.1 off it at worst; its way in with the glass (swept from the back) meets nothing; nothing of it over the active area; nothing of the case's inside shows through the cuts past the glass (0 at nominal, at most 0.12 mm² at a corner); nothing over the LEDs or in front of their faces (fans 0 / 0.08 % shaded); the LEDs' tops against the face and the slide cover's plate (0.2); nothing of the slide cover under its plate along the notches; the strip against every other part (no overlap); the cuts' heights on whole layers; the case's 14 checks with tub-ls in place |

**G-code read-backs** (`slice.json`; every one passes on both sizes, but one plate-file row on the 5.76, noted):

| Part | What is read back |
|---|---|
| tub | rim height; the key slits open; (round 4) each slit wall to wall at least 0.75 above the first layer (`slit_width_laid`; round 7: 0.6 slits, at least 0.50, laid 0.595 and 0.795 on the first; Ian's printed round 3 reads 0.497); the hinge layers (3); (v4) each rod's end layer and its nose's face as laid (0.00 off CAD; round 7: and the shoulders beside the 3.0 nose 0.6 behind it, round 6's G-code fails); every cap socket open, neck and undercut, in every layer (round 7: its section where the caps' ribs bite, 2.40); the far pillars' ends; (round 5) `rib_readback`: every crush rib at least 0.05 past the groove's side (0.12; round 4's G-code -0.15, fails) |
| tub-ls (the light strip's front) | everything the tub's is, and the same as the tub's within 0.02 (`same_as_tub`); `ls_readback`: nothing laid in the notches or the band on any layer; the skin's last layer over the strip the 4th (underside 4.30 / 4.65) and nothing over the strip on any layer above it (the 5.76's old G-code fails: its top wall's band on layers 1.8 to 2.2); nothing over any pad on a layer reaching its solder (a slice without the pockets fails: 103 of 1,822 points); nothing where the neck goes over the edge and into the chin; the five fingers solid on all four layers between the pockets; each notch's edges at least 0.05 off its LEDs at the worst placement (0.1 at the backs, 0.2 at the ends, as drawn) |
| back shell | its walls' top; its thin plate's top; all five key pockets within 0.01 of CAD (limit 0.05); every key's way in open (each layer's beads clear of the shadow of the key's part beyond that layer) |
| T cover | all six board posts; (v4) the far screws' seats (2.0) and bosses' ends (2.6); the logo's recesses open for two layers and closed by the third |
| grip | its top at 4.0 from the bed; all its screws' seats at 2.0 (round 7: three, and H3 / H4's two) |
| midplate | every spring strip's first layer laid as a bridge; (v4) the rails' top width (3.4) |
| key caps (v4) | the icon's recess open for two layers and closed by the third; the barbs' width (3.195, CAD 3.2); round 7: the post across its ribs where they bite (2.70, CAD 2.70) and plain below them (2.20; round 6's G-code fails it) |
| side keys (v4) | the ski's groove open at the bed; its mouth's width as laid |
| as printed | the T cover's home; the posts against the board; all the screws' thread with their heads on their seats as laid; (round 7) the far bosses' ends on the pillars' ends as laid (0.00, within -0.10 to +0.15; round 6's G-code: -0.20) and the caps' ribs into their sockets as laid (0.15 a side, 0.05 to 0.20; round 6: 0.10, and 0.04 in Ian's ElegooSlicer job); (v4) each key's hold on its rail as laid: rail top less groove mouth, at least 0.15 a side (0.425) |
| every part | `support_read` (Pass 2): no bead over air beyond the limits |
| slide cover (round 6, the easel) | `kick_readback`: in every layer at the fold, the back's beads against the base's, edge to edge, at least 0.05 (0.302). `easel_stop_readback`: each strip's end as laid, and the fold at which the back's plate meets it, within 85.5 to 88 (86.95 / 86.96; a strip laid 0.4 long reads 84.0 and fails). `click_readback` (round 6): the laps' gap (0.30), the bump's reach (1.20), its ride within 0.7 to 1.1 (0.90), the window's catch edge within -0.10 to +0.12 of CAD (0.00), each strip's slit open bead to bead on every 4th layer (at least 0.39, limit 0.20), and over every flat-stop tongue the gap to the back's shelf (0.40, at least 0.35); Ian's round-5 G-code fails it |
| plate files (v4, v5) | `inlay_switch.py`: the 8 inlays (12 with the light strip's plate 6) modifier parts with no setting; OFF = the no-inlay control (sliced alike, a difference counts if it repeats); ON: filament 2 only in the inlays' two layers and inside them, covering every glyph (v4 item 7, v5 item 3); round 7: each key cap's icon at least 83 % on both layers (round 6's arrowheads: 77 %). The 5.76's generic plate 5 fails the OFF row by 0.018 mm of filament (v5, item 3) |

**Shown both ways (v5).**
- **The keys' rest rows.** The graze row fails v4's 0.34 gap. The rest-load and pretravel limits fail a nose drawn 0.25
  into the plunger. v5 passes all three.
- **The kickstand's laid gap.** It reads 0.359 on the cover's G-code. With the leg's beads moved 0.5 mm it reads 0.0
  and fails, on both printers' plate files too.
- **The kickstand's stop as laid (round 3).** It fails round 2's G-code (44.5 degrees, the verifier's figure too) and
  the first round-3 heel, whose face was parallel to the wall (30.6). It passes the heel leaning back 0.2 (35.9 / 34.9).
- **`support_read` on the slide cover.** It failed the first round-2 cover: the prongs' strips had no first layer, so
  their second lay 1.2 off any bead for 37 mm round each strip. It passes the square-edged strips, whose first layer
  lays 38 mm of bead a side.
- **The two-colour read-back.**
  - Its OFF comparison flags a real difference: ON against the control, the 0.6 layer's bridge over the letters
    becomes solid infill.
  - It also flagged the whole-file slice against the control (the CLI's run-to-run variation), and a like-for-like
    slice of the same file agrees with the control.
  - `--wrong` fails every placement row, plate 5 included.

**Shown both ways (v4).**
- **The two-colour read-back.** It passes the plate files (96 of 96 rows). Against the same ON G-code with the inlays
  moved 1 mm (`--wrong`), its placement rows fail.
- **The flexure's strain limits.** They fail the first v4 flexure (t 0.4: 1.58 / 1.34 % at a click) and pass t 0.6.
- **The rail's as-laid hold.** It fails the 0.5 rail on its own G-code (-0.175 a side) and passes the 1.0 rail (0.425).
- **The first tub read-back.** It "failed" its rim, pillars and sockets. Re-deriving from the G-code by hand showed the
  read-back itself was wrong: a loop variable overwrote the bed offset. It was fixed and re-read, and the part was
  never changed.
- **The read-backs' frame (the verifier).** `slice.py` centred each part's first layer on the whole part's box. A side
  key's nub isn't in its first layer, so its scans landed 0.24 to 0.46 off in x. Its mouth is uniform there, so 2.55
  held, but the frame was wrong. It is now fitted on the first layer's outer wall against the part's own footprint
  (`_bed_offset`, 0.002 to 0.016 rms).
  - The per-part slices keep each STL's place, so every part must read (0, -1.5), the CC2's extruder offset, and every
    part does, to 0.012.
  - Every part was re-read (the T cover re-sliced from its final STL) and every check passes as before.
  - The 5.76 back shell's frame had been 0.05 off in y. Its keys' way-in margin reads 0.15, not 0.10.

**Shown both ways (v3).** The keys' way-in read-back passes at +0.15 mm on the real G-code. With the keys moved 0.3 mm
toward a pocket wall it fails at -0.15. Its first version checked a plan box round the whole key on every layer. It
failed by -0.21 on all keys at layer 5.0, where only the key's top (narrowed by its R 2.5 corners) passes. The shadow
reads what actually slides through.

The T cover's home as printed is 0.00 (5.76) and -0.05 (7.5). The 7.5's walls are 6.95 tall in CAD and lay at 7.0
(10.95 is not a whole number of layers), so its cover sits 0.05 back and its posts 0.05 off the board; the springs take
that up. The screws are read through the stack as laid: the head on the grip's seat, the grip on the cover, the cover
at its home. Every screw keeps 3.3 mm or more of thread with the cover 0.3 open (the limit is 3.0), and its tip stops
1.0 / 1.4 short of the pilot's end.

`src/compare_plate.py` (Ian's plate against the tub, sectioned through the skin): the window matches to 0.01. The new
differences are the plan corners (R 5 in place of R 1) and the outline sitting 0.04 inside his at the skin's mid-depth,
from the front edge's new chamfer and round. The 5.76's 3.6 mm at the far end and the 4.26's key slits are v1's and v2's.

## Pass 1: architecture

A sculpted back can't print in one piece without supports:
- outside face down, the thin zones float about 7 mm over the bed;
- inside face down, the spine's roof is a 60 mm bridge and the posts hang from it.

So the back is two parts (v3 adds a third, the grip):

- **Back shell.** The thin zones' plates, the spine's and hump's walls, and the coves between them. It prints
  **inverted**, so every outside surface is a top surface and the coves come out smooth. The thin plates keep a 0.5 mm
  sprung gap to the midplate, so a hard press on the back lands on the midplate long before it reaches the glass.
- **T cover.** The flat roof of the spine and hump. It carries the board posts, the screws' bosses, the gate cap and
  13 / 16 latch arms that hook into the shell's walls. It prints outside face down, like the old lid.
- **Grip (v3).** A third back part over the hump, 4 mm proud, holding the screws' heads (see "v3", request 2).

A flat 1.2 mm cover screwed only at the hump would bow about 1.6 mm under the board springs, which is why the latch arms
run the whole length of the spine.

First-build fixes:
- The 5.76 lost its middle screw: its boss sat in the SW8/SW3 cranks' cheeks, 2.5 mm apart.
- The 7.5's middle screw moved from y -8.0 to -11.1. Both crank types sweep to y -8.05 there, so its d5 boss now keeps
  0.55 and merges into the inner chin wall (crank_sweep had failed, and now passes).
- The cover's skirt is cut back at the spine's far end, where it hit J6.
- The cover got a notch for the USB plug, and the runway grew to 25 mm with a 45-degree end (v3: 26 mm, a rounded
  slot).

## Pass 2: printability and supports

New read-back `src/support_read.py`, run on every part of every slice. Per layer it rasterises the beads of the layer
below and measures, along each new bead, how far it is from material. A stretch over air passes if either:
- it is short (1 mm or less), or
- it is anchored at both ends, by the layer below or by same-layer beads that are themselves anchored, and is 25 mm
  or shorter.

Everything else **fails**: cantilevers, floating islands and overlong bridges.

**Shown both ways.** The rejected pose (the back shell sliced outside face down, `--demo`) fails with 87 failures: its
thin zones' first layer is laid over nothing, with walls up to 28 mm from any material below. The real inverted pose
passes. It also failed the first v2 back shell, which found these:

| Finding | Fix | As laid |
|---|---|---|
| Inverted, the seam groove's floor is a **roof**: Orca bridged it 122 mm *along* the groove, and its sag would hold the shell off the tub's tongue | a 45-degree gable groove, its sides as tall as the tongue (0.8), the apex 0.615 over; the tongue's tip chamfers face the slopes 0.35 apart | 0 failures; longest bridge 2.0 mm (5.76) |
| 7.5 only: the groove ran 0.09 mm from the hump end wall's inner face at the seam. Orca can't lay that sliver, so the wall above started 17.8 mm over air | `END_WALL_T` derived from the tub's side walls, leaving 1.2 mm (three lines) beyond the groove's mouth: 4.5 (5.76), 4.9 (7.5). The corner screws follow | longest bridge 3.6 mm (7.5) |
| The cap slots' roofs (3 mm; v3's key slots are open to the seam, so they have none) | none needed: anchored both sides | bridges 2 mm or shorter |
| The midplate's spring strips are 21.5 mm bridges (the 4.26's are 14) | kept: their ridge's contact height is its top layer's z, so a sagging first layer can't change the preload; 14 mm strips would be 3.9x stiffer and lift the 7.5's free thin-zone edges about 0.4 mm | plain anchored bridges |

All 12 sliced parts of each size passed in v2. **v3:** all 13 (the grip added) pass on both sizes, with the keys
standing on their bottom faces, the grip on its cover side and the back shell's new rounded runway lip and open key
slots. The longest anchored bridges are 2.3 mm (5.76 back shell), 3.6 mm (7.5 back shell) and 2.5 / 2.6 mm (the grips'
internal solid layers). Every plate file then slices 5 of 5 plates, with support roles only in the cranks' rafts.

## Pass 3: rigidity

From `src/rigidity.py`. The plates are modelled as printed: the CC2's 3 bottom and 5 top layers solid, the infill
ignored, PLA at E = 2500 MPa. The Kirchhoff finite-difference plate solver matches Timoshenko's tables to 0.2%
(simply supported square 0.01158 against 0.01160; clamped 0.00560 against 0.00560).

| | 5.76" | 7.5" |
|---|---|---|
| Thin zone: worst point, 10 mm fingertip | 0.0042 mm/N | 0.0088 mm/N |
| Press that closes the 0.5 gap to the midplate (walls clamp, rim supports; all edges simply supported in brackets) | **119 N** (72 N) | **57 N** (35 N) |
| Outer-edge lift under the shell springs at their highest preload (the edges are free) | 0.033 mm | 0.069 mm |
| T cover over the hump's hollow ends, 20 N finger squeeze: v2, the 1.2 mm roof alone | 0.06 to 0.16 mm | 0.11 to 0.30 mm |
| The same with v3's grip on it (bonded to slipping, edges clamped to simply supported) | **0.001 to 0.006 mm** | **0.002 to 0.011 mm** |
| Section EI, across (bonded / as separate parts) | 7.6e6 / 5.1e5 N mm^2 | 8.9e6 / 9.9e5 |
| Section EI, along the spine (v3: with the grip) | 1.9e7 / 1.3e6 | 2.2e7 / 2.2e6 |
| v3: the far end of the back off the tub, every spring at its highest preload and relaxing as the back lifts (the cover slipping on the shell's walls / acting with them) | **0.23** / 0.07 mm | **0.28** / 0.10 mm |

For scale, the 3.68's lid gives 0.27 mm/N at its back's centre. The new panels are 18 to 60 times stiffer, and a firm
thumb is 20 to 30 N, so no geometry change was needed. The 7.5's thin zones are the softest place: 2.4 mm thick
(against 2.0) for that reason.

v3's grip makes the hump about 28 times stiffer. Along the spine, EI rises about 37% bonded and 11 to 19% as separate
parts. The across cut (y 62) passes through the SW1 / SW5 pockets, now open to the seam, so its EI is up to 10% under
v2's: a local dip at the keys, not a change in the shell.

**The far end (new in v3's pass, but the design is v2's).** The back (shell + cover) is held to the tub only at the
hump, by the screws through the grip. Every midplate spring pushes it outward: the shell springs on its plates, and the
board springs through the board onto the cover's posts. Nothing else holds its far end down. As a cantilever from the
hump's wall:
- **Slipping is the case that applies.** The latch arms tie the cover to the shell's walls, but their pockets leave
  0.3 mm each way along the wall, and the bending needs only about 0.03 mm of slip.
- **The lift.** The far end stands about 0.2 mm off the tub at the springs' highest preload (0.23 on the 5.76, 0.28 on
  the 7.5) and about 0.16 / 0.20 at nominal.
- **What still holds.** Every spring keeps at least 0.08 N on the glass, and the 0.8 mm tongue stays in its groove.

It is listed under the risks.

## Pass 4: extras, the print-in-place kickstand (v2 concept archived; for v3 only a portrait leg in the grip stands)

*(v5: the kickstand is now in the slide cover, printed in place and read back from the G-code; see v5, item 2. This pass
is the history of the earlier tries, and the options below were for v3 and v4.)*

**v2's concept** is in `archive/v2-kickstand/` (its source, plus the 7.5's pictures and `kick.json`). It was never in
the parts.
- **Leg.** An 18 mm leg cut from the T cover's spine, hinged at y 70 (5.76) or y 54 (7.5) and reaching to 4 mm from the
  chin.
- **Hinge, all print in place.** A d4.0 barrel flush with the back, 45-degree cone pins 0.35 apart, and the leg's heel
  on the cover's plate edge as the stop at 28 degrees (swept clear to 28.0, touching at 28.5).
- **Stand.** It stood the device in landscape on its grip edge, reclined 20.2 degrees (5.76) and 21.3 (7.5), with the
  leg buckling at 10.6 N and 14.8 N.

**v3.** The grip sits over the lower end of v2's leg. Five layouts were tried, from the parts and the free-depth map
behind the cover (`out/<size>/cover_map.npz`, 1 mm grid). The angles come from a point-contact model of the stand,
which reproduces v2's mesh-solved stands to 0.5 degrees (69.4 against 69.8 on the 5.76, 68.2 against 68.7 on the 7.5):

| Layout | Result |
|---|---|
| v2's leg as it was | its lower 18 mm lie under the grip |
| v2's hinge, the leg stopping at the grip | 61 / 45 mm of leg (5.76 / 7.5) can't reach the table unless the device leans far back: at most 44 / 35 degrees off the table. The hinge can't go higher: past y 76 the board leaves 0.5 mm behind the cover |
| a low hinge just behind the grip, the leg up the spine to y 72, the grip's inner round as the stop at 95 degrees | the geometry works (swept clear to 95.0, touching at 95.5; a 15-degree recline), but it **folds**. Reclining the device closes the leg (d phi = -1.0 d theta), so the stop, which only limits opening, carries nothing. The leg is then a free strut 23 degrees below horizontal, and only friction at its foot could hold it: that needs mu >= 2.4, where PLA on a table gives about 0.3 to 0.5. It would need a lock |
| v2's leg running into a notch in the grip's inner half | with v2's 28-degree stop it stands 62 / 51 degrees off the table (v2: 70 / 69); a smaller stop steepens it, with less margin. It costs a 19 x 14 mm bite out of the grip, and its floor can't pass y 0 to 5, where board components sit 1.0 mm behind the cover and the floor needs 1.2 |
| **a leg inlaid in the grip, standing the device in portrait** on a side edge, the hinge high on the grip and the foot behind | **it stands.** The leg runs between the grip's end screws, 109 / 153 mm, and reaches the table from a recline of 26 / 22 degrees. At 30 degrees it stands 74 / 69 degrees from horizontal, and reclining opens it onto its stop (d phi = +3.0 / +2.5 d theta), as an easel should. The centre of mass is 13 / 20 mm inside the support triangle (the two edge contacts and the foot). **But the leg is the grip:** about 13 mm of the grip's 20.5 mm width, along 109 mm, becomes a hinged flap with a slot round it. Its hinge and stop would print in place inside the face-down grip, which nothing here reads back yet |

The board's and the cell's meshes are open, so the portrait row's centre of mass uses box estimates for their masses
(a 1.6 mm slab of each one's plan). Tripling the cell's estimate, to 13.6 g, moves the centre of mass 3.0 / 1.9 mm,
which the margin absorbs.

The notch row's floor finding applies to v2 as well. v2's floor ran over those components and would have hit them by
0.2 mm; its map check looked only at the hinge line and the cover's own features.

**Options, for Ian.**
1. No integrated stand: any separate stand works.
2. The portrait leg in the grip. It is the only layout here that stands as a true easel, but it turns most of the grip
   into a hinged flap. Its pictures would come before any CAD.
3. The grip notch, landscape, with a thinner floor or an open window over the board's bottom edge.
4. A separate snap-in leg: one more part.

## The dev header (J6): audited, not built

Ian (2026-12-12): "how realistic is it to add holes for the dev header on each of these sizes?", then, after the audit,
"ok I suppose just keep it documented". Both sizes keep J6 closed in. This is the audit, read off the round-5 parts by
`archive/j6-audit/j6_audit.py` (read-only). Per size it writes `j6_audit.json` and `j6_access.png`: a plan cut through
J6, the skirt and the far arms; a side cut through J6 with a seated header and Dupont housing; and the far edge with the
opening where it would show.

- **Where J6 is.** A 2 x 6 right-angle female header on the board's back (its body at z -5.17 to -0.09). Its mouth is
  at board y 113.15, 1.9 past the board's top edge, facing the far edge. A plug goes in along -Y, so an opening has to
  go through the far edge: the back shell's far wall, under the seam (z 1.5 / 1.45). The tub is not involved.
- **The opening tried** is the 4.26's (`case-426` `tub.header_opening` and the lid's cut): J6's box +0.3 in x, z -5.42
  to 0.22, 16.3 x 5.6. On the 4.26 it goes through a top wall 0.25 off J6's face, so J6's mouth is 2.45 from the
  outside.

| | 4.26 | 5.76 | 7.5 |
|---|---|---|---|
| J6's mouth to the outside | 2.45 | 3.6: 1.4 of room for the far arms, then the 2.2 wall | 10.95: 8.75 of open spine, then the 2.2 wall |
| In the opening's way | the wall | the T cover's skirt and its far arm at x 54.9 (0.45 out), 0.74 of the +X far post (0.35 out), the far wall (1.4 out) | the same, further out: the post from 5.65, the skirt and the arm from 7.85, the wall from 8.75 |
| A 2 x 6 Dupont housing (14 long), seated | | 10.4 proud | 3.05 proud |
| A straight 2 x 6 male header on a board (2.5 spacer) | seats | its spacer stops 1.1 inside the face: a board meets the case first, the pins 4.9 of 6 in | can't reach |

**5.76: realistic, in two parts.**
- **Back shell.** The opening goes through the far wall, from the T cover's face up to about z 0.2, on whole layers from
  the shell's bed; the wall keeps a lintel about 1.3 deep under the seam. It prints inverted as now, the opening open at
  the wall's end: no bridge. The +X far post (the shell's ring round the T cover's boss for the far M2 x 8) is trimmed
  where the opening clips it: its wall keeps 0.26 there at the thinnest, 0.56 with the opening cut to J6's own width
  (x 58.62).
- **T cover.** With the opening a keepout on the far wall, `joint.cover_latches`' own rule spaces three far arms
  (x 5.5 / 22.4 / 39.3; now four: 5.5 / 22.0 / 38.5 / 54.9), and the skirt gets a gap there.
- The tub, midplate, grip, caps, slide cover and screws don't change; plates 2 and 3 reprint.
- **The cost is at the far edge Ian found bowing** (v6 item 2). The T cover's longest stretch of far wall with neither
  an arm nor a post on it goes from 12.0 to 16.6: from the third arm, over the opening, to the post, with no wall under
  the cover over the opening either. For an edge held at both ends the lift goes as the span's third to fourth power:
  2.7 to 3.7 x today's worst stretch, and 1/38 to 1/129 of v5's 55.9 between the far posts, which bowed. That is an
  estimate (`rigidity.py` does not model the far arms); a printed T cover decides it.
- The 3.6 is v6's: the far end grew for the far arms' room (item 2), and v5's J6 was the 4.26's 2.45 from the outside.
  A recess 1.15 deep round the opening would give the 2.45 back, so a board-mounted header seats fully (an outside
  change: pictures first).

**7.5: not as a plain opening.**
- The panel's FPC fixes the board's place on both sizes (the glass's bottom edge at board y 7.40). The 7.5's glass runs
  5.45 past J6's face (its pocket 5.7), and the far screws' pillars grow its far edge 2.53 more (`FAR_GROW`). Nothing
  short of moving the board brings J6 near the edge.
- A plain opening leaves J6's 12 sockets at the bottom of an 11 mm blind tunnel across the open spine: nothing guides a
  plug onto them, and a header on a board can't reach.
- **A, a guide duct.** 16.3 x 5.6 inside and 8.5 long, from the far wall to 0.25 off J6's face, in the back shell
  (walls 1.2). Its room holds only the far arm and the skirt (they go, as on the 5.76) and, on its +X side, the far post
  and the T cover's boss for the far M2 x 8 (the post's wall is the duct's there, trimmed as on the 5.76). It prints in
  the back shell's inverted pose, its roof on the bed: no supports. It takes Dupont jumpers only: a 2 x 6 housing stands
  3.05 proud, just enough to grip.
- **B, an open bay.** The T cover and the far wall notched over J6, 16.3 wide and 11 deep, so any plug goes in from
  behind. It is a visible notch in the back's top edge, and it cuts further into the far edge that bowed (the T cover's
  corner round the +X far screw becomes a 6.6 mm tab).
- A bought long-pin 2 x 6 extension through a plain opening also reaches J6, but the hardware is screws only.

**Either size.**
- Carried, the slide cover's far end wraps the top 3.0 / 3.7 of the opening; it comes onto the far face square, never
  across it. On the easel the far edge is up and the opening free.
- Like the 4.26's `-nodev`, it could be a build option, so a closed far wall stays available.

## Risks and open items

- **Not printed yet.** Everything above is CAD and G-code. Print the 5.76 first.
- **The front keys' hinge will wear** (v4 item 2, v5 item 1).
  - **Strain at a click.** Resting on the switch, it is 0.71 / 0.64 % at a nominal click (round 7; v4: 1.13 /
    1.04 %), under the 4.26's 0.95 %. At the loose corner it is 1.10 / 1.08 %; on MJTP1117 boards, 0.82 / 0.82 %.
  - **Stiffness.** The model takes printed PLA at E 3,000 MPa. v5 re-ran `front_keys` at other moduli:

    | E (MPa) | click strain, nominal | tight-corner rest load | pretravel at rest |
    |---|---|---|---|
    | 2,300 | 0.94 / 0.78 % | 0.40 / 0.45 N | 0.048 / 0.053 mm |
    | 2,640 | 0.85 / 0.72 % | 0.46 / 0.51 N | 0.054 / 0.060 mm |
    | 3,000 (the model) | 0.78 / 0.66 % | 0.52 / 0.57 N | 0.061 / 0.067 mm |
    | 3,500 | 0.70 / 0.61 % | 0.60 / 0.66 N | 0.069 / 0.076 mm |

    - A softer print strains the hinge more, still inside its limits.
    - A stiff print (3,500), at the corner where all three tolerances stack against it, breaks the 3.68's rest rule
      on both sizes. The limits are 0.59 N and 0.075 mm. It is still far from a click: 0.66 N against the switch's
      least 1.96 N, and 0.076 of its least 0.15 mm click travel.
    - The 7.5's margin is the thinner: by the verifier's re-derivation it reaches its rest-load limit at E 3,082 MPa,
      3 % above the model's.
    - If a key ever feels pre-loaded or clicks by itself, the remedy is one number: `FRONT_GAP` 0.05 to 0.10 (the
      nose grazing just off the plunger).
  - **The root.** The number is nominal strain. The hinge's root steps from 0.6 to 1.2 thick where the moment peaks,
    and that step's stress concentration isn't in it.
  - Decisive test: print one tub and press a key a few hundred times; look for whitening at the hinge.
  - Remedies, in order: a PETG tub, or the crank back.
- **v4: the key caps' icons** are drawn for the right hand's portrait hold (and, turned round, the left's since v6 round
  3, whose arrows are Up / Down: the plate files' names since round 7). If the firmware turns the screen another way, one
  parameter turns them (`KEY_ICON_FRAME`).
- **MJTP1117 boards:** the nose rests 0.28 mm off their plunger (v4: 0.62), the switch sitting lower than JLC's
  TS365ZJ.
- **Hardware: 5 x M2 x 12 and 2 x M2 x 8** per case (socket head; a pan head fits). Round 7: from 7 x M2 x 12 (the
  grip's mid screws removed).
- **J5/J6 leads must be trimmed** (assembly step 4).
- **J6 (the dev header) stays closed in** on both sizes. Opening it was audited and not built: the 5.76 could take the
  4.26's opening (the back shell and the T cover), the 7.5 only with a guide duct or an open bay ("The dev header (J6):
  audited, not built").
- **v6: the side keys' hinge is two layers.** At a click it strains 0.71 to 0.82 %, and under a hard 10 N press at
  most 2.16 / 2.01 % (2.25 on SW10 with a Rev 1.0 board). It is new and unprinted.
  - Decisive test: print the T cover, press each side key a few hundred times on its edge, and look for whitening at the
    flexure.
  - If one feels stiff or preloaded, the remedy is one number per key: `SIDE_G0` (the nose's rest into its plunger).
- **v6: SW10 on a Rev 1.0 board** rests on its plunger with about 0.6 N and stands about 0.7 proud (item 1). It never
  clicks at rest.
- **The key caps' crush ribs** bite 0.15 a side as laid (round 7; v6: 0.10). That is a press fit a thumb makes, but it is
  unproven on hardware. If a cap goes on too hard or sits loose, the remedy is one number: `KEY_CAP['post']['rib_h']`
  (0.25).
- **v6 round 3: the reversible caps are untried on the keys.** Round 1's capped keys stuck because the caps went on
  turned round (item 6): each now lies the same either way round, 0.95 from the plate as laid since round 4. The 7.5's
  socket boss is new. If a capped key still won't move off the table, the cause is something else: report it.
- **Why the keys caught is unproven** (round 4 item 6; round 7 item 3). The slits are 0.6 since round 7 (0.8 in round 4,
  0.5 as first printed). If a key still catches on the slit's walls rather than on its switch, the remedy is
  `KEY_TAB_GROW`.
- **v6: the USB hole's top in print** is one bead laid over 6.8 mm of air. The hole is drawn 0.2 taller for its round
  and its sag (the verifier's round, R1), so a plug clears it by 0.33 / 0.48 if the bead sags no more than about 0.2.
  - Decisive test: print the T cover (or its port box alone), push a Rev 1.02 plug through it, and photograph the
    hole's top edge.
  - If the bead hangs into the plug, the remedy is one number: `USB_ROOF_ALLOW` (0.20).
- **v6: the +X band over the USB port and the reset hole** has 28.1 mm between holds, against 25 everywhere else; no
  arm fits between the two openings (item 2). If the cover lifts there, that is the place to look.
- **v6: the OK key's cause is unproven** (item 7). The bare-tab test decides it.
- **Round 6: the slide cover's new parts are unprinted** (the catch, the flat stop, the deeper snap).
  - **The catch's release force rests on friction.** It takes 2.0 / 2.0 N at the back's top at mu 0.2 and 5.6 / 5.5 at
    0.45. A face steeper than about 66 degrees would lock for good at mu 0.45; this one is 58. If it holds too hard or
    too little, the remedy is one number: `DET['catch_deg']` (58).
  - **The catch's bumps are flush with the walls' inner faces.** On the 7.5 a bump stands 0.03 off the device's side
    when the device is pushed against that wall (the 5.76: 0.16), so it rubs no more than the walls would.
  - **The hit on sliding on, and why round 5 slid off, are unproven** (see "v6 round 6"). The one test there tells the
    candidates apart.
  - **The flat stop shows.** Its 9 / 12 tongues are flush bars across the hinge on the outer face. Standing, they lie on
    the table behind the back and the stand takes 58.7 / 62.2 of table (48.5 / 52.0). The shelves over them are first
    layers bridged 5.8 across, 0.4 over the tongues (as laid). A sagging bridge that touched a tongue would tear free
    the first time the back folds.
  - **Pressing a chin key while it stands** can slide the whole stand on a smooth table (0.64 / 0.95 N at mu 0.3), as
    round 3's could. Steady it with a finger, or stand it on a mat.
- **Round 5's easel printed** (Ian, 2026-12-12): its click held far too little and the cover slid off, which round 6
  answers. Its sources are in `archive/v6r5-src/`.
- **Round 5: the tub's press fit is unproven.** Its crush ribs stand 0.12 into the back shell's groove (as laid too).
  If the back shell won't go home, or still lifts, the remedy is one number: `SEAM_RIB['proud']`.
- **v6: the 5.76 is 1.1 mm longer** at its far end (item 2).
- **The two-colour read-back** (`src/inlay_switch.py`): round 7 passes all 96 rows on each size, both printers, the light
  strip's plate 6 among them (v5 had one FAIL, 0.018 mm of filament in the 5.76's generic plate 5). OrcaSlicer's CLI
  varies run to run by about 1 % (internal solid infill only).
- **Midplate spring strips.** They are 22 mm, longer than the 4.26's proven 14 mm. Their preload doesn't depend on the
  bridge's sag, but a stringy bridge would show on plate 4.
- **7.5 grid conflict.** The cover sits 0.05 mm behind CAD (read back and accounted for; v6: the USB bezel's hole is
  drawn for it, `COVER_HOME_DZ`).
- **The thin zones' outer edges are not latched.** The springs lift them at most 0.07 mm. The far end is screwed now
  (v4), which closes v3's 0.2 mm far-end risk.

## Files

| Path | What it is |
|---|---|
| `src/params.py` | every number; v2 in its "Oasis back" section, v3's and v4's changes beside them |
| `src/shape.py` | the zones, v3's rounded outlines (`rounded_poly`, `rounded_prism`), v4's far screws (`far_screws`, `far_stack`) |
| `src/back.py` | the back shell (v4: the far posts; v6: the side keys' notches and ledges, the USB runway, the far wall's latch pockets) |
| `src/cover.py` | the T cover (v4: the far screws' bosses, the logo; v6: the side keys, the USB bezel box `usb_box` / `usb_hole`, the far arms) |
| `src/grip.py` | v3: the grip |
| `src/tub.py` | the tub (v4: Ian's rod keys, the far pillars, the chin ribs; v6: the cap sockets, the board screws' locating bores, the far arms' reliefs; round 3: the socket under the cap's middle, `cap_axis_y`, and the 7.5's `socket_boss`; round 5: the R2.5 front edge, `seam_ribs`) |
| `src/keycaps.py` | the key caps and their icons (v6: the solid posts with crush ribs, `fit`; round 3: symmetric about the post, `plan`, and the up / down arrows) |
| `src/logo.py` | v4: the wordmark and the icon on the spine, and their inlays (the 4.26's logo code) |
| `src/slidecover.py` | round 5: the slide cover as a front shield that folds into an easel: the base and the back on a full-width captive pin hinge, the laps with their spring strips (`lap_zone`, `strip_end_y`), the seat, the notched rim, the full logo on the back; its build, checks (`fold_sweep`, `click`, `captive`, `stand` with a full-room cell) and pictures (`slidecover.json`). Round 6: the catch in place of the click (`detent_points`, `_bump`, `window_poly`, `detent`, `catch_give_deg`, `click_profile`, `window_bars`), the flat stop (`FLAT`, `flat_tongues`, `flat_stop`), the snap read off the CAD with its ridges' path (`snap_profile`), the lead-ins (`_pocket_flares`, `_lip_lead_cut`), the stand's foot at the tongues (`foot_y`), and the stand again on the catch (`stand(fold_deg=...)`). Round 5's easel: `archive/v6r5-src/slidecover_easel_r5.py`; round 3's shield stand: `archive/v6r3-src/slidecover_shield.py`; v5's reversible cover: `archive/v5-src/slidecover_v5_final.py` |
| `src/midplate.py` | the midplate (no battery bay; v6: no rails) |
| `src/sidekeys.py` | v6: the side keys as flexure tabs of the T cover (their geometry, on whole layers) |
| `src/sidekey_mech.py` | v6: the side keys' beam model (the flexure, the switch's five regimes, the case stops), run by `checks.side_keys` |
| `src/joint.py` | the tongue and groove, and the latch arms (v6: the far wall; round 5: the tongue's crush ribs, `seam_rib_profile` / `seam_rib_spans`) |
| `src/build.py` | the parts, their print poses, the STEP/STL export, the report |
| `src/checks.py` | the CAD checks (v5: `_rest`, a key resting on its switch; v6: `side_keys` and its sweep, `usb` / `usb_visible` / `usb_hole_measured`, `board_screws` / `board_screw_stack_measured`, `cover_holds`, `keycaps`; round 3: `caps_either_way`, each cap both ways round; round 4: it also records each cap's and the bare tab's least gap to the slit's walls; round 5: `seam_press`) |
| `src/slice.py` | OrcaSlicer CLI and the G-code read-backs (`kick_readback`: a print-in-place part's laid gap; round 5: `easel_stop_readback`, `click_readback`, `rib_readback`; round 6: `click_readback` reads the catch, the strips' slits and the flat stop's gaps; v6: the side keys, the USB bezel, the cap sockets and posts, the board screws, and their as-printed fits; the bed offset from the G-code's header, `_bed_offset`; edges bisected, `_first_cover`; each slice's mesh volume, `stl_volume_mm3`; round 4: `slit_widths`, the chin keys' slits wall to wall; the light strip: `ls_readback` and tub-ls against the tub, `same_as_tub`) |
| `src/support_read.py` | the Pass 2 read-back (`--demo out/576` is its proof) |
| `src/rigidity.py` | Pass 3 |
| `src/compare_plate.py` | Ian's plate against the tub |
| `src/pictures.py`, `src/render.py` | the pictures (v5 round 3: the `land_*` views, the chin down) |
| `src/plates3mf.py` | the plate files (plate 6: the light strip's front) |
| `src/inlay_switch.py` | v4: the two-colour switch read back from the plate files (OFF, the no-inlay control, ON); v5: 8 inlays, OFF sliced as the control is; 12 with plate 6 (`expected_inlays`) |
| `src/lightstrip.py` | the light strip's front (tub-ls): the strip's place on the glass, the cuts (`cuts`: the ceiling, the 5.76's way in `drop_plan`, the notches, the pads' pockets `pad_plan`, the band, the stops), the strip's model (pieces, bare flex, LEDs, the pads' solder `PAD`, the neck's bend; `model(drop=...)` its way in), its checks (`lightstrip.json`; `peep`; the case with tub-ls in `out/<size>/light-strip/`) and pictures (`ls_*.png`) |
| `hardware/reference/light-strip/strip-geometry.json` | the strip's flat pattern: silkscreen-light-strip rev A's `build/geometry.json`, the copy the 4.26 and 3.68 carry |
| `src/geom.py` | small CadQuery helpers; `tight_box`, the exact box the print poses use |
| `archive/v1-block/` | v1 (the `archive/` rows here describe Ian's original folder; this repo keeps only `archive/v6r3-src/slidecover_shield.py`) |
| `archive/v2-kickstand/` | v2's kickstand concept (Pass 4) |
| `archive/v4-slidecover-r1/` | v4's slide cover, round 1 (the front only, the wordmark, no stand) |
| `archive/v5-src/` | v5's sources as they were before v6 |
| `archive/v6r3-src/` | round 3's slide cover, the shield stand (`slidecover_shield.py`), and its stop read-back's spec |
| `archive/v6r5-src/` | round 5's slide cover, the easel with its click (`slidecover_easel_r5.py`), and its `slice.py` (`slice_r5.py`), as Ian printed them |
| `archive/v6r6-src/` | round 6's whole `src/`, as Ian printed it before round 7 |
| `archive/v6r7-src/` | round 7's `src/`, as Ian printed it before round 8 |
| `archive/j6-audit/` | the dev header (J6) audit, not built: `j6_audit.py` (read-only) and per size `j6_audit.json`, `j6_access.png` |
| `src/nose_read.py`, `src/plate_fit.py` | v6: the OK-key read-back of Ian's own G-code (the noses as laid, the tub's place on his plate) |
| `src/thin.py` | round 7: the thin-wall scan (each layer's mid-plane opened by a 0.8 disc; `scan`, `near`, `corners`), run by `checks.thin_walls` |
| `hardware/reference/SOURCES.md` | 2026-12-16: the vendor panel drawings that are not in git, and where to get them |
| `HANDOFF.md` | round 7: how everything was done and why, for the next agent (the build chain, the checks, the open items) |

Round 7's changes by file: `params.py` (`FAR_PILLAR`, `FAR_PILLAR_AXIS_D`, `SEAM_EDGE_WALL`, `SEAM_CORNER_KEEP`,
`KEY_TAB_GROW`, `KEY_SLIT`, `ROD['nose_w' / 'shoulder']`, `KEY_CAP`'s icon and ribs, `KEY_ICON_MIN`, `SCREW_X_MID`);
`shape.far_stack` (the pillar's end at the boss's); `back.far_posts` (two bores, opened); `tub.py` (`rod`'s nose and
stepped body, `tab_half` / `tab_free`, `far_pillars`); `joint._corner_trim`; `keycaps.py` (`_glyph`, `_post`, `fit`);
`checks.py` (`keycap_icons`, `thin_walls`, `far_screws`' column, `front_keys`' nose row); `slice.py` (the rods' shoulders,
the caps' guide, `as_printed`'s far meet); `inlay_switch.KEY_ICON_COVER`; `plates3mf.CAP_NAMES`; `pictures.py`
(`cut_nose.png`, `cut_seam_corner.png`).
