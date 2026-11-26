# prototyping.rc.leanbuild

A unique 1:7 RC speedrun car, designed in code-CAD on top of an ARRMA Limitless V2 roller.

![front section v0.3](renders/front_section_v0.3/1_assembly.png)

## Current state – front section v0.3 (sandwich)
Carbon chassis plate at the bottom, one diff housing screwed on from below, alu posts, carbon top brace on top.
The housing carries the diff bearings, the input-shaft bearings and both hinge-pin pairs; the top brace clamps
the bearing caps and the upper hinge pins and ties the housing to the steering posts and the brace posts.
The diff stays visible through the brace window, the front crossbeam window and the arch windows in the bearing walls.

| | |
|---|---|
| ![](renders/front_section_v0.3/2_without_top_brace.png) | ![](renders/front_section_v0.3/3_exploded.png) |
| ![](renders/front_section_v0.3/4_diff_housing.png) | ![](renders/front_section_v0.3/5_top.png) |

**All donor dimensions are placeholders** until the Limitless V2 parts are measured.

### Parts (`models/front_section_v0.3/`)
| file | part | material | volume |
|---|---|---|---|
| stl/chassis_plate.stl, dxf/chassis_plate.dxf | chassis plate, front section (continues to the centre at y = −100) | 4 mm carbon | 67 cm³ |
| stl/housing.stl | front diff housing incl. both wishbone pin pairs + input carrier | MJF PA12 (or 7075) | 125 cm³ ≈ 126 g PA12 / 350 g 7075 |
| stl/diff_caps.stl, stl/input_cap.stl | top-loaded bearing caps | PA12 / alu | 3.5 + 5 cm³ |
| stl/posts.stl | 2 steering posts (bellcrank pivots) + 2 brace posts, Ø9, M3 both ends | alu | 12 cm³ |
| stl/top_brace.stl, dxf/top_brace.dxf | top brace | 3 mm carbon | 17 cm³ |
| stl/ring_guard.stl | open hoop over the ring gear | PA12 | 3 cm³ |
| stl/g_*.stl | context only: diff, CVDs, input shaft, bearings, pins, wishbones, hubs, bellcranks | – | – |

Fastening: plate → housing 18× M3 countersunk from below; brace → housing 20× M3 from the top;
posts M3 both ends; lower hinge pins blind at the rear support with an M3 keeper at the front face;
upper pins in open U-slots clamped by the brace.

Making it: the housing has all features on the three main axes (inside corners R3, edge breaks 0.6), so it can be
3-axis milled in 5 setups or printed (MJF/SLS) flat on its base without supports (use heat-set inserts in PA12).
Plate and brace are 2D – waterjet/CNC from the DXFs.

## Working on it
See [CLAUDE.md](CLAUDE.md) for decisions, design language, code layout and commands;
[docs/design_log.md](docs/design_log.md) for how we got here; [docs/donor_parts.md](docs/donor_parts.md) for the ARRMA parts.
