# Loads

All values are calculated. Nothing here has been measured on a real arm.

## Load during a motion

![Load on each servo and printed part while the arm picks up a can](../media/loads.gif)

Each servo and printed part has the color of its load. The line below shows the time. [Full video](../media/loads.mp4)

![Load on each servo and printed part over time](charts/loads.png)

100% is the design limit. For a servo it is the rated torque for continuous use (0.98 N m), and the load is averaged over 0.2 s. For a printed part it is half of its strength for a short load (safety factor 2). A servo can be above 100% for a short time, but it becomes hot if it stays there.

- **Servos** reach their limits first. The gripper is at 150% while it holds the can, because the model uses the 50% torque setting. The assembly guide now uses 30%, which gives 90%.
- **Printed parts** stay below 80% in both motions.
- **Pick policy:** the elbow and the gripper stay above their limits until the end of the episode.

The stress is estimated. It is the result of one stress test for each part, scaled with the torque of the servo that the part holds. It does not include side loads and impacts. The gray parts have no stress test for this motion. The elbow band lever is not shown, because the rubber bands pull on it all the time. The pull is 22 to 41 N in these motions, and its stress test uses 49 N for 1000 h.

## Payload

![Largest payload for each position of the hand](charts/payload.png)

The largest mass that the arm can hold between the pads, with a level hand and new rubber bands. The left chart is for a long hold, with each servo at its rated torque (0.98 N m) or less. The right chart is for a short lift, with each servo at the 50% limit (1.47 N m).

- Long hold: 387 g to 513 g. The lowest value is with the hand high and near the base.
- Short lift: 580 g to 826 g. The printed parts have been checked with 400 g only.

## Torque

![Torque of each servo during two pick motions](charts/torque.png)

Two simulated motions with a full 380 g can. The lines are the mean in each 0.1 s, and the bands are the minimum and the maximum.

| | `pick_can.py`, peak | Above rated torque | Pick policy, peak | Above rated torque |
|---|---|---|---|---|
| Base | 0.68 N m | 0% of the time | 1.47 N m | 1% |
| Shoulder, each of two | 1.16 N m | 5% | 1.47 N m | 6% |
| Elbow | 0.65 N m | 0% | 1.47 N m | 84% |
| Wrist | 1.12 N m | 6% | 1.47 N m | 9% |
| Roll | 0.04 N m | 0% | 1.17 N m | 0% |
| Gripper | 1.47 N m | 52% | 1.47 N m | 90% |

- **Gripper:** it pushes with all of its permitted torque while it holds the can. At the 50% limit, this is 1.5 times the rated torque. Set the gripper to 30%. In the simulation, `pick_can.py` lifts 380 g and 600 g at 15% and more, and fails at 10%. This is with rubber pads (friction 1).
- **Pick policy:** its targets change in steps, 20 times per second, and the servos vibrate at the limit. It also holds the can with the elbow above the rated torque. The reward has no cost for torque. Do not use this policy on a real arm.

## Supply current and speed

![Supply current, and torque against speed](charts/power.png)

The supply gives 5 A. `pick_can.py` needs 1.0 A on average and 2.1 A at its peak. The pick policy has a peak of 4.8 A.

The current is an estimate. It is the sum of the heat in the motor windings, the mechanical power and the no-load losses, from the servo specification at 12 V: 2.94 N m and 2.7 A when blocked, 4.71 rad/s and 0.20 A with no load, 1.08 N m/A.

## Stress

![Stress maps of the printed parts](charts/stress.png)

The circle shows the point with the highest stress. 100% is the calculated strength of the part for the temperature and the time of the load case. The servo pockets, the horn screw holes and the inner corners of the desk clamp have the highest stress.

![Peak stress and largest movement in each test](charts/margins.png)

The load cases and their limits are in [stress_tests.md](stress_tests.md).

## Draw the charts again

```bash
cd Simulation
pip install -r requirements.txt
python plot_loads.py
python load_video.py
python ../CAD/plot_stress.py
```
