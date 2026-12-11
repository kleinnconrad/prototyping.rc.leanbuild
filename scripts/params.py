"""All dimensions of the front bulkhead, wishbones and steering knuckle in one place (mm).

Coordinates: X right, Y forward, Z up. Origin = diff centre in X/Y, z = 0 is the underside of the chassis plate.
"""
import math

# ---------------------------------------------------------------- plates (carbon)
T_PLATE = 4.0                          # chassis plate
T_BRACE = 3.0                          # top brace
Z_AX = 38.0                            # diff / pinion axis height (close to the wheel axle: straight driveshafts)

# ---------------------------------------------------------------- diff + pinion
# Measured values from github.com/kleinnconrad/prototyping.rc.speedrun, bulkhead_lower_parameters.json and
# running_gear_parameters.json (caliper measurements of the Carten T410R 1:10 diff by Conrad; "no." = his
# measurement sheet). Conrad: scale them by 1.25 for the 1:8-class diff of this car. Estimate until the real
# diff is measured - bearings do not scale, so the bearing sizes below are envelopes, not catalogue sizes.
DIFF_SCALE = 1.25
_k = DIFF_SCALE
DIFF_BRG = (8.0, 16.0, 5.0)            # diff bearings: ARRMA ARA610037 = 688 (8 x 16 x 5), as in the exploded view of
                                       # the Limitless roller (Conrad: 688 everywhere; the spool runs on the same)
DIFF_OVER_BRG = 30.0 * _k              # diff with both bearings (no. 28: 30.0)
DIFF_LIP_X = 15.35 * _k                # inner face of the lips that hold the bearings (no. 14: 30.7 apart)
DIFF_LIP_D = 15.0                      # opening of the lips: they hold the outer rings of the 688s by 0.5 mm; the
                                       # outdrives pass through (spool: the head of the front outdrive, 14.3 mm)
DIFF_CASE_R = 12.5 * _k                # diff case (cavity r 13.5 after the test print)
RING_OD = 31.93 * _k                   # 42T ring gear (no. 27: 31.93)
DIFF_RING_T, DIFF_PINION_T = 42, 15    # teeth: ARRMA ring gear 42T (ARA311017) and input gear 15T (ARA311016)
RING_X = (5.0 * _k, 9.4 * _k)          # tooth tips / back face from the diff centre (photo)
PINION_OD = 14.1 * _k                  # (no. 29: 14.1)
PINION_POCKET_R = 8.25 * _k            # pocket for the pinion (test print)
PINION_Y = (-18.65 * _k, -10.5 * _k)   # pinion gear, between the inner bearing seat and the ring gear
PIN_BRG = (5.0 * _k, 10.0 * _k, 4.0 * _k)        # 2 pinion bearings d x D x B (manual: 5 x 10 x 4)
PIN_SEAT_Y = -18.65 * _k               # inner end of the pinion bearing seat (derived)
PIN_RIB = (0.9 * _k, 9.4 * _k)         # rib between the two pinion bearings: thickness, opening (test print)
PIN_END_Y = -27.9 * _k                 # end of the pinion housing (photo)
CUP_D, CUP_L = 10.0 * _k, 7.5 * _k     # joint cups: outer diameter, length
CVD_IN_X = DIFF_LIP_X + CUP_L * 0.75   # inner joint centre of the front CVD / rear dogbone, in the outdrive cup of
                                       # the diff (placeholder until the donor diff is measured)

# ---------------------------------------------------------------- donor: shocks (16 mm bore)
# The roller has two shock sets (Limitless V2 parts list on hobbydex.com, ARRMA exploded view ARA7116V2, "Shocks"):
#   front ARA330627: 77 mm, body 16 x 36 (ARA330595), shaft 4 x 43 (ARA330596), springs 35 mm (ARA330631)
#   rear  ARA330628: 87 mm, body 16 x 41 (ARA330597), shaft 4 x 48 (ARA330598), springs 40 mm (ARA330599)
DONOR_SHOCK_L = 77.0                   # front shock, eye to eye, fully extended
DONOR_SHOCK_L_R = 87.0                 # rear shock
DONOR_SHOCK_BODY_L = (36.0, 41.0)      # aluminium body, front / rear
DROOP_LIMIT = 15.0                     # droop of the wheel, limited inside the shock (spacer on the shaft)
DONOR_SHOCK_BODY_R, DONOR_SHOCK_SPRING_R = 9.5, 11.0

# ---------------------------------------------------------------- donor: car and wheels (ARRMA Limitless V2 data sheet)
CAR_WIDTH = 310.0                      # over the front tyres
WHEELBASE = 406.0
# Wheels (Conrad): wheels mounted like ARRMA's - on the ARRMA hexes of the roller, nothing prolonged. What a wheel
# must have to fit this car: 17 mm hex, tyre about 100 x 42 (the Limitless tyre: dBoots Hoons 42/100), its hub seat
# about 15 mm inside the outer face of the tyre (RIM_HUB below, as on the wheels of the roller: ARRMA's photo of
# the roller from above shows arms and hub carriers ending at the inner edge of the tyres), rim at least 70 mm inside.
# The HRC60806B37 foam wheels (100 x 42, rim 75 outside) do NOT fit: their hub seat is at the outer face, so on the
# ARRMA hexes they sit 12 mm further in (car 286 mm wide, front tyres in the shocks at full lock).
TYRE = (100.0, 42.0)                   # diameter, width
RIM_OD = 75.0                          # outside of the rim barrel: the smallest rim the car is drawn for (the HRC rim;
RIM_WALL = 2.5                         # ... with this wall it is 70 mm inside). The Limitless rim is 83 mm outside
RIDE_H = 10.0                          # Conrad: ground clearance under the chassis plate at the front axle
RIDE_H_R = 15.0                        # Conrad: ... at the rear axle. The plate is flat, so the car rakes nose down
DONOR_HUB_BRG = (8.0, 16.0, 5.0)       # wheel bearings: 688 (8 x 16 x 5), a standard size; ARRMA ARA610037. Their
                                       # bore is the diameter of the stub axle (ARRMA lists the CVD axle ARAC3980 as
                                       # 8 x 33.5 mm): the axle turns with the inner rings
BRG_LIP = (1.0, 1.0)                   # Conrad: two bearings in one bore are divided by a lip, 1 mm wide and 1 mm
                                       # high. It touches the outer rings only (outer ring of a 688: 14.2 mm inside)

# ---------------------------------------------------------------- donor: ARRMA driveline
# Conrad: CVDs, centre driveshafts, spool, cup joints and hex hubs come from the Limitless roller. Part numbers:
# exploded view ARA7116V2 of the roller; names and published sizes: Horizon Hobby product pages. Values marked
# (photo) are measured in the product photos, scaled by a published size of the same part: about +-1 mm, to be
# checked on the roller.
HUB_BRG_IN = (15.0, 21.0, 4.0)         # ARA610038 15 x 21 x 4 (6702-2RS): inner wheel bearing, on the cup of the axle
HUB_BRG_OUT = DONOR_HUB_BRG            # ARA610037 8 x 16 x 5 (688-2RS): outer wheel bearing, on the 8 mm stub
# Axles with joint cup (photo, scaled to the published length). u = distance from the outer end of the 8 mm stub
# toward the joint: length, end of the 8 mm stub, bearing seat (start, end = flange), end of the flange and its
# diameter, diameter of the cup, centre of the joint, cross hole for the hex pin
AXLE_F = dict(L=33.5, stub=20.9, seat=(25.3, 29.3), flange=(31.7, 17.5), cup_d=15.4, joint=26.0, pin=9.5)
                                       # front: CVD axle ARAC3980 (AR310451); the CVD pin crosses the cup at the joint
AXLE_R = dict(L=39.0, stub=22.3, seat=(23.7, 30.2), flange=(34.3, 16.9), cup_d=15.0, joint=34.5, pin=9.9)
                                       # rear: wheel axle ARAC9420 (AR310488), slotted cup for the dogbone ball
HEX_AF = 17.0                          # wheel hexes, 17 mm, pinned to the axle (pin 2.5 x 16.8, ARAC8005, held by a set
                                       # screw); the wheel nut (ARAC9763) screws onto their outer thread
HEX_F = (14.6, 6.5, 0.0)               # front ARA311035: overall length, length of the flats (photo), collar inboard
HEX_R = (16.5, 6.5, 1.9)               # rear AR310484 = ARAC9416: 16.5 mm long; the 1.9 mm more is a collar (photo)
HEX_THREAD_D = 12.0                    # outer thread of the hexes (photo)
CVD_L = 94.0                           # front CVD ARAC3983 (AR310455), between the joint centres: ARRMA's 124 mm CVD
                                       # set (ARAC3984) = 4 (inner ball) + 94 + 26 (joint -> end of the axle)
CVD_SHAFT_D, CVD_BALL_D = 5.0, 9.0     # shaft, inner ball with its cross pin (photo)
BONE_R = (91.0, 5.8, 8.5)              # rear dogbone ARAC4031 (AR310456): length, shaft, balls (photo)
BONE_C = (116.0, 5.6, 9.0)             # centre dogbones ARAC4032 (AR310472), two
                                       # The dogbone lengths are taken as overall lengths (ball end to ball end): the
                                       # joint centres are one ball diameter less apart. To be checked on the roller.
# Cup joints (ARRMA, photos): every ball (CVD inner end, dogbones) carries a cross pin square to its shaft; the
# cups have a bore with a round bottom for the ball and two opposite slots, open at the end, for the pin. The
# pin and the slots are drawn upright (the pose of the model: the slots turn with the cup in the car).
BONE_PIN = (2.5, 12.0)                 # cross pin of the balls: diameter, length (photo; it stays inside the cup)
CUP_SLOT = 3.0                         # width of the slots in the cups
CUP_PLAY = 0.4                         # bore of a cup = ball + this
CUP_PLUNGE = 2.0                       # the slots run this much deeper than the pin: the ball can slide in its cup
OUTDRIVE_TURN = CUP_D + 1.5            # diff outdrives ARAC4011: square head (CUP_D across the flats, placeholder size
                                       # of the diff) with turned corners; it turns inside the lip opening DIFF_LIP_D
# Outer CVD joint (ARAC3990): the pin crosses the cup of the axle and a barrel; the barrel turns in the bore of the
# slotted head of the CVD shaft. The barrel lies along the kingpin: the axle steers about it.
CVD_PIN = (2.5, 14.8)                  # pin 2.5 x 14.8 (published); under the inner wheel bearing, which keeps it in
CVD_BARREL = (6.0, 8.5)                # barrel: diameter, length (photo)
CVD_HEAD_D = 10.6                      # head of the CVD shaft: a ball, flat at the ends of the barrel (photo)
CVD_CUP_BORE = 11.0                    # bore of the cup of the CVD axle, round bottom around the joint (u = 20.5)

# ---------------------------------------------------------------- diff housing (rectangular frame, open top + bottom)
CAV_X = DIFF_OVER_BRG / 2 - DIFF_BRG[2]          # half width of the cavity = inner faces of the bearings
CAV_Y = math.ceil(RING_OD / 2 + 2.0)   # half length of the cavity: ring gear + 2
WALL_X, WALL_Y = 10.0, 8.0             # walls: thick enough for M3 heat-set inserts (hole 4.0 + 2 mm each side)
OUT_X, OUT_Y = CAV_X + WALL_X, CAV_Y + WALL_Y
SCREW_D = 3.3                          # clearance for M3
INSERT_D, INSERT_L = 4.0, 7.0          # hole for an M3 heat-set insert in PA12
BASE_SCREWS = [(CAV_X + WALL_X / 2, CAV_Y + WALL_Y / 2)]     # mirrored: M3 countersunk from below, one per corner
CAP_X = 7.0                            # the bearing caps sit in pockets of the side walls: 7 mm of the 10 mm wall.
                                       # The outer 3 mm stay; a U-slot in them lets the outdrive pass.
CAP_SCREWS = [(CAV_X + CAP_X / 2, math.ceil(DIFF_BRG[1] + SCREW_D + 5.0) / 2)]   # mirrored: M3 beside each bearing,
CAP_Y = CAP_SCREWS[0][1] + 5.0         # from the top through brace and cap. Half width of the bearing caps.
NOSE_X = PIN_BRG[1] / 2 + 5.0          # pinion block on the rear wall
NOSE_Y, NOSE_Z = (PIN_END_Y, -CAV_Y - 2.0), (Z_AX - NOSE_X, Z_AX + NOSE_X)

# ---------------------------------------------------------------- ears (wishbone mounts)
STEP = 8.0                             # stabilising rectangle at the foot of each ear
HINGE_X = OUT_X + STEP + 6.5           # hinge pins: clear of the stabilising rectangles
EAR_X = HINGE_X + 7.5                  # outer edge of the ears
PIN_D = 4.0                            # hinge pins: 4 mm steel pins (4 mm silver steel), 4 mm thick over the length
PIN_L = 2 * OUT_Y                      # between the outer faces of the two ears (60 mm), with an M3 end on each side
PIN_THREAD = 3.0                       # (turned down and threaded). The 4 -> 3 step sits at the outer face of the ear.
# Hex nuts (Conrad: they hold the hinge pins in place): an M3 locknut on each end of every hinge pin tightens against
# the 4 -> 3 step, so the pin cannot slide out. The 4 mm part is as long as the ears are wide (tolerance +0.1 / 0):
# the nuts touch the ear faces but do not squeeze the ears onto the wishbone. On the shock side the end of the
# upper pin of a housing is longer: it carries the upper end of the shock in front of its nut.
PIN_NUT = (5.5, 4.0)                   # M3 nylon insert hex locknut (DIN 985): across the flats, height
PIN_END = PIN_NUT[1] + 1.5             # M3 end of a pin beyond the ear face: the nut, and 1.5 mm beyond the nylon insert

# ---------------------------------------------------------------- wheel position (from track width and tyre size)
WHEEL_X = CAR_WIDTH / 2 - TYRE[1] / 2      # wheel centre plane            133.5
WHEEL_IN_X = CAR_WIDTH / 2 - TYRE[1]       # inner face of the tyre        112
AXLE_Z = TYRE[0] / 2 - RIDE_H              # wheel axle above plate underside 40
AXLE_Z_R = TYRE[0] / 2 - RIDE_H_R          # rear axle: 5 mm lower against the plate (same tyres) 35
RAKE = math.degrees(math.atan2(RIDE_H_R - RIDE_H, WHEELBASE))      # nose down, deg            0.71
                                       # (the 0.71 deg are ignored where heights are measured square to the plate)

# Limitless layout (Conrad): the tyres stay where they are (CAR_WIDTH); the ARRMA CVD sets the kingpin: its outer
# joint lies on the kingpin axis, CVD_L from the joint in the outdrive cup of the diff. The knuckle sits inside
# the rim. The ARRMA axle and hex then set where the wheel sits on the hex: HUB_X, the outer end of the hex flats.
KP_X = CVD_IN_X + math.sqrt(CVD_L ** 2 - (AXLE_Z - Z_AX) ** 2)    # kingpin axis = outer CVD joint       120.2
AXLE_END_F = KP_X + AXLE_F["joint"]    # outer end of the front axle stub
HUB_X = AXLE_END_F - (AXLE_F["pin"] - HEX_F[1] / 2)               # outer end of the hex flats = hub seat   139.9
AXLE_END_R = HUB_X + AXLE_R["pin"] - HEX_R[1] / 2                 # rear: the same wheel on the same hub plane
RJ_X = AXLE_END_R - AXLE_R["joint"]    # rear: centre of the dogbone joint in the axle                112.1
HEX_IN_F = AXLE_END_F - (AXLE_F["pin"] + HEX_F[1] / 2 + HEX_F[2])  # inboard face of the front hex: the outer wheel
HEX_IN_R = AXLE_END_R - (AXLE_R["pin"] + HEX_R[1] / 2 + HEX_R[2])  # bearing sits against it; ... of the rear hex
RIM_HUB = CAR_WIDTH / 2 - HUB_X        # what the wheel must have: its hub seat this far inside the outer face of the
                                       # tyre, for the car to be CAR_WIDTH wide                              15.05
RIM_ID = RIM_OD - 2 * RIM_WALL         # inside of the rim barrel: the knuckle has to fit in it               70
RIM_CLEAR = 1.5                        # ... with this much room
KN_FIT = RIM_ID / 2 - RIM_CLEAR        # radius around the axle that the knuckle may fill inside the rim   33.5

# ---------------------------------------------------------------- steering knuckle: ARRMA-style pivot ball upright
# A vertical plate inside the rim. The two pivot balls are screwed horizontally into the wishbone tips and
# sit in sockets of the plate; a retainer cap with two screws closes each socket from the wheel side.
BALL_D = 14.0                          # pivot ball ARRMA ARA330657 "Pivot Ball - Fine Thread M6x14x37mm" (Limitless V2
                                       # parts list, hobbydex.com): 14 mm ball, M6 fine thread, 37 mm overall
BALL_NECK_D, BALL_THREAD_D, BALL_THREAD_L = 6.0, 6.0, 16.0     # neck, M6 thread into the wishbone; the split of the
                                       # 37 mm between thread and neck is assumed (drawn: 35 mm) - measure it
KN_IN, KN_OUT = 6.5, 5.5               # plate thickness inboard / outboard of the ball centres
KN_CAP_T = 4.0                         # retainer caps
KN_CAP_WIN = (3.0, 1.0)                # opening in the middle of each cap (Conrad: the pivot ball screw is visible):
                                       # half size of the square, triangle in each of its corners. The ball is 14 mm,
                                       # so the cap still holds it all round the opening
KN_Y = 11.75                           # half width of the plate (the cap screws keep 2.25 mm of wall to its sides)
KN_BARREL = HUB_BRG_OUT[1] / 2 + 2.25  # half height of the block around the outer wheel bearing (2.25 mm around it)
KN_BLOCK = (HUB_BRG_IN[1] / 2 + 3.0, HUB_BRG_IN[1] / 2 + 3.0 - KN_BARREL)   # block around the inner wheel bearing
                                       # in the plate: half size (3 mm around the bore) and corner cuts, so that it just
                                       # holds the block of the outer bearing; the rod end of the steering link
                                       # passes 1.5 mm above its corner
KN_CAP = 10.5                          # half size of the square caps: the cap screws just fit beside the ball
KN_CAP_CUT = 1.5                       # ... their four corners cut off, to stay inside the rim
KN_CAP_SCREW = 7.5                     # the two M3 cap screws sit diagonally at (+-7.5, +-7.5) from the ball centre.
                                       # Button heads (5.7 mm), not countersunk: a sunk head needs a cap of 11 mm
KN_BALL = 21.75                        # ball centres from the axle, along the kingpin: as far out as the rim of the
                                       # HRC wheel allows (plate and caps inside KN_FIT), the caps 1 mm from the
                                       # block of the outer bearing. It was 23 for the 76 mm rim
KN_END = 9.75                          # plate beyond the ball centres, top and bottom
# wheel bearings in the knuckle (and in the rear hub carrier), set by the ARRMA axle: the 6702 sits on the cup
# against the flange, the 688 on the stub against the hex. Each is pressed in against a lip 1 mm high (BRG_LIP)
KN_BRG_IN = (AXLE_END_F - AXLE_F["seat"][1], AXLE_END_F - AXLE_F["seat"][1] + HUB_BRG_IN[2])    # x: inner bearing
KN_BRG_OUT = (HEX_IN_F - HUB_BRG_OUT[2], HEX_IN_F)                # x: outer bearing
BRG_PROUD = 0.5                        # the outer bearing stands this far out of its block: the hex clears the block

STEER_ARM = (-17.25, 8.0)              # steering arm: y of the tie rod ball (behind the axle), section size. Close to
                                       # the axle: at full lock the rim swings in behind the knuckle and the tie rod
                                       # passes it with about 1.4 mm; the rod end clears the plate by 0.75 mm
STEER_LOCK = 30.0                      # steering angle the parts must clear, both ways (deg)
KN_NOSE = 5.5                          # half width of the plate's inboard face: the plate is wedge-shaped in plan
KN_FLANK = 4.0                         # ... and reaches its full width this far outboard of the inboard face
SLOT_STEER = 37.0                      # the bores for the studs of the pivot balls widen sideways by this angle,
                                       # both ways: a little more than the steering lock (deg)
GROOVE_FLARE = 20.0                    # ... and up and down by this angle, for the suspension travel (deg)
SLOT_PLAY = 0.7                        # clearance around the neck of the pivot ball

# hinge pins at the heights of the ball centres (level wishbones): the knuckle inside the rim sets them
_cc = math.cos(math.radians(15.0))     # = cos(CASTER), the balls lie on the tilted kingpin
Z_LO = AXLE_Z - KN_BALL * _cc          # lower hinge pin                                                17.8
Z_UP = AXLE_Z + KN_BALL * _cc          # upper hinge pin = upper shock mount                            62.2

# ---------------------------------------------------------------- wishbones
ARM_T = 8.0                            # plate thickness of the wishbones
BOSS_R = 5.5
ARM_Y = CAV_Y                          # half width of the wishbones at the hinge (they fill the gap between the ears)
TIP_GAP = 11.5                         # ball centre -> tip face of the wishbone (neck and collar of the pivot ball)
ARM_L = KP_X - TIP_GAP - HINGE_X       # hinge pin -> tip face; the same for both wishbones
TIP_Y, TIP_Z, TIP_L = 7.0, 6.0, BALL_THREAD_L + 2.0      # block for the M6 thread: half width (4 mm around the thread; it was 8), half height, length
TIP_CUT = 3.0                          # its four long edges cut off (a triangle each): with the smaller rim of the HRC
                                       # wheels the rod end of the steering link passes close under the upper tip
ARM_UP_RECT = 16.0                     # length of the rectangular part of the upper wishbone
ARM_LO_RECT = 51.0                     # ... of the lower wishbone: it carries the shock lug; beyond it the wishbone
                                       # narrows to the tip, out of the way of the rim at full lock

# ---------------------------------------------------------------- shocks: on the front face, on ball heads
LUG_W = 6.0                            # half width of the seat of the shock lug
SHOCK_RUN = 47.0                       # hinge pin -> lower shock mount. It was 45 with the hinge pins 44.4 mm apart;
                                       # with the smaller knuckle they are 42 mm apart, and 47 keeps the shock as
                                       # long as before (the tyre must still clear the shock at full lock: checked)
SHOCK_L_RIDE = math.hypot(SHOCK_RUN, Z_UP - Z_LO)   # length of the shock at ride height                 63.2
                                       # (the builds print the shortest and longest length it needs - to be checked
                                       # on the donor shock)
SHOCK_Y = OUT_Y + DONOR_SHOCK_SPRING_R + 3.0     # shock plane: the spring 3 mm in front of the ear faces (the shock
                                       # body starts 8 mm from the upper pin: it clears the nut of that pin)
# Ball ends of the shocks (Conrad): the ARRMA shocks have a composite ball with a 3 mm bore pressed into the eye of
# the cap and of the rod end (ARAC3029; ARRMA mounts them on a 3 x 21.5 mm shock pin, ARAC8908). Upper end: the
# ball sits on the M3 end of the upper hinge pin, on a sleeve from the nut of the pin, held by washer and locknut.
# Lower end: an M3 screw through the ball and a sleeve into the insert of the lug. Sizes from the photos (assumed).
SHOCK_BALL = (6.8, 5.0, 3.0)           # ball: diameter, width over its two flats, bore
SHOCK_EYE = (11.5, 4.5)                # eye of the shock end around the ball: outer diameter, thickness (the ball stands
                                       # proud of it, so sleeve and washer bear on the ball only)
SHOCK_SLEEVE = 6.0                     # sleeves under the balls: outer diameter (M3 spacer)
LUG_Y = SHOCK_Y - SHOCK_BALL[1] / 2 - 2.0       # front face of the shock lug: the sleeve under the lower ball is 2 mm
Z_TOP = max(Z_UP + 7.0, 2 * Z_AX - T_PLATE - 3.0 + 2.0)    # top of housing and ears = underside of the top brace:
                                       # above the upper ears, and 2 mm above the tips of the largest pinion (they
                                       # stay 3 mm above the plate, so they reach 2 Z_AX - T_PLATE - 3 = 69)

# suspension travel of the wheel, from ride height (checked by the build together with full steering lock)
TRAVEL_BUMP = RIDE_H                   # compression: until the chassis plate touches the ground
_v = Z_UP - Z_LO                       # droop: until the shock is fully extended
TRAVEL_DROOP = min(DROOP_LIMIT, (KP_X - HINGE_X) * (DONOR_SHOCK_L ** 2 - SHOCK_RUN ** 2 - _v ** 2) / (2 * _v * SHOCK_RUN))

# caster: the kingpin axis leans back at the top. The hinge pins stay level; the pivot ball of the lower wishbone
# sits in front of the axle, the one of the upper wishbone behind it. The axis passes through the axle centre.
CASTER = 15.0                          # Conrad (deg); also in _cc above
BALL_Y_LO = (AXLE_Z - Z_LO) * math.tan(math.radians(CASTER))       # lower pivot ball, y
BALL_Y_UP = -(Z_UP - AXLE_Z) * math.tan(math.radians(CASTER))      # upper pivot ball, y
CAP_SCREW_L = 40.0                     # M3 screws through top brace and bearing cap into the insert below the cap

# ---------------------------------------------------------------- rear section
# The rear section is the front one turned by 180 deg: the same diff housing, bearing caps, top brace and hinge
# pins, pinion toward the centre of the car, shocks on the rear face. Same track width and wheels as at the front
# (the Limitless runs the same 100 x 43 tyre on all four corners). The rear wheels do not steer: the hub carrier
# hangs on two more hinge pins instead of pivot balls. It is a slim upright: the rear wishbones narrow to a tip
# like the front ones, and the carrier holds each tip between two pin eyes.
HC_Y = 20.0                            # hub carrier: half its width over the two posts. The outer hinge pins are 4 mm
                                       # over these 40 mm, with M3 ends and locknuts like the pins of the housing
HC_T = 8.0                             # ... its posts: webs 8 x 8. The tip of a wishbone sits between the posts:
                                       # 24 mm, enough for the 6702 (21 mm) to be pressed in between them
HC_EAR = 6.5                           # ... its pin eyes reach this far around the hinge pin (4.5 mm of material)
HC_WALL = (3.0, 2.5)                   # ... its bearing barrel (an octagon): around the 6702; around the bore of its nose
REAR_TOE = 2.5                         # Conrad: toe-in of the rear wheels (deg). The axle bore of the hub carrier is
                                       # set at this angle, about the vertical through the dogbone joint (RJ_X); camber 0
HC_BRG_IN = (AXLE_END_R - AXLE_R["seat"][1], AXLE_END_R - AXLE_R["seat"][1] + HUB_BRG_IN[2])     # x: inner bearing
HC_BRG_OUT = (HEX_IN_R - HUB_BRG_OUT[2], HEX_IN_R)                # x: outer bearing
HC_TYRE = 4.0                          # the pin eyes of the carrier keep this distance to the tyre, where the toed-in
                                       # wheel comes closest: that sets the outer hinge pins (their nuts are slimmer
                                       # than the eyes and stay further from the tyre)
RP_X = WHEEL_IN_X - HC_Y * math.sin(math.radians(REAR_TOE)) - HC_TYRE - HC_EAR
REAR_ARM_L = RP_X - HINGE_X            # rear wishbones, hinge pin -> hinge pin                    63.38
REAR_TIP_Y = HC_Y - HC_T - 0.2         # ... half width of their tip (0.2 mm play to the pin eyes)
REAR_TIP_L = HC_EAR + 4.5              # ... the tip is straight this far from the outer pin: the wishbone clears the
                                       # pin eyes over the whole travel. From there it widens like the front
                                       # wishbones, to the same rectangles (ARM_LO_RECT, ARM_UP_RECT)
REAR_TRAVEL_DROOP = TRAVEL_DROOP * REAR_ARM_L / (KP_X - HINGE_X)     # same shock, shorter arm
REAR_TRAVEL_BUMP = RIDE_H_R            # compression: until the chassis plate touches the ground at the rear axle
# The rear axle sits AXLE_Z_R above the plate: the hub carrier holds its bearings 5 mm lower than the knuckle,
# housing, hinge pins and wishbones stay the parts of the front; at ride height the wishbones are level.

# ---------------------------------------------------------------- steering (front section)
# Conrad: servo on the right side; steering with steering posts, bell cranks and a steering bridge; Ackermann.
# The layout follows the steering of his other car (github.com/kleinnconrad/prototyping.rc.speedrun,
# cad/generic_parts/steering and running_gear_parameters.json), adjusted to the principles of this build:
#   two steering posts stand on the chassis plate behind the front diff housing, one M3 screw from below each;
#   a bell crank turns on each post in two bearings, pressed in from both faces against a lip. It is a straight
#     lever with two equal arms and its three holes in line: no front and rear, the same part on both sides;
#   the steering bridge, a bar with a tower at each end, joins the rear arms (a parallelogram: both bell cranks
#     turn by the same angle). Each tower turns on a brass sleeve between two washers, as in the other car;
#   the ball for the servo link sits in the middle of the rear face of the bridge, on a boss with two triangles;
#   the servo lies across the car behind the bridge, right of the centre, output shaft forward, horn pointing up;
#   no servo saver.
# As in the other car (Conrad): the posts are tall and the bridge passes ABOVE the centre driveshaft.
# Different from the other car: rectangles and triangles instead of round outlines; two servo mount blocks
# screwed to the chassis plate instead of the floating mount with a top plate.
# The y values are in front bulkhead coordinates.
# Servo (Conrad): Savox SB-2292SG, standard size, aluminium case, 25T spline. Manufacturer: 40.3 x 20.2 x 38.7 mm
# (savox-servo.com). Dealers: bottom -> underside of the ears 25.9, top -> underside of the ears 11.7, 54 mm over
# the ears. Measured in the manufacturer's photos (to be checked on the servo): hole pattern 48 x 10 mm, open
# slots 4.6 mm wide, ears 2 mm thick, shaft 10 mm from the case end, boss 14.2 x 1.1 mm around the shaft.
SERVO_L, SERVO_W, SERVO_H = 40.3, 20.2, 37.6           # case: across the car, height, along the car (output face ->
                                       # bottom = 11.7 + 25.9; the 38.7 includes the boss around the shaft)
SERVO_EAR = (6.85, 2.0, 11.7)          # ears: length beyond the case, thickness, output face -> underside of the ears
                                       # (the face that lies on the mounts)
SERVO_HOLE = (3.85, 5.0)               # mounting holes: distance from the case end, +- from the middle of the height
SERVO_SHAFT = 10.0                     # output shaft: distance from the outer end of the case
SERVO_BOSS = (14.2, 1.1)               # boss around the shaft: diameter, height
SERVO_SPLINE = (5.9, 4.1)              # 25T spline: diameter, height above the boss
# Servo horn: Savox SH-82, single aluminium clamp horn for the 25T spline (two clamp screws beside the spline, the
# same horn as the double-arm one shown with the servo). Holes 23 / 26 / 29 / 32 / 35 / 38 mm from the shaft.
# The servo link is level, so the hole used sets the height of the servo: lift = 34.4 mm - hole distance. Conrad:
# the servo is at least 2 mm above the chassis plate (SERVO_MIN_LIFT) -> the 32 mm hole, the servo 2.4 mm above
# the plate. Each hole further in lifts the servo by 3 mm. Thickness of arm and hub: assumed, to be measured;
# they only move the servo along the car.
SERVO_HORN_HOLES = (23.0, 26.0, 29.0, 32.0, 35.0, 38.0)
SERVO_HORN = (32.0, 3.0, 5.6)          # hole used: shaft -> ball; thickness of the arm; gap case -> arm (boss 1.1,
                                       # 0.5 play, the hub stands 4 mm behind the arm)
SERVO_HORN_HUB = (9.6, 42.0, 18.0, 7.5)                # horn outline: radius of the hub, shaft -> tip, width at the
                                       # hub, width at the tip
SERVO_MIN_LIFT = 2.0                   # Conrad: the servo does not touch the chassis plate (vibrations)
# steering links and servo link (Conrad): a turnbuckle with a rod end at each end; the rod ends snap onto ball
# screws. Standard RC parts: M3 turnbuckle (right / left thread), rod end for 5.8 mm balls, ball screw M3 with a
# 5.8 mm ball. The rod end dimensions are typical values, to be matched to the parts bought.
TIE_BALL_D = 5.8                       # ball of the ball screws
TIE_BALL_H = 4.5                       # ball centre above / in front of the face the ball screw is screwed to
BELL_BALL_H = 6.5                      # ... on the bell cranks: 2 mm more (a spacer under the ball screw), so that the
                                       # rod end clears the edge of the rectangular bell crank at full droop
TIE_ROD_D = 3.0                        # turnbuckle M3
TIE_END_R = 4.75                       # rod end: radius of its head around the ball
ROD_END = (6.0, 6.0, 19.0, 12.0)       # rod end: thickness of the head, diameter of its shank, ball centre -> open end,
                                       # depth of its thread. Conrad: the links keep their length, the rod ends take a
                                       # bigger share of it (19 instead of 14 mm), for more room to adjust: with at
                                       # least 5 mm of thread engaged a steering link can be set +-7 mm (it was +-3 mm)
# heights, from the centre driveshaft upward
CENTRE_SHAFT_R = 3.75                  # centre driveshaft (envelope, as drawn in centre.dogbones)
BELL_ARM = 19.5                        # both arms: post -> ball of the tie rod (forward), post -> bridge (rearward).
                                       # Short enough that the bell cranks clear the motor can by 3 mm
BELL_BRG = DONOR_HUB_BRG               # bearings of the bell cranks: the same 688 as in the knuckles (one size for
                                       # the whole front section), one from below and one from above
BELL_H = 2 * BELL_BRG[2] + BRG_LIP[0]  # height of the bell cranks: two bearings and the lip between them
BELL_W = BELL_BRG[1] / 2 + 3.5         # half width of the bell cranks: a plain rectangle (Conrad), 3.5 mm around the bearings
BELL_END = 5.0                         # the rectangle reaches this far beyond the two outer holes
# joints of the bridge on the bell cranks (Conrad): flanged guide sleeves that stand 0.5 mm proud, a standard part.
# Sintered bronze flanged bush 3 x 6 x 9 x 4 (ISO 2795 type, e.g. Maedler 62350100, Oilite FFM0306-04): one from
# below and one from above, end to end. Together they are 0.5 mm longer than the bridge is thick, so the screw
# clamps the two bushes to the bell crank and the bridge turns freely between their flanges.
BRIDGE_BUSH = (3.0, 6.0, 9.0, 1.5, 4.0)                # bore, outer diameter, flange diameter, flange thickness, length
BRIDGE_PLAY = 0.5                      # how far the two bushes stand proud of the bridge together
BRIDGE_BAR = (6.0, 2 * (BRIDGE_BUSH[4] - BRIDGE_BUSH[3]) - BRIDGE_PLAY)    # bar of the bridge: width along the car, height
BRIDGE_TOWER = 6.0                     # half size of the square towers
BRIDGE_BOSS = (8.0, 5.0)               # boss for the ball of the servo link: width, depth behind the bar
BRIDGE_TRI = 3.5                       # stabilising triangles beside the boss
LINK_Z = Z_AX + CENTRE_SHAFT_R + TIE_END_R + 2.0      # ball of the servo link behind the middle of the bridge: its
                                       # ball cup passes 2 mm above the centre driveshaft
BRIDGE_Z = LINK_Z - BRIDGE_BAR[1] / 2  # underside of the bridge: 4.5 mm above the centre driveshaft
SERVO_LIFT = LINK_Z - SERVO_HORN[0] - SERVO_W / 2 - T_PLATE      # the servo hangs on its mounts this far above the
                                       # chassis plate: its horn ball is as high as the ball on the bridge (level link)
BELL_Z = BRIDGE_Z - BRIDGE_BUSH[3] - BRIDGE_PLAY / 2 - BELL_H       # underside of the bell cranks (the lower flange
                                       # lies on them)
TIE_Z = BELL_Z + BELL_H + BELL_BALL_H  # plane of the steering links: horizontal at ride height, as the wishbones
# ball stud on the steering arm of the knuckle, on top of the arm: at the height of the tie rods. In the
# coordinates of the upright knuckle (it is tilted about the axle by the caster afterwards): x, y, z
_c = math.radians(CASTER)
STEER_BALL_X = -1.75                   # the ball sits this far inboard of the kingpin. At full lock the long rod end
                                       # at the knuckle passes between the inner edge of the rim (HRC: 70 mm inside)
                                       # and the tip of the upper wishbone: 1.5 mm to each with this value
STEER_BALL = (KP_X + STEER_BALL_X, STEER_ARM[0],
              AXLE_Z + (TIE_Z - AXLE_Z - STEER_ARM[0] * math.sin(_c)) / math.cos(_c))
STEER_ARM_Z = STEER_BALL[2] - TIE_BALL_H - STEER_ARM[1] / 2          # middle of the steering arm, upright knuckle
TIE_OUT = (STEER_BALL[0], STEER_BALL[1] * math.cos(_c) - (STEER_BALL[2] - AXLE_Z) * math.sin(_c), TIE_Z)   # in the car
# bell cranks. The ball for the tie rod sits where a wishbone of the same length as the real ones would have its
# hinge: KP_X - HINGE_X inboard of the outer ball. The tie rod then moves exactly like the wishbones and the wheel
# does not steer when the suspension moves (no bump steer).
POST_X = TIE_OUT[0] - (KP_X - HINGE_X) # steering posts, x
TIE_RUN = 21.0                         # the tie rods run this far forward from the bell cranks to the steering arms:
                                       # about 101 % Ackermann at small angles, 118 % at full lock. Less brings the bell
                                       # cranks closer to the ears of the housing (4.8 mm at full lock)
POST_Y = TIE_OUT[1] - TIE_RUN - BELL_ARM          # steering posts, y
POST_W = 7.5                           # half size of the square posts
POST_PROUD = 0.2                       # the pin of a post ends this far above the upper bearing: what is clamped on top
                                       # of the posts rests on the pins, the bearings keep this much axial play
POST_BRIDGE = (6.0, 3.0, 6.0)          # post bridge (Conrad): a carbon strip across the tops of the two posts. Half
                                       # width, thickness, how far it reaches beyond the posts
SERVO_LINK = 48.0                      # servo link, ball centre to ball centre (Conrad: not longer): 10 mm of turnbuckle
                                       # stay between the rod ends, its hex and 2 mm of thread on each side
STEER_BELL = 21.5                      # the bell cranks turn this far, both ways (deg): 30.1 deg at the inner wheel
                                       # (the short steering arm turns the wheel more). The servo needs a different
                                       # angle for each side (inclined servo link): end points in the transmitter
SERVO_MOUNT = (2 * (SERVO_HOLE[0] - 0.25), 16.0)      # servo mount blocks: width (across the car; centred on the
                                       # mounting holes, 0.25 mm beside the end of the servo case, so that both
                                       # mounts are the same part), depth (behind the ear)

RHO = {"carbon": 1.55, "pa12": 1.01, "alu": 2.81}     # alu: 7075

# ================================================================ centre section: spool housing + motor mount
# Own origin: spool centre in X/Y, z = 0 = underside of the chassis plate. The spool axis runs along Y at the
# driveline height Z_AX, in line with the pinions of the front and rear diff.
# Conrad: the spool is turned end for end in the car (SPOOL_FLIP): its long outdrive points forward, the spur gear
# sits at the rear bearing, the rear wall carries the motor and the motor's shaft points forward. Longer motors fit
# that way: behind the spool housing there is room up to the rear diff housing.
# The section below is given in SPOOL coordinates, +y = the end of the spool with the spur gear and the motor plate
# (the front of the car when SPOOL_FLIP is False). centre.py builds the section that way and mirrors it into the
# car (SF = -1: y -> -y); the motor stays on the left.
SPOOL_FLIP = True
SF = -1 if SPOOL_FLIP else 1           # where the spur side of the spool points in the car: +1 front, -1 rear
# Spool: ARRMA spool set ARA311070 (exploded view): the long rear outdrive ARA311069 is the shaft. From the rear
# it carries a bearing (ARA610037 = 688), a spacer 8 x 12 x 9 (ARA714000), the spur gear, a spacer 8 x 12 x 2,
# the second bearing and the short front outdrive ARA311068; gear and front outdrive are fixed with M4 screw pins
# (ARA727415). Conrad: 34 teeth -> ARRMA spool gear ARA310944, 34T Mod 1, 8 mm bore (the roller has the 39T
# ARA310951 with the same bore). Lengths and diameters: photo of ARA311070 (scaled by the 41 mm gear, the 16 mm
# bearing and the 8 mm journal), +-1 mm.
# Along the spool, s = 0 in the middle between the two bearings, + = the spur side: (s0, s1, diameter)
SPOOL_BRG = 15.8                       # inner faces of the two bearings at +-SPOOL_BRG (9 + 20.6 + 2 mm between them)
SPOOL = [(-73.8, -52.8, 13.0),         # rear cup
         (-52.8, -24.8, 7.0),          # shaft
         (-24.8, -20.8, 9.7),          # collar against the rear bearing
         (-20.8, 20.8, 8.0),           # journal through the bearings
         (-15.8, -6.8, 12.0),          # spacer 9 mm
         (-6.8, 7.8, 16.0),            # hub of the spur gear (with its screw pin)
         (13.8, 15.8, 12.0),           # spacer 2 mm
         (20.8, 25.2, 10.3),           # front outdrive: collar against the bearing,
         (25.2, 34.2, 14.3),           # its head (screw pin),
         (34.2, 53.2, 13.0)]           # its cup
SPOOL_JOINT_S = (-66.8, 46.2)          # dogbone joints in the two cups: 7 mm inside the cup ends (spool coordinates)
SPOOL_JOINT = tuple(sorted(SF * j for j in SPOOL_JOINT_S))   # ... in the car: (rear, front)
SPUR_T, SPUR_MOD, SPUR_W = 34, 1.0, 6.0
SPUR_R = SPUR_T * SPUR_MOD / 2                   # pitch radius 17
SPUR_Y = (SPOOL_BRG - 2.0 - SPUR_W, SPOOL_BRG - 2.0)    # the gear, 2 mm inside the bearing on its side (2 mm spacer)
# Motor (Conrad): Hobbywing EzRun 4278SD G2R 2250 kV (combo HW38010607) = 42 mm diameter, 78 mm long, 5 mm shaft
# (hobbywing.com). Assumed as usual for this size: threads M3 and M4 on 25 mm, bearing boss up to 13 mm. The
# mount uses the M3 threads, one above and one below the shaft: with M4 only 1.8 mm of plate would stay between
# the sunk screw heads and the shaft slot.
MOTOR_D, MOTOR_L, MOTOR_SHAFT_D = 42.0, 78.0, 5.0
MOTOR_BOLT_PITCH = 25.4               # Hobbywing 4278SD G2R: 4 x M3 and 4 x M4 on a 25.4 mm bolt circle (manual, via
                                       # hobbydex.com); the mount uses two M3, one above and one below the shaft
MOTOR_BOLT_D = 3.4
MOTOR_HEAD_D, MOTOR_HEAD_SINK = 6.0, 3.5   # the heads of the motor screws are sunk into the motor plate
MOTOR_BOSS_D = 13.0                    # slot for the shaft and the bearing boss of the motor
# The motor slides as far as the housing allows, for as many gearing options as possible:
#   closest to the spool: 3 mm of wall stay between the shaft slot and the pocket of the bearing cap
#   farthest out:         the tips of the pinion stay 3 mm above the chassis plate
PINION_T = (math.ceil(2 * (CAP_Y + 3.0 + MOTOR_BOSS_D / 2 - SPUR_R) / SPUR_MOD),
            math.floor(2 * (Z_AX - T_PLATE - 3.0) / SPUR_MOD - 2))
PINION_NOM = 34                        # 1 : 1 with the spur gear
CUP_CLEAR = 1.5                        # gap between the motor can and the outdrive cup of the spool


def min_pinion(can_d):
    """smallest pinion a motor of this diameter can run: its can has to clear the outdrive cup of the spool"""
    cd = can_d / 2 + SPOOL[-1][2] / 2 + CUP_CLEAR
    return max(PINION_T[0], math.ceil(2 * (cd - SPUR_R) / SPUR_MOD))


MOTOR_X = (-(SPUR_R + PINION_T[1] * SPUR_MOD / 2), -(SPUR_R + PINION_T[0] * SPUR_MOD / 2))   # motor axis range

MID_CAV_X = max(math.ceil(SPUR_R + SPUR_MOD + 2.0), CAP_Y + 4.0)   # half width of the cavity: room for the spur
                                       # gear, and 4 mm of wall beside the pockets of the bearing caps
MID_WALL_X = 8.0                       # side wall (it carries no bearing)
# Conrad: the spool housing is CNC milled from 6061, so it is milling-friendly: rounded inside corners instead of
# the stabilising triangles. Vertical corners and the corners at the feet of the motor plate: the radius of a
# 6 mm end mill; the floors of the cap pockets: a 1 mm corner radius of the tool (the shared bearing cap has
# chamfers that clear both, bulkhead.CAP_CUT).
MILL_R, MILL_FLOOR_R = 3.0, 1.0
MID_OUT_X = MID_CAV_X + MID_WALL_X
MOTOR_PLATE_X = MOTOR_X[0] - MOTOR_D / 2 - 9.5   # outer end of the motor plate = spur-side wall continued sideways
FOOT = (8.0, 16.0, 10.0)               # stabilising rectangles at the foot of the motor plate: width, depth, height
_w = SPOOL_BRG + WALL_X / 2            # middle of the front and rear wall of the spool housing
MID_BASE_SCREWS = [(MID_CAV_X + MID_WALL_X / 2, _w), (MID_CAV_X + MID_WALL_X / 2, -_w),
                   (-MID_CAV_X + 6.0, -_w), (-30.0, _w),
                   (MOTOR_PLATE_X + 4.0, SPOOL_BRG + WALL_X + 9.0), (MID_OUT_X - 5.0, SPOOL_BRG + WALL_X + 9.0)]
                                       # M3 countersunk from below (spool coordinates)
MID_BRACE_SCREWS = [(-50.0, _w), (MOTOR_PLATE_X + 4.0, _w)]   # brace -> motor plate (spool coordinates)
car_xy = lambda pts: [(x, SF * y) for x, y in pts]             # noqa: E731  spool coordinates -> car

# ---------------------------------------------------------------- the whole car
# Car coordinates: origin = centre of the spool, y forward. The three modules stand on one chassis plate and
# under one top brace.
# The spool is not symmetric (one long outdrive): it sits off the middle of the wheelbase by half the difference
# of its two joints, so that both centre dogbones have the same length. Turned (SPOOL_FLIP) it sits behind the
# middle.
_d = (SPOOL_JOINT[1] + SPOOL_JOINT[0]) / 2
FRONT_Y, REAR_Y = WHEELBASE / 2 + _d, -WHEELBASE / 2 + _d      # front / rear axle                     213.3 / -192.7
DIFF_IN_Y = PIN_END_Y - 0.5 - CUP_L * 0.75     # joint centre in the input cup of a diff, from the diff centre
BONE_C_JOINTS = FRONT_Y + DIFF_IN_Y - SPOOL_JOINT[1]    # centre dogbones, between the joint centres
MODULE_SPLIT_Y = 125.0                 # centre and rear section meet here (-y; behind the motor); the front section
FRONT_SPLIT_Y = 30.0                   # reaches back to this y. Used only for the checks and renders of one module.
BRACE_WIN = (CAV_X - 2.0, CAV_Y - 4.0) # half size of the opening over each diff
BRACE_X = OUT_X + 3.5                  # half width of the top brace between the modules = over the diff housings
BRACE_RIM = 8.0                        # frame of the top brace around the opening over the spur gear
# chassis plate. Conrad: as wide as the car over the tyres. It is that wide between the wheels; at the axles it is
# narrow, because wheels and lower wishbones move through the plane of the plate.
PLATE_X = EAR_X + 0.25                 # half width at the axles: no wider than the ears
PLATE_MID_X = CAR_WIDTH / 2            # half width between the wheels
# Splitters (Conrad: like the ARRMA Limitless - a flat splitter plate in front of the car, on a mount - but built
# by the principles of this car: rectangles and triangles; the splitter a carbon plate, the mount an aluminium
# plate, both 2D cut). The same two parts at the rear, turned with the rear section. Limitless: 730 mm long on the
# same 406 mm wheelbase (data sheet), splitter ARA320718 about 5 to 6 times as wide as it is deep (exploded view).
TYRE_REACH = 55.9                      # a front tyre reaches this far ahead of the axle at the height of splitter and
                                       # mount (z 0-8), at full lock (31 deg) and full droop; the rear tyres less
SPLIT_Y = math.ceil(TYRE_REACH + 5.0)  # rear edge of the splitter, from the axle: 5 mm in front of the tyre, as the
                                       # wheel arches of the chassis plate (tyre at full lock and full droop + 5)  61
LIMITLESS_L = 730.0                    # overall length of the Limitless V2 roller (retailer data sheet)
SPLIT_FRONT = (LIMITLESS_L - WHEELBASE) / 2     # front edge, from the axle. Conrad: the car as long as the Limitless,
                                       # 730 mm over both splitters                                         162
SPLIT_X = CAR_WIDTH / 2                # as wide as the car over the tyres, like the chassis plate between the wheels
SPLIT_T = T_PLATE                      # 4 mm carbon, the sheet of the chassis plate: in its plane, the floor goes on
SPLIT_CUT = (60.0, 50.0)               # the outer front corners cut off at an angle, as on the Limitless splitter
MOUNT_T = 4.0                          # mount: carbon plate (Conrad: for cost; the sheet of the chassis plate), on top of
                                       # chassis plate and splitter
MOUNT_STEM = (OUT_X, OUT_Y + 1.0)      # its stem on the end of the chassis plate: as wide as the diff housing, from
                                       # 1 mm in front of the housing
MOUNT_BAR = (90.0, 26.0)               # its bar across the splitter: half width, depth
MOUNT_TRI = 15.0                       # stabilising triangles in the two inside corners of the T
MOUNT_NUT = (5.5, 4.0)                 # M3 locknut on top of the mount (carbon takes no thread): across the flats, height
MOUNT_SCREW_L = 12.0                   # M3 x 12 countersunk from below: 4 mm plate + 4 mm mount + the locknut
MOUNT_SCREWS = [(OUT_X / 2, (OUT_Y + 1.0 + SPLIT_Y) / 2),             # through the chassis plate (x2, mirrored)
                (MOUNT_BAR[0] - 15.0, SPLIT_Y + MOUNT_BAR[1] / 2)]    # through the splitter (x2, mirrored)
PLATE_END = SPLIT_Y                    # the chassis plate ends where the splitter begins (it was 40 mm beyond the axles)
PLATE_ARCH_F = 72.0                    # front wheel arches: from the axle back to here (tyre at full lock and full droop + 5)
PLATE_ARCH_CLEAR = PLATE_ARCH_F - TYRE[0] / 2    # what that leaves between a front tyre and the plate, seen from
                                       # above with the wheels straight: 22 mm
_t = math.radians(REAR_TOE)            # rear wheel arches (Conrad: as much clearance as at the front): the same 22 mm
PLATE_ARCH_R = (WHEEL_X + TYRE[1] / 2 - RJ_X) * math.sin(_t) + TYRE[0] / 2 * math.cos(_t) + PLATE_ARCH_CLEAR
                                       # in front of the front edge of the toed-in rear tyre
PLATE_TRI = 26.0                       # stabilising triangle in the inside corner of each wheel arch

# ---------------------------------------------------------------- battery trays
# Conrad: two battery trays like the one of his speedrun car (github.com/kleinnconrad/prototyping.rc.speedrun,
# cad/speedrun_parts/battery_tray: battery_tray_parameters.json, technical drawing RC-SR-BT), one on each side, on
# the outer ends of the chassis plate, toward the rear. Each holds one LiPo Absima GreenHorn V2 3S 5000 mAh 50C
# hardcase (370 g); the battery lies between two end stops and two low side walls, two 20 mm velcro straps run over
# it, down through slots beside it and through channels under the floor (they wrap battery and floor).
BATT = (138.0, 46.0, 35.0, 2.0)        # battery: length (along the car), width, height, radius of the vertical edges
BATT_CLEAR = 0.5                       # gap between battery and walls / end stops, all round
TRAY_FLOOR = 4.0                       # floor on the chassis plate (1.5 above the strap channels)
TRAY_WALL = (2.0, 6.0)                 # side walls: thickness, height above the floor; interrupted at the straps
TRAY_STOP = (7.5, 8.0, 4.0)            # end stops: length along the car, height above the floor, hole centre -> end
                                       # (7.39 on the speedrun tray, where its length followed the holes of that plate)
TRAY_STRAP = (20.0, 24.0, 4.5, 2.5, 80.0, 1.5)   # velcro strap width; slot length and channel width (along the car);
                                       # slot width (across, from 0.5 inside the battery outline); channel depth under
                                       # the floor; distance between the two straps; strap thickness (model)
TRAY_EAR = 1.5                         # floor beyond the slots (the ears at the straps)
TRAY_HOLE = (2.5, 4.5, 10.0)           # blind holes from below for M3 x 8 countersunk screws (through the 4 mm chassis
                                       # plate, 4 mm of thread): diameter, depth, half spacing across the car
TRAY_WIN = (6.0, 4.0, 3.0)             # windows in the floor (mass): to the side walls, to strap channels and end stops,
                                       # corner cut (a triangle: the speedrun tray has radius 3)
TRAY_TRI = 0.5                         # stabilising triangles in the inside corners of the pocket: as big as the room
                                       # the battery has all round, so they never touch it
TRAY_OUT = 1.0                         # the ears stay this far inside the outer edge of the chassis plate
TRAY_FRONT = 2.0                       # ... and the tray this far behind the front wheel arch (Conrad: toward the front)

# ---------------------------------------------------------------- body posts
# Conrad: body posts where the ARRMA Infraction 6S has them, so its wide range of bodies fits (Infraction 6S V2:
# the same 406 mm wheelbase, 310 mm wide, 15 mm ground clearance). ARRMA publishes no dimensions; measured in its
# photos of the bare Infraction chassis (ARA7615V2_A08 from above: scaled by the wheelbase, perspective corrected
# with the 309 mm centre brace ARA320502 - camera about 1.9 m above the car; ARA7615V2_A10 from the side for the
# heights). About +-3 mm. Posts: ARRMA Body Post Set ARAC3476 (the Infraction's own posts and oval platforms; the
# platform clips into a hole of the post and the body rests on it).
POST_F = (75.0, 49.0, 123.0)           # front pair: half spacing, ahead of the front axle, top of the platform above
                                       # the ground (150 mm apart)
POST_R = (60.0, 54.0, 111.5)           # rear pair: half spacing, behind the rear axle, platform above the ground
                                       # (120 mm apart)
POST_D = 7.0                           # stem of the ARRMA post (photo)
POST_PAD = (32.0, 17.0, 2.5)           # oval platform: length (along the car), width, thickness (photo)
POST_TOP = 10.0                        # the post reaches this far above its platform (clip holes)
POST_LUG = (4.0, 14.0)                 # cross lug of the post (diameter, length): it rests on the plate (photo)
POST_BELOW = 12.0                      # the stem reaches this far below the plate: a body clip under the plate holds it
# The posts stand on a 3 mm carbon plate on the top brace at each end (the same part front and rear, holes for both
# pairs): next to the shocks there is no room for a post from the chassis plate. It is held by the two outer
# bearing-cap screws of the housing (3 mm longer), so no screw is added.
BODY_PLATE_T = 3.0
BODY_PLATE_BAR = (82.0, 40.0, 63.0)    # bar in front of the housing: half width, from y, to y (module coordinates)
BODY_PLATE_STRIP = (BRACE_WIN[0], BRACE_X, 6.0)  # two strips back over the cap screws: from x, to x, from y (the
                                       # opening of the brace over the diff stays open)
BODY_PLATE_TRI = 8.0                   # stabilising triangles in the inside corners
CAP_SCREW_L_POST = CAP_SCREW_L + 5.0   # the two cap screws through the body post plate: M3 x 45 (6 mm in the insert)
