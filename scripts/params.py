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
DIFF_BRG = (10.0 * _k, 15.0 * _k, 4.0 * _k)      # diff bearings d x D x B (manual: 10 x 15 x 4)
DIFF_OVER_BRG = 30.0 * _k              # diff with both bearings (no. 28: 30.0)
DIFF_LIP_X = 15.35 * _k                # inner face of the lips that hold the bearings (no. 14: 30.7 apart)
DIFF_LIP_D = 12.28 * _k                # opening of the lips (no. 12); the outdrives pass through
DIFF_CASE_R = 12.5 * _k                # diff case (cavity r 13.5 after the test print)
RING_OD = 31.93 * _k                   # 42T ring gear (no. 27: 31.93)
RING_X = (5.0 * _k, 9.4 * _k)          # tooth tips / back face from the diff centre (photo)
PINION_OD = 14.1 * _k                  # (no. 29: 14.1)
PINION_POCKET_R = 8.25 * _k            # pocket for the pinion (test print)
PINION_Y = (-18.65 * _k, -10.5 * _k)   # pinion gear, between the inner bearing seat and the ring gear
PIN_BRG = (5.0 * _k, 10.0 * _k, 4.0 * _k)        # 2 pinion bearings d x D x B (manual: 5 x 10 x 4)
PIN_SEAT_Y = -18.65 * _k               # inner end of the pinion bearing seat (derived)
PIN_RIB = (0.9 * _k, 9.4 * _k)         # rib between the two pinion bearings: thickness, opening (test print)
PIN_END_Y = -27.9 * _k                 # end of the pinion housing (photo)
CUP_D, CUP_L = 10.0 * _k, 7.5 * _k     # joint cups: outer diameter, length
CVD_BALL_D = 6.0 * _k                  # end balls of the CVD driveshafts
CVD_D = 3.0                            # driveshaft diameter (Conrad: 3 mm, not scaled; the T410R bone is 4 mm)
CVD_IN_X = DIFF_LIP_X + CUP_L * 0.75   # inner CVD joint centre, in the outdrive cup

# ---------------------------------------------------------------- donor: shock (ARRMA ARA330628: 16 mm bore, 87 mm long)
DONOR_SHOCK_L = 87.0                   # eye to eye, fully extended
SHOCK_L_RIDE = 70.0                    # length at ride height. This sets the height of the diff housings (upper hinge
                                       # pin = upper shock mount): 70 mm is as short as the largest pinion of the
                                       # centre section allows the modules to be (see Z_TOP). The shock then needs
                                       # 23 mm of stroke up to full compression - to be checked on the donor shock.
DROOP_LIMIT = 15.0                     # droop of the wheel, limited inside the shock (spacer on the shaft)
DONOR_SHOCK_BODY_R, DONOR_SHOCK_SPRING_R = 9.5, 11.0

# ---------------------------------------------------------------- donor: car and wheels (ARRMA Limitless V2 data sheet)
CAR_WIDTH = 310.0                      # over the front tyres
WHEELBASE = 406.0
DONOR_TYRE = (100.0, 43.0)             # diameter, width
DONOR_RIM_OD = 83.0                    # "inner tyre / outer wheel diameter 3.27 in"
RIM_ID = DONOR_RIM_OD - 7.0            # inside of the rim barrel (assumed 3.5 mm wall)
RIDE_H = 10.0                          # ground clearance under the chassis plate (assumed)
DONOR_HUB_BRG = (8.0, 16.0, 5.0)       # wheel bearings: 688 (8 x 16 x 5), a standard size; ARRMA ARA610037. Their
                                       # bore is the diameter of the stub axle (ARRMA lists the CVD axle ARAC3980 as
                                       # 8 x 33.5 mm): the axle turns with the inner rings
BRG_LIP = (1.0, 1.0)                   # Conrad: two bearings in one bore are divided by a lip, 1 mm wide and 1 mm
                                       # high. It touches the outer rings only (outer ring of a 688: 14.2 mm inside)
DONOR_HEX = (17.0, 13.6)               # hex hub: across flats, width (ARAC9413)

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
PIN_D = 4.0                            # hinge pins: 4 mm, head at the rear, M3 thread on the front end
PIN_HEAD = (7.0, 2.5)                  # head: diameter, height
PIN_THREAD = 3.0
Z_LO = 11.0                            # lower hinge pin (the barrel just clears the chassis plate)

# ---------------------------------------------------------------- wheel position (from track width and tyre size)
WHEEL_X = CAR_WIDTH / 2 - DONOR_TYRE[1] / 2      # wheel centre plane            133.5
WHEEL_IN_X = CAR_WIDTH / 2 - DONOR_TYRE[1]       # inner face of the tyre        112
AXLE_Z = DONOR_TYRE[0] / 2 - RIDE_H              # wheel axle above plate underside 40

# ---------------------------------------------------------------- steering knuckle: ARRMA-style pivot ball upright
# A vertical plate inboard of the wheel. The two pivot balls are screwed horizontally into the wishbone tips and
# sit in sockets of the plate; a retainer cap with two screws closes each socket from the wheel side.
BALL_D = 14.0                          # pivot ball as ARRMA AR330197 (6 x 14 x 35)
BALL_NECK_D, BALL_THREAD_D, BALL_THREAD_L = 6.0, 6.0, 16.0     # neck, M6 thread into the wishbone (assumed)
KN_IN, KN_OUT = 6.5, 5.5               # plate thickness inboard / outboard of the ball centres
KN_CAP_T = 4.0                         # retainer caps
KN_CAP_WIN = (3.0, 1.0)                # opening in the middle of each cap (Conrad: the pivot ball screw is visible):
                                       # half size of the square, triangle in each of its corners. The ball is 14 mm,
                                       # so the cap still holds it all round the opening
KN_Y = 12.0                            # half width of the plate (and of the caps)
KN_END = 12.0                          # plate beyond the ball centres, top and bottom
KN_CAP_SCREW = 8.0                     # the two M3 cap screws sit diagonally at (+-8, +-8) from the ball centre
KP_X = WHEEL_IN_X - KN_OUT - KN_CAP_T - 1.5      # kingpin axis (vertical): the caps just clear the tyre
KP_AXLE_X = KP_X
KN_BARREL_L = 2 * DONOR_HUB_BRG[2] + BRG_LIP[0]         # the two wheel bearings and the lip between them: 11 mm
KN_BRG_X = KP_X + CUP_L / 2 + 15.5 - KN_BARREL_L       # inner face of the inner wheel bearing. The outer face of the
                                       # outer bearing (seat of the hex hub) is 15.5 mm outboard of the joint cup
KN_BARREL = 11.0                       # half size of the square block around the wheel bearings
STEER_ARM = (-27.0, 8.0)               # steering arm: y of the tie rod ball (behind the axle), section size
STEER_LOCK = 30.0                      # steering angle the parts must clear, both ways (deg)
KN_NOSE = 5.5                          # half width of the plate's inboard face: the plate is wedge-shaped in plan
KN_FLANK = 4.0                         # ... and reaches its full width this far outboard of the inboard face
SLOT_STEER = 37.0                      # the bores for the studs of the pivot balls widen sideways by this angle,
                                       # both ways: a little more than the steering lock (deg)
GROOVE_FLARE = 20.0                    # ... and up and down by this angle, for the suspension travel (deg)
SLOT_PLAY = 0.7                        # clearance around the neck of the pivot ball

# ---------------------------------------------------------------- wishbones
ARM_T = 8.0                            # plate thickness of the wishbones
BOSS_R = 5.5
ARM_Y = CAV_Y                          # half width of the wishbones at the hinge (they fill the gap between the ears)
TIP_GAP = 11.5                         # ball centre -> tip face of the wishbone (neck and collar of the pivot ball)
ARM_L = KP_X - TIP_GAP - HINGE_X       # hinge pin -> tip face; the same for both wishbones
TIP_Y, TIP_Z, TIP_L = 8.0, 6.0, BALL_THREAD_L + 2.0      # block for the M6 thread: half width, half height, length
ARM_UP_RECT = 16.0                     # length of the rectangular part of the upper wishbone

# ---------------------------------------------------------------- shocks: on the front face, on ball heads
LUG_W = 6.0                            # half width of the seat of the shock lug
SHOCK_RUN = ARM_L - LUG_W              # hinge pin -> lower shock mount: as far out as the lower wishbone allows
SHOCK_Y = OUT_Y + DONOR_SHOCK_SPRING_R + 1.0     # shock plane: the spring just clears the front face
SHOCK_BALL_D = 6.8                     # ball heads for both shock ends (to be matched to the ARRMA shock eyes)
LUG_Y = SHOCK_Y - 4.5                  # front face of the shock lug on the lower wishbone: seat of the ball head screw
Z_UP = round(Z_LO + math.sqrt(SHOCK_L_RIDE ** 2 - SHOCK_RUN ** 2))   # upper hinge pin = upper shock mount
Z_TOP = Z_UP + 7.0                     # top of housing and ears = underside of the top brace. Lower limits: the tips of
                                       # the largest pinion reach Z_AX + 31 = 69, the ring gears of the diffs 58.

# suspension travel of the wheel, from ride height (checked by the build together with full steering lock)
TRAVEL_BUMP = RIDE_H                   # compression: until the chassis plate touches the ground
_v = Z_UP - Z_LO                       # droop: until the shock is fully extended
TRAVEL_DROOP = min(DROOP_LIMIT, (KP_X - HINGE_X) * (DONOR_SHOCK_L ** 2 - SHOCK_RUN ** 2 - _v ** 2) / (2 * _v * SHOCK_RUN))

# caster: the kingpin axis leans back at the top. The hinge pins stay level; the pivot ball of the lower wishbone
# sits in front of the axle, the one of the upper wishbone behind it. The axis passes through the axle centre.
CASTER = 15.0                          # Conrad (deg)
BALL_Y_LO = (AXLE_Z - Z_LO) * math.tan(math.radians(CASTER))       # lower pivot ball, y
BALL_Y_UP = -(Z_UP - AXLE_Z) * math.tan(math.radians(CASTER))      # upper pivot ball, y
CAP_SCREW_L = 40.0                     # M3 screws through top brace and bearing cap into the insert below the cap

# ---------------------------------------------------------------- rear section
# The rear section is the front one turned by 180 deg: the same diff housing, bearing caps, top brace and hinge
# pins, pinion toward the centre of the car, shocks on the rear face. Same track width and wheels as at the front
# (the Limitless runs the same 100 x 43 tyre on all four corners). The rear wheels do not steer: the hub carrier
# hangs on two more hinge pins instead of pivot balls, between ears like the ones of the housing.
HC_T = 6.0                             # plate of the hub carrier
HC_EAR = 6.5                           # the ears reach this far around the hinge pin (4.5 mm of material)
REAR_TOE = 2.5                         # Conrad: toe-in of the rear wheels (deg). The axle bore of the hub carrier is
                                       # set at this angle, about the vertical through the driveshaft joint; camber 0
HC_X1 = WHEEL_IN_X - 1.5 - OUT_Y * math.sin(math.radians(REAR_TOE))    # wheel side of the plate: 1.5 mm to the tyre
                                       # where the toed-in wheel comes closest (the front edge of the plate)
HC_X0 = HC_X1 - HC_T                   # inboard face of the plate
RP_X = HC_X0 - 1.0 - BOSS_R            # outer hinge pins: the barrel of the wishbone clears the plate by 1 mm
REAR_ARM_L = RP_X - HINGE_X            # rear wishbones, hinge pin -> hinge pin                    59.75
HC_TRI = 8.0                           # stabilising triangle at the foot of each ear
REAR_TRAVEL_DROOP = TRAVEL_DROOP * REAR_ARM_L / (KP_X - HINGE_X)     # same shock, slightly shorter arm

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
ROD_END = (6.0, 6.0, 14.0, 8.0)        # rod end: thickness of the head, diameter of its shank, ball centre -> open end,
                                       # depth of its thread
# heights, from the centre driveshaft upward
CENTRE_SHAFT_R = 3.75                  # centre driveshaft (envelope, as drawn in centre.dogbones)
BELL_ARM = 24.0                        # both arms: post -> ball of the tie rod (forward), post -> bridge (rearward)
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
STEER_BALL = (KP_X + (KN_OUT - STEER_ARM[1] / 2), STEER_ARM[0],
              AXLE_Z + (TIE_Z - AXLE_Z - STEER_ARM[0] * math.sin(_c)) / math.cos(_c))
STEER_ARM_Z = STEER_BALL[2] - TIE_BALL_H - STEER_ARM[1] / 2          # middle of the steering arm, upright knuckle
TIE_OUT = (STEER_BALL[0], STEER_BALL[1] * math.cos(_c) - (STEER_BALL[2] - AXLE_Z) * math.sin(_c), TIE_Z)   # in the car
# bell cranks. The ball for the tie rod sits where a wishbone of the same length as the real ones would have its
# hinge: KP_X - HINGE_X inboard of the outer ball. The tie rod then moves exactly like the wishbones and the wheel
# does not steer when the suspension moves (no bump steer).
POST_X = TIE_OUT[0] - (KP_X - HINGE_X) # steering posts, x
TIE_RUN = 14.0                         # the tie rods run this far forward from the bell cranks to the steering arms:
                                       # tuned for 100 % Ackermann at about 20 deg of the inner wheel
POST_Y = TIE_OUT[1] - TIE_RUN - BELL_ARM          # steering posts, y
POST_W = 7.5                           # half size of the square posts
POST_PROUD = 0.2                       # the pin of a post ends this far above the upper bearing: what is clamped on top
                                       # of the posts rests on the pins, the bearings keep this much axial play
POST_BRIDGE = (6.0, 3.0, 6.0)          # post bridge (Conrad): a carbon strip across the tops of the two posts. Half
                                       # width, thickness, how far it reaches beyond the posts
SERVO_LINK = 48.0                      # servo link, ball centre to ball centre
STEER_BELL = 32.0                      # the bell cranks turn this far, both ways (deg). The servo needs a different
                                       # angle for each side (inclined servo link): end points in the transmitter
SERVO_MOUNT = (2 * (SERVO_HOLE[0] - 0.25), 16.0)      # servo mount blocks: width (across the car; centred on the
                                       # mounting holes, 0.25 mm beside the end of the servo case, so that both
                                       # mounts are the same part), depth (behind the ear)

RHO = {"carbon": 1.55, "pa12": 1.01}

# ================================================================ centre section: spool housing + motor mount
# Own origin: spool centre in X/Y, z = 0 = underside of the chassis plate. The spool axis runs along Y at the
# driveline height Z_AX, in line with the pinions of the front and rear diff.
# Spool: ARRMA centre spool with outdrives ARA311068/9 - no dimensions published. Conrad: the spur has 34 teeth.
# Assumed: Mod 1, same bearings and same width over the bearings as the diff (DIFF_BRG, DIFF_OVER_BRG); the spur
# gear sits at one end of the spool, next to the front bearing.
SPUR_T, SPUR_MOD, SPUR_W = 34, 1.0, 8.0
SPUR_R = SPUR_T * SPUR_MOD / 2                   # pitch radius 17
SPUR_Y = (CAV_X - 0.5 - SPUR_W, CAV_X - 0.5)     # the spur gear runs 0.5 mm behind the front wall
SPOOL_BODY_R = 9.0
# Motor (Conrad): 4274 = 42 mm diameter, 74 mm long. Assumed as usual for this size: 5 mm shaft, threads M3
# and M4 on 25 mm, bearing boss up to 13 mm. The mount uses the M3 threads, one above and one below the shaft:
# with M4 only 1.8 mm of plate would stay between the sunk screw heads and the shaft slot.
MOTOR_D, MOTOR_L, MOTOR_SHAFT_D = 42.0, 74.0, 5.0
MOTOR_BOLT_PITCH = 25.0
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
    cd = can_d / 2 + CUP_D / 2 + CUP_CLEAR
    return max(PINION_T[0], math.ceil(2 * (cd - SPUR_R) / SPUR_MOD))


MOTOR_X = (-(SPUR_R + PINION_T[1] * SPUR_MOD / 2), -(SPUR_R + PINION_T[0] * SPUR_MOD / 2))   # motor axis range

MID_CAV_X = max(math.ceil(SPUR_R + SPUR_MOD + 2.0), CAP_Y + 4.0)   # half width of the cavity: room for the spur
                                       # gear, and 4 mm of wall beside the pockets of the bearing caps
MID_WALL_X = 8.0                       # side wall (it carries no bearing)
MID_OUT_X = MID_CAV_X + MID_WALL_X
MOTOR_PLATE_X = MOTOR_X[0] - MOTOR_D / 2 - 9.5   # outer end of the motor plate = front wall continued sideways
FOOT = (8.0, 16.0, 10.0)               # stabilising rectangles at the foot of the motor plate: width, depth, height
MID_BASE_SCREWS = [(MID_CAV_X + MID_WALL_X / 2, CAV_X + WALL_X / 2), (MID_CAV_X + MID_WALL_X / 2, -CAV_X - WALL_X / 2),
                   (-MID_CAV_X + 6.0, -CAV_X - WALL_X / 2), (-30.0, CAV_X + WALL_X / 2),
                   (MOTOR_PLATE_X + 4.0, OUT_X + 9.0), (MID_OUT_X - 5.0, OUT_X + 9.0)]   # M3 countersunk from below
MID_BRACE_SCREWS = [(-50.0, CAV_X + WALL_X / 2), (MOTOR_PLATE_X + 4.0, CAV_X + WALL_X / 2)]   # brace -> motor plate

# ---------------------------------------------------------------- the whole car
# Car coordinates: origin = centre of the spool, y forward. The three modules stand on one chassis plate and
# under one top brace.
FRONT_Y, REAR_Y = WHEELBASE / 2, -WHEELBASE / 2      # front / rear axle
SPLIT_Y = 105.0                        # centre and rear section meet here (-y); the front section reaches back to
FRONT_SPLIT_Y = 42.0                   # this y. Used only for the checks and renders of one module.
BRACE_WIN = (CAV_X - 2.0, CAV_Y - 4.0) # half size of the opening over each diff
BRACE_X = OUT_X + 3.5                  # half width of the top brace between the modules = over the diff housings
BRACE_RIM = 8.0                        # frame of the top brace around the opening over the spur gear
# chassis plate. Conrad: as wide as the car over the tyres. It is that wide between the wheels; at the axles it is
# narrow, because wheels and lower wishbones move through the plane of the plate.
PLATE_X = EAR_X + 0.25                 # half width at the axles: no wider than the ears
PLATE_MID_X = CAR_WIDTH / 2            # half width between the wheels
PLATE_END = 40.0                       # the plate ends this far beyond the axles
PLATE_ARCH_F = 72.0                    # front wheel arches: from the axle back to here (tyre at full lock and full droop + 5)
PLATE_ARCH_CLEAR = PLATE_ARCH_F - DONOR_TYRE[0] / 2    # what that leaves between a front tyre and the plate, seen from
                                       # above with the wheels straight: 22 mm
_t = math.radians(REAR_TOE)            # rear wheel arches (Conrad: as much clearance as at the front): the same 22 mm
PLATE_ARCH_R = (WHEEL_X + DONOR_TYRE[1] / 2 - KP_X) * math.sin(_t) + DONOR_TYRE[0] / 2 * math.cos(_t) + PLATE_ARCH_CLEAR
                                       # in front of the front edge of the toed-in rear tyre
PLATE_TRI = 26.0                       # stabilising triangle in the inside corner of each wheel arch
