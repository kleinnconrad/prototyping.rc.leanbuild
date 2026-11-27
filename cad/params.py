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

# ---------------------------------------------------------------- diff housing (rectangular frame, open top + bottom)
CAV_X, CAV_Y = 29.0, 38.0              # half size of the cavity
WALL_X, WALL_Y = 10.0, 6.0             # side walls carry the diff bearings; front / rear walls
OUT_X, OUT_Y = CAV_X + WALL_X, CAV_Y + WALL_Y
CAP_Y = 22.0                           # half width of the bearing caps (rectangular notches in the side walls)
BOLT_D = 4.3
BOLTS = [(34.0, 17.0)]                 # mirrored in x and y: M4 through-bolts beside each diff bearing
NOSE_X, NOSE_Y, NOSE_Z = 14.0, (-64.0, -33.0), (24.0, 52.0)     # pinion block

# ---------------------------------------------------------------- ears (wishbone mounts)
STEP = 8.0                             # stabilising rectangle at the foot of each ear
HINGE_X = OUT_X + STEP + 6.5           # hinge pins: clear of the stabilising rectangles
EAR_X = HINGE_X + 7.5                  # outer edge of the ears
PIN_D = 4.0
Z_LO = 14.0                            # lower hinge pin
SHOCK_Y = 17.5                         # shock plane: beside the driveshaft, between the wishbone legs
SHOCK_RUN = 44.5                       # hinge pin -> shock cross pin on the lower wishbone
Z_UP = round(Z_LO + math.sqrt(SHOCK_L_RIDE ** 2 - SHOCK_RUN ** 2))   # upper hinge pin = upper shock mount
Z_TOP = Z_UP + 7.0                     # top of housing and ears = underside of the top brace

# ---------------------------------------------------------------- top brace + chassis plate (section)
BRACE_WIN = (25.0, 30.0)               # half size of the opening over the diff
PLATE_X, PLATE_Y = 72.0, (-82.0, 62.0)

# ---------------------------------------------------------------- context only (not designed yet)
ARM_LO_L, ARM_UP_L = 62.5, 46.5        # placeholder wishbone lengths (hinge -> ball joint)
BOSS_R, BOSS_W = 5.5, 8.0

RHO = {"carbon": 1.55, "pa12": 1.01}
