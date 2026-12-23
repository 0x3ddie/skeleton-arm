# Printing

Tested in the slicer with a 0.4 mm nozzle and a 220 x 220 mm bed. No part needs supports.

| Plate | Parts | Filament | Time |
|---|---|---|---|
| `0_Test_first` | Right shoulder plate, cross bar | 16 g | 1.6 h |
| `0b_Test_cable_side` | Left shoulder plate | 9 g | 1.0 h |
| `1_Desk_clamps` | Clamps, knobs, feet | 101 g | 7.7 h |
| `2_Base_frame` | Base frame, turret | 79 g | 7.3 h |
| `3_Base_stand` | Base stand | 36 g | 3.9 h |
| `4_Shoulder` | Second shoulder servo mount, band lever, posts | 65 g | 6.4 h |
| `5_Arm_links` | Upper arm, forearm, cross bars, band lever | 134 g | 12.3 h |
| `6_Gripper` | Hand, gripper, fingers | 84 g | 8.3 h |

Times are for about 50 mm/s.

## Settings

- Layer height: 0.2 mm
- Outer brim: 8 mm. The 3MF files do not set this.
- Walls and infill: keep the values in the 3MF files. If you print from STL, use 5 walls and 100% infill for the arm plates, shoulder plates, levers, coupler and spacer.
- Temperatures: use the filament label

Clean the bed with alcohol before you print the base frame. It is large and thin, and it can come loose.

## Fit check

Do this with one servo before you print plates 2 to 6.

1. Put both horns on the servo.
2. Put the plate from `0_Test_first` on the output side, and the plate from `0b_Test_cable_side` on the side with the cable sockets.
3. The servo must go into both pockets by hand, and the two rear screw holes of each plate must align with the case.
4. The cross bar must fit between the two plates. It is 37.25 mm long.

The servo case is 45.2 x 24.7 mm, and 37.3 mm over both horns. The horns have four M3 holes on a 14 mm circle. If your servo is different, change the parameters in [CAD](../CAD) first.
