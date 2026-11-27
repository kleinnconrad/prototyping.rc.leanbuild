"""All dimensions of the front bulkhead in one place (mm).

Coordinates: X right, Y forward, Z up. Origin = diff centre in X/Y, z = 0 is the underside of the chassis plate.
DONOR_* values describe the ARRMA Limitless V2 parts and are PLACEHOLDERS until the roller is measured.
"""
import math

# ---------------------------------------------------------------- plates (carbon)
T_PLATE = 4.0                          # chassis plate
T_BRACE = 3.0                          # top brace
Z_AX = 38.0                            # diff / pinion axis height

# ---------------------------------------------------------------- donor: diff + pinion
DONOR_DIFF_BRG = (15.0, 24.0, 5.0)     # id, od, width
DONOR_DIFF_BRG_X = 30.0                # inner face of the diff bearings (|x|)
DONOR_DIFF_CASE_R = 15.5
DONOR_DIFF_CASE_X = 28.0               # half length of the diff case
DONOR_RING_R = 28.5
DONOR_RING_X = (7.0, 15.0)
DONOR_OUT_CUP_R = 11.0
DONOR_OUT_CUP_X = (39.5, 53.0)
DONOR_CVD_IN_X = 46.0                  # inner CVD joint centre
DONOR_PIN_BRG = (8.0, 16.0, 5.0)
DONOR_PIN_BRG_Y = (-38.0, -58.0)       # centres of the two pinion bearings
DONOR_PINION_R = 9.0
DONOR_PINION_Y = (-32.0, -20.0)
DONOR_IN_CUP_R = 9.0
DONOR_IN_CUP_Y = (-85.0, -67.0)

# ---------------------------------------------------------------- donor: shock (ARA330628: 16 mm bore, 87 mm long)
DONOR_SHOCK_L = 87.0                   # eye to eye, fully extended
SHOCK_L_RIDE = 78.0                    # assumed length at ride height
DONOR_SHOCK_BODY_R, DONOR_SHOCK_SPRING_R = 9.5, 11.0

# ---------------------------------------------------------------- donor: car and wheels (ARRMA Limitless V2 data sheet)
CAR_WIDTH = 310.0                      # over the front tyres
WHEELBASE = 406.0
DONOR_TYRE = (100.0, 43.0)             # diameter, width
DONOR_RIM_OD = 83.0                    # "inner tyre / outer wheel diameter 3.27 in"
RIDE_H = 10.0                          # ground clearance under the chassis plate (assumed)
# ARRMA arms on this platform (Limitless / Infraction / Felony / Typhon 6S "M" arms: AR330503 lower, AR330215
# upper): 4 mm hinge pins (lower 4 x 63.5, upper 4 x 44.5), 14 mm pivot balls (AR330197, 6 x 14 x 35).
# ARRMA publishes no arm length for them, so the lengths below are derived from track width and wheel size.
DONOR_PIVOT_BALL_D = 14.0

# ---------------------------------------------------------------- diff housing (rectangular frame, open top + bottom)
CAV_X, CAV_Y = 29.0, 31.0              # half size of the cavity (ring gear r 28.5)
WALL_X, WALL_Y = 10.0, 6.0             # side walls carry the diff bearings; front / rear walls
OUT_X, OUT_Y = CAV_X + WALL_X, CAV_Y + WALL_Y
CAP_Y = 22.0                           # half width of the bearing caps (rectangular notches in the side walls)
BOLT_D = 4.3
BOLTS = [(34.0, 17.0)]                 # mirrored in x and y: M4 through-bolts beside each diff bearing
NOSE_X, NOSE_Y, NOSE_Z = 14.0, (-64.0, -34.0), (24.0, 52.0)     # pinion block on the rear wall

# ---------------------------------------------------------------- ears (wishbone mounts)
STEP = 8.0                             # stabilising rectangle at the foot of each ear
HINGE_X = OUT_X + STEP + 6.5           # hinge pins: clear of the stabilising rectangles
EAR_X = HINGE_X + 7.5                  # outer edge of the ears
PIN_D = 4.0                            # one pin diameter everywhere (as ARRMA)
Z_LO = 14.0                            # lower hinge pin

# ---------------------------------------------------------------- wishbones (MJF PA12)
WHEEL_X = CAR_WIDTH / 2 - DONOR_TYRE[1] / 2      # wheel centre plane            133.5
WHEEL_IN_X = CAR_WIDTH / 2 - DONOR_TYRE[1]       # inner face of the tyre        112
AXLE_Z = DONOR_TYRE[0] / 2 - RIDE_H              # wheel axle above plate underside 40
TIP = 11.0                             # half size of the square block around a ball joint
KP_LO_X = WHEEL_IN_X + 4.0             # lower ball joint: inside the rim
KP_UP_X = WHEEL_IN_X - TIP - 4.0       # upper ball joint: above the rim, so it stays inboard of the tyre
ARM_LO_L, ARM_UP_L = KP_LO_X - HINGE_X, KP_UP_X - HINGE_X     # hinge pin -> ball joint
ARM_T = 8.0                            # plate thickness of the wishbones
TIP_T = 12.0                           # thickness of the ball joint blocks
BOSS_R, BOSS_W = 5.5, 8.0
ARM_Y = CAV_Y                          # half width of the wishbones at the hinge (they fill the gap between the ears)
ARM_LO_RECT = 47.5                     # length of the rectangular part of the lower wishbone
ARM_UP_RECT = 16.0

# ---------------------------------------------------------------- shocks: on the front face, on prolonged pins
SHOCK_RUN = 42.0                       # hinge pin -> shock cross pin of the lower wishbone
SHOCK_Y = OUT_Y + DONOR_SHOCK_SPRING_R + 1.0     # shock plane: the spring just clears the front face
LUG_Y = OUT_Y + 7.0                    # front edge of the shock lug on the lower wishbone
Z_UP = round(Z_LO + math.sqrt(SHOCK_L_RIDE ** 2 - SHOCK_RUN ** 2))   # upper hinge pin = upper shock mount
Z_TOP = Z_UP + 7.0                     # top of housing and ears = underside of the top brace
STEER_LOCK = 15.0                      # steering angle the wishbones and shocks must clear (deg)

# ---------------------------------------------------------------- top brace + chassis plate (section)
BRACE_WIN = (25.0, 25.0)               # half size of the opening over the diff
PLATE_X, PLATE_Y = 72.0, (-82.0, 62.0)

RHO = {"carbon": 1.55, "pa12": 1.01}
