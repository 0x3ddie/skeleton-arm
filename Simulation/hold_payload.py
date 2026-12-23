"""Hold a payload in several poses and print the servo torques.

    python hold_payload.py --mass 0.4
"""

import argparse
from pathlib import Path

import mujoco
import numpy as np

SCENE = Path(__file__).parent / "scene.xml"
POSES = {  # shoulder, elbow, wrist in degrees
    "straight out": (90, 0, 0),
    "shoulder at 45 deg": (45, 45, 0),
    "upper arm vertical": (0, 90, 0),
    "low in front": (40, 80, -30),
    "folded": (-40, 100, 30),
}


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--mass", type=float, default=0.4, help="payload in kg")
    args = args.parse_args()

    model = mujoco.MjModel.from_xml_path(str(SCENE))
    data = mujoco.MjData(model)
    site, body = model.site("gripper_tip").id, model.body("gripper").id
    limit = model.actuator_forcerange[:, 1]
    weight = np.array([0, 0, -args.mass * 9.81])
    passed = True
    print(f"payload {args.mass * 1000:.0f} g, torque in N m (limit), sag of the gripper tip")
    for name, angles in POSES.items():
        mujoco.mj_resetDataKeyframe(model, data, 0)
        goal = np.radians([0, *angles, 0, 20])
        data.qpos[:6] = goal
        g = goal[5]
        data.qpos[6:11] = [-g, g, -g, g, -g]
        data.ctrl[:] = goal
        mujoco.mj_forward(model, data)
        height = data.site_xpos[site][2]
        for _ in range(4000):
            data.qfrc_applied[:] = 0
            mujoco.mj_applyFT(model, data, weight, np.zeros(3), data.site_xpos[site], body, data.qfrc_applied)
            mujoco.mj_step(model, data)
        torque = np.abs(data.actuator_force)
        ok = (torque < 0.98 * limit).all()
        passed &= bool(ok)
        sag = (height - data.site_xpos[site][2]) * 1000
        print(
            f"{name:20s} shoulder {torque[1]:.2f} ({limit[1]:.2f})  elbow {torque[2]:.2f} ({limit[2]:.2f})  "
            f"wrist {torque[3]:.2f} ({limit[3]:.2f})  sag {sag:.0f} mm  {'ok' if ok else 'OVER THE LIMIT'}"
        )
    print("PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
