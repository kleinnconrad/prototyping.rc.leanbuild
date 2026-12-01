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
- [How to make the parts](#how-to-make-the-parts)
- [How the car is built](#how-the-car-is-built)
- [With the electronics](#with-the-electronics)
- [Gearing and top speed](#gearing-and-top-speed)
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
| motor and gearing | Hobbywing 4278 (Ø42 × 78 mm) behind the spool, shaft forward, on a sliding mount; 34T spool gear, realistic pinions 24T–28T (the slots take up to 60T) |
| steering | servo Savöx SB-2292SG, bell cranks and steering bridge; 30° lock, Ackermann 101–118 %, no bump steer |
| front geometry | caster 15°, toe 0°, camber 0° (both adjustable) |
| rear geometry | toe-in 2.5°, camber 0° (both fixed) |
| batteries | two 3S LiPos (138 × 46 × 35 mm) in series, in trays on the outer edges of the chassis plate, toward the front |
| body | body posts at the positions of the ARRMA Infraction 6S, so its bodies fit, e.g. PROTOform Corvette C8 (PRM157700) or Dodge Challenger SRT Demon (PRM158600) |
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

## How to make the parts

| parts | material | process | why |
|---|---|---|---|
| chassis plate, top brace, splitters, pin plates, body post plates, post bridge | carbon plate | 2D milled | cheap |
| splitter mounts | aluminium 7075 plate | laser cut | cheap |
| spool housing with motor mount | aluminium 7075 | CNC milled | carries the hot motor; the most expensive part |
| all other parts: diff housings, wishbones, steering knuckles, hub carriers, battery trays, steering parts, caps | PA12 nylon | MJF 3D print | keeps the cost of the car reasonable |

## How the car is built

| | |
|---|---|
| ![](renders/car/2_top.png) | ![](renders/car/4_full_lock.png) |
| ![](renders/car/3_side.png) | ![](renders/car/5_rear.png) |

| module | what it holds | mass of the designed parts |
|---|---|---|
| **Front section** | diff housing, upper and lower wishbones, steering knuckles on pivot balls inside the rims, shocks on the front face of the housing (no shock tower), steering | 587 g |
| **Centre section** | spool housing with the ARRMA spool turned end for end; its rear wall continues sideways as the motor plate, with slots for the sliding motor | 114 g |
| **Rear section** | the front diff housing turned by 180°, wishbones, hub carriers on hinge pins, shocks on the rear face | 600 g |
| **Chassis plate and top brace** | 4 mm and 3 mm carbon. With the three housings they form a closed box from axle to axle | 767 g |
| **Battery trays** | one on each outer edge of the chassis plate, behind the front wheel arches | 48 g |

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
- **The motor sits behind the spool, its shaft forward:** the ARRMA spool is turned end for end, so both centre
  dogbones stay the same. Behind the motor there is room up to the rear diff housing: motors up to about 125 mm
  long fit.
- **The motor slides 20 mm** in slots as long as the housing allows. The largest pinion (60T) sets the height of
  all three modules.
- **Weight:** the batteries at the front and the motor at the rear balance each other: of the 1.2 kg of motor
  and batteries, about 49 % rest on the rear axle.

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

The ESC sits on the right side of the chassis plate behind the right battery. Receiver, gyro and the on/off
switch of the ESC sit on the top brace: the gyro in front of the spool housing near the servo, receiver and switch
behind it near the ESC. The motor wires and the series cables of the two packs cross the car on the chassis plate
behind the spool housing. The full list with sizes and sources: [docs/electronics.md](docs/electronics.md).

This is a picture only: ESC, receiver, gyro and switch have no mounts yet, and the cables are drawn where they
would run, not to their real lengths.

## Gearing and top speed

The pinions that are realistic with this setup – Hobbywing 4278SD G2R with 2250 kV and the EzRun MAX8 G2S on two
3S packs in series (6S), 34T spool gear, diff ratio 42/15 = 2.8, tyre 100 mm – with their theoretical top speed:

| pinion | ARRMA part (5 mm bore) | overall ratio | km/h at 22.2 V | km/h at 25.2 V | use |
|---|---|---|---|---|---|
| 24T | ARA310971 | 3.97 : 1 | 237 | 269 | start here |
| 25T | ARA310972 | 3.81 : 1 | 247 | 281 | one step up – watch the temperatures |
| 26T | ARA311056 | 3.66 : 1 | 257 | 292 | one step up – watch the temperatures |
| 27T | ARA311057 | 3.53 : 1 | 267 | 303 | one step up – watch the temperatures |
| 28T | ARA311058 | 3.40 : 1 | 277 | 314 | the limit |

- **ARRMA's Safe-D5 pinions** fit the 5 mm shaft of the 4278: they clamp on a flat of the shaft, so check that the
  motor shaft has one. Part numbers from Hobbydex (data: Hobbydex, https://hobbydex.com, CC BY 4.0).
- **24T is the smallest pinion that fits** next to the spool with a 42 mm motor; the slots take pinions up to 60T,
  but above 28T the car gets no faster, only hotter.
- **Why 28T is the limit:** the MAX8 delivers 160 A continuous, about 3.4 kW at 6S under load; with losses in
  motor, ESC and driveline about 2.6 kW reach the tyres. That pushes a 1:7 car to about 235 km/h (estimate: air
  drag of a 1:7 body, CdA about 0.015 m²). A motor delivering that much power runs at about 85 % of its no-load
  speed, so a theoretical top speed above about 275 km/h only adds current and heat.
- **The combination is already close to its limit:** Limitless owners report a MAX8 combo overheating on the
  Limitless stock gearing (27T on the same 34T spool and 2.8 diffs). Start with 24T, go up one tooth at a time and
  log the temperatures (the MAX8 records them). If 24T runs hot, more reduction needs a bigger spool gear, e.g.
  the roller's own 39T (ARA310951), which the spool housing would have to be checked for.
- **Theoretical top speed** = 2250 kV × voltage / overall ratio × π × 0.1 m: the motor at no load, the tyre at its
  nominal size; 22.2 V is the nominal voltage of the two packs, 25.2 V full. The real top speed is lower: under
  load the motor turns slower and the voltage drops. Overall ratio = 34 / pinion × 42 / 15.
- The motor itself is not the limit in rpm: Hobbywing rates the 4278SD G2R up to 60,000 rpm, 2250 kV × 25.2 V
  is 56,700 rpm.

## Wheels that fit

The wheels sit on the ARRMA hexes of the roller. A wheel fits if it has

| | needed |
|---|---|
| hex | 17 mm, for the ARRMA wheel nut |
| tyre | about 100 mm diameter, about 42 mm wide |
| hub seat | about 15 mm inside the outer face of the tyre (then the car is 310 mm wide) |
| rim | at least 70 mm inside, so that the steering knuckle fits in it |

**The roller comes with its own wheels:** dBoots Hoons 42/100 belted tyres, pre-mounted on 2.9" wheels with a
17 mm hex (ARA550063). They are the wheels the car is laid out for. Other wheels made for the Limitless or the
Infraction 6S should fit too. The HRC60806B37 foam wheels do not: their hub seat is at the outer face, so the car
would be 286 mm wide and the front tyres would touch the shocks at full lock.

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
| [`docs/electronics.md`](docs/electronics.md) | the electronics: motor, ESC, servo, batteries, receiver, gyro; where they sit, wiring, sources |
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
