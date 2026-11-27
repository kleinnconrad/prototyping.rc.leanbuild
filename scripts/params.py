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
SHOCK_L_RIDE = 78.0                    # assumed length at ride height
DONOR_SHOCK_BODY_R, DONOR_SHOCK_SPRING_R = 9.5, 11.0

# ---------------------------------------------------------------- donor: car and wheels (ARRMA Limitless V2 data sheet)
CAR_WIDTH = 310.0                      # over the front tyres
WHEELBASE = 406.0
DONOR_TYRE = (100.0, 43.0)             # diameter, width
DONOR_RIM_OD = 83.0                    # "inner tyre / outer wheel diameter 3.27 in"
RIM_ID = DONOR_RIM_OD - 7.0            # inside of the rim barrel (assumed 3.5 mm wall)
RIDE_H = 10.0                          # ground clearance under the chassis plate (assumed)
DONOR_HUB_BRG = (8.0, 16.0, 5.0)       # wheel bearings (ARA610037)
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
KN_Y = 12.0                            # half width of the plate (and of the caps)
KN_END = 12.0                          # plate beyond the ball centres, top and bottom
KN_CAP_SCREW = 8.0                     # the two M3 cap screws sit diagonally at (+-8, +-8) from the ball centre
KP_X = WHEEL_IN_X - KN_OUT - KN_CAP_T - 1.5      # kingpin axis (vertical): the caps just clear the tyre
KP_AXLE_X = KP_X
KN_BRG_X = KP_X + CUP_L / 2 + 1.5      # inner face of the inner wheel bearing (outboard of the CVD joint)
KN_BARREL_L = 14.0                     # two bearings 5 mm + 4 mm between
KN_BARREL = 11.0                       # half size of the square block around the wheel bearings
STEER_ARM = (-27.0, 8.0)               # steering arm: y of the tie rod ball (behind the axle), section size
STEER_LOCK = 30.0                      # steering angle the parts must clear, both ways (deg)
KN_NOSE = 5.5                          # half width of the plate's inboard face: the plate is wedge-shaped in plan
KN_FLANK = 4.0                         # ... and reaches its full width this far outboard of the inboard face
SLOT_STEER = 34.0                      # the bores for the studs of the pivot balls widen sideways by this angle,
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
Z_TOP = Z_UP + 7.0                     # top of housing and ears = underside of the top brace

# suspension travel of the wheel, from ride height (checked by the build together with full steering lock)
TRAVEL_BUMP = RIDE_H                   # compression: until the chassis plate touches the ground
_v = Z_UP - Z_LO                       # droop: until the shock is fully extended
TRAVEL_DROOP = (KP_X - HINGE_X) * (DONOR_SHOCK_L ** 2 - SHOCK_RUN ** 2 - _v ** 2) / (2 * _v * SHOCK_RUN)

# ---------------------------------------------------------------- rear section
# The rear section is the front one turned by 180 deg: the same diff housing, bearing caps, top brace and hinge
# pins, pinion toward the centre of the car, shocks on the rear face. Same track width and wheels as at the front
# (the Limitless runs the same 100 x 43 tyre on all four corners). The rear wheels do not steer: the hub carrier
# hangs on two more hinge pins instead of pivot balls, between ears like the ones of the housing.
HC_T = 6.0                             # plate of the hub carrier
HC_EAR = 6.5                           # the ears reach this far around the hinge pin (4.5 mm of material)
HC_X1 = WHEEL_IN_X - 1.5               # wheel side of the plate: 1.5 mm to the tyre, as the caps of the knuckle
HC_X0 = HC_X1 - HC_T                   # inboard face of the plate
RP_X = HC_X0 - 1.0 - BOSS_R            # outer hinge pins: the barrel of the wishbone clears the plate by 1 mm
REAR_ARM_L = RP_X - HINGE_X            # rear wishbones, hinge pin -> hinge pin                    59.75
HC_TRI = 8.0                           # stabilising triangle at the foot of each ear
REAR_TRAVEL_DROOP = TRAVEL_DROOP * REAR_ARM_L / (KP_X - HINGE_X)     # same shock, slightly shorter arm

# ---------------------------------------------------------------- steering (front section)
# Direct steering: one servo on the centre line, hanging under the top brace with its shaft pointing down. A
# triangular steering plate on the servo horn carries two ball studs; one tie rod runs from each of them to the
# steering arm of a knuckle. No bellcranks, no servo saver.
# Servo: low-profile size, ASSUMED (no model chosen yet): case 40.8 x 20.2 x 25.4, ears 6.85 beyond each end.
SERVO_L, SERVO_W, SERVO_H = 40.8, 20.2, 25.4
SERVO_EAR = (6.85, 2.5, 8.4)           # ear: length beyond the case, thickness, distance of its face from the case top
SERVO_HOLE = (4.35, 5.0)               # mounting holes: distance from the case end, +- from the centre line
SERVO_SHAFT = 10.2                     # output shaft: distance from the front end of the case
SERVO_SPLINE = (5.9, 4.0)              # 25T spline: diameter, height
SERVO_GAP = 1.0                        # clearance around the case in the mount and in the top brace
SERVO_Z = Z_TOP + T_BRACE              # the bottom of the servo is flush with the top of the brace
SERVO_Y0 = -OUT_Y - 10.5               # front end of the case (y in front bulkhead coordinates)
SERVO_YP = SERVO_Y0 - SERVO_SHAFT      # output shaft = pivot of the steering plate
SERVO_MOUNT_X = 15.0                   # half width of the servo mount
SERVO_MOUNT_BAR = 8.0                  # its front and rear bar (over the ears of the servo)
TIE_BALL_D, TIE_ROD_D, TIE_END_R = 5.8, 4.0, 4.5      # ball studs, tie rods, their ball cups
TIE_BALL_H = 4.5                       # ball centre above / below the face the ball stud is screwed to
TIE_Z = AXLE_Z + STEER_ARM[1] / 2 + TIE_BALL_H        # plane of the tie rods: horizontal, as the wishbones
STEER_PLATE_T = 3.0                    # steering plate (carbon), under the arm of the servo horn
STEER_PLATE_Z = TIE_Z + TIE_BALL_H     # its underside
STEER_R, STEER_S = 16.0, 8.0           # ball studs on the steering plate: behind the shaft, +- from the centre line.
                                       # Tuned for Ackermann geometry (see steering.ackermann)
STEER_PHI = 40.0                       # servo travel used, both ways (deg)
STEER_BALL = (KP_X + (KN_OUT - STEER_ARM[1] / 2), STEER_ARM[0])     # ball stud on the steering arm of the knuckle (x, y)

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
SPLIT_Y = 105.0                        # the modules meet here (+- y): used for the checks and renders of one module
BRACE_WIN = (CAV_X - 2.0, CAV_Y - 4.0) # half size of the opening over each diff
BRACE_X = OUT_X + 3.5                  # half width of the top brace between the modules = over the diff housings
BRACE_RIM = 8.0                        # frame of the top brace around its windows
PLATE_X = EAR_X + 0.25                 # chassis plate at the axles: no wider than the ears, the lower wishbones droop past it
PLATE_MID_X = -(MOTOR_PLATE_X - 4.0)   # ... and between the axles: as wide as the motor plate needs, both sides
PLATE_END = 40.0                       # the plate ends this far beyond the axles
PLATE_MID_Y = 104.0                    # full width up to here; then it tapers at 45 deg to the width at the axles
