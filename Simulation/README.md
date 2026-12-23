# MuJoCo model

| File | Contents |
|---|---|
| `skeleton_arm.xml` | The arm |
| `scene.xml` | The arm on a desk, with an overhead camera |
| `scene_can.xml` | The same scene with a full 355 ml can |
| `pick_can.py` | Picks up the can and puts it on a mark |
| `hold_payload.py` | Holds a payload in five poses and prints the servo torques |
| `env.py` | Gymnasium environments for the reach and pick tasks |
| `train.py` | Trains a policy with PufferLib |
| `evaluate.py` | Tests the checkpoints and draws the training curve |
| `play.py` | Shows or records a policy |
| `plot_loads.py` | Draws the [load charts](../docs/loads.md) |
| `load_video.py` | Shows the load on each servo and part [during a motion](../docs/loads.md) |
| `policies/` | Trained policies |
| `results/` | Test results of all checkpoints |

```bash
pip install mujoco
python -m mujoco.viewer --mjcf=Simulation/scene.xml
python Simulation/pick_can.py --view
python Simulation/hold_payload.py --mass 0.4
```

On macOS, use `mjpython` instead of `python` for `pick_can.py --view` and for `play.py` without `--video`.

## Joints

The actuators use the LeRobot joint names. Positive X is forward and Z is up. At zero, the arm points straight up and the gripper is almost closed (10 mm).

| Actuator | Range | Torque limit |
|---|---|---|
| `shoulder_pan` | -150 to 150 deg | 1.47 N m |
| `shoulder_lift` | -60 to 95 deg | 2.94 N m (two servos) |
| `elbow_flex` | -45 to 100 deg | 1.47 N m |
| `wrist_flex` | -95 to 95 deg | 1.47 N m |
| `wrist_roll` | -150 to 150 deg | 1.47 N m |
| `gripper` | -6.8 to 74 deg | 1.47 N m |

The controls are joint angles in radians. The torque limits match the 50% servo setting in the assembly guide.

## What is modeled

- Mass and inertia of each link, from the printed mass of each part and 69 g for each servo with its horns, screws and cable
- The rubber bands, as springs at the shoulder and the elbow
- The gripper gears and parallel links
- Box shapes for contact. The arm touches the base, the desk and objects, but not itself.

The servo values (stiffness, damping, friction, armature) are estimates from the datasheet speed and torque. They have not been fitted to a real servo. The band stiffness is also an estimate. Randomize these values if you train a policy for the real arm.

The overhead camera has the position and field of view of a Logitech C270, 900 mm above the desk.

## Load tests

| Test | Result |
|---|---|
| Pick up a 380 g can | Lifted 70 mm, put down 2 mm from the mark, upright |
| Hold 400 g, arm straight out | Shoulder 1.64 of 2.94 N m, elbow 0.82 of 1.47 N m |
| Hold 600 g, upper arm vertical | Elbow at its torque limit |

## Reinforcement learning

```bash
cd Simulation
pip install -r requirements.txt
python play.py pick policies/pick.pt       # watch a trained policy
python train.py pick --seed 0              # train one
python evaluate.py pick --plot             # test all checkpoints in runs/
```

| | `SkeletonArmReach-v0` | `SkeletonArmPick-v0` |
|---|---|---|
| Task | Move the gripper to a random point | Grip a full can (380 g) and lift it |
| Episode | 5 s | 10 s, or until the can falls over |
| Start | Point 200 to 320 mm from the base, within 90 deg to each side | Can 300 to 340 mm from the base, within 60 deg to each side |
| Success | Within 20 mm at the end of the episode | At the end of the episode, gripped, upright and more than 50 mm above the desk |

The action is a change of the six joint targets, 20 times per second, at 1 rad/s or less. The observation has the joint angles, speeds and targets, the gripper position, and the position of the goal or can. There are no camera images. On the real arm, the can position must come from the overhead camera.

Add `--randomize` to vary the motor, band, mass and friction values by up to 30% in each episode.

### Results

![Success rate during training](results/training.png)

Each checkpoint was tested on the same 100 episodes, which were not used in training. The lines are the mean of three training runs and the bands show the worst and the best run.

| Successful episodes after training | Run 0 | Run 1 | Run 2 |
|---|---|---|---|
| Reach, 1.5 million steps | 100 | 98 | 100 |
| Reach, varied model | 99 | 97 | 100 |
| Pick, 2 million steps | 91 | 100 | 100 |
| Pick, varied model | 78 | 99 | 100 |

`policies/` has run 2 of each task. In a second test with 500 new episodes, both policies passed all episodes with the normal model and with the varied model. The median time to success was 0.9 s for reach and 2.2 s for pick. The training took approximately 8 minutes for reach and 20 minutes for pick, each on one CPU core.

Same start positions, at three points in the training of run 2:

![Reach policy during training](../media/training_reach.gif)

![Pick policy during training](../media/training_pick.gif)

Full videos: [reach](../media/training_reach.mp4), [pick](../media/training_pick.mp4)

### Limits

- These results are from the simulation only. The policies have not been tested on a real arm.
- Do not run `pick.pt` on a real arm. The [load charts](../docs/loads.md#torque) show that its servos vibrate at the torque limit during the approach, and that the elbow servo holds more than its rated torque.
- The pick policies turn the base while they lift, because the reward does not prevent it. Run 0 turns it to the end of its range and drops some cans off the desk.
- `train.py` does not use `--randomize` by default. Use it for a policy that must run on the real arm.
