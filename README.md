# prototyping.rc.leanbuild

A 1:7 on-road RC speedrun car, designed from scratch in code-CAD on top of an ARRMA Limitless V2 roller
(diffs, centre spool, driveshafts, cup joints, shocks, hex hubs). We start with one module: **the front bulkhead with its wishbones and steering knuckles**.

![front bulkhead](renders/front_bulkhead/1_assembly.png)

## Front bulkhead, wishbones and steering knuckle – eighth sketch

| | |
|---|---|
| ![](renders/front_bulkhead/2_with_wheels.png) | ![](renders/front_bulkhead/7_knuckle.png) |
| ![](renders/front_bulkhead/9_full_lock.png) | ![](renders/front_bulkhead/10_full_lock_top.png) |
| ![](renders/front_bulkhead/3_exploded.png) | ![](renders/front_bulkhead/8_detail.png) |

Diff, driveshafts, axles, pivot balls, pins, shocks and wheels are context only.

**How it works**
- **Diff housing** (MJF PA12): a rectangular frame, open at the top and at the bottom. The carbon chassis plate
  closes it below, the carbon **top brace** closes it above. The brace has a rectangular opening over the diff.
- **Diff bearings** sit in the side walls, held by a lip on the outside as in the T410R bulkhead. The upper half of
  each seat is a rectangular **bearing cap** in a pocket of the side wall, clamped by the top brace. The outer 3 mm
  of the wall stay in one piece; a U-slot in them lets the outdrive pass when the diff is lifted out.
- **Edges and corners:** every outer edge of the printed parts has a 0.6 mm chamfer. Every inside corner has a
  stabilising triangle: 3 mm at the ears and their stabilising rectangles and around the pinion block, 2.5 mm in
  the corners of the cavity and on the knuckle. The carbon plates have their outer corners cut flat, a 3 mm
  triangle in every inside corner and a 0.4 mm edge break.
- **Screws, all M3:** four countersunk screws from below fix the housing to the chassis plate, one in each
  corner, into heat-set inserts. Four screws from the top go through the top brace and the bearing caps into
  inserts in the side walls. Side walls are 10 mm, front and rear walls 8 mm thick.
- **Ears:** the front and rear walls continue sideways as four rectangular ears with a stabilising rectangle at
  the foot. Each ear carries the lower and the upper hinge pin.
- **Hinge pins:** 4 mm, with a head at the rear ear and an M3 thread on the front end. The step from 4 to 3 mm is
  a shoulder, so whatever is screwed on tightens against the pin and does not squeeze the ears. The lower pin
  gets an M3 locknut. The upper pin is prolonged and gets the ball head for the shock.
- **Shocks on the front face, on ball heads:** the upper ball head is screwed onto the upper hinge pin, the lower
  one is a ball head screw in a tapered lug of the lower wishbone. No shock tower, no cross pin.
- **Wishbones** (MJF PA12): flat 8 mm plates made of rectangles and triangles. Each ends in a block with an M6
  thread; the pivot ball is screwed in horizontally, as on the ARRMA arms. Each is the same part left and right.
- **Steering knuckle** (MJF PA12 or metal print), built like the ARRMA pivot ball upright: a vertical plate inboard
  of the wheel, with a socket for a pivot ball at the bottom and at the top, the wheel bearings in a square block in
  the middle and a steering arm behind the axle. The balls go into the sockets from the wheel side; a square
  **retainer cap** with two diagonal M3 screws holds each one. Screwing a ball in or out sets the camber.
- **Steering angle: 30° both ways,** checked at ride height, at full compression (+10 mm, chassis plate on the
  ground) and at full droop (−15.4 mm, shock fully extended). Two features make room for it.
  Each socket is open toward the wishbone through a horizontal groove across the whole inboard side, so the
  socket itself never stops the steering; lips above and below the groove hold the ball. And the plate is a wedge
  in plan: 11 mm wide at its inboard face, 24 mm at the ball plane, so its corners stay clear of the wishbone tips.
- **Driveshafts:** 3 mm, with 7.5 mm end balls.

**Parts** (`cad/front_bulkhead/`)

| file | part | material | size | mass |
|---|---|---|---|---|
| step/diff_housing.step | diff housing (body 47.5 × 60 × 78) with ears and pinion block | MJF PA12 | 92 × 65 × 78 | 178 g |
| step/bearing_cap.step (×2) | bearing cap | MJF PA12 | 7 × 38 × 44 | 10 g |
| step/lower_wishbone.step (×2) | lower wishbone with shock lug | MJF PA12 | 57 × 59 × 12 | 20 g |
| step/upper_wishbone.step (×2) | upper wishbone | MJF PA12 | 57 × 44 × 12 | 12 g |
| step/steering_knuckle_R.step, _L.step | steering knuckle, right and mirrored left | MJF PA12 | 27 × 44 × 88 | 23 g |
| step/retainer_cap.step (×4) | retainer cap for a pivot ball | MJF PA12 | 4 × 24 × 24 | 2 g |
| step/top_brace.step, dxf/top_brace.dxf | top brace | 3 mm carbon | 92 × 60 | 17 g |
| step/chassis_plate.step | chassis plate, front section only (outline is a placeholder) | 4 mm carbon | – | – |

**Where the dimensions come from**

| | value | source |
|---|---|---|
| diff | T410R diff × 1.25: 37.5 mm over the bearings, ring gear Ø39.9, case Ø31, pinion Ø17.6 | Conrad's caliper measurements in [prototyping.rc.speedrun](https://github.com/kleinnconrad/prototyping.rc.speedrun) (`bulkhead_lower_parameters.json`), scaled by 1.25 |
| diff bearings / pinion bearings | 12.5 × 18.75 × 5 / 6.25 × 12.5 × 5 – scaled envelopes, not catalogue sizes | same |
| joint cups, driveshaft balls | Ø12.5, Ø7.5 | `running_gear_parameters.json`, scaled by 1.25 |
| driveshaft | Ø3 | Conrad |
| shock | 16 mm bore, 87 mm long (ARA330628); 78 mm assumed at ride height | ARRMA |
| car | width 310 mm, wheelbase 406 mm, tyre 100 × 43 mm, rim 83 mm | ARRMA Limitless V2 data sheet |
| wheel bearings, hex | 8 × 16 × 5, hex 17 × 13.6 | ARRMA part list |

Derived from that (10 mm ride height assumed):

| | value |
|---|---|
| diff housing | 47.5 mm wide, 60 mm long, 78 mm tall |
| hinge pins | 38 mm from the centre; lower pin 11 mm, upper pin 75 mm above the plate underside |
| both wishbones, hinge pin to pivot ball | 63 mm (51 mm to the tip face) |
| pivot balls | 14 mm as ARRMA AR330197, 6 mm neck and M6 thread assumed; both 101 mm from the centre |
| kingpin inclination / scrub radius | 0° / 32.5 mm |
| steering knuckle | plate 12 mm thick, 24 mm wide, 88 mm tall |
| wheel axle | 40 mm above the plate underside; the diff axis is at 38 mm, so the driveshaft is almost level |

**Bought parts this sketch assumes**

| part | qty | note |
|---|---|---|
| M3 × 10 countersunk | 4 | chassis plate → housing |
| M3 × 45 | 4 | top brace + bearing cap → side wall |
| M3 heat-set insert | 18 | 4 bottom, 4 under the bearing caps, 2 in the shock lugs, 8 in the knuckles |
| M3 × 10 countersunk | 8 | retainer caps → knuckles |
| hinge pin Ø4 × 60 with head, M3 thread | 2 | lower pins, with M3 locknut |
| hinge pin Ø4 × 68 with head, M3 thread | 2 | upper pins, the ball head is screwed on |
| ball head with M3 internal thread | 2 | upper shock mounts |
| ball head screw M3 | 2 | lower shock mounts |
| pivot ball Ø14 (ARRMA AR330197) | 4 | screwed into the wishbone tips |

The hinge pins are not a catalogue part as drawn (4 mm shank, M3 end); they are a simple turned part.

**What you should know about this sketch**
- **What is still sharp:** bearing seats, the bottoms of blind holes and the mouths of the ball sockets, on purpose.
  The build also counts short edges under 3 mm where chamfers meet (44 on the housing, 42 on each knuckle, 28
  and 20 on the wishbones, 8 on each bearing cap), and a few longer ones: 4 on the housing and 2 on each bearing
  cap at the split line of the bearing seats, 4 on the lower wishbone at its tip.
- **The wishbones lost their inboard corners.** A 45° cut on each end of the hinge barrel makes room for the
  triangles at the ears.
- **The diff is an estimate.** A 1:8-class diff is bigger than a 1:10 diff, but 1.25 is a round factor, not a
  measurement. What I found on the ARRMA 6S diff points to more: its bearings are 15 × 21 × 4 against 10 × 15 × 4
  on the T410R. Every millimetre of diff width moves the hinge pins and changes the wishbone length one to one.
- **The ball heads are 6.8 mm placeholders.** They have to match the eyes of the ARRMA shocks.
- **The upper ball head sits 12 mm in front of the ear,** because the shock spring has to clear the front face.
  The 4 mm pin carries the shock load over that distance in bending; this needs a calculation.
- **The knuckle now sits inboard of the wheel,** as in your picture. That costs wishbone length: 63 mm to the ball
  instead of 78 / 72 mm. The scrub radius goes from 11 to 32.5 mm and the kingpin is vertical.
- **The bulkhead grew 10 mm taller.** The lower shock mount has to stay on the shorter lower wishbone, 45 mm from
  the hinge pin. With the 87 mm shock that puts the upper hinge pin 64 mm above the lower one; the housing is now
  78 mm tall and the knuckle 88 mm.
- **The pivot ball dimensions are assumed** from the ARRMA part name (14 mm ball; I took a 6 mm neck and M6
  thread). A thicker neck needs a taller groove, which leaves thinner lips to hold the ball. The M6 thread is cut
  directly into the PA12 wishbone tip, as ARRMA does.
- **Tightest spots at full compression and 30° steering:** knuckle to wishbone tips 2.1 mm, driveshaft to knuckle
  2.3 mm, tyre to shock spring 3.4 mm. The upper wishbone passes 1.5 mm under the top brace.
- **The compression limit is the ground, not the shock.** At +10 mm the shock is 72 mm long; whether the ARRMA
  shock can go that short has to be measured. The wishbones are then at 9° and the stud grooves allow 12°.
- **What limits the steering now:** at ride height the wheel can turn 32.5° one way (then the tyre reaches the
  shock spring, 2.5 mm away at 30°) and 47.5° the other way. The driveshaft joint is not checked; it is a placeholder.
- **The ball is held by less material than before.** Toward the wishbone only the two lips above and below the
  groove hold it (about 2 mm of the ball's height each). That needs a test print or a metal knuckle.
- The bottom of the knuckle is 1 mm below the underside of the chassis plate.
- **The lower hinge pin is low:** its barrel clears the chassis plate by 1.5 mm.
- **The 3 mm driveshaft is drawn, not calculated.**
- Not designed yet: steering linkage, how the plate continues.

Checks run by the build: every part is one valid solid; the sharp edges left on each part are counted; no overlap
between any two parts at ride height, at full compression and at full droop – each straight ahead and at ±30°
steering, with shock and driveshaft following the wheel. It also reports how far the wheel could turn at ride
height before something touches.

## Working on it
Layout: `cad/` holds the CAD files (STEP, DXF, part list), `scripts/` the Python code that generates them,
`renders/` the images, `docs/` the donor part list.

```bash
pip install -r requirements.txt
python3 scripts/build.py out                                        # STEP, DXF, STL + checks
python3 scripts/render.py out/stl out/hero.png hero 1600x1070 56    # views: hero rear top front wheels knuckle detail exploded
```
All dimensions are in `scripts/params.py`. See [CLAUDE.md](CLAUDE.md) and [docs/donor_parts.md](docs/donor_parts.md).
