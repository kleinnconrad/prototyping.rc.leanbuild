# CAD: design details

Every designed part of the car, module by module: how it works, its dimensions and where they come from, the
bought parts it needs, and what to check before ordering. The overview is in the [root README](../README.md);
every dimension is in [`scripts/params.py`](../scripts/params.py), the ARRMA part numbers are in
[`docs/donor_parts.md`](../docs/donor_parts.md).

> **Work in progress:** no part has been built or tested yet, and every part may still change.
> **© 2026 Conrad Kleinn ([@kleinnconrad](https://github.com/kleinnconrad)). All rights reserved:** the designs may not be used
> without permission ([LICENSE](../LICENSE)).

**Contents**

- [Files](#files)
- [Whole car: chassis plate and top brace](#whole-car-chassis-plate-and-top-brace)
- [Front section: bulkhead, wishbones, steering knuckle, steering](#front-section-bulkhead-wishbones-steering-knuckle-steering)
- [Centre section: spool housing with motor mount](#centre-section-spool-housing-with-motor-mount)
- [Rear section: diff housing, wishbones, hub carrier, shocks](#rear-section-diff-housing-wishbones-hub-carrier-shocks)
- [Splitters: front and rear](#splitters-front-and-rear)
- [Body posts: where the Infraction 6S has them](#body-posts-where-the-infraction-6s-has-them)
- [Battery trays: two LiPos toward the front](#battery-trays-two-lipos-toward-the-front)
- [Wheels: what a wheel must have to fit](#wheels-what-a-wheel-must-have-to-fit)

## Files

| folder | holds |
|---|---|
| `car/` | chassis plate, top brace, battery tray; the assembly of the whole car; its technical drawing |
| `front_bulkhead/` | front section: diff housing, wishbones, knuckles, steering, splitter, body post plate |
| `centre_section/` | spool housing with motor plate |
| `rear_section/` | rear section: diff housing, wishbones, hub carriers, splitter, body post plate |

In each folder: `step/` (one STEP per part, and the assembly of the module), `stl/` (the same parts as STL),
`dxf/` (cutting outline of every flat part) and `parts.json` (part list with masses, sizes and the results of
the checks). A part that is used in two modules is in both folders under the same name.

- **The whole car assembled:** `car/step/car_assembly.step` holds every designed part in its place, each as its
  own named solid.
- **The technical drawing of the car:** `car/drawing/car_drawing.pdf` (one sheet A3, 1:3), the same sheet as
  `car_drawing.png` and its main dimensions as `car_drawing.json`
  (see [Technical drawing](#technical-drawing)).
- **DXF files** hold the outline, the openings and every bore as a circle. Countersinks are not in the DXF; they
  are in the STEP and STL files.
- **Coordinates:** x to the right, y forward, z up; z = 0 is the underside of the chassis plate. The origin is
  the diff centre (modules) or the spool centre (car).
- Bought parts (diff, driveshafts, shocks, wheels, servo, motor, screws) are drawn for the checks and the
  renders only; they are not in the CAD files.

## Whole car: chassis plate and top brace

| | |
|---|---|
| ![](../renders/car/5_rear.png) | ![](../renders/car/3_side.png) |
| ![](../renders/car/2_top.png) | ![](../renders/car/4_full_lock.png) |

### How the modules are joined
- **Chassis plate** (4 mm carbon, 528 × 310 mm): one plate under all three modules. Between the wheels it is as
  wide as the car over the tyres, 310 mm. At the axles it is 92 mm wide, because wheels and lower wishbones move
  through the plane of the plate. Each of the four wheel arches has a stabilising triangle of 26 mm in its inside
  corner. The front arches reach 72 mm behind the axle, the rear ones 74 mm in front of the axle. Both leave the
  same clearance: 22 mm between tyre and plate seen from above with the wheels straight. The plate ends 61 mm
  beyond each axle, where the splitters begin.
- **Bores in the chassis plate:** 30 countersunk M3 from below. 4 for each diff housing, 6 for the spool
  housing, 2 for the steering posts, 2 for the servo mounts, 2 at each end for the splitter mount, 4 for each
  battery tray.
- **Top brace** (3 mm carbon, 466 × 109 mm): one strip from the front diff housing to the rear one, 54.5 mm
  wide. It covers the housings, not their ears; over the motor plate it has one arm to the side. It is fixed
  on each module with the screws that also clamp the bearing caps: 4 on the front housing, 4 on the spool
  housing, 4 on the rear housing, and 2 more into the motor plate. All three housings have the same height, so
  the brace is flat.
- **The top brace is closed between the modules.** It has openings only where it covers a module: one over each
  diff, one over the spur gear.
- Chassis plate, the three housings and the top brace form a closed box from axle to axle.
- **Ground clearance (Conrad): 10 mm at the front, 15 mm at the rear,** under the chassis plate at the axles.
  The plate is flat, so the car stands nose down by 0.7°. The rear axle sits 35 mm above the underside of the
  plate, the front axle 40 mm: the hub carriers hold the rear bearings 5 mm lower. The housing and the hinge
  pins are the same parts at both ends, and at ride height the wishbones are level at both ends.
- **Positions:** the ARRMA spool is not symmetric (one outdrive is the long shaft). It is turned end for end, with
  the long outdrive forward, so it sits 10.3 mm behind the middle of the wheelbase (406 mm, as the Limitless):
  then both centre dogbones have the same length. The front axle is 213.3 mm in front of the spool, the rear axle
  192.7 mm behind it. The motor lies behind the spool on the left, its shaft forward; the steering servo lies
  across the car right of the centre, behind the front diff housing and the steering bridge.

### Height of the modules: 71 mm, as low as the parts allow

All three housings are 67 mm tall (top at 71 mm above the underside of the chassis plate). What limits it:

| what | needs | note |
|---|---|---|
| largest pinion of the centre section (60T) | 69 mm | the top brace lies 2 mm above its tips |
| upper ears (upper hinge pin at 61.0 mm) | 68.0 mm | the hinge heights follow from the knuckle inside the rim |
| ring gears of the diffs | 58 mm | no limit at the moment |

**The shocks** do not set the height. The roller has two sets: 77 mm at the front (ARA330627) and 87 mm at the
rear (ARA330628). Each shock sits between the two hinge heights and the lug on the lower wishbone: 63.0 mm long at
ride height, at the front 59.1 mm at full compression and 68.5 mm at full droop.
- **The front shock has to compress to 59.1 mm,** 17.9 mm shorter than extended; the rear one to 55.1 mm, 31.9 mm
  shorter than its 87 mm. ARRMA publishes the lengths but no stroke: measure it on the roller.
- **The droop is limited to 15 mm inside the shock** (a spacer on the shaft, 8.5 mm long at the front).

### Parts (`cad/car/`)

| file | part | material | size | mass |
|---|---|---|---|---|
| step/top_brace.step, dxf/top_brace.dxf | top brace | 3 mm carbon | 466 × 107 | 109 g |
| step/chassis_plate.step, dxf/chassis_plate.dxf | chassis plate | 4 mm carbon | 528 × 310 | 658 g |
| step/battery_tray.step, stl/battery_tray.stl | battery tray (2×, the same part left and right) | MJF PA12 | 57 × 154 × 12 | 24 g each |

The DXF files hold the outline, the openings and every bore as a 3.3 mm circle. The countersinks on the underside
of the chassis plate are not in the DXF; they are in the STEP and STL files.

All designed parts together weigh about 2.0 kg
(front 555 g and rear 524 g, each with 214 g of splitter and mount and 22 g of body post plate; centre 112 g; the
two plates 767 g, the two battery trays 48 g). Over both splitters the car is 730 mm long, as long as the
Limitless.

### Notes
- **The chassis plate is heavy:** 658 g. A 3 mm plate would weigh about 494 g.
- **Driveshaft lengths** (between the joint centres): the centre dogbones need 104.1 mm; the ARRMA 116 mm dogbone
  has about 107 mm if 116 is its overall length - it sits 1.5 mm deeper in each cup. The rear dogbones need
  85.9 mm; the ARRMA 91 mm dogbone has about 82.5 mm - it sits 1.7 mm further out of each cup. Both are inside
  the plunge of a dogbone, but the diff (input cup, outdrives) is still a placeholder: check on the roller.
- **The chassis plate does not fit a 500 mm carbon sheet:** it is 528 mm long. The top brace (466 mm) does.
- **On the wide chassis plate** stand motor, servo and the two battery trays; speed controller and receiver are
  not placed yet.
- **The top brace is thin for its length.** With the chassis plate it forms a box; alone it is a 3 mm strip.
- Not designed yet: electronics (speed controller, receiver), bumper, wing.

Checks run by `scripts/build_car.py`: both plates and the battery tray are valid solids; no overlap between any
two of the 120 parts of the car, straight ahead and with the bell cranks at both ends of their travel. The two
batteries and their straps are in this check as well, although they are not part of the car. At full lock the front tyres
stay 22 mm away from the chassis plate. It also prints the driveshaft lengths the car needs.

### Technical drawing

[![technical drawing of the car](car/drawing/car_drawing.png)](car/drawing/car_drawing.pdf)

One sheet A3, scale 1:3, first angle projection: side view from the left side of the car, top view below it, view
from the front right of it. `scripts/build_drawing.py` projects the views from the model of the car build with
hidden line removal: the 55 designed parts and the donor and bought parts that are drawn with them (driveline,
shocks, body posts, wheels, motor, servo, screws). Batteries, speed controller, receiver and cables are not shown.

- **Plate coordinates:** the chassis plate lies level on the sheet and heights are measured from its underside.
  The ground is the line under the tyres; it shows the rake of 0.71°.
- **Dimensioned:** overall length and height, top brace, axle heights and ground clearance at both axles, caster;
  front overhang, wheelbase and rear overhang; the body posts and the spool from the axles; width of the chassis
  plate, spacing of the body posts, rear toe-in; kingpin axes, track and width over the front tyres.
- **Wheelbase and overhangs** are measured from the wheel axles at the outer joints of the driveshafts: the rear
  wheels are toed in about these joints, so the centres of the rear tyres are 1 mm further forward.
- **Overall width:** 313.9 mm over the rear tyres, because they are toed in; chassis plate, splitters and front
  tyres are 310 mm wide.
- **Every value is read from the model** (bounding boxes of the parts, axle and kingpin axes) and compared with
  `scripts/params.py`; the build fails if one differs by more than 0.05.
- **Date in the title block:** the date of the last commit to `scripts/`, so that a rebuild of an unchanged model
  writes the same files; today's date while `scripts/` has uncommitted changes.

## Front section: bulkhead, wishbones, steering knuckle, steering

![front section](../renders/front_bulkhead/1_assembly.png)

| | |
|---|---|
| ![](../renders/front_bulkhead/2_exploded.png) | ![](../renders/front_bulkhead/3_knuckle.png) |
| ![](../renders/front_bulkhead/4_steering.png) | ![](../renders/car/4_full_lock.png) |

Diff, driveshafts, axles, pivot balls, pins, shocks, wheels, servo, servo horn, links, ball screws, bearings and the
sleeves and washers of the bridge are context only. The images show the front part of the chassis plate and of the top brace; the steering is shown without the top
brace, and the last image is the whole car at full lock, from above. Ring gear and
input gear of the diff are drawn with their teeth (42T and 15T bevel gears); the rod ends are drawn black. The
cup joints are drawn as ARRMA builds them (below).

### How it works
- **Diff housing** (MJF PA12): a rectangular frame, open at the top and at the bottom. The carbon chassis plate
  closes it below, the carbon **top brace** closes it above. The brace has a rectangular opening over the diff.
- **Diff bearings** (688, 8 × 16 × 5, as ARRMA uses in the Limitless diff) sit in the side walls, held by a lip
  on the outside as in the T410R bulkhead. The upper half of
  each seat is a rectangular **bearing cap** in a pocket of the side wall, clamped by the top brace. The outer 3 mm
  of the wall stay in one piece; a U-slot in them lets the outdrive pass when the diff is lifted out. The cap has
  a 1.6 mm chamfer on the three bottom edges that sit on the floor of the pocket and 2.5 mm on its two outer
  vertical edges, so the same cap also fits the rounded pockets of the milled spool housing.
- **Edges and corners:** every outer edge of the printed parts has a 0.6 mm chamfer. Every inside corner has a
  stabilising triangle: 3 mm at the ears and their stabilising rectangles and around the pinion block, 2.5 mm in
  the corners of the cavity and on the knuckle. The carbon plates have their outer corners cut flat, a triangle
  in every inside corner and a 0.4 mm edge break.
- **Screws, all M3:** four countersunk screws from below fix the housing to the chassis plate, one in each
  corner, into heat-set inserts. Four M3 × 40 from the top go through the top brace and the bearing caps into
  inserts in the side walls. Side walls are 10 mm, front and rear walls 8 mm thick.
- **Ears:** the front and rear walls continue sideways as four rectangular ears with a stabilising rectangle at
  the foot. Each ear carries the lower and the upper hinge pin.
- **Hinge pins: plain 4 × 60 mm steel pins,** as long as the two ears are wide over their outer faces (cut from
  4 mm silver steel or hardened pin stock). No head, no thread.
- **Pin plates hold them** (2 mm carbon, DXF): a plate on the outer face of each ear covers the ends of both
  pins, the lower and the upper one. One M3 countersunk screw holds it, into an insert in the ear between the two
  pins. Four plates per housing, all the same part, four screws.
- **Only the upper pins have an M3 end** for the shock (a turned part, 4 × 60 + M3 × 22). The step from 4 to 3 mm
  sits at the outer face of the front ear, behind the pin plate: the plate holds that pin as well.
- **Shocks on the front face, on their own ball ends.** The ARRMA shocks have a composite ball with a 3 mm bore
  in the eye of the cap and of the rod end (ARAC3029). Upper end: the M3 end of the upper hinge pin goes through
  a 6 mm sleeve from the pin plate, through the ball, a washer and a locknut. The nut clamps pin plate, sleeve and
  ball against the shoulder of the pin. Lower end: an M3 screw with a washer through the ball and a 2 mm sleeve
  into the insert in the lug of the lower wishbone. No shock tower.
- **Wishbones** (MJF PA12): flat 8 mm plates made of rectangles and triangles. Each ends in a block with an M6
  thread; the pivot ball is screwed in horizontally, as on the ARRMA arms. Each is the same part left and right.
  Both narrow toward the tip (rectangle + triangle): at full lock the rim swings in beside the tips.
- **Limitless layout: the knuckle sits inside the wheel.** The ARRMA CVD is 94 mm between its joints; its outer
  joint is the kingpin, so the kingpin sits 120.2 mm from the centre, 7 mm inside the inner face of the tyre.
  The ARRMA axle and hex then put the hub seat of the wheel 5.9 mm outboard of the middle of the tyre. Scrub
  radius 13.8 mm.
- **Hinge heights follow from the rim:** the knuckle has to fit in a rim of 70 mm inside (see Wheels), so
  the pivot balls sit 21.75 mm from the axle along the kingpin. The wishbones
  stay level: lower hinge pin 19.0 mm, upper one 61.0 mm above the plate underside. The wishbones are 81.9 mm
  from hinge pin to ball.
- **Caster: 15°.** The hinge pins stay level. The pivot ball of the lower wishbone sits 6 mm in front of the
  axle, the one of the upper wishbone 6 mm behind it, so the line through the two balls leans back by 15° and
  passes through the centre of the axle. On the ground it meets the road 11 mm in front of the tyre contact.
  The caster stays 15° over the whole suspension travel.
- **Steering knuckle** (MJF PA12 or metal print), built like the ARRMA pivot ball upright: a plate inside the
  wheel, tilted back by the caster, with a socket for a pivot ball at the bottom and at the top, the wheel
  bearings in the middle and a steering arm behind the axle. Screwing a ball in or out sets the camber.
- **Wheel bearings: ARRMA's own pair,** because that is what the ARRMA CVD axle is made for. A **6702 (15 × 21 ×
  4)** sits on the cup of the axle, in a block in the plate right at the kingpin; it goes in from the inboard
  side. A **688 (8 × 16 × 5)** sits on the 8 mm stub against the hex, in a block on the wheel side; it goes in
  from there. Each is pressed against a lip 1 mm high. Two 688s do not fit: between the cup and the hex the
  stub is free for only 8 mm.
- **Toe 0°, camber 0°.** The toe is set with the steering links, the camber with the pivot balls.
- **Mounting the knuckle:** on the wheel side each socket is as wide as the ball, so the ball goes in from
  there; a square **retainer cap** (21 mm, with cut corners so that it fits in the rim) with two diagonal M3
  button head screws closes it. On the inboard side only the stud of
  the pivot ball passes, through a slim bore.
- **What the caps are for:** the slim bore stops the knuckle from moving outward. The cap stops it from sliding
  inward along the stud; without it the knuckle would have about 8 mm of play. Each cap has a square opening of
  6 mm in its middle, with a triangle in each corner: the head of the pivot ball screw is visible, and a hex key
  reaches it to set the camber with the cap in place. Around the opening the cap still covers the ball.
- **Steering angle: 30° both ways,** checked at ride height, at full compression (+10 mm, chassis plate on the
  ground) and at full droop (−15 mm). Two features make room for it.
  The bore for the stud is slim at the ball and widens toward the wishbone like a fan: 37° to each side for the
  steering, 20° up and down for the suspension travel. The knuckle turns around the fixed stud inside this fan;
  around the bore the socket stays closed and holds the ball. The bore is 9 × 8 mm at the ball and 19 × 13 mm
  at the inboard face of the plate, 6.5 mm further in. And the plate is a wedge in plan: 11 mm wide at
  its inboard face, 23.5 mm at the ball plane, so its corners stay clear of the wishbone tips.
- **Driveshafts: ARRMA CVD ARAC3983** (94 mm between the joints), with the CVD axle ARAC3980 (8 × 33.5 mm) and
  the 17 mm hex ARA311035 (14.6 mm, with an outer thread for the wheel nut). The inner end is a ball with a
  cross pin in the outdrive cup of the diff.
- **Cup joints, as ARRMA builds them.** Every ball (inner end of the CVD, both ends of the dogbones) carries a
  cross pin 2.5 × 12 mm square to its shaft. Every cup (outdrives of the diffs, input cups, the two cups of the
  spool, the cup of the rear axle) has a bore with a round bottom for the ball and two opposite slots, 3 mm wide
  and open at the end, in which the pin drives and slides (2 mm of plunge past the joint). The diff outdrives
  (ARAC4011) have a square head with turned corners; they turn inside the 15 mm opening of the bearing lips.
  **Outer CVD joint** (ARAC3990): the pin 2.5 × 14.8 crosses the cup of the CVD axle and a barrel Ø6 × 8.5. The
  barrel turns in the bore of the head of the CVD shaft, a ball flat at the barrel ends and slotted for the pin.
  The barrel lies along the kingpin, so the axle steers about it, and the pin swings in the slot of the head;
  the inner wheel bearing sits over the pin and keeps it in. Sizes from the product photos (±1 mm); the diff is
  still the placeholder, its cups have its size.

### Steering: posts, bell cranks, bridge – with Ackermann geometry

The layout follows the steering of Conrad's speedrun car
([prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun), `cad/generic_parts/steering`),
adjusted to this build.

- **Two steering posts** (MJF PA12 or metal print) stand on the chassis plate behind the diff housing, 75.5 mm
  apart, 62 mm behind the axle. They are square columns of 15 × 15 mm, 41 mm tall, and lift the bell cranks above the centre driveshaft.
  On top each has a shoulder for the lower bearing and an 8 mm pin for the two bearings.
- **A bell crank** (MJF PA12) turns on each post in two bearings 688. One bearing is pressed in from below, one
  from above; a lip of 1 × 1 mm divides them. The bell crank is a plain rectangle of 23 × 49 mm, 11 mm tall,
  with two arms of 19.5 mm and its three holes in line: no front and rear, the same part on both sides. The front
  arm carries the ball screw for the steering link, the rear arm the joint of the steering bridge.
- **The post bridge** (3 mm carbon) lies across the tops of the two pins. One M3 × 55 countersunk screw from
  below goes through the chassis plate, the post and the post bridge to a locknut on top. The pins end 0.2 mm
  above the bearings, so the post bridge is clamped on the pins: it keeps the bearings and the bell cranks in
  place without touching them, and it ties the tops of the two posts together.
- **The steering bridge** (MJF PA12) is a bar of 6 × 4.5 mm across the car with a square tower at each end.
  Both bell cranks always turn by the same angle. **It passes above the centre dogbone,** 5.5 mm over it.
- **Joints of the steering bridge: flanged guide sleeves.** In each tower sit two flanged sintered bronze
  bushes 3 × 6 × 9 × 4, one from below and one from above, end to end. Together they are 0.5 mm longer than the
  tower is thick. An M3 × 25 screw from the top clamps the two bushes to the rear arm of the bell crank; the
  bridge is not clamped and turns freely between the two flanges.
- **The ball screw for the servo link** sits in the middle of the rear face of the bridge, on a boss with a
  stabilising triangle on each side.
- **The servo is the Savöx SB-2292SG** (standard size, 40.3 × 20.2 × 38.7 mm, 79 g, 25T spline, 50 kg·cm and
  0.055 s/60° at 8.4 V).
  It lies across the car behind the bridge, right of the centre, output shaft forward, horn pointing up.
- **The servo hangs on two servo mounts, 2.4 mm above the chassis plate.** It touches the car only at its ears.
  The mounts are rectangular PA12 blocks behind the ears, beside the two ends of the case, each fixed with one M3
  screw from below. Both mounts are the same part. The ears of this servo sit 11.7 mm behind the output face,
  so the mounts stand beside the case and are only as tall as the servo (23 mm).
- **Servo horn: Savöx SH-82,** the single aluminium clamp horn for the 25T spline (two clamp screws beside the
  spline). Its holes are 23, 26, 29, 32, 35 and 38 mm from the shaft. The ball screw of the servo link sits in
  the **32 mm hole**. The lower end of the horn passes 2.9 mm above the chassis plate.
- **Steering links and servo link: a turnbuckle with a rod end at each end.** The rod ends snap onto ball screws
  with a 5.8 mm ball. Turning the turnbuckle changes the length without taking anything apart: toe on the
  steering links, the centre position on the servo link.
- **Long rod ends,** for more room to adjust: the links keep their length, the rod ends take a bigger share of
  it: 19 mm from the ball to the open end, with 12 mm of thread. With at least 5 mm of thread in each rod end a
  steering link can be set ±7 mm.
- **The servo link is level.** The ball on the horn is exactly as high as the ball on the bridge (48.5 mm). The
  hole of the horn therefore sets the height of the servo: 34.4 mm minus the hole distance. The 32 mm hole gives
  2.4 mm above the plate; the 35 mm hole would touch the plate, each hole further in lifts the servo by 3 mm.
  The link (48 mm between the balls: 10 mm of turnbuckle stay between the rod ends, its hex and 2 mm of thread
  on each side) runs straight across the car.
- **The steering links** (84.6 mm between the balls) run from the bell cranks to the ball screws on top of the
  steering arms of the knuckles, 11 mm above the axle. **The steering arm is short:** its ball sits 21 mm behind
  the axle and 1.75 mm inboard of the kingpin. At full lock the rim swings in behind the knuckle, and the long
  rod end at the knuckle passes between the inner edge of the rim and the tip of the upper wishbone: 1.5 mm to
  each. For that the tips of the wishbones are slim (14 mm wide, their four long edges cut off).
- The top brace is not involved: the highest point of the steering is 17 mm below it.
- **Ackermann:** the steering links run outward and forward from the bell cranks to the steering arms, so the
  inner wheel turns more than the outer one.
- **No bump steer:** the ball on each bell crank sits exactly where a wishbone as long as the real ones would
  have its hinge. The steering link moves like the wishbones and the wheel does not steer when the suspension
  moves: 0.00° over the whole travel.

### Bearings and standard parts of the front section

| where | part | qty | why this one |
|---|---|---|---|
| steering knuckles, inner | ball bearing 6702 (15 × 21 × 4), e.g. 6702-2RS = ARRMA ARA610038 | 2 | bore 15 mm = the bearing seat on the cup of the ARRMA CVD axle ARAC3980; ARRMA uses it there |
| steering knuckles, outer | ball bearing 688 (8 × 16 × 5), e.g. 688-2RS = ARRMA ARA610037 | 2 | bore 8 mm = the stub of the axle; the hex presses on its inner ring |
| bell cranks | ball bearing 688 (8 × 16 × 5) | 4 | the same bearing: one size for the whole front section |
| joints of the steering bridge | sintered bronze flanged bush 3 × 6 × 9 × 4 (flange 1.5 mm) | 4 | catalogue part at bearing dealers (e.g. Mädler 62350100, Oilite FFM0306-04); oil-impregnated, runs against PA12 |
| steering links | turnbuckle M3 × 65, 2 long rod ends for a 5.8 mm ball (19 mm ball to end) | 2 sets | standard RC parts |
| servo link | turnbuckle M3 × 25–30, 2 long rod ends for a 5.8 mm ball | 1 set | standard RC parts |
| links | ball screw M3 with a 5.8 mm ball | 6 | 2 on the steering arms, 2 on the bell cranks, 1 on the bridge, 1 on the servo horn |
| diff | ball bearing 688 (8 × 16 × 5) | 2 | ARA610037, as in the ARRMA exploded view of the diff. The rest of the diff (pinion bearings 8 × 19 × 6 and 5 × 11 × 4 at ARRMA) is still the T410R placeholder |

- **688 and 6702 are stock sizes everywhere:** RC shops sell them as 8 × 16 × 5 and 15 × 21 × 4, bearing dealers
  as 688-2RS and 6702-2RS (61702).
- **In the knuckle each bearing is pressed against a lip 1 mm high:** the 6702 against a bore of 19 mm, the 688
  against a bore of 14 mm, so each lip touches the outer ring only. Between the two bearings the knuckle is
  7.5 mm long: the axle clamps it between its flange (6702) and the hex (688). That 7.5 mm comes from the photos
  of the axle; check it on the roller before printing, a shim may be needed.
- **The bell cranks have the same 688 and lip.** The rear hub carriers have the same pair as the knuckles.
- **The flanged bush exists for sure in 4 mm length.** One alone would leave only 2 mm of bridge around it, so
  there are two per joint. That also puts a bronze flange under and over the bridge.
- **The ball screws on the bell cranks stand 2 mm higher than the others** (a 2 mm spacer under the ball), so
  the rod end clears the edge of the rectangular bell crank at full droop.

| bell cranks | bridge travel | inner wheel | outer wheel | ideal outer wheel | Ackermann | servo, left / right turn |
|---|---|---|---|---|---|---|
| 8° | 2.7 mm | 9.8° | 8.9° | 8.9° | 101 % | 4.9° / 4.9° |
| 16° | 5.4 mm | 20.9° | 17.0° | 17.3° | 109 % | 9.7° / 9.7° |
| 21.5° (full lock) | 7.1 mm | 30.1° | 22.1° | 23.4° | 118 % | 13.0° / 12.9° |

100 % means both front wheels roll around the same point on the line of the rear axle.

### Compared with the steering of the speedrun car

| | speedrun car | here |
|---|---|---|
| bell cranks | straight, symmetric, arms 15 mm, bearings 5 × 8 × 2.5 against a 0.5 mm lip | the same idea; arms 19.5 mm, bearings 8 × 16 × 5 against a 1 mm lip |
| outline of the bell cranks | hull of three circles | a plain rectangle |
| steering bridge | bar with round towers, ball in the middle of the rear face on a boss with triangles | the same, with square towers |
| joint of the steering bridge | brass sleeve between two washers | two flanged bronze bushes, 0.5 mm proud |
| position of the steering bridge | 1 mm above the centre driveshaft | 5.5 mm above the ARRMA centre dogbone; the rod end of the servo link 3 mm |
| posts | turned aluminium, hexagon, threads at both ends | square columns, one screw through the whole post |
| top of the posts | a washer on each post | a post bridge across both posts |
| servo | Savöx SC-1252MG+ (low profile) across the car, shaft forward, clamp horn up, no servo saver | the same layout with the Savöx SB-2292SG (standard size) |
| servo horn and link | ball 28.4 mm from the shaft, link inclined by 22.9° | ball 32 mm from the shaft, servo 2.4 mm above the plate, link level |
| servo mount | floating: top plate on a fixed and a hanging post | two fixed blocks: one part twice, two screws from below |
| ball on the steering arm | on top of the arm | the same |

### Parts (`cad/front_bulkhead/`)

| file | part | material | size | mass |
|---|---|---|---|---|
| step/diff_housing.step | diff housing (body 47.5 × 60 × 67) with ears and pinion block | MJF PA12 | 92 × 65 × 67 | 157 g |
| step/bearing_cap.step (×2) | bearing cap | MJF PA12 | 7 × 35 × 33 | 6 g |
| step/lower_wishbone.step (×2) | lower wishbone with shock lug | MJF PA12 | 76 × 61 × 12 | 18 g |
| step/upper_wishbone.step (×2) | upper wishbone | MJF PA12 | 76 × 44 × 12 | 13 g |
| step/steering_knuckle_R.step, _L.step | steering knuckle, right and mirrored left | MJF PA12 | 19 × 44 × 67 | 13 g |
| step/retainer_cap.step (×4) | retainer cap for a pivot ball (corners cut off) | MJF PA12 | 4 × 21 × 21 | 2 g |
| step/steering_post.step (×2) | steering post | MJF PA12 or metal print | 15 × 15 × 41 | 7 g |
| step/bell_crank.step (×2) | bell crank | MJF PA12 | 23 × 49 × 11 | 10 g |
| step/steering_bridge.step | steering bridge | MJF PA12 | 85 × 14 × 4.5 | 3 g |
| step/post_bridge.step, dxf/post_bridge.dxf | post bridge | 3 mm carbon | 85 × 12 | 5 g |
| step/pin_plate.step, dxf/pin_plate.dxf (×4) | pin plate: holds both hinge pins of one ear | 2 mm carbon | 15 × 54 | 2.5 g |
| step/servo_mount.step (×2) | servo mount | MJF PA12 | 7 × 16 × 23 | 2 g |
| step/splitter.step, dxf/splitter.dxf | splitter (see Splitters) | 4 mm carbon | 310 × 101 | 175 g |
| step/splitter_mount.step, dxf/splitter_mount.dxf | splitter mount (see Splitters) | 4 mm carbon | 180 × 56 | 39 g |
| step/body_post_plate.step, dxf/body_post_plate.dxf | body post plate (see Body posts) | 3 mm carbon | 164 × 57 | 22 g |

Every part is also in `stl/` under the same name.

Top brace and chassis plate: see the whole car.

### Where the dimensions come from

| | value | source |
|---|---|---|
| diff | T410R diff × 1.25: 37.5 mm over the bearings, ring gear Ø39.9, case Ø31, pinion Ø17.6 | Conrad's caliper measurements in [prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun) (`bulkhead_lower_parameters.json`), scaled by 1.25 |
| diff bearings | 688 (8 × 16 × 5) | ARA610037 in the ARRMA exploded view of the roller |
| pinion bearings, cups of the diff | 6.25 × 12.5 × 5, cups Ø12.5 – scaled envelopes | T410R × 1.25, placeholder until the donor diff is measured |
| CVD | ARAC3983, 94 mm between the joints, shaft Ø5 | Horizon Hobby; the 124 mm CVD set (ARAC3984) = 4 + 94 + 26 shows how the 94 is measured; Ø from the photo |
| CVD axle | ARAC3980, 8 × 33.5 mm; 8 mm stub 20.9 mm long, bearing seat Ø15, flange Ø17.5, joint 26 mm from the end of the stub, hex pin at 9.5 mm | Horizon Hobby; positions measured in the product photo (±1 mm) |
| hex | ARA311035, 17 mm, 14.6 mm long, flats 6.5 mm, outer thread Ø12 | Horizon Hobby; flats and thread from the photo |
| wheel bearings | 6702 (15 × 21 × 4, ARA610038) on the cup, 688 (ARA610037) on the stub | ARRMA exploded view of the roller |
| caster | 15° | Conrad |
| shock | front: 16 mm bore, 77 mm long (ARA330627: body 16 × 36, shaft 4 × 43, springs 35 mm); 63.0 mm at ride height | the roller's parts list (hobbydex.com) and ARRMA's exploded view; the ride length follows from the hinge heights and the lug |
| car | width 310 mm, wheelbase 406 mm | ARRMA Limitless V2 data sheet (listings give 310–312 mm; other 1:7 cars are 324–343 mm wide) |
| wheels | 17 mm hex, tyre 100 × 42 mm, hub seat 15 mm inside the outer face (see Wheels) | what the ARRMA hexes and the 310 mm ask for |
| inside of the rim | Ø70 or more | the smallest rim the knuckle is made for (drawn: 75 mm outside, 2.5 mm wall) |
| servo | Savöx SB-2292SG: 40.3 × 20.2 × 38.7, 25T spline (Conrad) | savox-servo.com |
| servo ears | underside 11.7 mm behind the output face, 25.9 mm above the bottom; 54 mm over the ears | dealer data sheets |
| servo holes, shaft | holes 48 × 10 mm (open slots 4.6 mm wide), ears 2 mm thick, shaft 10 mm from the case end | measured in the manufacturer's photos; to be checked on the servo |
| servo horn | Savöx SH-82: holes 23–38 mm in steps of 3 mm, 53 mm long; ball in the 32 mm hole | savox-servo.com; hole distances from its photo and a dealer listing |
| servo above the plate | at least 2 mm; 2.4 mm here | Conrad; follows from the level servo link and the hole of the horn |
| toe / camber | 0° / 0° | Conrad |

Derived from that (Conrad: 10 mm ground clearance at the front):

| | value |
|---|---|
| diff housing | 47.5 mm wide, 60 mm long, 67 mm tall |
| hinge pins | 38 mm from the centre; lower pin 19.0 mm, upper pin 61.0 mm above the plate underside |
| both wishbones, hinge pin to pivot ball | 81.9 mm (70.4 mm to the tip face) |
| pivot balls | ARRMA ARA330657: 14 mm ball, M6 fine thread, 37 mm overall (6 mm neck assumed); both 120.2 mm from the centre, 21.75 mm from the axle along the kingpin |
| caster / kingpin inclination / scrub radius | 15° / 0° / 13.8 mm |
| steering knuckle | plate 12 mm thick, 23.5 mm wide, 63 mm long, tilted back by 15°; inside the rim, at most 33.4 mm from the axle |
| hub seat of the wheel | 139.9 mm from the centre, 15 mm inside the outer face of the tyre |
| wheel axle | 40 mm above the plate underside; the diff axis is at 38 mm, so the driveshaft is almost level |
| steering links and servo link | 51 and 48.5 mm above the plate underside, level |

### Bought parts of the front section

| part | qty | note |
|---|---|---|
| M3 × 10 countersunk | 4 | chassis plate → housing |
| M3 × 40 / M3 × 45 | 2 / 2 | top brace + bearing cap → side wall; the two outer ones also through the body post plate |
| M3 heat-set insert | 28 | 4 bottom, 4 under the bearing caps, 4 in the ears for the pin plates, 2 in the shock lugs, 8 in the knuckles, 6 in the servo mounts |
| ARRMA CVD ARAC3983 (94 mm), CVD axle ARAC3980, CVD rebuild set ARAC3990, hex ARA311035, wheel nut ARAC9763 | 2 each | from the roller |
| M3 × 10 button head | 8 | retainer caps → knuckles (button heads: the caps are too small for a sunk head) |
| hinge pin Ø4 × 60, plain | 2 | lower pins (4 mm silver steel or hardened pin stock, cut to length) |
| hinge pin Ø4 × 60 with an M3 × 22 end | 2 | upper pins: turned part; the ball of the shock sits on the M3 end |
| M3 × 8 countersunk | 4 | pin plates → ears |
| M3 × 12 countersunk + M3 locknut | 4 | chassis plate (2) and splitter (2) → through the splitter mount |
| ARRMA body posts with platforms (ARAC3476), body clips | 2 | front body posts, on the body post plate |
| sleeve Ø6 × 9.5 for M3 (steel spacer) + washer + M3 locknut | 2 each | upper shock mounts |
| M3 × 14 button head + washer + sleeve Ø6 × 2 | 2 each | lower shock mounts, into the insert of the lug |
| pivot ball Ø14, M6 fine thread, 37 mm (ARRMA ARA330657, from the roller) | 4 | screwed into the wishbone tips |
| servo Savöx SB-2292SG | 1 | standard size, 25T spline |
| servo horn Savöx SH-82 (SX-H-SH-82), aluminium, 25T | 1 | single clamp horn; ball screw in the 32 mm hole |
| ball bearing 688 (8 × 16 × 5) | 8 | 2 in the knuckles, 4 in the bell cranks, 2 in the diff |
| ball bearing 6702 (15 × 21 × 4) | 2 | in the knuckles, on the cups of the CVD axles |
| M3 × 55 countersunk with locknut | 2 | chassis plate + steering post + post bridge |
| sintered bronze flanged bush 3 × 6 × 9 × 4 | 4 | two in each joint of the steering bridge |
| M3 × 25 with washer and locknut | 2 | joints of the steering bridge |
| M3 × 10 countersunk | 2 | chassis plate → servo mounts |
| M3 × 8 with washer | 4 | servo → servo mounts (the ears have open slots 4.6 mm wide) |
| turnbuckle M3 × 65 with 2 long rod ends (5.8 mm ball, 19 mm ball to end) | 2 | steering links, 84.6 mm between the balls |
| turnbuckle M3 × 25–30 with 2 long rod ends (5.8 mm ball) | 1 | servo link, 48 mm between the balls |
| ball screw M3, 5.8 mm ball | 6 | 2 on the steering arms, 2 on the bell cranks (with a 2 mm spacer), 1 on the bridge, 1 on the servo horn (with an M3 locknut behind the horn) |

The hinge pins are not a catalogue part as drawn (4 mm shank, M3 end); they are a simple turned part.

### Notes
- **The knuckle sits inside the wheel, as on the Limitless.** That is what the ARRMA CVD (94 mm between its
  joints) and the ARRMA axle ask for. It has to fit in the rim: the build checks it against a rim of 70 mm
  inside with 1.5 mm room and finds 1.6 mm (see Wheels).
- **What is still sharp:** bearing seats, the bottoms of blind holes and the mouths of the ball sockets, on purpose.
  The build also counts short edges up to 2 mm where chamfers meet (44 on the housing, 28 on each wishbone, 26
  on each knuckle, 32 on the steering bridge, 6 on each bearing cap), and a few longer ones: 4 on the housing and
  2 on each bearing cap at the split line of the bearing seats, and 4 inside corners of 4 mm on each knuckle
  where the block of the inner bearing meets the wedge-shaped nose of the plate. The counts are in `parts.json`.
- **The wishbones have cut inboard corners:** a 45° cut on each end of the hinge barrel makes room for the
  triangles at the ears.
- **The diff is an estimate.** Its bearings are the ARRMA ones (688), the rest is the T410R diff × 1.25.
  The outdrive cups of the diff set where the CVDs start, and so the kingpin: every millimetre there moves the
  knuckle and the wheels.
- **The shock balls are drawn from the photos** (Ø6.8, 5 mm over the flats, 3 mm bore); measure them on the
  donor shocks: the bore sets the M3 end of the upper pin and the sleeves.
- **The upper shock ball sits 14 mm in front of the ear,** because the shock spring has to clear the pin plate.
  The M3 end carries the shock load over that distance; the clamped steel sleeve takes most of the bending. Use a
  steel sleeve, not an aluminium one.
- **The pin plates are clamped by the shock nut on the front face.** On the rear face they only cover the pins.
- **The pivot balls are ARRMA ARA330657** (M6 fine thread, 14 mm ball, 37 mm overall). How the 37 mm divide into
  thread and neck is assumed (6 mm neck, 16 mm of thread; drawn 35 mm overall): measure it. A thicker neck needs a
  wider bore, which leaves less socket to hold the ball. The fine thread is tapped directly into the wishbone tip,
  as ARRMA does in its composite arms; use a tap with the pitch of the ball.
- **With caster the pivot balls do not sit in the middle of the wishbone tips.** The tip blocks are shifted,
  the lower one forward, the upper one back. Each wishbone is still the same part left and right.
- **With caster the wheels lean when they are steered:** the outer wheel leans into the corner, the inner one
  out of it.
- **Tightest spots at 30° steering:** knuckle to wishbone tips 3.1 mm, CVD shaft to knuckle 3.5 mm.
- **The compression limit is the ground, not the shock.** At +10 mm the front shock is 59.1 mm long, 17.9 mm
  shorter than its 77 mm; whether it can go that short has to be measured. The wishbones are then at 7°
  (10.5° at full droop) and the bores for the studs allow 20°.
- **The shock lug sits 47 mm from the hinge pin** on the lower wishbone.
- **Room for more steering:** at ride height the wheel can turn 40° both ways before something touches.
- **Full lock needs 13.0° of servo travel to the left and 12.9° to the right.** The small difference comes from
  the bridge, which moves on an arc. Set the end points in the transmitter. The steering is fast: the servo
  uses a third of its travel. For finer steering use the 26 or 23 mm hole of the horn; the servo then sits 8.4 or
  11.4 mm above the plate (`SERVO_HORN` in `scripts/params.py`, the mounts follow).
- **The servo hangs 2.4 mm above the chassis plate,** held only by its two mounts. The build fails if the servo
  or its horn comes closer than 2 mm to the plate.
- **The holes of the SH-82 horn are small pilot holes** (about 1.5 mm in the photo). Drill the 32 mm hole to
  3 mm for the ball screw and lock it with an M3 nut behind the horn, or drill 2.5 mm and cut an M3 thread.
- **The horn is longer than needed:** it ends 42 mm from the shaft, 58 mm above the plate underside. That is
  below the top brace (71 mm). It can be cut off behind the 32 mm hole.
- **The Savöx page shows the servo with an aluminium double-arm clamp horn** of the same kind (SH-81). If it is
  in the box, you can use it instead of buying the SH-82: one arm has to be cut off, because it would point
  down into the chassis plate.
- **Ackermann rises toward full lock:** 101 % at small angles, 109 % at 21° of the inner wheel, 118 % at full
  lock, because the ball of the steering arm sits inboard of the kingpin (the room the 70 mm rim leaves).
  Less is possible only by moving the bell cranks forward onto the pin plates (2.3 mm left at full lock, `TIE_RUN`).
- **How the ball is held:** toward the wishbone the socket is closed all round the bore. The bore is 9 mm wide
  and 8 mm tall at the ball centre, the ball is 14 mm. Above and below the bore the socket overlaps the ball by
  about 1.5 mm, at the sides by 0.5 mm. That needs a test print or a metal knuckle.
- **The steering posts are tall,** 30 mm from the chassis plate to the bell crank. That is why they are square
  columns of 15 mm and not round pins. The post bridge holds their tops together across the car; along the car
  each post still stands alone.
- **The pin of a post is 8 mm** (the bore of the bearing) with the M3 screw through it. In PA12 that is the
  weakest spot of the steering; a metal post is the safe choice.
- **The rod end and turnbuckle dimensions are typical values** (head 9.5 mm, shank 6 mm, 19 mm from the ball to
  the open end, 12 mm of thread). Match the turnbuckle lengths to the rod ends you buy.
- **The ball screw of the servo link is screwed into a thread in the PA12 bridge,** as in the speedrun car. The bar
  is too slim for an insert.
- **Force of the servo:** 50 kg·cm at 8.4 V on a 32 mm horn gives about 15.6 kg at the steering bridge.
- **Tight spots of the steering:** the rod end of the servo link passes 3.0 mm above the centre dogbone, the
  steering bridge 5.5 mm. At full lock a corner of a bell crank comes within 2.7 mm of the rod end of the servo link. The
  steering link passes **1.5 mm from the rim** at full lock and full droop and **1.5 mm from the upper wishbone**
  at full lock and full compression - the tightest spots, both at the long rod end at the knuckle. It stays
  2.8 mm from the pin plates.
- **The rod ends are drawn black,** so they stand out from the turnbuckles in the renders.
- **Measure the servo before printing the mounts.** Case size and ear height are published. The hole pattern
  (48 × 10 mm), the ear thickness (2 mm) and the shaft position (10 mm from the case end) are measured in the
  manufacturer's photos.
- **Thickness of the horn is assumed** (arm 3 mm, hub 4 mm behind the arm). It only moves the servo along the
  car; measure it and set `SERVO_HORN`.
- **A wall of 1.6 mm is left beside the inserts in the servo mounts.** The mounts are 7.2 mm wide, because the
  holes of the servo are only 3.85 mm from the end of its case and both mounts shall be the same part.
- **No servo saver,** as in the speedrun car. A hit on a front wheel goes into the servo gears.
- The bottom of the knuckle is 4.3 mm above the underside of the chassis plate (14.3 mm above the ground).
- **The CVD sets the kingpin:** 94 mm from its inner joint in the outdrive cup of the diff (26.2 mm from the
  centre in the placeholder diff). Over the suspension travel its inner ball slides by −0.5 / +0.2 mm in the cup;
  steering does not move it, the outer joint lies on the kingpin.

Checks run by the build: every part is one valid solid; the sharp edges left on each part are counted; no overlap
between any two parts at ride height, at full compression and at full droop – each straight ahead and at ±30°
steering, with shock and driveshaft following the wheel. It also reports how far the wheel could turn at ride
height before something touches, and that the splitter stays at least 5 mm from the tyre (±31°, whole travel).
Then the steering linkage: the wheel angles, the Ackermann value and the servo
angles for three bell crank angles, the toe change over the suspension travel, and no overlap with the bell
cranks at 0° and ±21.5° in all three suspension positions. Then the shock lengths over the travel and the height
of the servo.

## Centre section: spool housing with motor mount

![centre section](../renders/centre_section/1_assembly.png)

| | |
|---|---|
| ![](../renders/centre_section/2_exploded.png) | ![](../renders/car/2_top.png) |

Spool, bearings, motor, pinion, driveshaft ends and screws are context only. The renders show the 4278 motor
with a 34T pinion (1 : 1).
The gears are drawn with their teeth: the 34T spur gear and the motor pinion as involute gears (Mod 1, in
mesh), the ring gear (42T) and input gear (15T) of the diffs as bevel gears.

### How it works

The same principles as the front bulkhead.
- **Housing** (MJF PA12, or CNC milled from aluminium 6061 as recommended in the root README): rectangular
  walls, open at the top and at the bottom. The carbon chassis plate closes it below, a carbon **top brace** above.
- **The spool is the ARRMA spool set ARA311070** with the 34T spool gear ARA310944 (34T Mod 1, 8 mm bore; the
  roller has the 39T ARA310951). Its long outdrive is the shaft; it carries a 688, a 9 mm spacer, the spur gear,
  a 2 mm spacer, the second 688 and the short outdrive; gear and short outdrive are pinned with M4 screw pins.
  127 mm long.
- **The spool is turned end for end (Conrad):** the long outdrive points forward, the spur gear sits 2 mm in
  front of the rear bearing. So the motor can sit behind the spool housing with its shaft forward, where there is
  room for long motors up to the rear diff housing. Both centre dogbones keep the same length.
- **Spool bearings** (688) sit in the front and the rear wall, each under a bearing cap in a pocket of the wall,
  with a U-slot for the outdrive. The caps are **the same part as on the front bulkhead**, and the housing has the
  same height, so one flat top brace fits all modules. The ARRMA spool has its bearings 31.6 mm apart inside, so
  the walls, seats and pockets sit 2 mm further out than in the diff housing.
- **Motor mount:** the rear wall continues sideways as the motor plate. The motor sits behind it, next to the
  rear centre driveshaft; its shaft goes forward through the plate and the pinion meets the spur gear right in
  front of it.
- **Sliding range:** three slots (shaft and two M3 screws, one above and one below the shaft) let the motor slide
  20 mm sideways. The slots are as long as the housing allows: toward the spool they stop 3 mm before the
  pocket of the bearing cap, outward they stop where the pinion would come closer than 3 mm to the chassis plate.
  That is every pinion from **20T to 60T** on the 34T spur. The screw heads are sunk into the plate, because the
  pinion runs 2 mm in front of it.
- **Stabilising rectangles** stand at the foot of the motor plate, one on each side of the motor, each rounded
  into the plate above and beside it.
- **The side toward the motor is open,** so the pinion can reach the spur gear. The top brace has a rectangular
  opening over the spur gear.
- **Screws, all M3:** six countersunk from below into inserts, four M3 × 40 from the top through brace and caps,
  two from the top into the motor plate.
- **Milling-friendly (Conrad: CNC milled from aluminium 6061):** every outer edge is chamfered, and every inside
  corner is rounded instead of a stabilising triangle: R3 (a 6 mm end mill) in the corners of the cavity, of the
  cap pockets and at the feet of the motor plate, R1 at the floors of the cap pockets (the corner radius of the
  tool). The slots have chamfered mouths. In 6061 the holes for the inserts become M3 threads (core hole 2.5 mm).

### Gearing options with the 4278 motor and the 34T spur

| pinion | ratio motor : spool | centre distance | what limits it |
|---|---|---|---|
| 24T (smallest) | 1.42 : 1 | 29 mm | the motor can is 0.8 mm from the outdrive cup of the spool |
| 34T | 1 : 1 | 34 mm | – |
| 60T (largest) | 0.57 : 1 | 47 mm | the pinion is 3 mm above the chassis plate and 2 mm under the top brace |

The slots themselves reach down to 20T; a motor of 36 mm could use it, 40 mm starts at 22T. Wider motors lose
small pinions: 46 mm starts at 28T, 50 mm at 32T, 56 mm at 38T.

### Parts (`cad/centre_section/`)

| file | part | material | size | mass |
|---|---|---|---|---|
| step/centre_housing.step | spool housing with motor plate | MJF PA12 or CNC 6061 | 107 × 68 × 67 | 99 g in PA12, 266 g in 6061 |
| step/bearing_cap.step (×2) | bearing cap, same part as on the front bulkhead | MJF PA12 | 7 × 35 × 33 | 6 g |

Top brace and chassis plate: see the whole car.

### Given and assumed

| | value | source |
|---|---|---|
| spur gear | 34T | Conrad |
| | ARRMA ARA310944, Mod 1 (pitch Ø34), 8 mm bore; 6 mm wide (photo) | Horizon Hobby |
| spool | ARA311070: bearings 688 (ARA610037), spacers 8 × 12 × 9 and 8 × 12 × 2 (ARA714000), M4 × 15 screw pins | ARRMA exploded view, Horizon Hobby |
| | lengths and diameters (cups Ø13, bearings 31.6 mm apart inside, 127 mm overall) | measured in the product photo, ±1 mm |
| position of the spur gear | 2 mm in front of the rear bearing (the 2 mm spacer; the spool turned end for end) | follows from the spool |
| centre dogbones | ARAC4032, 116 mm | Horizon Hobby |
| motor | Hobbywing EzRun 4278SD G2R 2250 kV: Ø42 × 78 mm, 5 mm shaft, 465 g | Conrad; hobbywing.com |
| | M3 threads on 25 mm, bearing boss up to 13 mm | assumed as usual for this size – check on the motor |
| driveline height | 38 mm, the same as the pinions of the diffs | this design |

### Notes
- **The motor screws are M3.** The 4278 has 4 × M3 and 4 × M4 threads on a 25.4 mm bolt circle (Hobbywing). The
  plate uses two M3, one above and one below the shaft. With M4 only about 2 mm of plate would stay between the
  sunk screw heads and the shaft slot; with M3 it is 3.2 mm there and 4.5 mm in the rest of the plate.
- **Long slots weaken the plate.** Three parallel slots of 18.5 mm leave two webs of 4.5 mm that carry the
  motor. That is the price of the range, and one more reason to print this part in metal.
- **Motor heat.** The motor is bolted straight to the housing. PA12 softens at about 95 °C under load, which a
  speedrun motor can reach. This is the part to print in metal, or to give a separate aluminium motor plate.
- **The motor hangs on the plate alone.** A second support at its far end is not designed yet.
- **Room for longer motors:** behind the 4278 there are 54 mm left to the rear diff housing, so motors up to
  about 125 mm long fit (less some room for the wires at the end bell).
- **The largest pinion sets the height of all modules.** The tips of the 60T pinion reach 69 mm; the top brace
  lies at 71 mm, 2 mm above them. A lower car means fewer pinion sizes: 1 mm for every 2 teeth.
- **The spool is the ARRMA one, measured in photos.** Bearings, gear and spacers are ARRMA part numbers; the
  lengths are from the product photo (±1 mm). Check the distance between the two bearings on the roller: it sets
  where the walls stand.
- **The bearing lips are set after measuring (open point).** One lip on the outer side of each seat holds the
  spool in both directions: the spool is a closed stack (the collar of the long outdrive and the pinned short
  outdrive clamp both inner rings), the spur gear is straight-cut and the dogbones run in line, so the only push
  along the axis is the friction of the dogbones in their cups. The lips sit where the shared code of the diff
  housing puts them, 0.44 mm beyond each bearing: 0.9 mm of end play. They overlap the 16 mm outer rings by
  0.5 mm (opening 15 mm); on the spur side the 14.3 mm head of the short outdrive turns 0.6 mm deep inside the
  lip, on the front wall only the 7 mm shaft and its 9.7 mm collar pass (an opening of about 11.5 mm would give a
  2 mm shoulder). With the roller measured: lips 0.1 mm from the bearings (seats, pockets and caps about 0.34 mm
  further in), the front lip smaller. The diff housings have the same 0.9 mm; there the axial position also
  sets the mesh of the bevel gears.
- **The spool sits 10.3 mm behind the middle of the wheelbase,** so that both centre dogbones have the same
  length (104.1 mm between the joints).
- **Turn the motor the other way in the ESC.** With the motor behind the spur gear, the spool turns the other way
  for the same motor direction than with a motor in front of it: set the motor direction in the ESC.
- **Sharp edges left:** the split lines of the bearing seats (4) and the seats of the motor screw heads (8), plus
  40 edges under 2 mm where chamfers meet.
- Not designed yet: the motor support.

Checks run by `scripts/build_centre.py`: every part is one valid solid; the sharp edges left are counted; no
overlap between any two parts with the motor at the smallest, the 1 : 1 and the largest pinion.

## Rear section: diff housing, wishbones, hub carrier, shocks

![rear section](../renders/rear_section/1_assembly.png)

| | |
|---|---|
| ![](../renders/rear_section/2_exploded.png) | ![](../renders/rear_section/3_hub_carrier.png) |

Diff, driveshafts, axles, pins, shocks and wheels are context only.

### How it works

The front bulkhead turned by 180°, with a hub carrier instead of the steering knuckle.
- **Same parts as at the front:** diff housing, bearing caps, hinge pins and shocks. The housing
  stands the other way round: the pinion points forward to the centre section, the shocks sit on the rear face.
  That also puts the ring gear on the other side, which is what a rear diff on the same centre shaft needs.
- **Hub carrier** (MJF PA12 or metal print): a slim upright, 40 mm wide, 36 × 40 × 55 mm. Two posts stand in the
  plane of the two outer hinge pins, one in front of the wishbone tips and one behind them, 40 mm over their outer
  faces. Each post has a square pin eye at the bottom and at the top (13 × 13 mm, 8 mm wide, 4.5 mm of material
  around the pin) and a slim web (8 × 8 mm) between them, with triangles where the eyes run into the web. A short
  crossbar joins the webs above the wheel axle, with a triangle in each corner. Along the wheel axle runs an
  octagonal barrel, 27 mm across the flats (3 mm around the 6702), tapering behind the 6702 to a nose of 24 mm. It
  leaves the webs on the wheel side (triangles around it), ends 131 mm from the centre and reaches 18 mm into the
  rim. Between the posts its underside rises at 45° to the inboard face, like a mitred tube (a triangle along each
  post): the carrier is open there for the tip of the lower wishbone and the driveshaft. The bearings of the ARRMA
  rear axle: a 6702 (15 × 21 × 4) on its cup, pressed in from the inboard side between the posts (24 mm between
  them, the 6702 is 21 mm), and a 688 on its stub, pressed in from the wheel side; each against a lip 1 mm high.
  Because of the toe-in, left and right are mirrored parts.
- **Hinge pins instead of pivot balls:** the tip of each wishbone sits between the two pin eyes of one height. The
  outer pins are plain 4 × 40 mm pins (a standard length). The pin plate of the housing (`pin_plate`) is used
  here too: one on the outer face of each post, covering both pins; one M3 countersunk screw each, into an insert
  in the web of the post, between the pins. The plate is 1 mm wider than the pin eyes on each side.
- **No toe link:** all four hinge axes of one side are parallel. The wishbones are equally long and parallel, so
  the carrier moves up and down without tilting or turning.
- **Toe-in 2.5°, camber 0°.** The toe-in is built into the hub carrier: the barrel and its bores are turned by
  2.5° about the vertical through the centre of the dogbone joint. The posts stay square to the car. Toe and
  camber do not change over the suspension travel.
- **Rear wishbones** (MJF PA12): like the front ones. The same full-width rectangles (lower 51 mm long, upper
  16 mm), then they narrow to a slim tip: a short hinge barrel, 23.6 mm wide (0.2 mm play to the pin eyes on each
  side), straight for 11 mm from the outer pin, between the two pin eyes of the carrier. Plate 8 mm. The lower
  one has the shock lug of the front wishbone, at the same distance from the inner hinge pin (47 mm), so the
  shock works as at the front. Each is the same part left and right.
- **Driveline: the roller's rear parts.** Dogbone ARAC4031 (91 mm), wheel axle ARAC9420 (8 × 39 mm) with a
  slotted cup, hex ARAC9416 (17 mm, 16.5 mm). The wheel sits on the same hub plane as at the front.
- **Shocks:** as at the front. The upper ball of the shock on the M3 end of the upper hinge pin, the lower one on
  an M3 screw into the lug of the lower wishbone.
- **Track and wheels** as at the front: 310 mm over the tyres, same tyre, the rim on the same hex seat.

### Parts (`cad/rear_section/`)

| file | part | material | size | mass |
|---|---|---|---|---|
| step/diff_housing.step | diff housing – same part as at the front | MJF PA12 | 92 × 65 × 67 | 157 g |
| step/bearing_cap.step (×2) | bearing cap – same part as at the front | MJF PA12 | 7 × 35 × 33 | 6 g |
| step/rear_lower_wishbone.step (×2) | rear lower wishbone with shock lug | MJF PA12 | 74 × 61 × 11 | 19 g |
| step/rear_upper_wishbone.step (×2) | rear upper wishbone | MJF PA12 | 74 × 44 × 11 | 14 g |
| step/hub_carrier_L.step, _R.step | hub carrier, left and mirrored right | MJF PA12 or metal print | 36 × 40 × 55 | 17 g |
| step/pin_plate.step, dxf/pin_plate.dxf (×8) | pin plate of the housing and of the hub carriers – same part as at the front | 2 mm carbon | 15 × 54 | 2.5 g |
| step/splitter.step, dxf/splitter.dxf | splitter – same part as at the front | 4 mm carbon | 310 × 101 | 175 g |
| step/splitter_mount.step, dxf/splitter_mount.dxf | splitter mount – same part as at the front | 4 mm carbon | 180 × 56 | 39 g |
| step/body_post_plate.step, dxf/body_post_plate.dxf | body post plate – same part as at the front | 3 mm carbon | 164 × 57 | 22 g |

Top brace and chassis plate: see the whole car. `step/rear_section_assembly.step` holds the assembly as it sits
in the car (pinion forward).

### Dimensions

| | value | source |
|---|---|---|
| toe-in / camber | 2.5° / 0° | Conrad |
| ride height | 15 mm under the chassis plate (front: 10 mm); rear axle 35 mm above the plate underside | Conrad |
| outer hinge pins | plain 4 × 40 mm pins, 101.5 mm from the centre, at the heights of the inner pins (19.0 and 61.0 mm) | the pin plates of the carrier keep 3 mm to the toed-in tyre |
| rear wishbones | 63.3 mm from hinge pin to hinge pin | from the two pin positions |
| hub carrier | 36 × 40 × 55 mm; octagonal barrel 27 mm across the flats, to 131 mm from the centre, its axis 35 mm above the plate underside (5 mm below the middle between the pins) | posts 40 mm over their outer faces |
| wheel bearings | 6702 at 116.4–120.4 mm, 688 at 126.5–131.5 mm from the centre | the ARRMA rear axle (photo, ±1 mm) |
| dogbone | 85.9 mm between the joints at ride height | from the outdrive cup of the diff to the cup of the ARRMA axle |
| wheel travel | +15 mm compression, −11.6 mm droop | chassis plate on the ground / droop limited inside the shock |
| shock length | 87 mm extended (rear shock ARA330628: body 16 × 41, shaft 4 × 48, springs 40 mm), 63.0 mm at ride height, 55.1 mm at full compression | the shock is 31.9 mm shorter than extended when the plate touches the ground |
| reserve | no contact up to +20 mm of wheel travel (shocks left out: they would have bottomed out; 34.8 mm shorter than extended) | more than the ground allows |
| dogbone | changes its length by −1.0 / +0.1 mm over the travel | taken up by the cups |

### Notes
- **What the toe-in does:** the front of each rear tyre stands 2.2 mm closer to the hub carrier than a straight
  wheel would; the pin plates of the carrier end 3 mm before it. The rear edges of the rear tyres stand 2.2 mm further
  out: the car is 314 mm wide over the tyres there, the chassis plate 310 mm.
- **The toe-in is fixed.** Another angle needs other hub carriers (one number in `scripts/params.py`).
- **Camber is fixed at 0°** as well: nothing on the rear axle is adjustable.
- **The hub carrier weighs 17 g,** the front knuckle 13 g.
- **The rear axle has the same hub plane as the front one:** both rims sit on the same plane. With the ARRMA axle
  and hex that needs 85.9 mm between the joints of the rear dogbone; the ARRMA 91 mm dogbone has about 82.5 mm if
  91 is its overall length - its balls then sit 1.7 mm further out of the cups. Check on the roller.
- **The rear shock has the most to do:** with 15 mm of ground clearance the rear wheel can go 15 mm up before
  the plate touches the ground, and on the shorter rear wishbone that takes the shock from 63.0 down to 55.1 mm,
  31.9 mm shorter than its 87 mm (front: 17.9 mm of 77 mm). If the donor shock has less stroke, it stops the wheel before
  the plate touches the ground - the shock is then the bump stop. Measure the stroke on the roller.
- **The rear axle is 5 mm lower against the plate than the front one** (ground clearance 15 mm instead of 10).
  Only the hub carrier changes for it: its bearing barrel sits 5 mm below the middle between its hinge pins.
  The dogbone runs 3 mm down from the diff to the wheel at ride height.
- **Small play:** the wishbones have 0.2 mm of play between the ears of the housing and between the pin eyes of the carrier.
- **Sharp edges left on the hub carrier:** 0 straight ones over 2 mm; 18 short ones (under 2 mm) where the
  triangles around the barrel and along its mitre end; 22 round ones (shoulders of the bearing seats, the mouth of
  the mitre, mouths of holes). Rear wishbones: 0 straight, 4 / 2 round ones (mouths of the pin holes).
- Not designed yet: a wing mount.

Checks run by `scripts/build_rear.py`: every part is one valid solid; the sharp edges left are counted; no overlap
between any two parts at ride height, at full compression, at full droop and with the wheel 20 mm up (more than
the ground allows), with shock and driveshaft following the wheel. It also prints the smallest gaps around the
hub carrier: tyre 4.1 mm (its pin plates 3.0 mm), shock spring 21.4 mm, driveshaft 4.4 mm; pin plate of the carrier to the shock lug 3.8 mm at ride height, 3.0 mm at full travel; tyre to lower wishbone 16.0 mm, to upper wishbone 8.9 mm.

## Splitters: front and rear

| front | rear |
|---|---|
| ![](../renders/car/1_car.png) | ![](../renders/car/5_rear.png) |

Conrad: a splitter like the one of the ARRMA Limitless, by the principles of this car; the splitter a carbon plate,
the mount a carbon plate too (flat plates keep it cheap). The same two parts at the front and at the rear.

### How it works
- **Splitter** (4 mm carbon, 310 × 101 mm): a rectangle as wide as the car, lying in the plane of the chassis
  plate - the floor goes on under it. Its outer front corners are cut off
  at an angle (60 × 50 mm), as on the Limitless splitter (ARA320718).
- **Length (Conrad): the car is as long as the Limitless,** 730 mm over both splitters (Limitless V2 roller:
  730 mm on the same 406 mm wheelbase). So each splitter reaches 162 mm beyond its axle, 112 mm beyond the tyres.
- **Where it begins:** 61 mm ahead of the axle, 5 mm in front of the tyre at full lock (31°) and full droop -
  the same rule as for the wheel arches of the chassis plate. The chassis plate ends there as well; the splitter
  butts against it.
- **Mount** (4 mm carbon, 180 × 56 mm): a flat T lying on top of both plates, across the joint. The stem
  lies on the end of the chassis plate, as wide as the diff housing and 1 mm in front of it; the bar lies across
  the splitter (180 × 26 mm). A stabilising triangle of 15 mm in each inside corner. Chassis plate and splitter
  are both 4 mm thick, so the flat mount lies on both.
- **Four M3 × 12 countersunk screws from below** at each end, as everywhere on this car: two through the chassis
  plate, two through the splitter, each through the mount into an M3 locknut on top (carbon takes no thread). The
  underside stays flat.
- As on the Limitless, where the splitter is screwed from below to a splitter mount at the front of the chassis
  (ARA320515), but here the mount is one flat plate and the splitter one flat rectangle.
- **The rear has the same two parts,** turned with the rear section. There it is a flat floor behind the wheels,
  not a diffuser with tunnels like the moulded one of the Limitless (ARA320518).

### Parts (in `cad/front_bulkhead/` and, the same parts, in `cad/rear_section/`)

| file | part | material | size | mass |
|---|---|---|---|---|
| step/splitter.step, dxf/splitter.dxf | splitter | 4 mm carbon | 310 × 101 | 175 g |
| step/splitter_mount.step, dxf/splitter_mount.dxf | splitter mount | 4 mm carbon | 180 × 56 | 39 g |

In `dxf/splitter.dxf` the two bores are 3.3 mm (countersunk on the underside: in the STEP file); in
`dxf/splitter_mount.dxf` the four bores are 3.3 mm. Bought per end: 4 × M3 × 12 countersunk, 4 M3 locknuts.

**Checks:** the front build checks that the splitter stays at least 5 mm from the tyre with the wheel steered by
±31° over the whole travel: 6.3 mm at the tightest. At the rear the tyre stays 16.4 mm away (full droop). No
overlap with any other part, in any of the poses the builds check.

### Notes
- **214 g per end** (splitter 175 g, mount 39 g), 428 g for the car. Splitters reaching only 115 mm beyond the
  axle would save 154 g. A 3 mm splitter would save 44 g each, but then the flat mount would no longer lie on
  both plates. A 3 mm mount would save about 10 g.
- **Ground clearance:** the splitters lie in the plane of the chassis plate, which stands 10 mm above the ground
  at the front axle and 15 mm at the rear one. Nose down by 0.7°, the front splitter's leading edge is 8 mm
  above the ground, the rear one's 17 mm. The front edge touches the ground before the plate at the axle does.
- **The splitter hangs free** in front of the mount: 75 mm ahead of the bar, and outside the bar (±90 mm) 65 mm
  to each side, as on the Limitless. A deeper bar would carry the long splitter further forward, at 7 g per
  5 mm.
- **The Limitless reaches its 730 mm with body and wing;** here the two splitters alone make the length. Its
  splitter may not reach as far forward. The length is one parameter (`LIMITLESS_L` → `SPLIT_FRONT`).
- Not done: a diffuser shape at the rear (ramp, fins), dive planes at the front.

## Body posts: where the Infraction 6S has them

| | |
|---|---|
| ![](../renders/car/3_side.png) | ![](../renders/front_bulkhead/1_assembly.png) |

Conrad: body posts at the positions of the ARRMA Infraction 6S, because there is a wide range of bodies for it.
The Infraction 6S V2 has the same 406 mm wheelbase, is 310 mm wide and runs the same 100 mm tyres.

**Where the Infraction has its posts.** ARRMA publishes no dimensions, so they are measured in ARRMA's own photos
of the bare Infraction chassis:
- From above (ARA7615V2_A08): the four post platforms against the four wheels. The wheelbase (406 mm) gives the
  scale at axle height; the 309 mm centre brace (ARA320502), which lies higher, shows how much bigger higher parts
  appear (the camera was about 1.9 m above the car). The platforms appear 3-4 % too big; that is corrected.
- From the side (ARA7615V2_A10): the height of the platforms, against the wheels (100 mm).

| | front pair | rear pair |
|---|---|---|
| distance from its axle | 49 mm in front of the front axle | 54 mm behind the rear axle |
| spacing (centre to centre) | 150 mm | 120 mm |
| top of the oval platform (the body rests on it) above the ground | 123 mm | 111.5 mm |

About ±3 mm. On the Infraction the front posts sit on the front bumper frame, the rear ones at the ends of the
"20 mm" body post mount (ARA320517) behind the rear shock tower.

### How it is built here
- **The posts are ARRMA's own:** Body Post Set ARAC3476 (posts with clip holes along their length and the oval
  platforms that clip onto them). The body sits on the same platforms as on the Infraction, with the same clips.
- **Body post plate** (3 mm carbon, DXF): next to the shocks there is no room for a post standing on the chassis
  plate, so the posts stand on a plate on the top brace at each end. A bar across the car in front of the diff
  housing carries the posts, two strips reach back over the two outer bearing-cap screws, which hold it (M3 × 45
  instead of × 40 for these two; no screw is added). The opening of the top brace over the diff stays open.
  Stabilising triangles in the inside corners.
- **The same plate at both ends:** it has the holes of both pairs (150 mm and 120 mm apart); at each end two are
  used. The rear section turns it with everything else.
- **Each post** is pushed down through its hole until its cross lug rests on the plate; a body clip under the
  plate holds it. The platform is clipped at the Infraction's height.
- **Heights here:** 113 mm above the chassis plate at the front (10 mm ground clearance), 96.5 mm at the rear
  (15 mm) - the same height above the ground and the wheels as on the Infraction.

### Parts (in `cad/front_bulkhead/` and, the same part, in `cad/rear_section/`)

| file | part | material | size | mass |
|---|---|---|---|---|
| step/body_post_plate.step, dxf/body_post_plate.dxf | body post plate | 3 mm carbon | 164 × 57 | 22 g |

Bought per end: 2 ARRMA body posts with platforms (ARAC3476), 2 body clips (or the clip retainers ARAC3447),
2 × M3 × 45 instead of 2 × M3 × 40.

### Notes
- **±3 mm:** body holes are usually drilled to the posts anyway; for a body with marked holes, check the posts
  against it before drilling the plate (the plate is cheap to recut).
- **Post shape from the photos:** stem 7 mm, lug, oval platform 32 × 17 mm. Check the hole of the plate (7.5 mm)
  on the real post.
- **The front plate passes 6 mm above the upper end of the front shocks;** the posts stay clear of everything over
  the whole steering and suspension travel.
- **The splitters reach further than the Infraction:** this car is 730 mm long over them, the Infraction 695 mm
  overall (data sheet), so the splitters stick out under an Infraction body.
- Not done: the centre body support post of the Infraction (ARA320500).

## Battery trays: two LiPos toward the front

| | |
|---|---|
| ![](../renders/car/6_battery.png) | ![](../renders/car/2_top.png) |

Conrad: two battery trays like the one of his speedrun car (`kleinnconrad/prototyping.rc.speedrun`,
`cad/speedrun_parts/battery_tray`), one on each side, on the outer ends of the chassis plate, toward the front.

### Where they sit
- **On the outer ends of the chassis plate:** one tray at each outer edge of the wide part of the plate, the long
  side of the battery along the car. The ears at the straps end 1 mm inside the edge of the plate; the tray spans
  97–154 mm from the centre line.
- **Toward the front (Conrad):** each tray ends 2 mm behind the front wheel arch of the plate. It reaches from
  14.7 mm behind the spool to 139.3 mm in front of it; the middle of the battery is 151 mm behind the front axle.
  37 % of the weight of the two batteries (740 g) rests on the rear axle.
- **Clearances:** with the wheels straight the front tyre stays 32 mm from the battery. At full steering lock
  the inner front tyre comes within 19.1 mm of its tray and 23.2 mm of the battery. No overlap with any part of
  the car.

### The tray

The speedrun tray, built by the principles of this car:
- **The same battery:** LiPo Absima GreenHorn V2 3S 5000 mAh 50C hardcase, 138 × 46 × 35 mm, 370 g. It has
  0.5 mm of play all round.
- **Floor** 4 mm on the chassis plate, with three windows. **End stops** 8 mm high at both ends of the battery,
  **side walls** 6 mm high, interrupted at the straps. The battery leads stay free above the end stops.
- **Two velcro straps 20 mm**, 80 mm apart: over the battery, down through a slot beside it on each side
  (24 × 4.5 mm), and through a channel under the floor (2.5 mm deep). Each strap wraps battery and floor, a loop
  of about 170 mm. Lay the straps into the channels before the tray is screwed on.
- **4 countersunk M3 × 8 from below** through the chassis plate into blind holes Ø2.5 × 4.5 mm in the end stops:
  4 mm of thread, formed by the screw or tapped M3. The speedrun car uses M3 × 6 here, so × 8 is for the 4 mm
  plate.
- **Different from the speedrun tray:**
  - the same part left and right (it is symmetric);
  - built from chamfered blocks (0.6 mm edge break);
  - a stabilising triangle of 0.5 mm in every inside corner of the pocket, as big as the play of the battery,
    so the battery never touches it;
  - triangles also where the walls end at the straps and beside the ears;
  - the window corners cut at 45° instead of rounded (r 3);
  - the strap channels chamfered at their mouths and ends, the slots at both ends.
- **24 g** (23.8 cm³ MJF PA12), as the speedrun tray. 292 short edges (under 2 mm) stay sharp where chamfers,
  triangles and openings meet.
- **Battery and straps are not part of the car** (Conrad): the car build places them only to check that they
  fit. They are neither in the CAD files nor in the renders.

**Parts** (`cad/car/`): `step/battery_tray.step`, 2× (in the table of the whole car). Bought per tray: the battery, 2 velcro straps
20 mm, 4 × M3 × 8 countersunk.

### Notes
- **Weight:** the batteries put 37 % of their weight on the rear axle, the motor behind the spool 69 % of its
  465 g. Together that is about 49 % on the rear axle. The batteries sit far out to the sides (125 mm from the
  centre line). Their place along the car is one number (`TRAY_FRONT` in `scripts/params.py`; the car build
  checks the clearances).
- **Battery size from the manufacturer** (as on the speedrun car). A different LiPo needs only `BATT` in
  `scripts/params.py`; the tray follows.
- **The straps run across the car** (left – right) as on the speedrun car.
- **The batteries stand at the edge of the plate:** their outer side is 6.5 mm inside it, their top 43 mm above
  the underside of the plate. Check the side skirts of the body against them.

## Wheels: what a wheel must have to fit

| | |
|---|---|
| ![](../renders/car/3_side.png) | ![](../renders/front_bulkhead/3_knuckle.png) |

Conrad: the driveshafts and hexes are the roller's, nothing is prolonged, and the car is as wide as the roller.
That fixes where a wheel sits: on the ARRMA hex, 139.9 mm from the centre of the car. A wheel fits if it has

| | needed | why |
|---|---|---|
| hex | 17 mm, for the ARRMA wheel nut | the hexes of the roller (ARA311035 front, ARAC9416 rear) |
| tyre | about 100 mm diameter, about 42 mm wide | ground clearance 10 / 15 mm; the Limitless tyre is 42/100 |
| hub seat | about 15 mm inside the outer face of the tyre (27 mm from its inner face) | then the car is 310 mm wide. Every millimetre less makes the car 2 mm narrower |
| rim | at least 70 mm inside over the first 20 mm from its inner edge | the knuckle sits in there: at most 33.4 mm from the axle, 1.6 mm of room in a 70 mm rim |

**The wheels of the roller are like that.** ARRMA's photo of the roller from above shows arms and hub carriers
ending at the inner edge of the tyres, front and rear; from there the axle reaches 20 to 28 mm further out to the
hex. The hub seat of ARRMA's wheel lies about in the middle of the wheel.

**The HRC60806B37 foam wheels do not fit** (1/8 "Rally Game", tyre 100 × 42, rim 75 mm outside). Their hub seat is
close to their outer face, so on the ARRMA hexes each wheel sits 12 mm further in: the car would be 286 mm wide
and the front tyres would run into the front shocks at full lock. A hex with 12 mm more offset is not an option
(Conrad): the wheel would hang 6 mm beyond the end of the axle.

**The car is drawn for a rim of only 70 mm inside** (the HRC rim; the Limitless rim is about 76 mm). So the
knuckle is small - pivot balls 21.75 mm from the axle, retainer caps 21 mm with cut corners and button head
screws - and the hinge pins sit at 19.0 and 61.0 mm. Any wheel from the table fits, also one with a bigger rim.

### Notes
- **Measure the hub seat of a wheel before buying four:** from the outer face of the tyre to the face the wheel
  nut clamps. 15 mm gives 310 mm; 10 mm gives 300 mm.
- **Wheels sold for the Limitless or the Infraction 6S** should have this mount. Foam tyres for them exist; no
  specific one is checked yet.
- **With a narrower car the front tyres come closer to the front shocks at full lock.** The build is checked for
  the 310 mm position only.
