"""Every number of the two Oasis-style cases (5.76" and 7.5"), one file for both.

Pick the size with the environment variable OASIS_SIZE ('576' or '750'; default '576').

Frames
  board  (the model's frame, the same as enclosures/case-426): mm, X = KiCad X - 44.24, Y = 148.25 - KiCad Y, Z = 0 at the
         PCB's rear face, +Z toward the screen. The bottom-row switches (SW9 SW8 SW3 SW2) sit on the board's bottom edge, y 0.
  plate  Ian's Onshape frame of the two "Top Plate" STEP files (hardware/plates/): landscape, the chin with the four keys
         at -Y, the screen's glass front (the skin's underside) at z 0, +Z toward the viewer.
         plate = board + (X0B, Y0B, -LIP).  Every exported STEP is in the plate frame, so it overlays Ian's part.

The board lies with its long axis across the panel's long axis ("perpendicular"): its bottom edge (the four bottom
switches) faces the chin, which is the grip when the reader is held upright like a Kindle Oasis.
"""
import math
import os

SIZE = os.environ.get('OASIS_SIZE', '576')
assert SIZE in ('576', '750'), SIZE
SIZES = ('576', '750')

# ---- printing ------------------------------------------------------------------------------------
NOZZLE = 0.4
LAYER = 0.2
FIT = 0.20                # sliding / drop-in clearance per side, printed part to hardware
LOOSE = 0.30              # moving printed parts

# ---- the board (hardware/board, Ian's 2026-09-21 revision, the 4.26 cases' frozen copy) ----------
PCB_REAR = 0.0
PCB_FRONT = 1.6
BOARD_W, BOARD_L = 60.0, 111.25
J6_FACE = 113.15          # the dev header overhangs the top edge by 1.9 (fitted or not, the case clears it)
LEAD_TIP = 2.35           # through-hole leads trimmed to 0.75 proud of the front face (as the 4.26)
# parts the board marks DNP that Ian fits: SW6, the BOOT button (2026-12-14: on the next 160 boards), a 6 x 3.5 x 4.3
# through-hole tact switch on the back (MJTP1243-type). The board model leaves DNP parts out, so midplate.tht_pads takes
# their pads from footprints.json and checks.fitted_dnp stands their bodies in. Their legs are trimmed like the rest:
# untrimmed, SW6's stand 1.9 proud of the board's front, into the glass
FITTED_DNP = {'SW6': (6.0, 3.5, 4.3)}                       # ref: its body (along x, along y, proud of the board's back)

# ---- Z stack (board frame), front to back --------------------------------------------------------
MID_REAR = 2.0            # midplate rear face: 0.4 in front of the PCB, cut clear of every lead
MID_T = 1.0
DISP_REAR = MID_REAR + MID_T                      # 3.0: the glass rests on the midplate
SEAM = -3.75              # tub / lid parting plane (as the 4.26: the side gate's numbers hang on it)
LID_FLOOR_IN = -5.5       # 0.33 behind J6, the deepest part (-5.165)
LID_T = 1.2
Z_BACK = LID_FLOOR_IN - LID_T                     # -6.7
SKIN = 1.2                # Ian's plates draw 1.1; 1.2 puts the lip on the face-down tub's layer grid (6 layers)

# ---- the panels ----------------------------------------------------------------------------------
# Landscape, display face toward the viewer, the FPC on the bottom long edge. Offsets of the active area (AA) and the
# front-plane laminate (FPL) from the glass edges; fpc = the tail's straight part (12.5 wide) from the glass's left
# edge; flare = the wide bond end as it leaves the glass; tail = 24 from the glass edge, the last `stiff` rigid.
PANELS = {
    '576': dict(name='GDEH0576T81', W=125.4, H=99.5, T=0.90, tol_wh=0.2, tol_t=0.10,
                aa=dict(left=3.862, right=3.870, bottom=9.898, top=2.630),
                fpl_bottom=7.40, cog=(1.75, 3.04), fpc=(55.48, 67.98), flare=(49.455, 73.311), flare_len=5.648,
                tail=24.0, stiff=6.0, flex_t=0.10, stiff_t=0.30, tft=0.60,
                source='hardware/reference/panel-576.json (Good Display GDEH0576T81 drawing, vectors)'),
    '750': dict(name='GDEY075T7', W=170.2, H=111.2, T=1.25, tol_wh=0.2, tol_t=0.10,
                aa=dict(left=3.50, right=3.50, bottom=9.79, top=3.49),
                fpl_bottom=4.55, cog=(1.5, 3.0), fpc=(77.80, 90.30), flare=(72.0, 96.1), flare_len=5.65,
                tail=24.0, stiff=6.0, flex_t=0.10, stiff_t=0.30, tft=0.70,
                source='hardware/reference/GDEY075T7.pdf p7 (outline 170.20 x 111.20 x 1.25, AA 163.20 x 97.92, '
                       'FPC 12.50 wide, its pin-24 edge 79.90 from the right edge, tail 24.00, stiffener 6.00; '
                       'the flare is not drawn: modelled like the 5.76)'),
}

# ---- Ian's plates, in the plate frame (read from the STEP files: hardware/plates/) -----------------
PLATES = {
    '576': dict(step='hardware/plates/top-plate-576.step', outer=(-56.286, 75.114, -43.524, 79.976),
                pocket=(-53.29, 72.11, -24.90, 75.18), window=(-50.29, 69.11, -15.02, 73.68),
                keys_x=(-10.13, 1.81, 14.77, 26.96), key_w=6.68, key_y=(-40.32, -25.52), key_r=1.0,
                plunger=dict(w=4.8, y=(-37.82, -34.77), z=-10.1), skin=1.1, rim_z=-4.2, corner_r=1.0, edge_r=1.0,
                bosses=((-54.54, -41.77), (73.34, -41.81), (-54.56, 78.26), (73.41, 78.21)),
                usb_notch=dict(wall='+x', y=(1.22, 14.89), z=(-4.2, -3.0))),
    '750': dict(step='hardware/plates/top-plate-750.step', outer=(-56.286, 120.694, -63.524, 73.626),
                pocket=(-53.49, 118.09, -40.92, 71.03), window=(-50.29, 114.69, -30.92, 67.33),
                keys_x=(13.74, 25.68, 38.64, 50.83), key_w=6.68, key_y=(-60.27, -45.47), key_r=1.0,
                plunger=dict(w=4.8, y=(-54.78, -51.68), z=-10.1), skin=1.1, rim_z=-10.6, corner_r=1.0, edge_r=1.0,
                bosses=((-52.88, -60.32), (31.79, -59.86), (117.02, -59.98), (-54.56, 71.92), (118.98, 71.83)),
                usb_notch=dict(wall='+x', y=(-15.24, -1.57), z=(-10.6, -4.1))),
}

PANEL = PANELS[SIZE]
PLATE = PLATES[SIZE]

# ---- where the board goes ------------------------------------------------------------------------
# X: J2 (the panel connector, its 24 pins centred at board x 29.247) under the centre of the panel's FPC tail.
# Y: the FPC reach. The tail is 24 long and its last 6 are stiff, so 18 mm of flex has to go from the glass edge, down
# through the board's ribbon slot (board y 5.75-7.05) and along the board's back to the stiffener's start in front of J2
# (its contacts end at board y 24.0). fpc_reach() gives the length; G is the glass edge's board y, chosen so the flex
# reaches with GLASS_EDGE_SLACK to spare on both panels.
J2_X = 29.247
J2_MOUTH_Y, J2_END_Y = 20.6, 24.0
SLOT_Y = (5.75, 7.05)
G = 7.40                                              # glass bottom (FPC) edge, board y
FPC_BEND_R = 0.5                                      # flex 0.1 thick: 5x its thickness


def _plate_glass():
    p, pl = PANEL, PLATE
    cx = (pl['pocket'][0] + pl['pocket'][1]) / 2
    cy = (pl['pocket'][2] + pl['pocket'][3]) / 2
    return cx - p['W'] / 2, cy - p['H'] / 2          # glass's lower-left corner in the plate frame (centred in Ian's pocket)


_gx, _gy = _plate_glass()
X0B = _gx + sum(PANEL['fpc']) / 2 - J2_X            # plate x = board x + X0B
Y0B = _gy - G                                        # plate y = board y + Y0B
LIP = DISP_REAR + PANEL['T']                         # glass front = the bezel lip's underside (board z)
Z_FRONT = LIP + SKIN


def to_plate(x, y, z=0.0):
    return x + X0B, y + Y0B, z - LIP


def from_plate(x, y, z=0.0):
    return x - X0B, y - Y0B, z + LIP


# glass, active area and window in the board frame
GLASS = (_gx - X0B, _gx - X0B + PANEL['W'], G, G + PANEL['H'])
AA = (GLASS[0] + PANEL['aa']['left'], GLASS[1] - PANEL['aa']['right'],
      GLASS[2] + PANEL['aa']['bottom'], GLASS[3] - PANEL['aa']['top'])
# The window keeps Ian's size and is centred on the active area (his 5.76 window sat 0.31 / 1.42 off the AA at the
# bottom / top, his 7.5 window 0.99 / 0.79 off it at the left / right, with the glass centred in his pocket).
_ww = PLATE['window'][1] - PLATE['window'][0]
_wh = PLATE['window'][3] - PLATE['window'][2]
_acx, _acy = (AA[0] + AA[1]) / 2, (AA[2] + AA[3]) / 2
WINDOW = (_acx - _ww / 2, _acx + _ww / 2, _acy - _wh / 2, _acy + _wh / 2)

POCKET_CLR = 0.15                                     # per side, at the drawing's largest glass (as the 4.26)
_pc = PANEL['tol_wh'] / 2 + POCKET_CLR
POCKET = (GLASS[0] - _pc, GLASS[1] + _pc, GLASS[2] - _pc, GLASS[3] + _pc)

# ---- outline (board frame) -----------------------------------------------------------------------
_o = PLATE['outer']
OUT_X0, OUT_X1 = _o[0] - X0B, _o[1] - X0B
OUT_Y0 = _o[2] - Y0B
TOP_WALL = 2.2                            # as the 4.26's: the lid's groove leg keeps 1.1 outside the tongue
# 5.76: Ian's top edge sits 0.64 inside the board's top edge, so it grows: the inside clears J6's face (113.15) and the
# 503035 cell (to 113.1) by 0.3, as the 4.26's (TOP_IN 113.4). The 7.5 keeps Ian's top edge; its cavity stops at the
# pocket (J6 and the cell end 5.7 short of it), so its top wall is 2.7.
# v6 (Ian 2026-12-12: the T cover "still has some bowing and protruding especially on the perimeter between the two m2x8
# screws"): the T cover's far edge was held only by those two screws (64 mm apart: no latch arm and no skirt along the
# spine's far end, J6 and the cell stood 0.3 inside its wall). Its far wall now carries arms and the skirt like the
# others, so its inside stands FAR_ARM_ROOM clear of J6 (and the cell's room): an arm's root is 0.95 deep, its tip 0.7
# plus the barb's 0.45 while it snaps, leaving 0.25. The 5.76 grows 1.1 mm at its far end; the 7.5 had the room.
FAR_ARM_ROOM = 1.4
TOP_IN = max(J6_FACE + FAR_ARM_ROOM, POCKET[3])
# v4: the far screws (shape.far_screws) stand FAR_INSET in from the spine's far corners (SCREW_INSET: the counterbore
# keeps 0.5 inside the T cover's 0.8 edge chamfer). Each hangs on a pillar from the tub (d, the back shell's bore round
# it clr), whose root must be on the tub's material past the glass's pocket: the 5.76's cavity over the glass has a
# ceiling there, the 7.5's stops at the pocket, so its top edge grows FAR_GROW to hold the pillars. The head sits in a
# boss on the T cover (boss_d, its bore in the back shell boss_clr).
# Round 7 (Ian 2026-12-13: "the holes for the m2x8 screws are too tight for a gentle fit with the midframe. The screws
# also will break off the posts very easily"): v4-v6 stopped the pillar 0.1 (on the 0.2 grid, 0.2) short of the boss, so
# the screw clamped the T cover onto the back shell's walls and the walls onto the tub's rim, and pulled the tub's
# free-standing pillar (d3.7 round a 1.7 pilot: 8.5 mm2 of layer bond, about 150 N) in tension across its layers against
# an M2's 300-400 N of hand preload. Now the pillar's end meets the T cover's boss's end (the boss bears on it: both are
# top surfaces in their prints, flat), so the screw pulls the pillar's threaded part toward its end, which the boss
# holds: a compression column, its root unloaded. The T cover's plate still sits on the shell's walls and post; any gap
# between the two contacts closes by the cover's plate flexing round the boss (a little load), not by stretching the
# pillar. The boss's bore runs bore_past beyond the boss's end, so the boss bears on the pillar, not on the shell.
# The pillar 3.7 -> 4.2 (its end bears on 9.3 mm2), its bore's clearance 0.2 -> 0.35 a side and the boss's 0.2 -> 0.3:
# a gentle fit. The boss 5.4 -> 5.2 (0.5 round the 4.2 counterbore) keeps the 5.76's walls round its bore as they were
# (0.5 to the spine's faces: the cell and the board leave the screws no room inward)
FAR_PILLAR = dict(d=4.2, clr=0.35, boss_d=5.2, boss_clr=0.3, bore_past=0.2)
FAR_POST_WALL = 1.0                       # the back shell's post round the T cover's boss's bore
FAR_POST_MIN_WALL = 0.8                   # round 7: the post's walls thinner than this (beside the cell and J6) are dropped
FAR_SCREW_L = 8.0                         # M2 x 8 socket head (ISO 4762): the grip's are M2 x 12
FAR_INSET = 3.4
_out_y1 = max(_o[3] - Y0B, TOP_IN + TOP_WALL)
FAR_PILLAR_AXIS_D = 3.7                   # round 7: the axis rule keeps v4's pillar (the 7.5's outline, so the slide cover,
#                                           stays); the thicker pillar is cut flat where it would reach over the pocket
FAR_Y = round(max(_out_y1 - FAR_INSET, POCKET[3] + FAR_PILLAR_AXIS_D / 2), 4)
OUT_Y1 = max(_out_y1, FAR_Y + FAR_INSET)
FAR_GROW = round(OUT_Y1 - _out_y1, 3)                # 0 on the 5.76
CORNER_R = 5.0                                       # v3 (Ian 2026-12-10, "round out the design"): R5 plan corners;
                                                     # Ian's plate has R1 (PLATE['corner_r'])
FRONT_EDGE_R = PLATE['edge_r']
FRONT_EDGE = dict(chamfer=0.8, r=2.5)                # v3: the front's edge, a 45-degree bed chamfer rounded into the side;
                                                     # round 5 (Ian 2026-12-12, "rounding out the corners a bit"): R2.5
                                                     # (v3-round 4: 0.6 + R1.6). The chamfer stays past the round's 45-degree
                                                     # point (0.293 R in), so the face-down print has no shallower overhang
BACK_EDGE_R = 1.0
SIDE_WALL = POCKET[0] - OUT_X0                       # the walls beside the pocket (2.75 on both sizes)

# ---- bottom keys (v4, Ian 2026-12-11: "go with the original design for the front buttons with the long rod attached to
# the plate rather than doing the crank + filament method"): Ian's own keys. Each is a flexure tab in the skin (his
# plate's U slit) with a rod hanging from its back (his 4.8 x 3.05 post). A press turns the tab about its thinned root
# (the screen side), so the rod's lower end swings +Y into its switch's plunger, which points -Y out of the board's
# bottom edge: a one-piece lever, no crank, filament rod or gate. Left to right SW9 Back, SW8 OK, SW3 Left, SW2 Right.
BOTTOM_SWITCHES = ['SW9', 'SW8', 'SW3', 'SW2']
KEY_X = (11.4975, 23.4975, 36.4975, 48.4975)         # the plungers' X (mechanical.json): the keys sit on them
KEY_HALF = PLATE['key_w'] / 2                         # 3.34: Ian's cap width
KEY_GAP = 0.80                                        # the slit round a key: Ian's 0.1/0.2 would fuse on the bed. v6 round 4
#   (Ian 2026-12-12: "there is not much room for error on the front button tabs, maybe leave some room so that they
#   don't get stuck when pushed inward"): 0.5 -> 0.8. His round-3 tub (his 13:49 job, out/ian-prints/) laid each slit
#   0.50 above the first layer (0.70 on it), with an outer wall's seam inside every slit on every one of the skin's six
#   layers (SW3: five), most on the tab's own side about 1 mm from its free end, where it moves most. Why the keys caught
#   is unproven; 0.8 leaves room for a seam's blob on both walls. The plate files still put seams there (a near tie).
#   Round 7: KEY_GAP is the opening's offset from Ian's cap outline (KEY_HALF, KEY_FREE); the tab is grown into it
KEY_TAB_GROW = 0.20                                   # round 7 (Ian 2026-12-13: "the stuck buttons still occurs. but I think
#   it's because the rod itself gets stuck on the switches rather than the tabs getting stuck on the surrounding walls.
#   Feel free to buff out the area of the tabs a bit more"): each tab grown 0.2 into its slit at its sides and free end
#   (the opening in the plate where round 4 put it), so the slit is KEY_GAP - KEY_TAB_GROW = 0.6 and the tab 7.08 wide.
#   The key caps keep their plan and place (keycaps.plan works from KEY_HALF and rigid_y: the slide cover's pockets fit
#   them), now 0.35 inside the tab's edges
KEY_SLIT = round(KEY_GAP - KEY_TAB_GROW, 3)
KEY_FREE = PLATE['key_y'][0] - Y0B                   # cap's free end (chin side), board y
# round 9 (Ian 2026-12-14: "it still has the stuckage issue on the front buttons when a lot of force is used ... Could this
# be something that is aided maybe by a reduced range of motion, shorter \"tabs\"?"): the hinge line KEY_CUT toward the
# chin, the flexure shorter. The tab turns about a point nearer its nose, so the nose slides less down the plunger's face
# for the same push (the 5.76: 0.87 -> 0.40 mm per mm), and the shorter flexure pulls a jammed nose back harder (0.59 ->
# 1.07 N from the switch's stop; checks.key_return). That it is the slide that sticks is not proven. The 7.5 slid less to
# begin with and its rod stands nearer the hinge: 1.5 is what its flexure can give up
KEY_CUT = {'576': 4.2, '750': 1.5}[SIZE]
KEY_HINGE = PLATE['key_y'][1] - Y0B - KEY_CUT        # the tab's root (screen side): the hinge line
KEY_R = PLATE['key_r']
# the flexure: the tab's outer HINGE t stays (whole layers from the bed: the tub prints face down) over L from the hinge
# line; the rest of the tab is the full skin. v4: the switch pushes back sideways on the rod, so the flexure carries the
# whole press as shear as well as turning (v3's crank pad carried the press): its peak strain is theta t / 2L for the turn
# plus 3 P L / (E b t^2) for the shear (checks.front_keys). t 0.6 (three layers): four layers (0.8) pull back harder, but
# then a nose that the print's tolerance puts into its plunger rests the key on its switch (checks._rest). t 0.4 (v3's) ran
# 1.7 % at a v4 click and 5-6 % under a hard press. L: the rod must stand on the rigid part
HINGE = dict(t=0.6, L={'576': 4.0, '750': 3.5}[SIZE])   # round 9: 6.0 -> 4.0, 4.9 -> 3.5
# the slide cover's pockets stay as round 8 cut them (Ian keeps his printed cover): the caps' plan as it was then
# (keycaps.plan_pockets). Round 9's caps lie inside it
SLIDE_CAPS = dict(hinge=PLATE['key_y'][1] - Y0B, L={'576': 6.0, '750': 4.9}[SIZE], contact_y=-2.20)
# the switches' plunger faces (board y, before BOARD_DZ): the TS365ZJ that JLC fits stands 0.28 further out than the
# APEM MJTP1117 the board model carries (the 4.26's crank-T / crank-M split)
KEY_NUB_Y = {'T': -2.20, 'M': -1.92}
# v5 (Ian 2026-12-11: "ensure the buttons are easy to press, no excessive straining or pushing in ... The rod should rest
# grazing on the buttons"): the rod's nose rests ON the TS365ZJ's plunger as drawn (v4 kept FRONT_GAP 0.34 off it). The
# tolerances (the board's 0.15 on its pins, the print 0.10, the TS365's tip 0.20) make it overlap up to 0.45 or stand
# off up to 0.45: an overlap turns the tab out (its flexure gives 1.34 N per mm at the nose, the switch's spring far
# more), so the rest load stays under 0.3 x the switch's least operating force and the plunger far short of its click
# (checks._rest, REST_LIMIT). Nominal: the click at 0.40 / 0.32 of cap travel (v4: 0.80 / 0.68), 3.1 / 3.0 N (3.5 / 3.4),
# the flexure's strain 0.77 / 0.67 % (1.13 / 1.04)
# round 9: 0.0 -> 0.10. The stiffer flexure gives more load for the same overlap, and grazing it no longer passed the rest
# rule; 0.1 is a layer's half, inside the print's own tolerance
FRONT_GAP = 0.10
# Ian's 4.8 x 3.05 rod: t across Y including the nose (0.3 proud of its +Y face, a flat nose_flat tall with 45-degree
# flanks), its end `below` past the nose's lower flank (which runs on to the end). The nose's flat is centred NOSE_Z at
# rest: a press turns the tab about its flexure, so the nose slides toward the back (-Z) as it pushes, about 0.95 x its
# push on the 5.76 (its flexure's pivot is 6.4 nearer the screen than the nose) and 0.4 x on the 7.5. So it starts high:
# on the TS365ZJ's plunger (-3.15..-1.15 as the board sits) from rest, and on the MJTP1117's (-3.56..-2.06) from the
# contact on; checks.front_keys keeps 0.3 of the flat on the plunger from rest (v5: a tab turned out by an overlap holds
# its nose higher) to the switch's stop. Ian's rod hung 10.1 behind the skin; this one stops 1.0 past the
# nose, so its end neither swings into the TS365ZJ's housing nor reaches the T cover.
ROD = dict(w=5.2, t=4.1, below=0.40, nose=0.30, nose_flat=0.6, nose_w=3.0, shoulder=0.3)   # v6: 4.8 x 3.06 -> 5.2 x 4.1
# round 7 (Ian 2026-12-13: "the rod itself gets stuck on the switches ... I want as much force translation as possible
# with no hiccup/stuckage"): the nose was the rod's whole 5.2 width, 0.75 a side wider than the TS365ZJ's 3.7 plunger,
# and was meant to land on the switch's housing beside it as a hard stop (a short plunger, the board away) - the
# housing's face and its bracket, which the drawing does not know (the board model carries the MJTP1117) and which the
# nose scrubs down as it presses (0.95 x its push on the 5.76). Now the nose is nose_w wide on the plunger's middle,
# 0.35 a side inside the TS365ZJ's plunger (0.25 with the board's slack): the nose meets the plunger and nothing else,
# the switch's own stop takes a hard press, and the rod's 5.2 body (the cap's socket) stands `nose` behind it, and from
# below the socket's floor `nose` + `shoulder` (0.6): round 6's nose was the hard stop before the body could reach the
# housing; now the stroke runs to the switch's stop, where the body's lower corners came 0.003 mm3 into the TS365ZJ's
# housing (its tallest plunger, the board away), so they step back (checks.front_keys sweeps it)
NOSE_Z = -2.20                                       # v5: the 5.76's -1.90 -> -2.20 (the 7.5's): resting on the TS365ZJ, the
#                                                      nose meets the MJTP1117 at once, before it has slid down onto it
FRONT_CONTACT_Y = KEY_NUB_Y['T'] - FRONT_GAP          # -2.20 (v4: -2.54): the nose's face at rest
KEY_FORCE = {'T': (1.96, 2.45, 2.94), 'M': (1.27, 1.57, 1.86)}    # N, min / nominal / max: TS365ZJ, MJTP1117
KEY_TRAVEL = (0.15, 0.25, 0.45)                      # to the click (min, nominal) and the switch's stop
FRONT_MU = 0.3                                        # PLA on the plunger
# snap-on key caps (v4, Ian: "caps that can snap onto the tabs to add a mm or so of height ... not interfering with the
# press ... back, ok, left, right indicators"): a plate t thick over the tab's rigid part (inset from its edges, hinge_clr
# short of the flexure), printed face down (its face's edge a 45-degree `edge` chamfer, the icon icon_d into the face:
# two layers, the inlay's). Its stem's two tines go into a socket in the rod (from the tab's face, through the skin):
# the tines (w across both, gap between) are 0.1 a side inside the socket's neck, their barbs 0.2 a side over it, and
# the barbs spring out into the undercut at the socket's end (`under` a side, under_h long). The barbs' catch faces are
# 45 degrees (an overhang the cap's print can lay), their lead-ins about 30.
# v6 (Ian 2026-12-12: "the legs for the button caps are way too fragile, the mechanism likely needs something a bit
# sturdier"): v4's two tines (0.95 x 1.1 each, 5 long, standing up from the face-down cap: their layers across them)
# snapped. Now one solid post (post w x t, len long, its tip chamfered) in a socket in the rod (socket w x t, depth deep,
# its mouth chamfered), the rod grown to 5.2 x 4.1 to hold it with 0.8 / 0.55 walls. Nothing flexes: four crush ribs on
# the post's long faces (rib_w wide, standing rib_h off the face: rib_h less the socket's 0.1 clearance, 0.10, into the
# socket's wall) hold it by friction. Its weakest section is 14x stiffer than the tines (checks.keycaps_fit). Press the
# caps on with the tub face up on the table (it rests on the rods' ends: the press goes into the table, not the hinge).
# v6, round 2 (Ian 2026-12-12: "make a slight modification to the front plate so that the buttons still have motion to
# push inward if the caps are on them? it acts as an obstacle when pushing in"): the post was not under the cap's middle
# (0.42 toward the chin on the 5.76, 3.05 toward the hinge on the 7.5), and it went into its socket either way round.
# Turned round, the 5.76's cap reached 0.18 past the slit onto the plate at the chin and the press drove it into the
# plate; the 7.5's sat on the plate past the hinge. Round 2 keyed the post to go in one way only.
# Round 3 (Ian: "You gotta make em reversible so that someone can hold the device left or right handed"): the key is
# gone, and each cap is symmetric about its post, so it lies the same either way round: the icons read upright for the
# right hand one way and for the left hand turned round. The socket sits at the middle of the cap's largest plan on the
# tab's rigid part, where the rod allows (tub.cap_axis_y): the 5.76's cannot move toward the hinge (its +Y wall would run
# into the switch's side of the rod), so its cap is symmetric about the rod's socket, 0.83 shorter at the hinge end
# (7.52 long); the 7.5's socket moves 3.05 toward the chin, to the cap's middle, in a boss under the tab (socket
# boss_floor below the socket's end, the rod's width, joined to the rod), and its cap keeps its 9.45.
KEY_CAP = dict(t=1.2, inset=0.15, hinge_clr=0.3, r=0.9, edge=0.3, icon_d=0.4, icon=4.0, stroke=1.1,
               socket=dict(w=3.6, t=2.4, depth=4.6, mouth=0.3, wall_y=0.7, boss_floor=0.6),
               post=dict(w=3.4, t=2.2, len=4.0, tip=0.4, rib_w=0.8, rib_h=0.25, ribs_x=(-0.95, 0.95), rib_len=2.0))
# round 7 (Ian 2026-12-13: "the button caps sometimes don't snap into place, it's inconsistent. I notice it more with the
# arrow keys than I do the back/select ones"): his tub (13:49 job) laid all four sockets alike (3.60 x 2.40, a corner
# seam) and his 16 two-colour caps (Dec 13 10:51 job) all four posts alike, the ribs 0.14 proud as laid (0.2 drawn:
# 0.04 a side into the socket): no per-key difference in the G-code, so the cause is unproven. v6's ribs ran the post's
# whole length from 0.6 above its tip, so they bit from the first 0.6 of a press while the tab turned under it (the cap
# pushes the key): a cap a little off the socket's line could jam part way. Now the post goes 2.0 into its socket on its
# 0.1 clearance before the ribs reach the mouth, and the ribs (rib_len at the post's root, their lower end a 45-degree
# lead) bite over the last 1.7; they are 0.8 wide and 0.25 proud (0.15 a side drawn), big enough for the slicer to lay
# (slice.py reads their fit as laid, CAP_RIB_FIT)
# round 7 (Ian: "the button cap icons are too small to print right as the infill layer for multimaterial"): his job laid
# each 0.7 stroke as one black line and the arrowheads as outlines (filament 2 covered 77-93 % of each icon). Strokes are
# now `stroke` (1.1: two lines across, KEY_ICON_MIN stroke), the icons up to `icon` tall (4.0 across the cap's 6.38),
# the gaps of filament 1 inside them at least KEY_ICON_MIN gap, and at least KEY_ICON_MIN edge of filament 1 round them
# on the face's first layer (inside its chamfer); checks.keycap_icons, and inlay_switch's per-icon cover KEY_ICON_COVER
KEY_ICON_MIN = dict(stroke=1.0, gap=0.9, edge=0.85)
CAP_PLATE_CLR = 0.3                                   # v6 round 2: a cap, either way round, to the fixed plate (caps_either_way)
# v6 round 3 (Ian: "make the 'left/right' caps up/down respectively with the arrows"): the two arrow caps point along the
# row of keys. Held in the right hand (as drawn), the upper of the two (SW2) points up. Held in the left hand (the device
# turned round, the Back and OK caps turned round on their posts to read upright, the arrow caps not), SW3 is the upper
# and points up (Ian's 'left'), SW2 down ('right'). Either arrow cap goes on either way, to point up or down; the two
# are one part, one of them turned round.
KEY_ICONS = {'SW9': 'back', 'SW8': 'ok', 'SW3': 'down', 'SW2': 'up'}
# the icons upright for the right hand's portrait hold (the chin on the right, board +X up; seen from the front, right is
# board -Y), and turned round (the caps are reversible) for the left hand's; 'plate' draws them in Ian's plate frame
# instead (the chin at the bottom)
KEY_ICON_FRAME = 'portrait'
# the chin wall's inside: beyond the cap's free end by the slit and a little (the back shell's chin wall stands just
# outside the tub's inner chin wall there). v6 round 4: kept where round 1's 0.5 slit put it (KEY_FREE - 0.6), so the
# back shell and the seam's joint stay as printed; the wider slit's last 0.2 at the free end is a blind slot over it
BOT_IN = KEY_FREE - 0.5 - 0.1
CHIN_RIB_T = 1.2                                      # v4: the tub's ribs between the key tabs (tub.chin_ribs)
LEDGE_RELIEF = dict(depth=0.30, y=(G - 0.20, G + PANEL['fpl_bottom'] + 0.40))   # skin's underside over the COG ledge

# ---- v3's crank, rail, rod and side gate (the 4.26 / 3.68 numbers): retired in v4 (crank.py is in archive/v3-crank).
# PLUNGER_Z is the side switches' plunger height too; the rest stays for the archived crank.py ---------------------------
PLUNGER_Y = -1.92                         # MJTP1117 plunger face (the modelled switch)
PLUNGER_Z = -2.709
ROD_YZ = (-2.50, 0.60)
ROD_D = 1.75                              # filament, 1.72-1.78 real
ROD_CUT = 63.25                           # +-0.2: the same rod (and rod jig) as the 4.26 and 3.68
ROD_TIP = dict(taper=1.25, flat=0.8)
ROD_HOLE_D = 2.10
# The case's -X wall in the 4.26 is an internal bulkhead here (the case is far wider than the board): same X, same slot.
X0 = -4.09                                # bulkhead's outer (-X) face: the 4.26's X0
LOW_X0 = -1.41                            # bulkhead's inner face: the 4.26's POCKET_X0
STOP_X1 = 61.41                           # the rod's +X stop: the 4.26's +X wall's inner face (POCKET_X1), a rib here
GATE_SLOT = dict(lip=1.10, mouth=(-3.85, -1.15), cavity=(-4.35, -0.65), end_r=0.40, floor_z=0.90,
                 channel_chamfer=0.30, sliver_lead=0.50)
GATE = dict(web=GATE_SLOT['lip'], flange=0.65, web_y=(-3.75, -1.25), flange_y=(-4.20, -0.80), top_clr=0.20, top_chamfer=0.20,
            bed_chamfer=0.40, bearing_break=0.05, pull_d=1.30, pull_depth=1.0, pull_z=-2.00)
ROD_STOP_X0 = X0 + GATE['web'] + GATE['flange']            # -2.34: the gate's inner face
ROD_STOPS = (ROD_STOP_X0, STOP_X1)
RAIL_Y = (-4.225, -0.45)
RAIL_SEAT_MOUTH = (262, 370)
RAIL_END_X = 56.3
RAIL_RING_BOTTOM = -1.20
SLOT = (3.60, 5.40)
SLOT_ROOF = 3.60
WEB_Z0 = 1.0
WEB_OUTER = (4.8, 55.2)
CRANK_CHEEK = (3.75, 5.25)
CRANK_LEG = 1.30
CRANK_BORE = dict(d=2.0, ream=1.9, lead=0.3, flat=1.15)
CRANK_BORE_D = CRANK_BORE['d']
CRANK_REAM = CRANK_BORE['ream']
CRANK_NOSE = {'M': (-2.92, -2.35), 'T': (-3.20, -2.35)}
CRANK_NOSE_R = 1.0
CRANK_PAD = dict(c=(-7.45, -0.80), r=0.6, end=-7.70)
CRANK_UNDERSIDE = -2.20
CRANK_BELLY_FOOT = ((-2.92, -3.05), (-3.22, -3.35))
CRANK_TOP = -0.60
CRANK_BELLY_TOP = (-4.65, -2.92, -1.30)
CRANK_FILLET = dict(top=0.4, under=0.4, crown=0.3)
CRANK_CHEEK_TRIM_Y = -0.70
CRANK_CHEEK_TRIM2 = ((0.954, 0.301), 2.0)
CRANK_CHEEK_RING = dict(x0=4.05, top_r=2.20, roof_c=5.575,
                        fill=((-3.40, 0.0), (-1.50, 0.0), (-1.30, -0.70), (-1.70, -2.20), (-3.40, -2.20)))
# the bulkheads: from the chin wall up to BULK_Y1 (short of the glass edge), skin to SEAM
BULK_Y1 = G - 1.0
STOP_RIB_W = 2.0                                     # +X stop rib's thickness in X

# ---- screws: M2 x 8 (ISO 4762 socket head; a pan head fits too), thread-forming into printed pilots ----------------------
M2_PILOT = 1.7
M2_CLEAR = 2.4
M2_HEAD_CB = 4.2
M2_HEAD_CB_DEPTH = 2.0                    # 10 layers: a socket head (k 2.0) flush with the back, a pan head 0.4 below
M2_CB_BRIDGE_LAYERS = 2
SCREW_L = 12.0                            # v3: M2 x 12, through the grip and the T cover into the tub (v2: M2 x 8)
SCREW_TIP = 0.8                           # the tapered point: not thread
SCREW_BOSS_D = 5.0
SCREW_INSET = 3.4                         # screw axis from both outer faces at a corner (head counterbore keeps 1.3 of wall)
THREAD_MIN = 3.0                          # thread in the pilot (asprinted's limit in the 4.26 / 3.68)
THREAD_TARGET = 3.6                       # the 4.26's relief value: a clearance bore below the pilot keeps it near this
FACE_WALL_MIN = 0.8                       # plastic left in front of a screw tip


def _screws():
    """Screw axes (board frame), grip and T cover to tub, all in the hump: the T cover's two corners, just inside the hump's
    end walls, and SCREW_X_MID between them (v4: three, the cranks gone so the chin was free; round 7: the middle one,
    between SW8's and SW3's tabs: their slits end 4.72 apart there since v6 round 4's 0.8 openings, so the 5.0 boss
    reaches 0.14 under each opening's outer edge, behind the skin, where the tab never goes). Every tub boss stays outside
    the pocket's outline (the panel goes in from the back past them). The board's H3 / H4 screws (v6) are the other two
    at the chin. The far end's two (v4) are shape.far_screws (they stand on the spine's walls, which shape.band_x places)."""
    xa = OUT_X0 + END_WALL_T + 0.25 + CB_BOSS_D / 2
    xb = OUT_X1 - END_WALL_T - 0.25 - CB_BOSS_D / 2
    return [(xa, SCREW_Y)] + [(x, SCREW_Y) for x in SCREW_X_MID] + [(xb, SCREW_Y)]


# ---- v2 (2026-12-10): the Oasis back (Ian: thin the regions that are only screen, a spine over the board, a hump at the
# grip, the buttons and the USB port as simple openings in the slopes). Four large parts: the tub (front, face down), the
# midplate, the BACK SHELL (the thin zones' plates, the spine's and the hump's walls and the coves between them, printed
# inner face down so every outside surface prints as a top surface) and the T COVER (the spine's and the hump's flat
# roof, printed outside face down like the old lid: the board posts, screws, gate cap and the latch arms that hook it to
# the back shell's walls). The board frame is unchanged; Z_BACK / LID_FLOOR_IN are now the T cover's faces.
SEAM_DEPTH = round((Z_FRONT - 1.5) / LAYER) * LAYER       # the tub's walls, from the face, in whole layers
Z_SEAM = round(Z_FRONT - SEAM_DEPTH, 4)                    # 1.5 (5.76), 1.45 (7.5): tub / back shell; the shell's bed
THIN_T = {'576': 2.0, '750': 2.4}[SIZE]                    # the thin zones' plate: Orca's skins and infill make a sandwich
Z_THIN = Z_SEAM - THIN_T                                    # the thin zones' back face
WALL_T = 2.2                                                # the spine's side walls and the hump's inner walls
BAND_IN = (-2.85, 63.28)                                    # the spine's walls' inner faces (v4's, shape.band_x)
END_WALL_T = math.ceil((max(POCKET[0] - OUT_X0, OUT_X1 - POCKET[1]) + 0.15 + 0.3 + 1.2) * 10 - 1e-6) / 10
# the hump's end walls: they carry the groove for the tub's tongue, so they reach 1.2 (three lines) past the groove's
# mouth (its clr 0.15 + mouth 0.3 off the tub's side wall's inner face): 3.6 left the 7.5 a 0.09 sliver at the seam that
# Orca could not lay, and the wall over it started 17.8 mm over air (support_read). 4.5 (5.76), 4.9 (7.5)
CHIN_WALL_T = 1.2                                           # the hump's chin wall, outside the tub's inner chin wall
INNER_CHIN_T = 1.2                                          # the tub's chin wall behind the seam (the webs' root, to WEB_Z0)
HUMP_Y = 9.0                                                # the hump's inner walls' outer face (0.5 off the gate bulkhead)
R_COVE = 3.0                                                # the coves from the thin zones up the walls
R_THIN_EDGE = {'576': 1.6, '750': 2.0}[SIZE]                # v3: the thin zones' outside edge, a top surface in the shell's print
T_CORNER = dict(inside=4.0, hump=0.0, spine_end=0.0)        # v3: the T region's plan corners: the spine into the hump R4;
                                                            # square where it meets the device's edge (a cove must end
                                                            # square on the outside face, not run tangent into it)
HUMP_RISE = 4.0                                             # v3: the grip stands this far behind the spine (Ian: a hump you
Z_HUMP = round(Z_BACK - HUMP_RISE, 4)                       # can hold anywhere along it, not only beside the thin zones)
GRIP = dict(r_top=3.6, chamfer=0.3)                         # its top edge round, and a bed chamfer
COVER_CHAMFER = 0.8                                         # the T cover's edge, 45 degrees at its bed
COVER_CLR = 0.15                                            # the T cover's skirt inside the walls
SKIRT = dict(t=0.8, h=1.0)                                  # the T cover's locating skirt
SEAM_TONGUE = dict(t=0.93, h=0.8, clr=0.15, mouth=0.3)      # the 4.26's tongue, shortened for the 2.0 plate over it
# round 5 (Ian 2026-12-12, "improve its snap fit to the intermediate plate"): crush ribs on the tongue's outer face, `proud`
# past the groove's outer side (into the back shell's wall, outboard of the groove), len along the wall, every `pitch`,
# their tip end chamfered `lead` (the groove's mouth guides them in). None within j1_keep of the USB port's middle or
# end_keep of a run's end. The tub only: the back shell is unchanged
SEAM_RIB = dict(proud=0.12, len=3.0, pitch={'576': 13.75, '750': 14.0}[SIZE], lead=0.15, j1_keep=9.0, end_keep=4.0,
                min_ribs={'576': 21, '750': 23}[SIZE])       # round 6's counts (checks.seam_press)
# round 7's verifier: the corner trim below left the 5.76's runs 0.2 (top) and 1.6 (sides) short of round 6's ribs at
# pitch 14.0, 17 for 21; at 13.75 they are 9 + 8 + 2 + 2 again. The 7.5 keeps its 23 at 14.0
# round 7 (Ian 2026-12-13: "The corners of the midframe that snap to the front plate are too thin/small and don't print
# right"): the tongue and its groove stop short of the device's corners (joint._corner_trim): the groove's mouth keeps
# SEAM_EDGE_WALL of the back shell to the outline (the 5.76's straight top wall keeps 0.82), and each run stops
# SEAM_CORNER_KEEP short of the groove that comes into the corner along the other wall (round 6 left 0.16 between them)
SEAM_EDGE_WALL = 0.8
SEAM_CORNER_KEEP = 1.25
LATCH_Z_SHIFT = -0.7                                        # the T cover's arms catch 0.7 nearer the back than the old lid's
CAP = dict(nub_w=2.2, nub_h=1.1, stem_w=2.6, stem_h=2.4, collar_w=4.0, collar_h=3.0, collar_t=0.8, head_w=6.0, head_h=3.0,
           clr=0.25, collar_clr=0.15)
RUNWAY = dict(w=12.4, len=28.0, r=4.5, lip=1.0)             # v3: the plug's runway, a rounded slot with round lips: it
                                                            # v6: as wide as the port's opening (v3-v5: 12.9), and 2 mm
                                                            # longer (v3-v5: 26): the T cover now frames the port, so a plug
                                                            # slides out 10.8 before its shell clears the cover's band and
                                                            # can lift away; at 26 only a 16.75 overmold could
USB_PORT = dict(r=1.2, cover_r=1.5)                         # v3: the port's mouth in the wall and the cover's notch, rounded
LEAD_TIP = 2.35                                             # the 4.26's rule: J5's and J6's leads trimmed to stand 0.75 proud
SCREW_Y = -3.0                                              # the grip's screws, in the hump between its chin and inner walls
SCREW_X_MID = (30.0,)                                       # v4: three more between the corner pair; round 7 (Ian
#   2026-12-13: "remove the screw posts next to the ones added for the board's mounting holes, they're redundant now. Keep
#   the one in the middle and the ends so that 5 m5x12 screws are needed instead of 7"): the middle one only. The H3 / H4
#   board screws (v6) stand where those two did their work: 2 corners + the middle + H3 + H4 = five M2 x 12
CB_BOSS_D = 6.2
SCREWS = _screws()

# ---- the board's location ----------------------------------------------------------------------------
# v1-v5: the bottom edge was held to the tub by two pins hanging from the tub at H3 and H4 (d1.90 in the 2.2 holes:
# +-0.15), the midplate's pins went through H1, H2 and H6, the lid's posts carried the board's back, and H5's post had the
# 4.26's locating pin (d1.9).
# v6 (Ian 2026-12-12: "if there aren't already screws positioned for the board's two mounting holes beside the 4-buttons
# at the bottom, I'd say take advantage of them so that positioning can become consistent"): an M2 x 12 at H3 and at H4,
# from the grip's back (the grip screws' counterbore: a socket head flush) through the grip and the T cover, forming its
# thread in the cover's H3 / H4 post (BOARD_SCREW thread: a clearance relief above it, as the 4.26's), its shank through
# the board's hole (M2 2.0 in 2.2: +-0.10, the 4.26's REACH_SCREW) and its tip in a locating bore in the tub's boss. The
# tub here is only 3.4 deep in front of the board (an M2 would form 1.8 of thread in it: v1's reason for the pins), so
# the cover's 5.4 post takes the thread. The board, the cover and the tub all sit on the same two screws at its bottom
# edge, and H5's pin grows to d2.0 (+-0.10), so the board sits within about 0.1 of the cover at every side switch
# (checks.board_screws, checks.side_keys).
PIN = dict(d=1.90, tip=-1.00, tip_r=0.30)            # the 4.26's 'pole' pins: d1.90 in the 2.2 holes (now the midplate's)
TUB_PIN_HOLES = ()                                    # v6: none (v1-v5: H3, H4)
BOARD_SCREW_HOLES = ('H3', 'H4')
BOARD_SCREW = dict(L=12.0, thread=3.6, locate_d=2.2, locate_end_wall=0.8, slack=0.10)
TUB_PIN_BOSS_D = 4.4                                  # the tub's H3 / H4 bosses (v6: the screws' locating bores)
MID_PIN_HOLES = ('H1', 'H2', 'H6')
LID_POST_D = {'H1': 4.4, 'H2': 4.4, 'H3': 4.4, 'H4': 4.4, 'H5': 4.3, 'H6': 5.0}
LID_POST_BORE = (3.0, -1.40)              # clearance bore for a pin's tip in a lid post, and its floor
# round 9 (Ian 2026-12-14: the side buttons "can also get stuck with force, and it seems like pressing either end shifts
# positioning of the board enough to cause problems for the other side"): v6's d2.0 pin left the board 0.1 to slide either
# way. Now a d1.9 core with three crush ribs rib_w wide out to rib_d, past the board's hole_d: the ribs hold the board,
# the core never does. The T cover carries the side keys too, so the pin holds the board to them directly
H5_PIN = dict(d=1.9, rib_d=2.35, rib_w=0.6, ribs=(90, 210, 330), hole_d=2.2, top=PCB_REAR + 1.19, cone=0.4, tip_d=1.2)

# ---- tub / lid joint: the 4.26's tongue, groove and latch arms ------------------------------------------
JOINT = dict(t=0.93, h=1.4, clr=0.15, lead=0.2, mouth=0.3, lip=0.85, min_run=4.0)
SNAP = dict(w=4.5, gap=0.1, barb=0.55, t_root=0.85, t_tip=0.6, catch=1.5, flat=0.2, lead_deg=35.0,
            pocket=0.6, notch=0.85)
SNAP_INNER_CHAMFER = (0.4, 0.4)
SNAP_PITCH = 16.0                         # v4 (Ian: "more secure joints for snapping"): the T cover's latch arms about this
                                          # far apart (v3: 24), every free stretch of the back shell's walls
LATCH_PLAY = 0.15                         # v4: the arms' pockets this much wider than the arm each side (v3: 0.3), so
                                          # the cover acts with the shell's walls in bending (rigidity.far_end_lift)

# ---- USB-C: a tunnel from the case's +X face to J1 (no extension cable) ------------------------------------
# J1 (USB4085 on Rev 1.0, USB4105 on Rev 1.02) is 34-55 mm in from the +X face. A tunnel the size of a typical
# overmold (the 4.26's divot, 11.5 x 6.16 R1.5, +0.55 a side) runs from the face to 0.30 in front of J1's mouth; its
# floor is the lid's floor, its walls stand on the lid, the midplate is its roof. A plug goes in straight.
J1_MOUTH_X = 61.195
J1_Y, J1_Z = 41.30, -1.955               # Rev 1.0; Rev 1.02 is 0.14 nearer the board
USB_TUNNEL = dict(w=12.6, h=7.0, r=2.0, z0=LID_FLOOR_IN, wall=1.2, end_gap=0.30, lead=0.8)   # v1's (lid.usb_tunnel)
USB_PLUG = dict(w=8.25, h=2.40, len=6.5, over_w=11.5, over_h=6.16, over_r=1.5, over_len=18.0)
# v6 (Ian 2026-12-12: "wrap the usb port in a way that's a bit more purposeful than just leaving a wide hole. I'd rather
# the port itself were surrounded professionally across its entire opening, even with some imprecision"). v3-v5 cut the
# +X wall's full height, the T cover's edge back to J1's mouth (so a plug could lift out after 7 mm) and showed the board.
# Now the T cover's edge runs on over the port, and a port box hangs from it inside the wall: two fins and a BEZEL in
# front of J1's mouth, a stadium hole in it the plug's shell's size (both boards' J1 heights, the board's slack on its
# screws and H5's pin, USB_FIT_MIN a flat), so only J1's opening shows. The overmold rides between the fins and stops on
# the bezel, the 4.26's divot floor's numbers: its inside gap in front of the mouth, t thick, so a plug seats about 0.17
# short of full depth (the 4.26's). The opening through the wall and the runway are the port box's width (typical cables,
# the 4.26's USB_RECESS rule: a larger overmold stops at the case face); the opening's top corners are rounded by fillets
# on the cover. A plug slides out along the runway until its shell clears the wall, then lifts.
USB_BEZEL = dict(gap=0.115, t=0.5, inside_w=12.4, fin_t=0.8, fin_clr=0.15, bottom=1.8, corner_r=1.5)
USB_FIT_MIN = 0.10                       # the plug's shell to the bezel's hole, each flat, both boards (the 4.26's)
# The hole's top in print (its +z flat, toward the board: the T cover prints from its outer face) is the bezel's first
# layer over the hole, one bead over 6.8 mm of air (OrcaSlicer: an overhang wall, 0.40 x 0.20 flow, 0.069 mm2). Free of
# any layer below, that bead is round, about 0.30 across, so it hangs about 0.10 below a laid layer's bottom, and it
# sags (v6 verifier, R1). That flat clears the plug by USB_FIT_MIN + USB_ROOF_ALLOW (0.10 for the round, 0.10 for sag)
USB_ROOF_ALLOW = 0.20
# Every edge of the hole is drawn this much past its limit: the slicer lays the hole's edges on CAD to about +-0.002
# (slice.py, v6 verifier B3), so an edge drawn exactly at USB_FIT_MIN read 0.098 to 0.102 as laid (the y edges; the z
# edges round outward onto the layer grid anyway)
USB_EDGE_MARGIN = 0.02
# The T cover's home as printed (slice.py's as_printed cover_home_dz; the 4.26's LID_HOME_DZ): the 7.5's back shell walls
# stand 6.95 from their bed (its seam is 0.05 off the cover's layer grid) and print 7.0, so its cover sits 0.05 behind
# CAD. The USB bezel's hole is drawn for the cover there: drawn for CAD, the Rev 1.02 plug cleared its top flat by 0.08
COVER_HOME_DZ = {'576': 0.0, '750': -0.05}[SIZE]
J1_REV102_DZ = 0.14                      # Rev 1.02's USB4105 opening sits this much nearer the board (+z)
J1_SEAT_DZ = 0.085                       # KiCad seats parts this far behind where a real board's rear face rests

# ---- side keys (v6): tabs of the T cover, printed in place (sidekeys.py) --------------------------------------------
# SW1 / SW4 / SW10 (power) on the board's +X edge, SW5 / SW7 on its -X edge, their plungers along X at z -2.71.
# Ian 2026-12-12: "reactive more to force on the edge of the device with a hint of vertical force, more diagonal if
# anything, rather than forced horizontal where the fingers can't really press it ... a living spring printed in place".
# Each key is the spine's edge over w: a tab of the T cover between two slits, turning about a flexure inboard of its
# switch; a rod under it, inside the wall, rests its nose on the plunger. A press on the edge (down or diagonally in)
# turns the tab, so the nose swings in: the flexure is the spring, the switch's own spring helps it back.
#   w            the key along the spine (its tab, its flank and its flexure: the flexure is the key's full width, so its
#                two layers are the back's own outer face and nothing shows but the slits)
#   flex_t, L    two layers on the bed (0.4) over 5.0: the nose's arm is only 3.7 (the plunger sits 3.7 under the cover's
#                bed face), so a three-layer flexure made a 2.4 N / 3.4 N (down / diagonal) key that strained 1.2 % at a
#                click, and its rest load on an overlapping plunger passed the limit unless it stood 0.15-0.2 off
#                (checks.side_keys' model, run on both). Two layers: about 1.6 / 2.3 N, 0.9 %
#   rod          rod_t across X, rod_w along Y, rod_wall_clr off the wall's inner face (0.4: at the most raised rest, the
#                stiffest switch and the worst print, the foot swings 0.38 out on SW10; at 0.3 it touched the wall,
#                checks.side_keys' sweep); its foot at rod_foot
#   nose         nose_w along Y, a flat nose_flat tall at the plunger's middle height, 45-degree flanks (an overhang the
#                cover's print lays; the lead-in that lets it ride over the plunger as the cover goes on)
#   flank        the key's face on the spine's side, from the cover's edge down to flank_bottom, in a notch in the
#                back shell's wall whose floor is the cove's top line (floor): the gap between them shows (it reads as the
#                key's travel, like a trigger's) and is never closed in use
#   ledge        the case stop: a block on the back shell's wall under the rod's foot (ledge_gap under it, ledge_w wide,
#                reaching to ledge_clr off the plunger's tip): a hard press anywhere on the key ends on it and the
#                switch's own stop, so the two-layer flexure stays under 2.2 % (10 N at the hinge or the edge)
# Heights on the parts' layer grids: flank_bottom and rod_foot whole layers from the cover's bed (Z_BACK), floor and the
# ledge's top whole layers from the back shell's (Z_SEAM).
SIDE_KEYS = {'SW1': +1, 'SW4': +1, 'SW10': +1, 'SW5': -1, 'SW7': -1}
# ledge_gap: per size, on whole layers (the foot is on the cover's grid, the ledge's top on the back shell's: 0.6 / 0.8 on
# the 5.76, whose seam shares the cover's grid; 0.55 / 0.75 on the 7.5, its seam 0.05 off it). v6's first 0.65 / 0.75 sat
# off the grid and would have printed 0.6 / 0.8, where SW5 and SW7 left the switch 0.337 of travel (worst print) against
# 0.34: the noses are retuned for the gaps that print (checks.side_keys' model, both boards)
SIDE_KEY = dict(w={'*': 6.5, 'SW10': 5.5}, slit=0.5, flex_t=0.4, flex_L=5.0, rod_t=1.0, rod_w=4.0, rod_wall_clr=0.4,
                nose_w=3.4, nose_flat=0.6, flank_bottom=-4.7, floor=-3.5, rod_foot=-1.3,
                ledge_gap={'576': {'*': 0.6, 'SW1': 0.8, 'SW10': 0.8, 'SW5': 0.8, 'SW7': 0.8}, '750': {'*': 0.75}}[SIZE], ledge_w=3.0, ledge_clr=0.35)
# Rev 1.03 moved two side switches and Rev 1.04 keeps them (the 4.26's params.SIDE_REV103): how much further out of its
# own edge each plunger sits there than in the Rev 1.0 copy these cases are built from, mm.
SIDE_REV103 = {'SW1': 0.045, 'SW10': -0.2175}
# The power key's nose is drawn for Rev 1.03 / 1.04 (the 4.26's SIDE_NUB_REV103): with its plunger 0.2175 further in
# there, no single nose met the travel budget on both boards with a two-layer flexure (checks.side_keys' model: on both
# boards a key whose case stop leaves the switch its travel strains past 2.2 % under a hard press). On a Rev 1.0 board
# it rests on its plunger, about 0.6 N, short of the click, its edge about 0.7 proud. Its key is narrower (5.5), as the
# 4.26's power pad: harder to hit by accident.
SIDE_NOSE_REV103 = ('SW10',)
# The nose's face against the plunger's tip at rest, on the board the key is drawn for (< 0: into it; the flexure gives,
# the key stands a little raised): v5's grazing rule for the front keys, here a touch in, so the plunger is always met.
# SW1 grazes (0.0; +0.02 on the 5.76, whose 0.8 ledge strained 2.23 % on a Rev 1.03 board at 0.0): Rev 1.03 puts its
# plunger 0.045 further out, and 0.05 in left it 0.40 N on a Rev 1.03 board (0.38). The 5.76's 0.6 ledges want 0.06 in
# (0.05 left SW5 / SW7 0.337 of travel)
SIDE_G0 = {'576': {'SW1': 0.02, 'SW4': -0.06, 'SW10': -0.05, 'SW5': -0.06, 'SW7': -0.06},
           '750': {'SW1': 0.0, 'SW4': -0.05, 'SW10': -0.05, 'SW5': -0.05, 'SW7': -0.05}}[SIZE]
# Round 8: the switch Ian's boards carry is the TS365ZJ (the board's BOM, JLC C557598), not the MJTP1117 the board model
# carries: its plunger stands KEY_NUB_Y['M'] - KEY_NUB_Y['T'] = 0.28 further out (+-0.2), and it takes 2.45 N (1.96-2.94)
# to click. v6 and v7 drew and checked the side keys on the MJTP1117 alone. The -X rods had 0.48 from the model's tip to
# their inner face (the spine's wall is 0.43 nearer the board on that side; the +X keys had 0.91), which the TS365ZJ's
# longest plunger takes whole: on Ian's prints SW5 / SW7 could not go down, the rod sitting on the plunger (his look,
# 2026-12-14). So the -X keys are the +X ones mirrored (SW4's nose, SIDE_G0 above) with:
#   SIDE_ROD_OUT  the rod this much further outboard, the nose longer by it (the flexure stays where it was, so the force
#                 at the edge is as before), in a pocket SIDE_POCKET into the back shell's wall (1.2 of it left)
#   ledge_gap     0.8 on the 5.76 (SIDE_KEY, was 0.6): the foot, further from the hinge, moves further per degree
# The 45-degree flank of the nose is what slides the rod outboard over the plunger as the cover goes on.
SIDE_ROD_OUT = {'SW5': 0.6, 'SW7': 0.6}
# the pocket's depth per key. The +X rods do not move, but their pockets give them the way out they lack: on the TS365ZJ
# at its longest the plunger pushes a rod 0.54 outward, and the wall stood 0.4 behind it (round 8's sweep: SW1 / SW4
# 0.19 into the shell, the switch taking the rest)
SIDE_POCKET = {'SW1': 0.6, 'SW4': 0.6, 'SW10': 0.6, 'SW5': 1.0, 'SW7': 1.0}
# the TS365ZJ's plunger past the board model's tip: (short, nominal, long)
SIDE_TS365_PROUD = tuple(round(KEY_NUB_Y['M'] - KEY_NUB_Y['T'] + t, 2) for t in (-0.2, 0.0, 0.2))
# every key, the model's plunger tip to the rod's inner face, at least: the longest TS365ZJ (0.48), the board's slack
# (SIDE_SLACK, 0.15 at most) and the print (0.10). Round 7's -X keys had 0.48 (checks.side_keys)
SIDE_ROD_ROOM = 0.75
# The board against the T cover at each switch: v6's H3 / H4 screws and H5's d2.0 pin hold it to +-0.10 (SW10 stands
# 17.5 past H5, so the board's turn on the screws adds 0.05 there); the cover's own print SIDE_PRINT.
SIDE_SLACK = {'SW1': 0.10, 'SW4': 0.10, 'SW10': 0.15, 'SW5': 0.10, 'SW7': 0.10}
SIDE_PRINT = 0.10
ROD_KEY = dict(w=2.6, h=2.4, z=PLUNGER_Z, cap_w=6.0, cap_h=3.0, collar=0.8, clr=0.25, travel_clr=0.15)   # v1's (joint.openings)
RESET = dict(ref='SW11', d=1.3, z=PLUNGER_Z)        # paperclip guide from the +X face to SW11

# ---- battery: Ian's 503035 (hardware/board/battery-connected-mm.stl), in the board's notch as on the 4.26 ---------
BATT = dict(x=(1.11, 38.31), y=(82.0, 113.1), z=(MID_REAR - 5.18, MID_REAR))
# v4 (Ian 2026-12-11: "remove the springs and slots for the battery ... I want the option of using a thicker battery as
# long as it fits with the case shut"): no bay on the midplate and no ribs on the T cover; the cell's front lies on the
# midplate's back, held by foam or tape. checks.battery_room reports the largest box that fits with the case shut.
BATT_CLR = 0.3                            # the room's clearance to every part round it

# ---- branding (v4, Ian 2026-12-11: "add branding similar to the 4.26"/3.68" design, and do the same thing with
# mutli-filament printing setups"): the 4.26's back marks (its LOGO_BACK_WORDMARK and LOGO_BACK: logo.py), engraved
# into the T cover's spine as the brand's lockup (the wordmark, then the icon on its right, seen from behind), along the
# spine's centre line. Two layers deep, so each inlay body (the second colour) is two whole layers.
LOGO_WORDMARK = dict(svg='hardware/logo/silkscreen-logo.svg', part='wordmark', width=40.0, depth=0.4, axes='spine',
                     min_feature=0.24, bold=0.055, weight=0.12)
LOGO_ICON = dict(svg='hardware/logo/silkscreen-icon.svg', painter=True, width=24.0, depth=0.4, axes='spine',
                 min_feature=0.36, bold=0.10, min_stroke=0.7)
LOGO_GAP = 7.0                            # between the wordmark's end and the icon
LOGO_SHIFT = (0.0, 0.0)                   # the lockup's centre off the spine's centre (x, y)

# ---- midplate -------------------------------------------------------------------------------------------------
MID_EDGE_CLR = 0.20                       # to the pocket, per side
MID_Y0 = G + 0.20                         # backs the glass to 0.2 inside its FPC edge: the flex goes straight down past it
SPRING = dict(L=22.0, w=3.0, t=0.4, ridge_h=0.75, ridge_w=(2.4, 1.2), window_clr=0.5)
# The board's seat, in whole layers (a height on a layer's mid-plane flips between slices): every lid post 0.1 under the
# board's rear face, the tub's H3/H4 bosses at least 0.1 over its front face, so the board floats 0.2 there and the
# springs push it back onto the lid's posts. As built its rear face is at BOARD_DZ, and every spring's ridge lands at
# SPRING_TOP: the board's front face there, or a lid post's top at the same height.
BOARD_DZ = -0.10
SPRING_TOP = PCB_FRONT + BOARD_DZ
SPRING_POST_D = 5.0

# ---- report ---------------------------------------------------------------------------------------------------
def summary():
    return dict(size=SIZE, panel=PANEL['name'], X0B=round(X0B, 3), Y0B=round(Y0B, 3), LIP=LIP, Z_FRONT=round(Z_FRONT, 3),
                thickness=round(Z_FRONT - Z_BACK, 3), outline_board=[round(v, 3) for v in (OUT_X0, OUT_X1, OUT_Y0, OUT_Y1)],
                outline_plate=[round(OUT_X0 + X0B, 3), round(OUT_X1 + X0B, 3), round(OUT_Y0 + Y0B, 3), round(OUT_Y1 + Y0B, 3)],
                size_mm=[round(OUT_X1 - OUT_X0, 2), round(OUT_Y1 - OUT_Y0, 2), round(Z_FRONT - Z_BACK, 2)],
                glass=[round(v, 3) for v in GLASS], window=[round(v, 3) for v in WINDOW], pocket=[round(v, 3) for v in POCKET],
                key_free=round(KEY_FREE, 3), key_hinge=round(KEY_HINGE, 3), bot_in=round(BOT_IN, 3), top_in=round(TOP_IN, 3),
                screws=[[round(a, 2), round(b, 2)] for a, b in SCREWS], far_y=FAR_Y, far_grow=FAR_GROW)


if __name__ == '__main__':
    import json
    print(json.dumps(summary(), indent=1))
