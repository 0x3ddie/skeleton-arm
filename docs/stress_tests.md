# Stress tests

Finite element results for single parts in PLA. The target safety factor is 2. Nothing here has been measured on a printed part. [loads.md](loads.md#stress) has stress maps of all the tests.

| Part | Load case | Safety factor | Deflection |
|---|---|---|---|
| Elbow band lever | Band force of 49 N for 1000 h | 2.02 | 0.35 mm |
| Desk clamp | 120 N for 1000 h | 2.05 | 1.47 mm |
| Forearm plate | 400 g payload for 8 h | 2.08 | 0.55 mm |
| Forearm plate | 15 N side bump at the hand | 2.39 | 0.91 mm |
| Shoulder plate | 50% servo torque | 2.41 | 0.37 mm |
| Finger | 24 N grip for 1 h | 2.76 | 0.22 mm |
| Upper arm plate | 400 g payload for 8 h | 2.93 | 0.82 mm |
| Shoulder coupler | 92 N at 32 mm | 3.61 | 0.38 mm |
| Desk clamp | 300 N | 3.89 | 1.87 mm |
| Upper arm plate | Sudden stop with 400 g | 4.27 | 0.96 mm |
| Forearm plate | 400 g payload for 1 min | 4.52 | 0.40 mm |
| Finger | 24 N grip for 1 min | 4.78 | 0.18 mm |
| Forearm plate | Fast base rotation | 14 | 0.28 mm |

The arm and shoulder cases use 65% of the PLA strength and 80% of its stiffness, for a part at 45 °C beside a warm servo. The finger case is at 35 °C.

Not covered: impacts at full speed (about 60 N), side load on the servo shafts, gears, screws, repeated loads, and the hand plates, turret, base stand and base frame. Clamped faces are rigid in the model, so real factors can be lower.

The load cases are in `CAD/*.test.txt`. The [MuJoCo model](../Simulation) covers motion, grip and servo torque.
