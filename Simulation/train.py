"""Train a policy with PufferLib (PPO).

    python train.py reach
    python train.py pick --seed 1 --train.total-timesteps 8_000_000

Every PufferLib option works on the command line. Checkpoints go to runs/<task>/<seed>/.
"""

import argparse
import math
import sys
from pathlib import Path

import env  # noqa: F401, registers the environments
import gymnasium as gym
import psutil
import pufferlib.emulation
import pufferlib.models
import pufferlib.vector
import torch
from pufferlib import pufferl
from torch import nn

TASKS = {"reach": "SkeletonArmReach-v0", "pick": "SkeletonArmPick-v0"}
STEPS = {"reach": 1_500_000, "pick": 2_000_000}
RUNS = Path(__file__).parent / "runs"
CHECKPOINTS = 10
HIDDEN = 128
DEFAULTS = """
    --vec.num-envs 64 --vec.batch-size 64
    --train.minibatch-size 1024 --train.update-epochs 4
    --train.optimizer adam --train.learning-rate 0.001 --train.adam-eps 1e-5
    --train.gamma 0.97 --train.gae-lambda 0.95 --train.ent-coef 0.0
""".split()


def make_env(task, buf=None, seed=0, **kwargs):
    world = pufferlib.EpisodeStats(gym.make(TASKS[task], **kwargs))
    return pufferlib.emulation.GymnasiumPufferEnv(world, buf=buf, seed=seed)


def make_policy(world):
    policy = pufferlib.models.Default(world, hidden_size=HIDDEN)
    inputs = world.single_observation_space.shape[0]
    policy.encoder = nn.Sequential(nn.Linear(inputs, HIDDEN), nn.Tanh(), nn.Linear(HIDDEN, HIDDEN), nn.Tanh())
    return policy


def load_policy(task, path):
    policy = make_policy(make_env(task))
    policy.load_state_dict(torch.load(path, map_location="cpu"))
    return policy


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("task", choices=TASKS)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--randomize", action="store_true", help="vary the motor, mass and friction values")
    options, rest = parser.parse_known_args()
    task = options.task

    # PufferLib reads its options from sys.argv. Options given by the user come last and win.
    device = "cuda" if torch.cuda.is_available() else "cpu"
    cores = psutil.cpu_count(logical=False) or 1
    workers = 2 ** int(math.log2(max(1, min(64, cores - 1))))  # keep a core free, and divide the 64 environments
    sys.argv[1:] = [
        *DEFAULTS,
        *f"--train.total-timesteps {STEPS[task]} --train.seed {1000 * options.seed}".split(),
        *f"--train.device {device} --vec.num-workers {workers}".split(),
        *rest,
    ]
    args = pufferl.load_config("default")
    config = dict(args["train"], env=task)

    torch.manual_seed(options.seed)
    world = pufferlib.vector.make(make_env, env_kwargs=dict(task=task, randomize=options.randomize), **args["vec"])
    policy = make_policy(world.driver_env).to(config["device"])
    trainer = pufferl.PuffeRL(config, world, policy)

    folder = RUNS / task / str(options.seed)
    folder.mkdir(parents=True, exist_ok=True)
    for i in range(CHECKPOINTS + 1):
        while trainer.global_step < config["total_timesteps"] * i / CHECKPOINTS:
            trainer.evaluate()
            trainer.train()
        torch.save(policy.state_dict(), folder / f"{trainer.global_step:09d}.pt")
    trainer.close()


if __name__ == "__main__":
    main()
