# prototyping.rc.leanbuild

A 1:7 on-road RC speedrun car, designed from scratch in code-CAD on top of an ARRMA Limitless V2 roller
(diffs, centre spool, driveshafts, cup joints, shocks, hex hubs). We start with one module: **the front bulkhead and its wishbones**.

![front bulkhead](renders/front_bulkhead/1_assembly.png)

## Front bulkhead with wishbones – second sketch

| | |
|---|---|
| ![](renders/front_bulkhead/2_with_wheels.png) | ![](renders/front_bulkhead/3_exploded.png) |
| ![](renders/front_bulkhead/4_top.png) | ![](renders/front_bulkhead/6_front.png) |

Shocks, pins, driveshafts, diff and wheels are context only.

**How it works**
- **Diff housing** (MJF PA12): a rectangular frame, open at the top and at the bottom. The carbon chassis plate
  closes it below, the carbon **top brace** closes it above. The brace has a rectangular opening over the diff.
- **Diff bearings** sit in the side walls. The upper half of each seat is a rectangular **bearing cap** that drops
  into a rectangular notch and is clamped by the top brace. Brace off → caps out → diff lifts out.
- **Four M4 through-bolts**, one on each side of each diff bearing, clamp chassis plate, housing, caps and brace.
  These are the only screws of the bulkhead; nothing is threaded into the printed parts.
- **Ears:** the front and rear walls continue sideways as four rectangular ears. Each ear carries the lower and the
  upper hinge pin. A stabilising rectangle (8 × 8 mm, full height) fills the corner at the foot of every ear.
- **Shocks on the front face:** the upper hinge pin and the cross pin of the lower wishbone are prolonged forward.
  The shock sits on these two pin ends, in front of the housing. No shock tower.
- **Wishbones** (MJF PA12): flat 8 mm plates made of rectangles and triangles, with a square block around the
  ball joint. The lower one is a rectangle with two triangular windows and a rectangular lug for the shock pin;
  the upper one is a triangle. Each is the same part left and right (turned over).
- **Pinion:** a rectangular block on the rear wall holds both pinion bearings.

**Parts** (`models/front_bulkhead/`)

| file | part | material | size | mass |
|---|---|---|---|---|
| step/diff_housing.step | diff housing with ears and pinion block | MJF PA12 | 122 × 101 × 83 | 214 g |
| step/bearing_cap.step (×2) | bearing cap | MJF PA12 | 10 × 44 × 49 | 18 g |
| step/lower_wishbone.step (×2) | lower wishbone with shock lug | MJF PA12 | 79 × 75 × 12 | 25 g |
| step/upper_wishbone.step (×2) | upper wishbone | MJF PA12 | 60 × 62 × 12 | 16 g |
| step/top_brace.step, dxf/top_brace.dxf | top brace | 3 mm carbon | 122 × 74 | 21 g |
| step/chassis_plate.step | chassis plate, front section only (outline is a placeholder) | 4 mm carbon | – | – |

**Where the wishbone dimensions come from**

ARRMA publishes no lengths for these arms. What I could find:

| ARRMA data | value | source |
|---|---|---|
| arms of the Limitless / Infraction / Felony / Typhon 6S | "M" arms: AR330503 front lower, AR330215 front upper | retailer listings |
| pivot ball of these arms | AR330197, 6 × 14 × 35 mm | retailer listing |
| 6S hinge pins | 4 mm; lower 4 × 63.5 (ARA330731), upper 4 × 44.5 (ARA330732) – fit to the Limitless not confirmed | retailer listings |
| front shock | 16 mm bore, 87 mm long (ARA330628) | ARRMA |
| car | width 310 mm, wheelbase 406 mm, tyre 100 × 43 mm, rim 83 mm | ARRMA data sheet |

Derived from that (10 mm ride height assumed):

| | value |
|---|---|
| wheel centre plane / inner face of the tyre | 133.5 / 112 mm from the car centre |
| wheel axle | 40 mm above the underside of the chassis plate |
| lower ball joint | 116 mm from the centre, inside the rim |
| upper ball joint | 97 mm from the centre – it sits above the rim, so it has to stay inboard of the tyre |
| lower / upper wishbone, hinge pin to ball joint | 62.5 / 43.5 mm |
| kingpin inclination / scrub radius | 16° / 11 mm |
| ball joint | 14 mm ball as ARRMA (the joint itself is a placeholder until the upright is designed) |
| hinge pins | 4 mm as ARRMA: lower 80 mm, upper 97 mm, shock cross pin 91 mm |

**What you should know about this sketch**
- **Our wishbones are shorter than ARRMA's.** ARRMA hinges the lower arm under the diff; ours hinge on the ears,
  53.5 mm from the centre. With the same track width that leaves 62.5 mm. My estimate for the ARRMA lower arm is
  about 80 mm.
- **The shock length still sets the height.** With an 87 mm shock (78 mm assumed at ride height) the upper hinge
  pin sits 66 mm above the lower one and the housing is 83 mm tall. That is also why the upper ball joint cannot
  go inside the rim and the kingpin inclination is as high as 16°.
- **Steering lock is tight.** At 15° the tyre clears the lower wishbone by 1.2 mm and the shock spring by 2.4 mm.
  The shock lug cannot move further out; more lock means a shorter lug distance and a taller bulkhead.
- **The prolonged pins are loaded in bending.** The shock eye sits 12 mm in front of the ear on a 4 mm pin; a
  spacer sleeve is drawn, but this needs a calculation before it is built.
- **The housing got smaller.** With the shocks out of the wishbones the ears are 62 mm apart instead of 76.
- All ARRMA dimensions are placeholders until the roller is measured.
- Not designed yet: uprights, steering, pin retention, how the plate continues.

Checks run by the build: every part is one valid solid; no overlap between any designed part and the diff,
pinion, driveshafts, pins, shocks or wheels; the tyre clears everything at ±15° steering.

## Working on it
```bash
pip install -r requirements.txt
python3 cad/build.py out                                        # STEP, DXF, STL + checks
python3 cad/render.py out/stl out/hero.png hero 1600x1070 56    # views: hero rear top front wheels exploded
```
All dimensions are in `cad/params.py`. See [CLAUDE.md](CLAUDE.md) and [docs/donor_parts.md](docs/donor_parts.md).
