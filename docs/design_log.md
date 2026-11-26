# Design log

## Goal
1:7 speedrun car built on an ARRMA Limitless V2 roller. Buy what has to be bought (ARRMA drivetrain,
screws, bearings), design the rest. Prefer MJF PA12 and carbon plates; keep parts CNC-able.

## Front section iterations (26 Nov 2026)

| version | idea | verdict |
|---|---|---|
| v0.1 – `archive/v0.1_openscad` | one-piece front module (floor, diff housing, pivot pillars, steering bosses, splitter nose) in OpenSCAD, top-loaded bearings, carbon deck clamps everything | technically sound, right direction, but "really ugly – heavy brutalist" ([image](history/v0.1_blocky_one_piece.png)) |
| v0.2a – organic | same interfaces, slender tapered struts with smooth blends (SDF modelling) | "too light and too organic" ([image](history/v0.2a_organic.png)) |
| v0.2b – technical | 2.5D machined shapes, R3 corners, triangulated windows, gussets, open around the diff | technical look OK, but "looks like separate parts glued to the plate" ([image](history/v0.2b_technical_assembled_look.png)) |
| v0.2c – carved block | whole module pocketed out of one block (tub) | looks like one piece, but "wrong approach" – the chassis should be a sandwich ([image](history/v0.2c_carved_block.png)) |
| **v0.3 – sandwich** | carbon chassis plate + diff housing (diff, input bearings, both pin pairs) screwed from below + alu posts + carbon top brace | current |

## Requirements collected along the way
- Housings and mounts sit on a carbon chassis plate; a carbon top-brace system ties them together, posts where needed.
- Wishbone mounts: integrated in the diff housing (Conrad's choice over separate mounts).
- Pivot-ball suspension: upper + lower wishbones on hinge pins.
- Integrated steering posts, front splitter mount.
- Parts top-loaded, fixed when the top brace is mounted.
- Technical, machined design language: radii and triangles for stability, no sharp corners, easy for CNC and MJF/SLS.
- Openness: seeing the diff spin is a feature.

## Open questions
- Real donor dimensions (see CLAUDE.md, next steps).
- Lower wishbone droop vs. chassis plate (plate is relieved under the arms; check with real arm geometry).
- Splitter design (currently only 3 mounting holes in the plate nose).
- Brace stiffness with the large diff window – FEA once dimensions are real.
