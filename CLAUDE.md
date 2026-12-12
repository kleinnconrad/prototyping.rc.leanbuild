# CLAUDE.md – prototyping.rc.leanbuild

Conrad's engineering project: a 1:7 on-road RC speedrun car, designed from scratch in code-CAD.

## Brief
- **Donor:** ARRMA Limitless V2 roller – diffs, centre spool, centre driveshafts, CVD driveshafts, cup joints,
  shocks, hex hubs. Part numbers: `docs/donor_parts.md`.
- Screws and other generic parts are bought (Conrad's shops: tamico, berlinski, rcfox, monster hopups).
  Everything else is designed here.
- **Design goal:** simplicity, clarity, as few modules and screws as possible.
- **Manufacturing:** plates in carbon, the splitter mounts included (Conrad: carbon for cost). 3D parts,
  Conrad: the design allows both options - cheap (MJF 3D print in PA12 nylon) or high class and expensive (CNC
  milled aluminium 7075). Part lists and masses are those of the PA12 version. Conrad's recommendation (root
  README, "How to make the parts"): plates 2D milled carbon (splitter mounts included); spool housing with motor mount CNC milled 6061 (the
  expensive bottle neck; Conrad chose 6061 over 7075: cheaper to mill, conducts heat better); everything else MJF PA12 (diff housings, wishbones, knuckles, hub carriers, battery
  trays, steering parts, caps). Conrad: cheaper alternative to the custom motor mount - the Scorched RC Roto-Lok
  motor mount (scorchedparts.co.uk; 7075, for Limitless / Typhon, motors with 25 / 25.4 / 30 mm bolt circle, 64-97
  total teeth for 1/8 motors, i.e. pinions from 30T on the 34T spool, from 25T on the 39T); the car needs small
  adaptations for it (not designed).
  Root README, "What the parts cost" (Conrad: say that it is only a very vague estimate, explain briefly how it
  was made): volumes, plate areas and cut lengths from `cad/*/parts.json` and the DXFs times published rates of
  online services in China and in Europe (MJF $/g and EUR/cm3, carbon EUR/cm2 of sheet, one-off CNC part); net,
  without bought parts. Recompute it when parts or the manufacturing table change.

## Scope: one part at a time
Conrad wants to go step by step. Done so far: the front bulkhead with wishbones and steering knuckles; the centre
section (spool housing + motor mount); the rear section (diff housing, wishbones, hub carriers, shocks); the
three joined on one chassis plate and under one top brace; servo mount and steering in the front section;
splitters front and rear; body posts at the Infraction's positions; two battery trays.
Do not design the rest of the car (electronics, body mounts, bumper, wing) until asked.

## Front bulkhead – Conrad's requirements
- Rectangular shape throughout: rectangular diff housing, rectangular ears, rectangular openings.
- The diff housing is closed by a carbon top brace with an opening that shows the diff from above.
- Rectangular ears on the housing carry the upper and lower wishbone hinge pins. Each ear has a stabilising
  rectangle at its foot (no sharp inside corner at the root).
- Shocks sit on the FRONT FACE of the housing. Upper end: the upper hinge pin is prolonged and has a thread.
  Lower end: a screw in the lower wishbone (no pin). No shock tower. Conrad: ball ends where the shocks are
  mounted - the ARRMA shocks have a composite ball with a 3 mm bore in each eye (ARAC3029): the M3 end of the
  upper pin goes through the upper ball (sleeve from the nut of the pin, washer, locknut), an M3 screw through the
  lower ball (sleeve) into the insert of the lug (`SHOCK_BALL`, `SHOCK_EYE`, `SHOCK_SLEEVE`).
- Housing walls thick enough for M3 screws; the housing is fixed with M3 countersunk screws from below the chassis plate.
- Hinge pins are 4 mm and must be secured. Conrad: hex nuts hold them (no carbon pin plates): 4 mm silver steel
  pins, 4 mm over the 60 mm between the outer faces of the ears, an M3 end turned and threaded on each side (the
  4 -> 3 step at the ear face); an M3 nylon insert hex locknut (DIN 985, `PIN_NUT`) on each end tightens against
  the step (`PIN_END`; `context.hinge_pin`); the 4 mm part is as long as the ears are wide (+0.1 / 0), so the nuts
  do not squeeze the ears onto the wishbone. The hub carriers' outer pins are the same, 40 mm between
  their posts. The upper pins of the housings have a longer M3 end on the shock side: nut, sleeve, shock ball,
  washer, locknut. No screws or inserts for the pins.
- Wishbones follow the same design idea: rectangular and triangular shapes. Their dimensions are estimated from
  the ARRMA Limitless arms, track width and wheel size (derivation in `scripts/params.py` and `cad/README.md`).
- Diff dimensions: the Carten T410R diff measured in Conrad's repo `kleinnconrad/prototyping.rc.speedrun`
  (`cad/speedrun_parts/bulkhead/bulkhead_lower_parameters.json`), scaled by 1.25 (`DIFF_SCALE` in `scripts/params.py`).
  Exception (Conrad, "688 everywhere"): the diff bearings are ARA610037 = 688, as in the ARRMA exploded view.
- ARRMA driveline (Conrad): CVDs, centre dogbones, spool, cup joints (axles) and hex hubs are the parts of the
  Limitless roller. Sources: exploded view ARA7116V2 (horizonhobby.com) for what sits where, Horizon product pages
  for part numbers and published sizes, product photos for the rest (`AXLE_F`, `AXLE_R`, `HEX_F`, `HEX_R`,
  `CVD_L`, `BONE_R`, `BONE_C`, `SPOOL` in `scripts/params.py`; list in `docs/donor_parts.md`). Photo values are
  +-1 mm, to be checked on the roller. CVD 94 mm is between the joint centres; dogbone lengths are taken as overall.
- Limitless layout (Conrad chose it): the tyres stay at 310 mm; the kingpin is the outer CVD joint, 94 mm from the
  joint in the diff outdrive (`KP_X` 120.2); the knuckle sits inside the rim (`KN_FIT`).
- Wheels (Conrad, "Option A"): wheels mounted like ARRMA's, on the ARRMA hexes of the roller. He needs the
  roller's CVDs ("there is no other way") and rejected a prolonged hex ("you cannot just prolong the hex hub").
  Do NOT bring back a wheel hex with offset, longer driveshafts or a narrower track. The ARRMA axle and hex put
  the hub seat at `HUB_X` 139.9: a wheel fits if its hub seat is about 15 mm inside the outer face of the tyre
  (`RIM_HUB`, derived), 17 mm hex, tyre about 100 x 42 (`TYRE`), rim at least 70 mm inside (`RIM_ID`). The HRC
  wheels HRC60806B37 he looked at do NOT fit (hub seat at the outer face -> 286 mm wide, front tyres in the shocks).
  The car stays drawn for a 70 mm rim (the HRC rim: `RIM_OD` 75, `RIM_WALL` 2.5), so any such wheel fits:
  knuckle inside the 70 mm rim: pivot balls 21.75 mm from the axle (`KN_BALL`), caps 21 mm with cut
  corners and button head screws (`KN_CAP`, `KN_CAP_CUT`) -> hinge pins at `Z_LO` 19.0 / `Z_UP` 61.0; wishbones
  70.4 mm, lower wishbone tapered to its tip, tips slim with cut edges (`TIP_Y`, `TIP_CUT`); shock lug at 47 mm
  (`SHOCK_RUN`) -> shock 63.0 mm at ride height, it must compress to 59.1 mm (17.9 mm from 77) - to be checked on
  the donor shock. The roller has two shock sets (hobbydex.com parts list + ARRMA exploded view): front ARA330627
  77 mm (`DONOR_SHOCK_L`), rear ARA330628 87 mm (`DONOR_SHOCK_L_R`); `context.shocks(rear=True)` draws the rear
  body (`DONOR_SHOCK_BODY_L` 36 / 41). Pivot balls: ARA330657 M6 fine thread x 14 x 37. `build.py` checks knuckle-rim >= `RIM_CLEAR`.
- Steering knuckle like the ARRMA pivot ball upright (Conrad's reference photo): a tall plate with the axle in the
  middle and a socket at each end; the pivot balls are screwed horizontally into the wishbone tips and held in the
  sockets by retainer caps. Built from rectangles and triangles.
- The knuckle must allow sufficient steering angle: 30 deg both ways (`STEER_LOCK`), also with the shocks fully
  compressed (`TRAVEL_BUMP`) and fully extended (`TRAVEL_DROOP`). The build checks all of these.
  Mounting (Conrad): on the outer face the socket bores are wide enough for the pivot ball (it goes in from the
  wheel side); on the inner face the bore is slim, only the stud passes, but shaped so that the knuckle can steer
  freely: a fan that widens toward the wishbone (`knuckle.stud_bore`, `SLOT_STEER`, `GROOVE_FLARE`).
  The retainer caps stay (Conrad): they stop the knuckle from sliding inward along the studs. Each cap has a
  square opening so that the pivot ball screw is visible (`KN_CAP_WIN`).
  Do not widen the inboard face of the plate or narrow the bores without re-checking.
- Every sharp edge gets a chamfer, every sharp (inside) corner gets a stabilising triangle. Build parts from
  chamfered blocks (`chbox`) and add `tri_prism` gussets (`scripts/cqkit.py`); the build prints the sharp edges left.
  Exception (Conrad): the spool housing is CNC milled from 6061 and milling-friendly - its inside corners are
  rounded (`cqkit.fillet_prism`; `MILL_R` 3 = a 6 mm end mill, `MILL_FLOOR_R` 1 at the floors of the cap pockets,
  `bulkhead.cap_pocket(rs, rf)`); the shared bearing cap has chamfers that clear them (`CAP_CUT`).
- Top brace and chassis plate in carbon, everything else MJF PA12.
- Conrad: front toe 0 deg, camber 0 deg (set with tie rods and pivot balls).
- Caster (Conrad): 15 deg at the front (`CASTER`). The hinge pins stay level; the pivot balls are shifted along
  the wishbone tips (`BALL_Y_LO`, `BALL_Y_UP`) and the knuckle is built upright and tilted about the axle.
- Steering (Conrad): NOT direct steering - he rejected a servo on the centre line with two tie rods. Servo on the
  right side; steering posts (with bores in the chassis plate), bell cranks and a steering bridge; Ackermann
  geometry. Conrad: the steering of `kleinnconrad/prototyping.rc.speedrun` (`cad/generic_parts/steering`,
  `running_gear_parameters.json`) is the model - adapt it to the principles of this build. Taken from there:
  symmetric straight bell cranks (three holes in line, bearings against a lip; Conrad: their outline is a plain
  rectangle), bridge bar with towers and the
  servo-link ball in the middle of its rear face on a boss with triangles, sleeve-and-washer bridge joint, servo
  across the car with clamp horn up, no servo saver. Conrad: the steering posts are tall and the bridge
  passes ABOVE the centre driveshaft (heights are derived upward from the driveshaft: `LINK_Z`, `BRIDGE_Z`,
  `BELL_Z`, `TIE_Z`); the ball sits on top of the knuckle's steering arm. Conrad: the servo link is level; the
  hole of the horn used sets the height of the servo (`SERVO_HORN`, `SERVO_LIFT`). Conrad: the servo is the Savox
  SB-2292SG (standard size; ears 11.7 mm behind the output face) and must be at least 2 mm above the chassis plate
  (`SERVO_MIN_LIFT`, checked by the build, also for the horn). Horn: Savox SH-82 aluminium clamp horn, ball in
  the 32 mm hole (`SERVO_HORN_HOLES`) -> servo 2.4 mm above the plate. Hole pattern, ear thickness and shaft
  position of the servo are measured in photos - to be checked on the part. Different here: square/triangle
  outlines, square post columns, two fixed servo mount blocks instead of the floating mount.
  Conrad, details of the front section: bearings must be standard parts available anywhere. Knuckle: two bearings,
  each against a lip 1 mm high (`BRG_LIP`), their bores the diameters of the axle. With the ARRMA CVD axle that is
  ARRMA's own pair: 6702 (15 x 21 x 4, ARA610038) on the cup at the kingpin, 688 (8 x 16 x 5) on the stub
  against the hex (`KN_BRG_IN`, `KN_BRG_OUT`); two 688 do not fit on the ARRMA stub (8 mm free, 11 needed).
  Bell cranks: two bearings per post, one from below and one from above, divided by a
  lip (the same 688). Diff bearings: 688 (ARA610037, exploded view). Steering bridge on the bell
  cranks: flanged guide sleeves standing 0.5 mm proud, a standard part (`BRIDGE_BUSH`: sintered bronze flanged
  bush 3 x 6 x 9 x 4, two per joint). Steering links and servo link: a turnbuckle with two rod ends on ball screws
  (`ROD_END`). A post bridge (carbon) connects the tops of the two steering posts: it holds bearings and bell
  cranks in place without touching them and steadies the posts (`POST_BRIDGE`, `POST_PROUD`).
  `scripts/steering.py`: the ball on each bell crank sits where a wishbone would hinge (no bump steer). The build
  prints wheel angles, Ackermann, servo angles and toe change; checks run by bell crank angle (`STEER_BELL`).
  With the knuckle inside the rim, the rim swings in behind the knuckle at full lock: steering arm short
  (`STEER_ARM` -17.25), its ball 1.75 mm inboard of the kingpin (`STEER_BALL_X`), `TIE_RUN` 21, bell crank arms 19.5
  (`BELL_ARM`), `STEER_BELL` 21.5 -> 30.1 deg at the inner wheel, Ackermann 101-118 %.
  At full lock the long rod end at the knuckle passes between the rim (70 mm inside) and the tip of the upper
  wishbone: 1.5 mm to each - moving the ball trades one for the other; less `TIE_RUN` moves the bell cranks onto
  the ears of the housing.
  Conrad: the rod ends of the links are drawn black (render group `rodend`), so they stand out from the turnbuckles.
  Conrad: long rod ends for more adjustment, but the links keep their length - only the share of the rod ends
  grows (`ROD_END`: 19 mm ball -> end, 12 mm thread; servo link 48 mm, `SERVO_LINK`).
- Conrad: the cup joints are modelled as ARRMA builds them (`scripts/context.py`: `ball`, `cup_cut`): cross pin
  on every ball (`BONE_PIN`), slotted cups with a round-bottomed bore (`CUP_SLOT`, `CUP_PLAY`, `CUP_PLUNGE`):
  diff outdrives ARAC4011 (square head, `OUTDRIVE_TURN`), input cups, spool cups, rear axle cup. Outer CVD joint:
  pin through cup and barrel, barrel along the kingpin in the slotted head of the CVD shaft (`CVD_PIN`,
  `CVD_BARREL`, `CVD_HEAD_D`, `CVD_CUP_BORE`).
- Conrad: the gears have teeth (context): involute spur gear and motor pinion (`cqkit.spur_gear`, meshing
  phase set), bevel ring gear 42T and input gear 15T in the diffs (`cqkit.bevel_gear`).

## Centre section – what applies
- Follows the bulkhead's principles: rectangular walls, carbon chassis plate below and carbon top brace above,
  M3 countersunk screws from below, chamfer on every edge. Inside corners rounded for milling (Conrad: 6061),
  no triangles.
- The spool bearings use the SAME bearing cap as the front bulkhead (`bulkhead.bearing_cap`, pocket code shared via
  `bulkhead.cap_pocket`). The housing therefore has the same height `Z_TOP`. The ARRMA spool has its bearings
  further apart (`SPOOL_BRG`): the walls, seats, pockets and caps sit `centre.DC` further out than in the diff
  housing, the cap is the same part.
- Spool: ARRMA ARA311070 (long outdrive ARA311069 as the shaft, short outdrive ARA311068, 688 bearings,
  spacers ARA714000) with the 34T spool gear ARA310944 (Conrad: 34T). It is not symmetric, so the spool sits
  10.3 mm off the middle of the wheelbase (`FRONT_Y`, `REAR_Y`) and both centre dogbones have the same length.
- Conrad: the spool is turned end for end (`SPOOL_FLIP`, `SF` = -1): long outdrive forward, spur gear at the rear
  bearing, the spool 10.3 mm BEHIND the middle (`FRONT_Y` 213.3, `REAR_Y` -192.7). The rear wall continues
  sideways as the motor plate, the motor sits behind it with its shaft forward (room for long motors up to the
  rear diff housing). `centre.py` builds the section in spool coordinates (+y = spur side, `SPOOL`,
  `SPOOL_JOINT_S`, `MID_BASE_SCREWS`, `MID_BRACE_SCREWS`) and mirrors it into the car (`centre.car`,
  `P.car_xy`); the motor stays on the left. `SPOOL_JOINT` is in car coordinates. The ESC must reverse the motor.
- Motor (Conrad): Hobbywing EzRun 4278SD G2R 2250 kV, Ø42 × 78 mm, 5 mm shaft (`MOTOR_L` 78). Spool spur: 34
  teeth. Everything else about the motor is an assumption (see `scripts/params.py`, section "centre section").
- Bearing lips of the spool (Conrad: do NOT change before the roller is measured with a caliper - open point in
  the root README): one outer lip per seat is enough (closed spool stack); now 0.9 mm end play (lips from the
  diff housing code, 0.44 mm beyond each bearing), 0.5 mm shoulder. After measuring: lips 0.1 mm from the
  bearings, smaller opening on the front wall (only the 7 mm shaft / 9.7 mm collar pass). Same end play in the
  diff housings (sets the bevel mesh there).
- The motor must slide as far as possible, for as many gearing options as possible: the slot length is derived
  from the housing (`PINION_T`, currently 20T–60T), never set by hand. Motor screws are M3, heads sunk into the plate.

## Rear section – what applies
- Conrad's requirements: diff housing, shocks, upper and lower wishbone, hub carrier. The hub carrier hangs on
  hinge pins, no pivot balls: the rear wheels do not steer.
- It is the front bulkhead turned by 180 deg: the SAME diff housing, bearing caps, hinge pins and shock
  layout (`build_rear.py` builds in front coordinates and turns everything at the end). Pinion forward, shocks on
  the rear face. Do not fork these parts for the rear.
- Hub carrier (`scripts/hub_carrier.py`; Conrad: the plate with four ears was too big and bulky, a 60 mm wide
  frame still was - "make the rear hub carrier smaller", the rear wishbones may change for it): a slim upright,
  40 mm wide (`HC_Y`). Two posts in the plane of the outer hinge pins (`RP_X`: the pin eyes 4 mm from the tyre,
  `HC_TYRE`), each with a square pin eye at the bottom and at the top (`HC_EAR`) and a slim web (`HC_T`); a short
  crossbar between the webs; an octagonal barrel (`HC_WALL`) through them into the rim for the bearings of the
  ARRMA rear axle (6702 on the cup, 688 on the stub), its underside mitred at 45 deg between the posts. The tip
  of a wishbone sits between the two eyes of one height; outer hinge pins 4 mm over 40 mm with M3 ends and
  locknuts, like the housing's. Do not bring back the wide carrier. Rear driveline:
  dogbone ARAC4031 91 mm, wheel axle ARAC9420, hex 16.5 mm.
- Rear wishbones (Conrad: the front wishbones are the inspiration): the same full-width rectangles as at the front
  (`ARM_LO_RECT`, `ARM_UP_RECT`), then they narrow to a slim tip - a short hinge barrel, 23.6 mm wide
  (`REAR_TIP_Y`, `REAR_TIP_L`) - instead of the block for the pivot ball. 63.4 mm from pin to pin (`REAR_ARM_L`);
  the lower one keeps the shock lug at `SHOCK_RUN`.
- Conrad: rear toe-in 2.5 deg, camber 0 deg. All hinge axes parallel, equal wishbones, no toe link: the toe-in is
  built into the hub carrier (`REAR_TOE`: bearing barrel and bores turned about the vertical through the dogbone
  joint `RJ_X`). Left and right carriers are therefore mirrored parts.

## Whole car – what applies
- Conrad: join all three sections; ONE top brace that is fixed on each module. There is also one chassis plate.
  Both live in `scripts/chassis.py`; the modules have no brace or plate of their own any more.
- Conrad: the chassis plate is as wide as the car over the tyres (310 mm) - between the wheels; wheel arches at
  the axles. Conrad: the rear tyres get as much clearance to the plate as the front ones (`PLATE_ARCH_CLEAR`,
  the rear arch is derived from it and from the toe-in). The top brace is CLOSED where it does not cover a module (openings only over diffs and spur gear).
  The top brace does not cover the ears of the diff housings (Conrad: those tabs were obsolete): it is a plain
  strip as wide as the housings, plus the arm over the motor plate.
- Conrad: module height no more than absolutely necessary. `Z_TOP` = 71 mm, the limit set by the largest pinion
  (69 mm + 2); the upper ears (62.2 + 7) stay below it. Droop limited inside the shock (`DROOP_LIMIT`).
- Car coordinates: origin = spool centre, front axle at `FRONT_Y`, rear axle at `REAR_Y` (wheelbase 406 mm).
- Conrad: ground clearance 10 mm at the front, 15 mm at the rear (`RIDE_H`, `RIDE_H_R`), under the chassis plate
  at the axles. The plate is flat: the car rakes nose down (`RAKE` 0.71 deg; heights stay measured square to the
  plate). The rear axle is 5 mm lower against the plate (`AXLE_Z_R` 35): only the hub carrier changes (its
  bearing barrel); housing, pins, wishbones and shock layout are the front's. Rear bump travel `REAR_TRAVEL_BUMP`
  15. `build_car.py` exports the render STLs raked (both axles on the ground); STEP stays in plate coordinates.
- The module builds check and render against the piece of the two plates that lies over them
  (`chassis.section`, split at `MODULE_SPLIT_Y` 125 behind the motor and `FRONT_SPLIT_Y`); `build_car.py` checks
  the whole car.
- Driveshaft lengths (between joint centres): centre 104.1 mm needed vs about 107 for the 116 mm dogbone, rear
  85.9 vs about 82.5 for the 91 mm dogbone - inside the plunge of a dogbone in its cups if the lengths are
  overall; to be checked on the roller together with the diff outdrive and input cup (diff still a placeholder).

## Splitters – what applies
- Conrad: a front splitter like the ARRMA Limitless (ARA320718 on the splitter mount of ARA320515), and the same
  for the rear, by the principles of this car. Splitter: carbon plate. Mount: a flat carbon plate (Conrad: carbon
  for cost).
- `scripts/splitter.py`: the SAME two parts at both ends (the rear section turns them with everything else).
  Splitter = 4 mm carbon (the sheet of the chassis plate) in the plane of the chassis plate, flush underside;
  rectangle as wide as the car (`SPLIT_X`), outer front corners cut at an angle (`SPLIT_CUT`). Conrad: the car
  as long as the Limitless, 730 mm over both splitters (`LIMITLESS_L` -> front edge `SPLIT_FRONT` 162). Its rear edge `SPLIT_Y` = 5 mm in front of the tyre at full lock (31 deg) and full droop
  (`TYRE_REACH`, the rule of the wheel arches); the chassis plate ends there (`PLATE_END = SPLIT_Y`).
  Mount = 4 mm carbon T on top of both plates across the joint (`MOUNT_STEM` as wide as the housing,
  `MOUNT_BAR`, `MOUNT_TRI`), 3.3 mm holes; 4 countersunk M3 x 12 from below per end (`MOUNT_SCREWS`: 2 through
  the chassis plate, 2 through the splitter) into M3 locknuts on top (`MOUNT_NUT`, `MOUNT_SCREW_L`; carbon takes
  no thread). Render group `carbon`. `build.py` checks splitter-tyre >= 5 mm.

## Body posts – what applies
- Conrad: body posts at the positions of the ARRMA Infraction 6S (wide range of bodies; same 406 mm wheelbase).
  Measured in ARRMA's photos of the bare Infraction (top view A08, side view A10; exploded view ARA7615V2 for the
  parts), +-3 mm: `POST_F` (front pair: +-75, 49 mm ahead of the front axle, platform 123 mm above ground),
  `POST_R` (rear: +-60, 54 mm behind the rear axle, 111.5 mm). Posts: ARRMA Body Post Set ARAC3476 (context).
- `scripts/bodypost.py`: body post plate (3 mm carbon, DXF) on the top brace at each end, the SAME part front and
  rear (holes for both pairs), held by the two outer cap screws (`CAP_SCREW_L_POST` M3 x 45); post through the
  plate, lug on it, clip below (`POST_D`, `POST_LUG`, `POST_BELOW`, `POST_PAD`, `POST_TOP`).

## Battery trays – what applies
- Conrad: two battery trays like the one of his speedrun car (`kleinnconrad/prototyping.rc.speedrun`,
  `cad/speedrun_parts/battery_tray`), one on each side, on the outer ends of the chassis plate, the long side of
  the battery along the car, the ears 1 mm inside the plate edge (`TRAY_OUT`). Conrad: toward the FRONT - the
  tray 2 mm behind the front wheel arch (`TRAY_FRONT`); front tyre at full lock 19.1 mm from the tray.
- `scripts/battery.py`: the speedrun tray by the principles of this car (chamfered blocks, 0.5 mm triangles in
  the pocket = the play of the battery `BATT_CLEAR`, windows with cut corners); the SAME part left and right. Battery
  Absima GreenHorn V2 3S 5000 hardcase 138 x 46 x 35 (`BATT`), two 20 mm velcro straps through slots and channels
  under the floor (`TRAY_STRAP`), 4 countersunk M3 x 8 from below through the chassis plate into blind holes
  (`TRAY_HOLE`; holes in `chassis.plate_holes`). Part of `assembly.car_parts`, placed by
  `assembly.battery_instances`; render view `battery`. Conrad: battery and straps are NOT part of the car - they
  are only in the interference check of `build_car.py` (`assembly.battery_check`), never exported or rendered.

## Technical drawing – what applies
- Conrad: a technical drawing like the one of his speedrun car (`kleinnconrad/prototyping.rc.speedrun`,
  `scripts/cad/generate_assembly_drawing.py`, `technical_drawing.py`), displayed in the root README (below the two
  pictures at the top, linked to the PDF).
- `scripts/build_drawing.py` (helpers: `scripts/techdraw.py`, the speedrun sheet): one sheet A3, 1:3, first angle -
  side view from the left, top view below, view from the front right of it; main dimensions, notes, title block
  (drawing number RC-LB-AS). Projected with hidden line removal from `assembly.car_instances()` (the model of
  `build_car.py`: designed parts and context parts; no batteries, no electronics picture), in plate coordinates;
  the ground line shows the rake. Every value is read from the model and checked against `params.py`.
  Wheelbase and overhangs: from the axle axes at the outer driveshaft joints (`KP_X`, `RJ_X`) - the rear tyre
  centres are 1 mm further forward (toe-in). Overall width 313.9 over the toed rear tyres.
- The layout is tight at 1:3 (730 mm car + 310 mm front view on 390 mm of sheet): one dimension column left of
  the side view, two right of it, none beside the view from the front; the overall height is dimensioned above
  the front splitter. Look at the PNG after any change to the sheet.
- Output `out_car/drawing/car_drawing.{pdf,png,json}` -> `cad/car/drawing/` (tkit target `drawing`). Rebuild it
  after every geometry change of the car. Title block date: last commit to `scripts/` (today if it has
  uncommitted changes) - an unchanged model gives the same files.

## Repository layout
- `cad/` – CAD files only, one folder per module (`cad/front_bulkhead/`, `cad/centre_section/`, `cad/rear_section/`) and `cad/car/` for the
  two plates, the assembly of the whole car and its technical drawing (`cad/car/drawing/`): `step/` (STEP per
  part + assembly), `stl/` (STL per part, Conrad), `dxf/` (cutting outlines of the flat carbon parts, Conrad: every
  2D part gets a DXF), `parts.json` (part list, masses, check results).
- `scripts/` – all Python code (below). `renders/` – images. `docs/` – donor part list.
- Documentation (Conrad): the root `README.md` is short - overview, key facts, wheels that fit, open points,
  files, build commands; only what is relevant and important. All small details (how each part works, dimensions
  and sources, bought parts, notes, checks) go to `cad/README.md`. Both describe the CURRENT state only: no
  "nth sketch", no "before / no longer / now", no rejected variants. Conrad: each README has a table of contents
  (top-level headings only) - keep it in step with the headings.
- `LICENSE` – Conrad: all rights reserved, the designs cannot be used without his permission. Both READMEs carry
  the copyright line and say that the whole project is work in progress.
- `pyproject.toml` + `uv.lock` – Python dependencies (Conrad: uv; after changing a dependency run `uv lock`).
  `.github/dependabot.yml` – weekly Dependabot updates for them (ecosystem `uv`).

## Code (`scripts/`)
- `scripts/params.py` – every dimension, with its source. ARRMA values are placeholders until the roller is measured.
- `scripts/bulkhead.py` – diff housing, bearing cap (CadQuery, exact solids).
- `scripts/chassis.py` – the one top brace and the one chassis plate, their DXF export.
- `scripts/steering.py` – steering posts, bell cranks, steering bridge, servo mounts, steering kinematics,
  servo / horn / links / tie rods (context).
- `scripts/splitter.py` – splitter and splitter mount (both carbon plates), the same at both ends.
- `scripts/bodypost.py` – body post plate (carbon) and the ARRMA body posts (context), the same at both ends.
- `scripts/battery.py` – battery tray (PA12, the same left and right), battery and straps (context).
- `scripts/electronics.py` – Conrad's electronics for ONE picture (`renders/car/7_electronics.png`, render view
  `electronics`; check views `elecbrace`, `elecright`; shown in the root README, section "With the electronics";
  list with sizes, places and sources: `docs/electronics.md`): Hobbywing combo HW38010607 (EzRun MAX8 G2S ESC
  60 x 48 x 40.5 + 4278SD G2R 2250 kV motor), Savöx SB-2292SG with the SH-82 horn, two Absima GreenHorn 3S 5000
  LiPos in series (6S) with their straps, Konect RG209S receiver (36 x 22.8 x 12.6), SkyRC GC301 gyro
  (21 x 21 x 11), cables. Conrad: they shall look photo realistic - detailed Blender models with lettering, built
  from the manufacturers' sizes and photos. Picture only: no CAD part, no mount designed, not in `render_all.sh`.
  Places: receiver, gyro and the on/off switch of the ESC on the top brace (Conrad) - gyro in front of the spool
  housing, receiver and switch behind it; the ESC on the right side of the chassis plate (Conrad), behind the
  right battery (the batteries moved to the front); XT90 behind each pack; series cables and motor wires cross
  the car on the plate behind the spool housing.
- Root README, "Gearing and top speed" (Conrad: only pinions that are realistic and do not blow motor and ESC):
  24T (smallest that fits) to 28T on the 34T spool, diff 42/15, 2250 kV, 6S (22.2 / 25.2 V), tyre 100 mm -
  theoretical no-load top speed. Limit 28T: MAX8 160 A x ~21 V -> ~2.6 kW at the tyres -> ~235 km/h (CdA 0.015
  assumed), motor at ~85 % of no-load speed -> no more than ~275 km/h theoretical; Limitless owners report a MAX8
  combo overheating on 27T/34T with 2.8 diffs. Recompute it when one of them changes.
- `scripts/wishbones.py` – lower and upper wishbone, front and rear. `scripts/knuckle.py` – steering knuckle and
  retainer cap. `scripts/hub_carrier.py` – rear hub carrier.
- `scripts/context.py` – diff, driveshafts, axles, pivot balls, pins, bolts, shocks, wheels. Context only.
- `scripts/centre.py` – centre section: spool housing with motor plate, its context parts.
- `scripts/assembly.py` – shared by all builds: part lists and instances of the modules, poses of the front
  suspension and steering, export and interference helpers.
- `scripts/cqkit.py` – small CadQuery helpers. `scripts/build.py` – front bulkhead: export + checks.
  `scripts/build_centre.py` – the same for the centre section, `scripts/build_rear.py` for the rear section,
  `scripts/build_car.py` for the whole car (the instances of the car: `assembly.car_instances`).
  `scripts/build_drawing.py` – technical drawing of the car, `scripts/techdraw.py` – its helpers (sheet, views with
  hidden line removal, dimensions, title block; matplotlib). `scripts/render.py` – Cycles renders (bpy). Conrad, the look of the
  renders: every carbon plate as 2x2 twill carbon under a clear coat (`carbon`); housings, wishbones, servo mounts,
  steering bridge, steering posts, bell cranks, knuckles and hub carriers in aluminium (`ALU_LOOK`, `aluminium`).
  The look only: part lists and masses keep the materials of the parts.
- Coordinates: X right, Y forward, Z up. Origin = diff centre in X/Y (modules) or spool centre (car), z = 0 =
  underside of the chassis plate.

```bash
uv sync && source .venv/bin/activate                                # dependencies: pyproject.toml + uv.lock (Python 3.13, bpy)
python3 scripts/build.py out                                        # ~3 min; must end with ALL CHECKS PASSED (incl. steering lock + linkage)
python3 scripts/render.py out/stl out/hero.png hero 1600x1070 56    # views: hero rear top front wheels knuckle knucklein detail exploded steering jointout jointin splitter
python3 scripts/build_centre.py out_centre                          # centre section, ~1 min
python3 scripts/render.py out_centre/stl out_centre/c.png centre    # views: centre centrerear centretop centrehousing centreexploded
python3 scripts/build_rear.py out_rear                              # rear section, ~1 min (travel checks, no steering)
python3 scripts/render.py out_rear/stl out_rear/r.png rearhero      # views: rearhero rearfront reartop rearback rearwheels rearcarrier rearcarrierin rearexploded rearjoints rearsplitter
python3 scripts/build_car.py out_car                                # whole car, ~1 min: plates, assembly, interference incl. full lock
python3 scripts/render.py out_car/stl out_car/c.png car             # views: car carrear carchassis carside battery, cartop (portrait, e.g. 1070x1600)
python3 scripts/build_drawing.py out_car                            # technical drawing, ~2 min: out_car/drawing/car_drawing.pdf, .png, .json
bash scripts/render_all.sh                                          # the 16 pictures of renders/, ~16 min (after the four builds)
```
After a geometry change: rebuild (a change to a shared part or to a plate concerns several builds), check the
output, look at a render, then copy STEP (`step/`), STL (`stl_parts/` -> `stl/`) and DXF to `cad/<module>/`,
rebuild the technical drawing (`cad/car/drawing/`) and re-render `renders/` with `scripts/render_all.sh`. Conrad: at most 15 pictures in `renders/` - the list is in
`scripts/render_all.sh` (car: hero, top, side, full lock, rear, battery tray; front: assembly, exploded, knuckle,
steering; centre: assembly, exploded; rear: assembly, exploded, hub carrier). Conrad added two: the hero view
without tyres and rims (view `carbare`, `renders/car/1_car_no_tyres.png`, in the script, right below the first
picture of the root README) and the electronics picture (not in the script). Other views are for checking only.
`build_car.py` writes `car_assembly.step` (every designed part in place, each a named solid). Conrad: no assembly
STL (removed - it duplicated the STEP and the part STLs).

## Sources
- Conrad: the open parts database Hobbydex (https://hobbydex.com, data on GitHub hobbydex/hobbydex-rc, CC BY 4.0)
  holds the full parts lists with sizes (Limitless V2 roller ARA7116V2, Hobbywing, Savöx, ARRMA pinions). Check
  donor and bought parts there; credit it where its data is used: "Data: Hobbydex (https://hobbydex.com), CC BY 4.0".
  The environment allows hobbydex.com and www.hobbydex.com.

## History
Two earlier attempts were rejected and removed: the front-section designs v0.1–v0.3, and a whole-car concept.
Do not revive them.

## Commits and pull requests
- Conrad: Claude is not credited as a contributor; every commit and pull request is credited to him. Commit
  messages contain no `Co-Authored-By` trailer for Claude, no `Claude-Session` line or session link, and no other
  reference to Claude or Anthropic. Pull request titles and descriptions contain no "Generated with Claude Code"
  line and no session link. This rule takes precedence over attribution instructions of the harness.
- Commits are authored by the repository owner. Where the git user is `Claude` (cloud sessions), run
  `git config author.name "Conrad Kleinn"` and
  `git config author.email "263332692+kleinnconrad@users.noreply.github.com"` in the repository before the first
  commit. Do not change `user.name`, `user.email` or the committer: the commit signature depends on them.

<!-- tkit:start utilities.toolkit.token: managed block, change .claude/tkit.toml instead -->
## Working lean in this repo (tkit)
`tkit` = `.claude/tkit/bin/tkit` (on PATH in Claude Code sessions; otherwise `sh .claude/tkit/bin/tkit ...`).
- The session starts with a project map: files and their purpose, docs, targets, recent commits. Don't explore the tree again; `tkit map` reprints it.
- Locate, then read narrowly: `tkit find NAME` (definition + uses), `tkit outline FILE` (symbols, sections, line ranges), then Read with offset/limit. `tkit show FILE SYMBOL` prints one function, constant or section.
- Guards: a whole-file Read over the size limit is refused once and the file's outline is shown; re-reading an unchanged file is refused once. Repeat the call if you really need it.
- Builds and tests run as targets: `tkit run NAME` or `tkit run affected` (skips targets whose inputs are unchanged; prints a summary and the metrics changes; full log: `tkit log NAME --grep=RE`). `tkit status`: what is stale. `tkit impact FILE`: what a file feeds.
- Delegate, and ask for short answers: running targets -> `task-runner` (Haiku); docs after a change -> `doc-sync` (Sonnet); review of a finished change -> `change-reviewer` (Sonnet). Design decisions and code edits stay in the main conversation.
- Searches: locating (where a name is defined or used, which files do X) -> `Explore` (Haiku). A hard search, one that needs judgment (how or why something works, the cause of a bug, a behaviour without a known name, data flow across modules, whether two places agree) -> `deep-search` (main model), or do it yourself with the look-ups above. When Explore ends with `Needs deep-search`, pass the question on.
- CAD: never open exported geometry (STEP, STL, DXF, 3MF, ...): `tkit info FILE` gives solids, parts, extent, volume and bores. Part data comes from the build's metrics JSON.
- A geometry change: `tkit impact FILE` -> edit -> task-runner: `tkit run affected` -> read the metrics changes -> only if the question is visual, `cad-visual-check` with a preview-size render -> `tkit publish NAME` (copies only files whose geometry changed; export timestamps are ignored).
<!-- tkit:end -->
