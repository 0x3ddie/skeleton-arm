"""Watch a policy, or record one or more policies side by side.

    python play.py reach policies/reach.pt
    python play.py reach runs/reach/0/*.pt --video reach.mp4

On macOS, use mjpython to open the viewer.
"""

import argparse
import time
from pathlib import Path

import gymnasium as gym
import numpy as np
from evaluate import FIRST_SEED, act
from train import TASKS, load_policy


def watch(task, path, episodes):
    policy = load_policy(task, path)
    world = gym.make(TASKS[task], render_mode="human")
    for episode in range(episodes):
        obs, _ = world.reset(seed=FIRST_SEED + episode)
        done = False
        while not done:
            obs, _, terminated, truncated, _ = world.step(act(policy, obs))
            done = terminated or truncated
            time.sleep(1 / world.metadata["render_fps"])
    world.close()


def film(task, path, episodes, length):
    """Frames of the same episodes for each policy. A finished episode stays on its last frame."""
    policy = load_policy(task, path)
    world = gym.make(TASKS[task], render_mode="rgb_array", width=480, height=480)
    frames = []
    for episode in range(episodes):
        obs, _ = world.reset(seed=FIRST_SEED + episode)
        done = False
        for _ in range(length):
            if not done:
                obs, _, terminated, truncated, _ = world.step(act(policy, obs))
                done = terminated or truncated
                frame = world.render()
            frames.append(frame)
    world.close()
    return frames


def record(task, paths, episodes, length, output):
    import imageio.v2 as imageio
    from PIL import Image, ImageDraw, ImageFont

    font = ImageFont.load_default(22)
    films = [film(task, path, episodes, length) for path in paths]
    with imageio.get_writer(output, fps=20, macro_block_size=1) as video:
        for frames in zip(*films):
            image = Image.fromarray(np.hstack(frames))
            draw = ImageDraw.Draw(image)
            for i, path in enumerate(paths):
                name = f"{int(path.stem):,} steps" if path.stem.isdigit() else path.stem
                draw.text((480 * i + 16, 14), name, fill="#191919", font=font)
            video.append_data(np.asarray(image))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("task", choices=TASKS)
    parser.add_argument("policy", type=Path, nargs="+")
    parser.add_argument("--video", type=Path)
    parser.add_argument("--episodes", type=int, default=5)
    parser.add_argument("--length", type=int, default=None, help="steps to record per episode")
    options = parser.parse_args()
    if options.video:
        length = options.length or gym.spec(TASKS[options.task]).max_episode_steps
        record(options.task, options.policy, options.episodes, length, options.video)
    else:
        watch(options.task, options.policy[0], options.episodes)
