# LockNFire v2: base (pan axis)

![drawing](img/base_drawing.png)
![exploded](img/base_exploded.png)

The base holds the pan NEMA 17 and all the electronics (Arduino UNO Q, ESP32 + 2× TMC2209 on a
perfboard). On top, a 4 in lazy-susan bearing carries the turntable deck, and the tilt yoke will
bolt onto the deck in the next step.

## How the pan axis works

- **The lazy susan takes the weight.** Its two square plates sit in 1.5 mm square pockets, one in the
  lid and one under the deck. Nothing screws into the bearing, so its hole pattern doesn't matter.
- **The M8 pivot locates everything.** An M8×90 bolt stands up from a hex pocket under the floor
  through a printed column. A 608ZZ sits in the centre of the ring gear, so the gear stays exactly
  65.625 mm from the pinion. The nyloc nut clamps the 608's inner ring onto the column step, which
  sits 0.5 mm below the outer-ring ledge. Tightening it pulls the whole turret down onto the lazy
  susan, which removes the bearing's wobble.
- **The drive is printed herringbone gears.** A 15T pinion on the motor drives a 90T ring gear, a
  6:1 ratio, so each 1/16 microstep turns the turret 0.019°. Gear mesh is set from outside with the
  jack screw.
- **Wiring runs through the middle.** Cables from the deck go down the hub tube and out through three
  large windows in the gear web.
- **Homing.** A tab under one gear spoke presses a microswitch once per revolution.

## Key numbers

| | |
|---|---|
| Footprint | Ø200 mm, 99 mm to the deck top |
| Lazy susan | 4 in (101.6 mm) square, 7.93 mm tall, opening 56.7 mm. **Measure yours** and edit `LS_*` in `params.py` |
| Pan gears | m1.25, 25° herringbone, 10 mm face, 15T → 90T, centre 65.625 mm (bracket slides ±2.5 mm) |
| Motor | STEPPERONLINE 17HE15-1504S: 5 mm shaft, 23.5 mm long, 20 mm D-cut. The pinion sits 9–25 mm above the motor face, all on the flat |
| Pivot | M8×90, 608ZZ at z 72–79, 0.5 mm hold-down preload |

All dimensions are in `cad/params.py`. Run `python3 cad/build.py` to regenerate every STL/STEP and
re-check clearances: 81 checks covering every pair of parts, the homing tab's full-turn sweep, the
motor bracket at both ends of its slot, and the gear mesh. `RESULT: all clear` means nothing
collides.

## Parts to print

| STL | Material | Orientation / notes |
|---|---|---|
| `base_tub` | PLA or PETG | floor down, no supports. Needs a bed ≥ 205 mm. The M8 column prints with it |
| `base_lid` | PETG | ribs up (flat side on the bed). 4 walls, 40% infill |
| `pan_motor_bracket` | PETG | upside down (motor plate on the bed), no supports |
| `pan_pinion` | PETG | teeth on the bed, hub up. 100% infill, 0.12–0.16 mm layers |
| `pan_hub` | PETG | **upside down: tube end on the bed**, gear on top. The cable windows print over the tube wall without supports. 100% infill on the gear, 4 walls |
| `turntable_deck` | PETG | square pocket up, no supports |

## Hardware (see the BOM sheet)

4 in lazy susan, 608ZZ, M8×90 bolt + nyloc + 2 washers, NEMA 17, KW12 microswitch + 2× M2×10, about 23 M3
heat-set inserts, M3 screws (lid 6× M3×8, deck 3× M3×10, motor 4× M3×10, bracket feet 4× M3×8,
boards 8× M3×6, jack screw M3×12 + nut, pinion M3×6 as a set screw + nut), and a 12 mm-bushing ARM
toggle rated ≥ 5 A DC. The ARM toggle is also the power kill switch.

## Assembly

1. **Inserts.** Press heat-set inserts into the tub's lid bosses, board standoffs and bracket feet,
   the jack-screw boss (from **outside**), the hub's 3 tube lugs, and the deck's 8 yoke holes.
2. **Pivot bolt.** Drop the M8×90 up through the floor so its head sits in the hex pocket underneath.
3. **Motor.** Put an M3 nut in the pinion's nut trap. Slide the pinion onto the shaft with the set
   screw on the flat and the pinion's bottom 9 mm above the motor face. Screw the motor to the bracket
   (4× M3×10). Fit the bracket with 4× M3×8 from **under** the floor and leave them loose. Slide it
   fully outward.
4. **Homing switch.** Screw the switch to the post's inner face (M2, lever up). Leave it loose for now.
5. **Turret sub-assembly (off the tub).**
   1. Press the 608 into the hub's pocket from inside the tube.
   2. Push the hub tube up through the lid from below.
   3. Drop the lazy susan over the tube into the lid's pocket.
   4. Set the deck on top with its pocket over the lazy susan.
   5. Screw the deck to the hub lugs (3× M3×10).
6. **Mount it.** Lower the sub-assembly onto the tub so the 608 slides down the M8 bolt. Turn it until the
   ring gear lines up with the pinion. Fit the 6 lid screws.
7. **Hold-down.** Through the deck's centre hole, fit a washer and the nyloc on the bolt. Tighten
   until the deck sits firmly on the lazy susan with no rock, but still turns smoothly by hand.
   - If the deck lifts off the lazy susan as you tighten, sand about 0.3 mm off the top of the column
     step.
   - If it still rocks with the nut snug, add a thin washer under the 608's inner ring.
8. **Gear mesh.** Turn the jack screw in until there's no perceptible play when you rock the turret,
   then back it off 1/8 turn. Tighten the 4 floor screws, then the jam nut.
9. **Homing.** Rotate until the tab is over the switch. Slide the switch up in its slots until the tab
   clicks it without hitting the switch body. Tighten.

## Panel cut-outs (angles CCW from the motor, looking down)

| Cut-out | Angle | Height |
|---|---|---|
| ARM / kill toggle, 12.2 mm | 215° | 42 mm |
| DC jack, 11.2 mm | 100° | 40 mm |
| USB slot, 14 × 8 mm | 125° | 22 mm |

Check your parts before printing:
- The perfboard holes are modelled at an 85 × 65 mm pattern; measure your board and edit `PERF_*` if it differs.
- The UNO Q uses the standard UNO hole pattern.
