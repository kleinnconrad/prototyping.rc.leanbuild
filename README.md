# prototyping.rc.leanbuild

A 1:7 on-road RC speedrun car, designed from scratch in code-CAD. The driveline, shocks and wheel hexes come
from an ARRMA Limitless V2 roller; everything else is designed here.

> **Work in progress.** The whole project is unfinished: no part has been built or tested yet, and every part may
> still change (see [Open points](#open-points)).
>
> **© 2026 Conrad Kleinn ([@kleinnconrad](https://github.com/kleinnconrad)). All rights reserved.** The designs may not be used
> without my permission (see [Copyright](#copyright)).

![the car](renders/car/1_car.png)

![the car without tyres](renders/car/1_car_no_tyres.png)

**Contents**
- [At a glance](#at-a-glance)
- [Design principles](#design-principles)
- [How the car is built](#how-the-car-is-built)
- [With the electronics](#with-the-electronics)
- [Wheels that fit](#wheels-that-fit)
- [Open points](#open-points)
- [Files](#files)
- [Build it](#build-it)
- [Copyright](#copyright)

All details of every part are in [`cad/README.md`](cad/README.md).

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
- **Cheap or high class: the design allows both.** The housings, wishbones, knuckles, hub carriers and steering
  parts can be made in either of two ways:
  - **cheap:** MJF 3D prints in PA12 nylon;
  - **high class, expensive:** CNC milled from aluminium 7075.

  The flat parts are the same in both versions: carbon plates (2D cut, a DXF for each) and laser cut aluminium
  7075 plates for the splitter mounts.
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

The pictures show the aluminium version: housings, wishbones, knuckles, hub carriers and steering parts in
aluminium. The masses in this README and in the part lists are those of the PA12 version.

## With the electronics

![the car with its electronics](renders/car/7_electronics.png)

| | |
|---|---|
| motor and ESC | Hobbywing combo HW38010607: EzRun 4278SD G2R 2250 kV and EzRun MAX8 G2S |
| servo | Savöx SB-2292SG with the Savöx SH-82 aluminium clamp horn |
| batteries | 2 × Absima GreenHorn V2 3S 5000 mAh hardcase, connected in series (6S) |
| receiver | Konect RG209S (9 channels) |
| gyro | SkyRC GC301 |

The ESC sits on the right side of the chassis plate in front of the battery; receiver, gyro and the on/off switch
of the ESC sit on the top brace. The motor wires cross the car on the chassis plate in front of the servo.

This is a picture only: ESC, receiver, gyro and switch have no mounts yet, and the cables are drawn where they
would run, not to their real lengths. The 4278 motor is 4 mm longer than the 4274 the car is drawn for; it fits,
1.1 mm from the left bell crank at full lock.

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

The car is drawn from published sizes and product photos; no donor part has been measured yet. What has to
happen before the parts are made, in this order:

- **Buy the roller.** The ARRMA Limitless V2 roller supplies the donor parts
  ([`docs/donor_parts.md`](docs/donor_parts.md)).
- **Measure the donor parts with a caliper:** diffs, spool, driveshafts, axles, hexes and shocks. The values
  replace the estimates in `scripts/params.py`.
- **Redo the parts where the measurements differ.** Any designed part may have to change to fit the real donor
  parts.
- **Look closer at the mounting of the wishbones and of the shocks.** Both need more investigation before
  they are final.
- **Print the parts in FDM to verify them:** fit of the donor parts, assembly, suspension travel and steering.
- **Order the parts** once the verification prints are fine: carbon plates, aluminium plates, and the 3D parts
  as MJF PA12 prints or CNC milled in aluminium 7075.

## Files

| where | what |
|---|---|
| [`cad/`](cad/) | every designed part as STEP and STL, every flat part as DXF, a part list per module |
| [`cad/README.md`](cad/README.md) | **all details:** how each part works, dimensions and their sources, bought parts, checks |
| `cad/car/step/car_assembly.step` | the whole car assembled, every part as its own named solid |
| `cad/car/stl/car_assembly.stl` | the whole car assembled as one STL mesh |
| [`docs/donor_parts.md`](docs/donor_parts.md) | the ARRMA parts of the roller with their part numbers |
| `scripts/` | the Python code that generates everything; all dimensions are in `scripts/params.py` |
| `renders/` | the pictures: the 16 of `scripts/render_all.sh` and the car with its electronics |

## Build it

```bash
uv sync && source .venv/bin/activate        # Python 3.13 and the packages from uv.lock
python3 scripts/build.py out                # front section: STEP, STL, DXF and checks (~3 min)
python3 scripts/build_centre.py out_centre  # centre section
python3 scripts/build_rear.py out_rear      # rear section
python3 scripts/build_car.py out_car        # whole car: plates, battery tray, assembly, checks
bash scripts/render_all.sh                  # the 16 pictures in renders/ (~16 min)
python3 scripts/render.py out_car/stl renders/car/7_electronics.png electronics 1920x1280 80   # with electronics
```

Every build must end with `ALL CHECKS PASSED`. The builds check that every part is one valid solid and that no
two parts of the car overlap: at ride height, at full compression and full droop, straight ahead and at full
steering lock, and for the smallest and the largest pinion.

Dependencies are declared in `pyproject.toml` and pinned in `uv.lock`; Dependabot proposes updates once a week.
Working notes for the project are in [CLAUDE.md](CLAUDE.md).

## Copyright

© 2026 Conrad Kleinn ([@kleinnconrad](https://github.com/kleinnconrad)). All rights reserved.

The designs in this repository – CAD files, code, renders and documentation – may not be used, copied, modified,
manufactured or distributed without my prior written permission. The full notice is in [LICENSE](LICENSE). To ask
for permission, open an issue or contact me on GitHub.
