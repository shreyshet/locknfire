# LockNFire v2: base (pan axis, stationary half)

![drawing](img/base_drawing.png)
![exploded](img/base_exploded.png)

The base holds the pan NEMA 17, the 61814 bearing that carries the whole turret, and all the
electronics (Arduino UNO Q, ESP32 + 2× TMC2209 on a perfboard). The rotating hub, which carries the 90T ring gear,
bolts through the bearing. It's the next design step, and the ring gear is shown here only for clearance checks.

## Key numbers

| | |
|---|---|
| Footprint | Ø200 mm × 97 mm tall (to bearing retainer top) |
| Pan drive | printed herringbone gears, m1.25, 25° helix, 10 mm face |
| Ratio | 15T pinion → 90T ring = 6:1 (0.01875°/microstep at 1/16) |
| Centre distance | 65.625 mm nominal, bracket slides ±2.5 mm |
| Mesh check | teeth just clear at nominal; contact begins 0.05–0.1 mm closer (CAD-verified) |
| Bearing | 61814-2RS, 70 × 90 × 10. Housing ledge Ø85 (outer ring only, < Da max 86.8). Hub shoulder must be Ø75 (> da min 73.2, < d1 76.6) |
| Motor | any NEMA 17, body length 34–48 mm, 5 mm D-shaft ≥ 22 mm long |

All dimensions live in `cad/params.py`. Change a number and run `python3 cad/build.py` to regenerate
every STL/STEP and re-run the clearance checks (`RESULT: all clear` = no part collides with another).

## Parts to print

| STL | Qty | Material | Orientation / notes |
|---|---|---|---|
| `base_tub` | 1 | PLA or PETG | as modelled (floor down). Needs a bed ≥ 205 mm. 3 walls, 20% infill |
| `base_lid` | 1 | PETG | flat side down. Carries the turret, so use 4 walls and 40% infill |
| `bearing_retainer` | 1 | PLA/PETG | flat |
| `pan_motor_bracket` | 1 | PETG | upside down (motor plate on the bed), no supports |
| `pan_pinion` | 1 | PETG | teeth on the bed, hub up. 100% infill, 0.12–0.16 mm layers |

## Hardware

| Item | Qty |
|---|---|
| 61814-2RS bearing (70 × 90 × 10) | 1 |
| NEMA 17 stepper, 34–48 mm body | 1 |
| M3 brass heat-set inserts (needs a 4.0 mm hole, ≥ 5.7 mm long) | 25 |
| M3×8 socket screws (lid 6, retainer 6, bracket feet 4) | 16 |
| M3×10 socket screws (motor) | 4 |
| M3×6 screws (board standoffs) | 8 |
| M3×12 screw (jack screw) + M3 nut as a lock nut | 1 |
| M3×6 set screw + M3 nut (pinion) | 1 |
| Ø12 mm stick-on rubber feet | 4 |
| 22 mm E-stop (NC), 12 mm latching ARM switch, 5.5×2.1 panel DC jack (11 mm hole) | 1 each |

## Assembly

1. Press heat-set inserts into all lid bosses, standoffs, bracket feet, lid retainer holes, and the jack-screw
   boss. The jack-screw insert goes in from **outside** the tub.
2. Put the M3 nut in the pinion's nut trap. Slide the pinion onto the motor shaft with the set screw on the flat and the
   teeth 9 mm above the motor face. The gear face runs 64–74 mm from the floor underside.
3. Slide the motor into the bracket from the open side and screw it to the plate (4× M3×10).
4. Drop the bracket in and fit the 4× M3×8 from **under** the floor through the slots. Leave them loose.
5. Drop the bearing into the lid pocket and fit the retainer (6× M3×8).
6. Install the hub (next step): its spigot goes through the bearing and the ring gear screws on from below. Then
   set the lid on the tub, with the ring gear meshing the pinion, and fit the 6 lid screws.
7. **Set the mesh:** turn the jack screw in until the turret has no perceptible play when you rock it by hand,
   then back it off about 1/8 turn so it turns freely. Tighten the 4 floor screws, then the jam nut on the jack screw.

## Panel cut-outs (angles measured CCW from the motor, looking down)

| Cut-out | Angle | Height |
|---|---|---|
| E-stop 22 mm | 180° | 40 mm |
| ARM switch 12 mm | 215° | 42 mm |
| DC jack 11 mm | 100° | 40 mm |
| USB slot 14 × 8 | 125° | 22 mm |

Check your parts before printing:
- The perfboard holes are modelled at an 85 × 65 mm pattern (7×9 cm board, 2.5 mm inset). Measure your board and edit
  `PERF_*` in `params.py` if yours differs.
- The UNO Q uses the standard Arduino UNO hole pattern.
- Panel-mount switches vary. Check each hole diameter against your switch before printing.
