# prototyping.rc.leanbuild

A 1:7 on-road RC speedrun car, designed from scratch in code-CAD. The driveline, shocks and wheel hexes come
from an ARRMA Limitless V2 roller; everything else is designed here.

![the car](renders/car/1_car.png)

## At a glance

| | |
|---|---|
| size | wheelbase 406 mm, 310 mm wide over the tyres, 730 mm long over both splitters (as the Limitless) |
| ground clearance | 10 mm front, 15 mm rear, under a flat chassis plate (the car stands nose down by 0.7°) |
| height | 71 mm from the underside of the chassis plate to the top brace |
| driveline | 4WD: ARRMA diffs front and rear, ARRMA spool in the centre, CVDs at the front, dogbones at the rear |
| motor and gearing | 4274 motor on a sliding mount; 34T spur with pinions from 24T to 60T |
| steering | servo Savöx SB-2292SG, bell cranks and steering bridge; 30° lock, Ackermann 101–118 %, no bump steer |
| front geometry | caster 15°, toe 0°, camber 0° (both adjustable) |
| rear geometry | toe-in 2.5°, camber 0° (both fixed) |
| batteries | two 3S LiPos (138 × 46 × 35 mm) in trays on the outer edges of the chassis plate, toward the rear |
| body | body posts at the positions of the ARRMA Infraction 6S, so its bodies fit |
| designed parts | 45 parts, about 2.1 kg |

## Design principles

- **Few parts, few screws.** Three modules on one chassis plate under one top brace. Parts are reused: the diff
  housing is the same front and rear; one bearing cap serves both diffs and the spool; splitter, splitter mount,
  body post plate and battery tray are each one part used twice.
- **Rectangles and triangles.** Every outer edge has a chamfer, every inside corner a stabilising triangle.
- **Cheap to make.** Flat carbon plates (2D cut, a DXF for each), MJF PA12 prints, flat aluminium plates for the
  splitter mounts.
- **Standard parts.** All screws are M3, countersunk from below wherever they pass the chassis plate. The ball
  bearings in the designed parts are 688 and 6702.

## How the car is built

| | |
|---|---|
| ![](renders/car/2_top.png) | ![](renders/car/4_full_lock.png) |
| ![](renders/car/3_side.png) | ![](renders/car/5_rear.png) |

| module | what it holds | mass of the designed parts |
|---|---|---|
| **Front section** | diff housing, upper and lower wishbones, steering knuckles on pivot balls inside the rims, shocks on the front face of the housing (no shock tower), steering | 587 g |
| **Centre section** | spool housing; its front wall continues sideways as the motor plate, with slots for the sliding motor | 114 g |
| **Rear section** | the front diff housing turned by 180°, wishbones, hub carriers on hinge pins, shocks on the rear face | 600 g |
| **Chassis plate and top brace** | 4 mm and 3 mm carbon. With the three housings they form a closed box from axle to axle | 767 g |
| **Battery trays** | one on each outer edge of the chassis plate, in front of the rear wheel arches | 48 g |

Front and rear section each include a **splitter** (4 mm carbon, in the plane of the chassis plate) on an
aluminium **splitter mount** (245 g per end) and a carbon **body post plate** on the top brace (22 g).

| front section | centre section | rear section |
|---|---|---|
| ![](renders/front_bulkhead/1_assembly.png) | ![](renders/centre_section/1_assembly.png) | ![](renders/rear_section/1_assembly.png) |
| ![](renders/front_bulkhead/2_exploded.png) | ![](renders/centre_section/2_exploded.png) | ![](renders/rear_section/2_exploded.png) |

**What is special**
- **The hinge pins are plain 4 × 60 mm pins,** held by small carbon pin plates on the ears. The upper pins of the
  housings end in an M3 thread that carries the upper end of the shock.
- **The steering knuckle sits inside the rim,** as on the Limitless: the outer joint of the ARRMA CVD is the
  kingpin. The retainer caps of the pivot balls have a window, so the camber can be set with the caps in place.
- **The steering bridge passes above the centre driveshaft** on tall steering posts; a carbon post bridge ties
  the two posts together. The servo hangs between two mounts, 2.4 mm above the chassis plate.
- **The rear toe-in is built into the hub carriers:** no toe link, all hinge axes parallel.
- **The motor slides 20 mm** in slots as long as the housing allows. The largest pinion (60T) sets the height of
  all three modules.

| steering knuckle | steering | hub carrier | battery tray |
|---|---|---|---|
| ![](renders/front_bulkhead/3_knuckle.png) | ![](renders/front_bulkhead/4_steering.png) | ![](renders/rear_section/3_hub_carrier.png) | ![](renders/car/6_battery.png) |

In the pictures the housings, wishbones, knuckles, hub carriers and steering parts are drawn in aluminium. That
is the look of the renders only: these parts are designed for MJF PA12 (or a metal print).

## Wheels that fit

The wheels sit on the ARRMA hexes of the roller. A wheel fits if it has

| | needed |
|---|---|
| hex | 17 mm, for the ARRMA wheel nut |
| tyre | about 100 mm diameter, about 42 mm wide |
| hub seat | about 15 mm inside the outer face of the tyre (then the car is 310 mm wide) |
| rim | at least 70 mm inside, so that the steering knuckle fits in it |

Wheels made for the Limitless or the Infraction 6S should fit. The HRC60806B37 foam wheels do not: their hub seat
is at the outer face, so the car would be 286 mm wide and the front tyres would touch the shocks at full lock.

## Open points

**Measure on the roller before ordering parts**
- **The diff is a placeholder** (a Carten T410R diff scaled by 1.25, with the ARRMA bearings). Its outdrive cups
  set where the CVDs start, and so where the kingpins and wheels sit.
- **Stroke of the shocks:** they must compress from 87 mm to 59.1 mm at the front and to 54.6 mm at the rear.
  ARRMA publishes no stroke.
- **Driveshaft lengths:** the centre dogbones (116 mm) sit 1.5 mm deeper in each cup than drawn, the rear ones
  (91 mm) 1.7 mm further out, if ARRMA's lengths are overall lengths.
- **ARRMA axles, hexes and spool** are measured in product photos (±1 mm). The distance between the spool
  bearings sets where the walls of the spool housing stand.
- **Servo, servo horn and motor:** hole patterns and shaft positions are taken from photos and usual values.

**Weak spots**
- **Motor heat:** the motor is bolted to the spool housing, and PA12 softens at about 95 °C under load. This is
  the part to print in metal. The motor has no second support at its far end.
- **Steering posts:** the 8 mm pin of a post carries the bell crank bearings; a metal post is the safe choice.
- **No servo saver:** a hit on a front wheel goes into the servo gears.
- **The chassis plate** weighs 658 g and is 528 mm long: it does not fit a 500 mm carbon sheet.
- **The batteries sit far back and far out:** 62 % of their weight rests on the rear axle. The trays can move
  forward along the plate.

**Not designed yet:** electronics (speed controller, receiver), bumper, wing, motor support.

## Files

| where | what |
|---|---|
| [`cad/`](cad/) | every designed part as STEP and STL, every flat part as DXF, a part list per module |
| [`cad/README.md`](cad/README.md) | **all details:** how each part works, dimensions and their sources, bought parts, checks |
| `cad/car/step/car_assembly.step` | the whole car assembled, every part as its own named solid |
| `cad/car/stl/car_assembly.stl` | the whole car assembled as one STL mesh |
| [`docs/donor_parts.md`](docs/donor_parts.md) | the ARRMA parts of the roller with their part numbers |
| `scripts/` | the Python code that generates everything; all dimensions are in `scripts/params.py` |
| `renders/` | the 15 pictures |

## Build it

```bash
uv sync && source .venv/bin/activate        # Python 3.13 and the packages from uv.lock
python3 scripts/build.py out                # front section: STEP, STL, DXF and checks (~3 min)
python3 scripts/build_centre.py out_centre  # centre section
python3 scripts/build_rear.py out_rear      # rear section
python3 scripts/build_car.py out_car        # whole car: plates, battery tray, assembly, checks
bash scripts/render_all.sh                  # the 15 pictures in renders/ (~15 min)
```

Every build must end with `ALL CHECKS PASSED`. The builds check that every part is one valid solid and that no
two parts of the car overlap: at ride height, at full compression and full droop, straight ahead and at full
steering lock, and for the smallest and the largest pinion.

Dependencies are declared in `pyproject.toml` and pinned in `uv.lock`; Dependabot proposes updates once a week.
Working notes for the project are in [CLAUDE.md](CLAUDE.md).
