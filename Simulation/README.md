# MuJoCo model

| File | Contents |
|---|---|
| `skeleton_arm.xml` | The arm |
| `scene.xml` | The arm on a desk, with an overhead camera |
| `scene_can.xml` | The same scene with a full 355 ml can |
| `pick_can.py` | Picks up the can and puts it on a mark |
| `hold_payload.py` | Holds a payload in five poses and prints the servo torques |

```bash
pip install mujoco
python -m mujoco.viewer --mjcf=Simulation/scene.xml
python Simulation/pick_can.py --view
python Simulation/hold_payload.py --mass 0.4
```

On macOS, run `pick_can.py --view` with `mjpython` instead of `python`.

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

## Results

| Test | Result |
|---|---|
| Pick up a 380 g can | Lifted 70 mm, put down 2 mm from the mark, upright |
| Hold 400 g, arm straight out | Shoulder 1.64 of 2.94 N m, elbow 0.82 of 1.47 N m |
| Hold 600 g, upper arm vertical | Elbow at its torque limit |
