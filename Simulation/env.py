"""Gymnasium environments for Skeleton Arm.

    import gymnasium as gym
    import env

    reach = gym.make("SkeletonArmReach-v0")
    pick = gym.make("SkeletonArmPick-v0", randomize=True)

The action is a change of the six joint targets, scaled to [-1, 1]. Observations
are in radians and metres, except the vector from the gripper to the goal or can,
which is in decimetres so that small errors are visible to a network.
"""

from pathlib import Path

import gymnasium as gym
import mujoco
import numpy as np

ROOT = Path(__file__).parent
NUM_JOINTS = 6
REACH_ERROR = 0.02  # m
LIFT_GOAL, LIFT_PASS = 0.10, 0.05  # m, the reward pays up to 10 cm so that the arm does not stop at the pass mark
PADS = ("pads0_col", "pads1_col")
WIDE, ON_CAN = np.radians(73), np.radians(35)  # gripper angle, open and with the pads on the can
MAX_SPEED = 1.0  # rad/s, the base speed limit in the assembly guide
MAX_LEAD = 0.1  # rad, how far a joint target can be ahead of the joint (max_relative_target in LeRobot)

# The servo and rubber band values are estimates, so randomize=True varies them.
RANDOMIZED = (
    "actuator_gainprm",
    "dof_damping",
    "dof_frictionloss",
    "dof_armature",
    "tendon_stiffness",
    "body_mass",
    "geom_friction",
)


class SkeletonArmEnv(gym.Env):
    metadata = {"render_modes": ["human", "rgb_array"], "render_fps": 20}
    scene = "scene.xml"

    def __init__(self, render_mode=None, camera="front", width=640, height=480, randomize=False):
        spec = mujoco.MjSpec.from_file(str(ROOT / self.scene))
        self.add_to_scene(spec)
        self.model = spec.compile()
        self.data = mujoco.MjData(self.model)
        self.frame_skip = round(1 / (self.metadata["render_fps"] * self.model.opt.timestep))
        self.max_step = MAX_SPEED / self.metadata["render_fps"]

        self.render_mode = render_mode
        self.camera, self.width, self.height = camera, width, height
        self.renderer = self.viewer = None

        self.randomize = randomize
        self.nominal = {name: getattr(self.model, name).copy() for name in RANDOMIZED}

        self.action_space = gym.spaces.Box(-1, 1, (NUM_JOINTS,), np.float32)
        self.reset_model()
        mujoco.mj_forward(self.model, self.data)
        size = self.observe().size
        self.observation_space = gym.spaces.Box(-np.inf, np.inf, (size,), np.float32)

    def randomize_model(self):
        """Scale each value in RANDOMIZED by 0.7 to 1.3."""
        for name, value in self.nominal.items():
            scale = self.np_random.uniform(0.7, 1.3, len(value))
            getattr(self.model, name)[:] = (value.T * scale).T
        gain = self.model.actuator_gainprm[:, 0]
        self.model.actuator_biasprm[:, 1] = -gain
        mujoco.mj_setConst(self.model, self.data)

    @property
    def tip(self):
        return self.data.site("gripper_tip").xpos

    def arm_state(self):
        return np.concatenate([self.data.qpos[:NUM_JOINTS], self.data.qvel[:NUM_JOINTS], self.data.ctrl, self.tip])

    def set_gripper(self, angle):
        """Set the gripper joint and the parts that move with it."""
        self.data.qpos[5:11] = angle * np.array([1, -1, 1, -1, 1, -1])
        self.data.ctrl[5] = angle

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        if self.randomize:
            self.randomize_model()
        self.reset_model()
        mujoco.mj_forward(self.model, self.data)
        return self.observe(), {}

    def step(self, action):
        action = np.clip(action, -1, 1)
        low, high = self.model.actuator_ctrlrange.T
        joints = self.data.qpos[:NUM_JOINTS]
        target = np.clip(self.data.ctrl + action * self.max_step, joints - MAX_LEAD, joints + MAX_LEAD)
        self.data.ctrl[:] = np.clip(target, low, high)
        mujoco.mj_step(self.model, self.data, self.frame_skip)
        reward, terminated, info = self.score()
        reward -= 0.01 * np.square(action).sum()
        if self.render_mode == "human":
            self.render()
        return self.observe(), float(reward), bool(terminated), False, info

    def render(self):
        if self.render_mode == "human":
            if self.viewer is None:
                from mujoco import viewer

                self.viewer = viewer.launch_passive(self.model, self.data)
            self.viewer.sync()
            return None
        if self.renderer is None:
            self.renderer = mujoco.Renderer(self.model, self.height, self.width)
        self.renderer.update_scene(self.data, self.camera)
        return self.renderer.render()

    def close(self):
        for window in (self.renderer, self.viewer):
            if window is not None:
                window.close()
        self.renderer = self.viewer = None

    def add_to_scene(self, spec):
        pass

    def reset_model(self):
        raise NotImplementedError

    def observe(self):
        raise NotImplementedError

    def score(self):
        """Return the reward, whether the episode must end, and the info values."""
        raise NotImplementedError


class ReachEnv(SkeletonArmEnv):
    """Move the gripper tip to a random point."""

    def add_to_scene(self, spec):
        # MuJoCo ignores later changes to a site that starts at the origin, so start elsewhere.
        color = [0.1, 0.7, 0.3, 0.5]
        spec.worldbody.add_site(name="goal", pos=[0.3, 0, 0.2], size=[REACH_ERROR] * 3, rgba=color, group=0)

    @property
    def goal(self):
        return self.model.site("goal").pos

    def reset_model(self):
        mujoco.mj_resetDataKeyframe(self.model, self.data, 0)
        pan = self.np_random.uniform(-np.pi / 2, np.pi / 2)
        distance = self.np_random.uniform(0.20, 0.32)
        height = self.np_random.uniform(0.05, 0.30)
        self.goal[:] = distance * np.cos(pan), distance * np.sin(pan), height

    def observe(self):
        return np.concatenate([self.arm_state(), self.goal, 10 * (self.goal - self.tip)]).astype(np.float32)

    def score(self):
        error = float(np.linalg.norm(self.goal - self.tip))
        return 1 - np.tanh(10 * error), False, {"is_success": bool(error < REACH_ERROR), "error": float(error)}


class PickEnv(SkeletonArmEnv):
    """Grip a full can and lift it by 5 cm."""

    scene = "scene_can.xml"

    def add_to_scene(self, spec):
        spec.delete(spec.geom("target"))  # only pick_can.py uses the mark

    def reset_model(self):
        mujoco.mj_resetDataKeyframe(self.model, self.data, 0)
        self.set_gripper(WIDE)
        pan = self.np_random.uniform(-np.pi / 3, np.pi / 3)
        distance = self.np_random.uniform(0.30, 0.34)
        self.data.joint("can").qpos[:2] = distance * np.cos(pan), distance * np.sin(pan)

    @property
    def grasp_point(self):
        """Point halfway between the pads."""
        return sum(self.data.geom(pad).xpos for pad in PADS) / 2

    def grip(self):
        """Squeeze on the can, 0 to 1. Both pads must touch it."""
        pairs = self.data.contact.geom
        touching = pairs[(pairs == self.model.geom("can").id).any(axis=1)]
        if not all(self.model.geom(pad).id in touching for pad in PADS):
            return 0.0
        return np.clip(-self.data.actuator("gripper").force[0], 0, 1)

    def lift(self):
        """Height of the lowest edge of the can above the desk. Tilting the can does not count."""
        radius, half_height, _ = self.model.geom("can").size
        can = self.data.body("can")
        upright = np.clip(can.xmat[8], -1, 1)
        return can.xpos[2] - half_height * abs(upright) - radius * np.sqrt(1 - upright**2)

    def observe(self):
        can = self.data.body("can")
        turn = self.data.body("shoulder").xmat.reshape(3, 3)  # frame that turns with the arm
        vectors = np.stack([can.xpos, 10 * (can.xpos - self.grasp_point), can.xmat[[2, 5, 8]]])
        return np.concatenate([self.arm_state(), (vectors @ turn).ravel()]).astype(np.float32)

    def score(self):
        can = self.data.body("can")
        lift = self.lift()
        fell = can.xmat[8] < 0.9
        grip = self.grip()
        distance = np.linalg.norm(can.xpos - self.grasp_point)
        reward = 0.3 * (1 - np.tanh(10 * distance))
        if distance < 0.02:  # the can is between the pads, so close them
            reward += 0.1 * np.clip((WIDE - self.data.qpos[5]) / (WIDE - ON_CAN), 0, 1)
        reward += 0.2 * grip + 0.4 * grip * np.clip(lift / LIFT_GOAL, 0, 1)
        success = grip > 0 and lift > LIFT_PASS and not fell
        return reward, fell, {"is_success": bool(success), "lift": float(lift)}


gym.register("SkeletonArmReach-v0", entry_point=ReachEnv, max_episode_steps=100)
gym.register("SkeletonArmPick-v0", entry_point=PickEnv, max_episode_steps=200)
