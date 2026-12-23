"""Test every checkpoint in runs/ on the same 100 episodes.

    python evaluate.py reach
    python evaluate.py --plot

The first command writes results/reach.csv, the second draws results/training.png.
"""

import argparse
import csv
from pathlib import Path

import gymnasium as gym
import numpy as np
import torch
from train import RUNS, TASKS, load_policy

RESULTS = Path(__file__).parent / "results"
EPISODES = 100
FIRST_SEED = 1_000_000  # not used in training
MEASURE = {"reach": "error", "pick": "lift"}
COLUMNS = ["seed", "steps", "randomized", "success", "seconds", "distance_mm"]


def act(policy, obs):
    with torch.no_grad():
        action = policy(torch.as_tensor(obs[None]))[0].mean[0].numpy()
    return np.clip(action, -1, 1)


def evaluate(policy, task, randomize):
    """Success at the end of the episode, median time to success, and median final error or lift."""
    world = gym.make(TASKS[task], randomize=randomize)
    wins, times, distances = 0, [], []
    for episode in range(EPISODES):
        obs, _ = world.reset(seed=FIRST_SEED + episode)
        steps, first, done = 0, None, False
        while not done:
            obs, _, terminated, truncated, info = world.step(act(policy, obs))
            steps += 1
            done = terminated or truncated
            if info["is_success"] and first is None:
                first = steps / world.metadata["render_fps"]
        wins += info["is_success"]
        distances.append(1000 * info[MEASURE[task]])
        if info["is_success"]:
            times.append(first)
    world.close()
    seconds = f"{np.median(times):.2f}" if times else ""
    return wins / EPISODES, seconds, f"{np.median(distances):.1f}"


def benchmark(task):
    RESULTS.mkdir(exist_ok=True)
    with open(RESULTS / f"{task}.csv", "w", newline="") as file:
        table = csv.writer(file)
        table.writerow(COLUMNS)
        for path in sorted((RUNS / task).glob("*/*.pt")):
            policy = load_policy(task, path)
            for randomize in (False, True):
                row = [path.parent.name, int(path.stem), int(randomize), *evaluate(policy, task, randomize)]
                table.writerow(row)
                file.flush()
                print(*row, sep="\t")


def plot():
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 10, "text.color": "#191919", "axes.labelcolor": "#666666"})
    plt.rcParams.update({"xtick.color": "#666666", "ytick.color": "#666666", "axes.edgecolor": "#e7e7e7"})
    lines = [(0, "#257de0", "Normal model"), (1, "#f47230", "Motor, mass and friction values varied by 30%")]
    figure, axes = plt.subplots(1, len(TASKS), figsize=(9, 3.4), sharey=True, layout="constrained")
    for axis, task in zip(axes, TASKS):
        rows = np.genfromtxt(RESULTS / f"{task}.csv", delimiter=",", names=True)
        for randomized, color, label in lines:
            part = rows[rows["randomized"] == randomized]
            runs = [part[part["seed"] == seed] for seed in np.unique(part["seed"])]
            steps = runs[0]["steps"] / 1e6
            success = 100 * np.array([run["success"] for run in runs])
            axis.fill_between(steps, success.min(0), success.max(0), color=color, alpha=0.15, linewidth=0)
            axis.plot(steps, success.mean(0), color=color, linewidth=2, label=label)
        axis.set_title(f"{task.capitalize()}, {len(runs)} training runs", loc="left", fontsize=11)
        axis.set_xlabel("Training steps (million)")
        axis.set_ylim(0, 102)
        axis.set_xlim(0, steps[-1])
        axis.set_xticks(np.arange(0, steps[-1] + 0.01, 0.5))
        axis.grid(axis="y", color="#e7e7e7", linewidth=0.8)
        axis.set_axisbelow(True)
        axis.spines[["top", "right", "left"]].set_visible(False)
        axis.tick_params(length=0)
    axes[0].set_ylabel("Success in 100 test episodes (%)")
    figure.legend(*axes[0].get_legend_handles_labels(), loc="outside upper left", ncols=2, frameon=False)
    figure.savefig(RESULTS / "training.png", dpi=160)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("task", choices=TASKS, nargs="?")
    parser.add_argument("--plot", action="store_true")
    options = parser.parse_args()
    if options.task:
        benchmark(options.task)
    if options.plot:
        plot()
