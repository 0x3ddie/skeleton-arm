"""Draw the payload, torque and power charts in docs/charts.

    python plot_loads.py
"""

import contextlib
import io
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import mujoco
import numpy as np
import pick_can

HERE = Path(__file__).parent
CHARTS = HERE.parent / "docs" / "charts"

# STS3215-C018 at 12 V, from the Waveshare and Feetech specifications
STALL = 2.94  # N m
RATED = 0.98  # N m, for continuous use
LIMIT = 1.47  # N m, the 50% torque setting in the assembly guide
NO_LOAD_SPEED = 4.71  # rad/s
TORQUE_CONSTANT = 1.08  # N m/A
RESISTANCE = 12 / 2.7  # ohm, from the stall current
IDLE, NO_LOAD_CURRENT = 0.03, 0.20  # A
SUPPLY = 5.0  # A

SERVOS = ["Base", "Shoulder (each of two)", "Elbow", "Wrist", "Roll", "Gripper"]
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e7e7e7"
BLUES = ["#cce3fd", "#9dc8f7", "#519ced", "#2370cd", "#1757ac", "#0e3d7e"]
STYLE = {"font.size": 10, "text.color": INK, "axes.labelcolor": MUTED, "axes.edgecolor": GRID}
STYLE |= {"xtick.color": MUTED, "ytick.color": MUTED, "axes.titlesize": 11, "axes.titlelocation": "left"}


def clean(axis):
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.grid(axis="y", color=GRID, linewidth=0.8)
    axis.set_axisbelow(True)
    axis.tick_params(length=0)


def draw_range(axis, time, values, color, label):
    """Mean in each 0.1 s as a line, minimum and maximum as a band."""
    count = len(values) // 50 * 50  # 50 steps of 2 ms
    time, values = time[:count].reshape(-1, 50), values[:count].reshape(-1, 50)
    middle = time.mean(1)
    axis.fill_between(middle, values.min(1), values.max(1), color=color, alpha=0.25, linewidth=0)
    axis.plot(middle, values.mean(1), color=color, linewidth=1.8, label=label)


# Payload chart: static torque with the hand level, solved for the mass


def holding_torque(model, data, joints, mass, grip):
    """Torque of the shoulder, elbow and wrist that holds a mass between the pads."""
    mujoco.mj_resetData(model, data)
    data.qpos[:6] = [0, *joints, 0, grip]
    data.qpos[6:11] = grip * np.array([-1, 1, -1, 1, -1])
    mujoco.mj_forward(model, data)
    load = np.zeros(model.nv)
    point, body = data.site("gripper_tip").xpos, model.body("gripper").id
    mujoco.mj_applyFT(model, data, np.array([0, 0, -9.81 * mass]), np.zeros(3), point, body, load)
    return (data.qfrc_bias - data.qfrc_passive - load)[1:4]


def largest_payload(model, data, distance, height, torque):
    """Mass in grams at which the first of the three joints needs the given torque per servo."""
    grip = np.radians(35)
    with np.errstate(invalid="ignore"):
        joints = np.array(pick_can.reach(distance, height, grip))
    low, high = model.jnt_range[1:4].T
    if not np.all((joints >= low) & (joints <= high)):  # also true for a point out of reach
        return np.nan
    empty = holding_torque(model, data, joints, 0, grip)
    per_kg = holding_torque(model, data, joints, 1, grip) - empty
    limit = torque * np.array([2, 1, 1])  # two servos at the shoulder
    if np.any(np.abs(empty) > limit):
        return 0
    return 1000 * np.min((np.sign(per_kg) * limit - empty) / per_kg)


def plot_payload():
    model = mujoco.MjModel.from_xml_path(str(HERE / "scene.xml"))
    data = mujoco.MjData(model)
    distances, heights = np.arange(0.12, 0.40, 0.002), np.arange(0.04, 0.38, 0.002)
    levels = [300, 400, 500, 600, 700, 800]
    figure, axes = plt.subplots(1, 2, figsize=(9, 4.4), sharey=True, layout="constrained")
    cases = [(RATED, "Long hold: servos at their rated torque"), (LIMIT, "Short lift: servos at the 50% limit")]
    for axis, (torque, title) in zip(axes, cases):
        mass = np.array([[largest_payload(model, data, r, z, torque) for r in distances] for z in heights])
        print(f"{title}: smallest {np.nanmin(mass):.0f} g, largest {np.nanmax(mass):.0f} g")
        filled = axis.contourf(1000 * distances, 1000 * heights, mass, levels, colors=BLUES, extend="max")
        axis.text(135, 130, "Not reachable\nwith a level hand", fontsize=9, color=MUTED)
        axis.set_title(title)
        axis.set_xlabel("Distance from the base axis (mm)")
        axis.set_aspect("equal")
        axis.spines[["top", "right"]].set_visible(False)
        axis.tick_params(length=0)
    axes[0].set_ylabel("Height above the desk (mm)")
    figure.colorbar(filled, ax=axes, label="Largest payload (g)", ticks=levels, shrink=0.9).outline.set_visible(False)
    figure.savefig(CHARTS / "payload.png", dpi=160)


# Torque and power during two pick motions


def record(run):
    """Run a function and return the time, torque and speed of the six actuators, and qpos, at each step."""
    rows, step = [], mujoco.mj_step

    def logged(model, data, count=1):
        for _ in range(count):
            step(model, data)
            rows.append([data.time, *data.actuator_force, *data.qvel[:6], *data.qpos])

    mujoco.mj_step = logged
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            run()
    finally:
        mujoco.mj_step = step
    rows = np.array(rows)
    time, torque, speed, qpos = np.split(rows, [1, 7, 13], axis=1)
    torque[:, 1] /= 2  # two servos at the shoulder
    keep = time[:, 0] > 0.05
    return time[keep, 0], torque[keep], speed[keep], qpos[keep]


def scripted_pick():
    sys.argv = ["pick_can.py"]
    pick_can.main()


def policy_pick():
    import gymnasium as gym
    from evaluate import FIRST_SEED, act
    from train import TASKS, load_policy

    policy, world = load_policy("pick", HERE / "policies" / "pick.pt"), gym.make(TASKS["pick"])
    obs, _ = world.reset(seed=FIRST_SEED)
    done = False
    while not done:
        obs, _, terminated, truncated, _ = world.step(act(policy, obs))
        done = terminated or truncated


def supply_current(torque, speed):
    """Estimated current from the 12 V supply: winding heat, mechanical power, and no-load losses."""
    heat = (torque / TORQUE_CONSTANT) ** 2 * RESISTANCE / 12
    work = np.maximum(torque * speed, 0) / 12
    losses = IDLE + (NO_LOAD_CURRENT - IDLE) * np.abs(speed) / NO_LOAD_SPEED
    return (heat + work + losses) @ np.array([1, 2, 1, 1, 1, 1])


def plot_torque(runs):
    figure, axes = plt.subplots(2, 3, figsize=(9, 4.8), sharex=True, sharey=True, layout="constrained")
    for i, (axis, name) in enumerate(zip(axes.flat, SERVOS)):
        for (label, color), (time, torque, *_) in runs.items():
            draw_range(axis, time, np.abs(torque[:, i]), color, label)
        axis.axhline(LIMIT, color=INK, linewidth=1, linestyle="--")
        axis.axhline(RATED, color=MUTED, linewidth=1, linestyle=":")
        axis.set_title(name)
        axis.set_ylim(0, 1.65)
        axis.set_xlim(0, 14)
        clean(axis)
    axes[0, 0].text(13.9, LIMIT + 0.03, "50% limit", ha="right", fontsize=8.5)
    axes[0, 0].text(13.9, RATED + 0.03, "rated for continuous use", ha="right", fontsize=8.5, color=MUTED)
    figure.supylabel("Torque of one servo (N m)", fontsize=10, color=MUTED)
    figure.supxlabel("Time (s)", fontsize=10, color=MUTED)
    figure.legend(*axes[0, 0].get_legend_handles_labels(), loc="outside upper left", ncols=2, frameon=False)
    figure.savefig(CHARTS / "torque.png", dpi=160)


def plot_power(runs):
    figure, (left, right) = plt.subplots(1, 2, figsize=(9, 3.8), layout="constrained")
    for (label, color), (time, torque, speed, _) in runs.items():
        draw_range(left, time, supply_current(torque, speed), color, label)
        moving = np.abs(speed[::20]).ravel(), np.abs(torque[::20]).ravel()
        right.scatter(*moving, s=5, color=color, alpha=0.35, linewidths=0)
    left.axhline(SUPPLY, color=INK, linewidth=1, linestyle="--")
    left.text(13.9, SUPPLY + 0.08, "5 A supply", ha="right", fontsize=8.5)
    left.set_title("Estimated supply current, all servos")
    left.set(xlabel="Time (s)", ylabel="Current at 12 V (A)", xlim=(0, 14), ylim=(0, 6))
    right.plot([0, NO_LOAD_SPEED], [STALL, 0], color=INK, linewidth=1.5)
    right.text(2.5, 1.55, "servo at 12 V", fontsize=8.5)
    right.axhline(LIMIT, color=INK, linewidth=1, linestyle="--")
    right.text(4.9, LIMIT + 0.05, "50% limit", ha="right", fontsize=8.5)
    right.set_title("Torque and speed of each servo")
    right.set(xlabel="Speed (rad/s)", ylabel="Torque (N m)", xlim=(0, 5), ylim=(0, 3.1))
    clean(left)
    clean(right)
    figure.legend(*left.get_legend_handles_labels(), loc="outside upper left", ncols=2, frameon=False)
    figure.savefig(CHARTS / "power.png", dpi=160)


def main():
    plt.rcParams.update(STYLE)
    CHARTS.mkdir(parents=True, exist_ok=True)
    plot_payload()
    runs = {("pick_can.py", BLUE): record(scripted_pick), ("Trained pick policy", ORANGE): record(policy_pick)}
    for (label, _), (_, torque, speed, _) in runs.items():
        torque_rms, over = np.sqrt((torque**2).mean(0)), 100 * (np.abs(torque) > RATED).mean(0)
        print(f"{label}: supply current mean {supply_current(torque, speed).mean():.1f} A, "
              f"peak {supply_current(torque, speed).max():.1f} A")
        for i, name in enumerate(SERVOS):
            print(f"  {name:23s} peak {np.abs(torque[:, i]).max():.2f}  rms {torque_rms[i]:.2f} N m  "
                  f"above rated {over[i]:.0f}% of the time")
    plot_torque(runs)
    plot_power(runs)


if __name__ == "__main__":
    main()
