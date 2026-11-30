# Electronics

> **Work in progress:** none of these parts is fitted to the car yet; there are no mounts for ESC, receiver and
> gyro. © 2026 Conrad Kleinn ([@kleinnconrad](https://github.com/kleinnconrad)). All rights reserved
> ([LICENSE](../LICENSE)).

The electronics Conrad chose for the car. They are drawn in one picture, the car with its electronics
(`renders/car/7_electronics.png`, built by `scripts/electronics.py`); they are not CAD parts.

**Contents**
- [Parts](#parts)
- [Where they sit](#where-they-sit)
- [Wiring](#wiring)
- [Do they work together](#do-they-work-together)
- [Sources](#sources)

## Parts

| part | product | number | size | mass | qty |
|---|---|---|---|---|---|
| motor | Hobbywing EzRun 4278SD G2R, sensored brushless, 2250 kV, 3–6S, 5 mm shaft, 6.5 mm bullets, 4 × M3 and 4 × M4 on a 25.4 mm bolt circle, up to 60,000 rpm | combo HW38010607 (motor alone 30402141) | Ø42 × 78 mm | 465 g | 1 |
| ESC | Hobbywing EzRun MAX8 G2S, 160 A, 3–6S, BEC 6 / 7.4 / 8.4 V (6 A), XT90 input, 6.5 mm bullet sockets, fan 30 × 30 × 10, on/off switch | combo HW38010607 | 60 × 48 × 40.5 mm | 192 g with wires | 1 |
| servo | Savöx SB-2292SG, brushless, high voltage, steel gears, 25T spline, 50 kg·cm and 0.055 s/60° at 8.4 V | SB-2292SG | 40.3 × 20.2 × 38.7 mm | 79 g | 1 |
| servo horn | Savöx SH-82, aluminium clamp horn for the 25T spline, ball in the 32 mm hole | SX-H-SH-82 | 53 mm long | – | 1 |
| batteries | Absima GreenHorn V2 LiPo 3S 5000 mAh 50C, hardcase | – | 138 × 46 × 35 mm | 370 g | 2 |
| receiver | Konect RG209S, 9 channels, 2.4 GHz, for the Konect X9S transmitter, 3.5–9 V | KN-XR-RG209S | 36 × 22.8 × 12.6 mm | 8.3 g | 1 |
| gyro | SkyRC GC301 steering gyro, 4–8.4 V | SK-600142-01 | 21 × 21 × 11 mm | 3.6 g | 1 |

Also needed: a series adapter for the two packs (two XT90 → one XT90), 4 velcro straps 20 mm for the battery
trays, double-sided tape for ESC, receiver, gyro and switch.

Total about 1.49 kg (motor 465 g, ESC 192 g, servo 79 g, batteries 740 g, receiver and gyro 12 g; without horn,
adapter and straps).

## Where they sit

| part | place |
|---|---|
| motor | behind the rear wall of the spool housing on the left, its shaft forward (the motor plate) |
| servo | across the car right of the centre, behind the front diff housing, on its two servo mounts |
| batteries | in the two battery trays on the outer edges of the chassis plate, behind the front wheel arches |
| ESC | on the right side of the chassis plate, behind the right battery |
| receiver, ESC switch | on the top brace, behind the spool housing |
| gyro | on the top brace, in front of the spool housing, near the servo |

Only the motor, the servo and the batteries have a seat in the design (motor plate, servo mounts, battery trays).
The ESC, receiver, gyro and switch are drawn as taped down; their mounts are not designed yet.

## Wiring

- **Batteries in series:** the two 3S packs make 6S (22.2 V nominal, 25.2 V full). The XT90 of each pack sits
  right behind it; the series cables cross the car on the chassis plate behind the spool housing.
- **Motor → ESC:** the three phase wires and the sensor lead run from the end bell of the motor behind the motor
  and the ESC on the chassis plate, under the rear centre dogbone.
- **Servo → gyro → receiver:** the servo plugs into the gyro, the gyro into the steering channel of the
  receiver. The ESC lead goes into the throttle channel; the BEC of the ESC powers receiver, gyro and servo.

## Do they work together

| check | result | source |
|---|---|---|
| motor on this ESC | Hobbywing: with 6S a 4278 motor up to 2400 kV; the 4278SD has 2250 kV | hobbywing.com, MAX8 G2S |
| voltage | 6S from two 3S packs in series: within 3–6S of ESC and motor | hobbywing.com |
| BEC voltage | set it to 7.4 V (or 8.4 V): the servo is a high-voltage servo, the receiver takes up to 9 V, the gyro up to 8.4 V | savox-servo.com, konect-rc.com, skyrc.com |
| motor direction | the motor sits behind the spur gear: set its direction in the ESC so that the car drives forward | this design |
| pinions | 24T to 28T on the 34T spool: above 28T the car gets no faster, only hotter; start with 24T and log the temperatures | [root README](../README.md#gearing-and-top-speed), arrmaforum.com |

Sizes are the published ones. Check hole patterns, wire lengths and connectors on the parts before the mounts
are designed.

## Sources

- Motor and ESC: [Hobbywing EzRun MAX8 G2S](https://www.hobbywing.com/en/products/ezrunmax8g2s),
  [Hobbywing EzRun 4268 & 4278 SD G2R](https://www.hobbywing.com/en/products/ezrun4268g2r); shop:
  [monsterhopups.de, combo HW38010607](https://www.monsterhopups.de/Hobbywing-HW38010607-Ezrun-MAX8-G2S-Combo-mit-4278SD-2250kV-G2R)
- Receiver: [Konect Radio X9S](https://konect-rc.com/radio-x9s/) (receiver RG209S); shop:
  [rcfox.de, KN-XR-RG209S](https://www.rcfox.de/KN-XR-RG209S-Konect-9-Kanal-Empfaenger-RG209S-fuer-X9S)
- Gyro: [SkyRC GC301](https://www.skyrc.com/GC301_Gyro); shop:
  [monsterhopups.de, SK600142-01](https://www.monsterhopups.de/SkyRC-SK600142-01-Car-Gyro-GC301)
- Servo and horn: [savox-servo.com](https://www.savox-servo.com) (SB-2292SG, SH-82)
- Batteries: Absima GreenHorn V2 3S 5000 mAh hardcase, the battery of the battery trays (size from the
  manufacturer, as on Conrad's speedrun car)
- Bolt circle of the motor, servo torque and mass, pinion part numbers: the open parts database Hobbydex.
  Data: Hobbydex (https://hobbydex.com), CC BY 4.0
