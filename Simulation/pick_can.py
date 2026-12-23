"""Pick up a full 355 ml can and put it down on the other side.

    python pick_can.py            run without a window and print the result
    python pick_can.py --view     run in the MuJoCo viewer
"""

import argparse
import time
from pathlib import Path

import mujoco
import numpy as np

SCENE = Path(__file__).parent / "scene_can.xml"
UPPER_ARM, FOREARM, SHOULDER_Z = 0.130, 0.100, 0.1286
HAND, CRANK = 0.1595, 0.042  # wrist to pads with the gripper closed, gripper link length


def reach(distance, height, grip):
    """Joint angles that put the pads at a distance and height, with the hand level."""
    r = distance - (HAND - CRANK * (1 - np.cos(grip)))
    z = height - SHOULDER_Z
    d = np.hypot(r, z)
    bend = np.arccos((UPPER_ARM**2 + d**2 - FOREARM**2) / (2 * UPPER_ARM * d))
    shoulder = np.arctan2(r, z) - bend
    forearm = np.arctan2(r - UPPER_ARM * np.sin(shoulder), z - UPPER_ARM * np.cos(shoulder))
    return shoulder, forearm - shoulder, np.pi / 2 - forearm


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--view", action="store_true")
    args.add_argument("--mass", type=float, default=0.38, help="mass of the can in kg")
    args = args.parse_args()

    model = mujoco.MjModel.from_xml_path(str(SCENE))
    body = model.body("can").id
    model.body_inertia[body] *= args.mass / model.body_mass[body]
    model.body_mass[body] = args.mass
    data = mujoco.MjData(model)
    mujoco.mj_resetDataKeyframe(model, data, 0)

    can, target = data.body("can"), model.geom("target").pos
    mujoco.mj_forward(model, data)
    start = can.xpos.copy()
    distance, pan = np.hypot(*start[:2]), np.arctan2(start[1], start[0])
    wide, closed = np.radians(73), np.radians(8)
    grip = np.arcsin((2 * 0.029 - 0.010) / (2 * CRANK))  # pads touch the can

    def pose(pan, height, gripper):
        return np.array([pan, *reach(distance, height, grip), 0, gripper])

    # (seconds, target): move, then hold until the next line
    plan = [
        (2.0, pose(pan, 0.21, wide)),
        (1.5, pose(pan, 0.09, wide)),
        (1.2, pose(pan, 0.09, closed)),
        (1.5, pose(pan, 0.17, closed)),
        (2.5, pose(-pan, 0.17, closed)),
        (1.5, pose(-pan, 0.092, closed)),
        (1.0, pose(-pan, 0.092, wide)),
        (1.5, pose(-pan, 0.21, wide)),
        (1.0, pose(-pan, 0.21, wide)),
    ]

    viewer = None
    if args.view:
        from mujoco import viewer as window

        viewer = window.launch_passive(model, data)

    top, peak = start[2], np.zeros(model.nu)
    previous = data.ctrl.copy()
    for seconds, goal in plan:
        steps = round(seconds / model.opt.timestep)
        for i in range(steps):
            s = min(1.0, i / (0.8 * steps))
            data.ctrl[:] = previous + (goal - previous) * s * s * (3 - 2 * s)
            mujoco.mj_step(model, data)
            top, peak = max(top, can.xpos[2]), np.maximum(peak, np.abs(data.actuator_force))
            if viewer:
                viewer.sync()
                time.sleep(model.opt.timestep)
        previous = goal

    lift = top - start[2]
    miss = np.hypot(*(can.xpos[:2] - target[:2]))
    tilt = np.degrees(np.arccos(np.clip(can.xmat.reshape(3, 3)[2, 2], -1, 1)))
    passed = lift > 0.05 and miss < 0.03 and tilt < 5
    print(f"can mass        {args.mass * 1000:.0f} g")
    print(f"lifted          {lift * 1000:.0f} mm")
    print(f"distance to mark {miss * 1000:.0f} mm")
    print(f"tilt at the end {tilt:.1f} deg")
    for i in range(model.nu):
        print(f"peak {model.actuator(i).name:14s} {peak[i]:.2f} of {model.actuator_forcerange[i, 1]:.2f} N m")
    print("PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
