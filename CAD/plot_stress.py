"""Draw the stress maps and the safety factors of all stress tests in docs/charts.

    python plot_stress.py

The maps come from the *.stress.txt result files next to this script.
"""

import base64
import gzip
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.cm import ScalarMappable
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize

HERE = Path(__file__).parent
CHARTS = HERE.parent / "docs" / "charts"
TARGET = 2
TESTS = {  # name: part, load, direction from which the map is drawn
    "band_lever": ("Elbow band lever", "49 N for 1000 h", (-0.4, -0.5, -1)),
    "desk_clamp_weeks": ("Desk clamp", "120 N for 1000 h", (-1, -0.6, 0.4)),
    "forearm_hold": ("Forearm plate", "400 g for 8 h", (0.5, 0.6, -1)),
    "forearm_bump": ("Forearm plate", "15 N side bump", (0.5, 0.6, -1)),
    "shoulder_limit": ("Shoulder plate", "50% servo torque", (0.5, 0.6, -1)),
    "finger_grip": ("Finger", "24 N grip for 1 h", (-0.5, -0.7, -0.6)),
    "upper_arm_hold": ("Upper arm plate", "400 g for 8 h", (0.5, 0.6, -1)),
    "coupler_torque": ("Shoulder coupler", "92 N at 32 mm", (0.5, -0.6, 1)),
    "desk_clamp_tight": ("Desk clamp", "300 N", (-1, -0.6, 0.4)),
    "upper_arm_stop": ("Upper arm plate", "Sudden stop, 400 g", (0.5, 0.6, -1)),
    "forearm_turn": ("Forearm plate", "Fast base rotation", (0.5, 0.6, -1)),
}
BLUE, INK, MUTED, GRID = "#257de0", "#191919", "#666666", "#e7e7e7"
HEAT = LinearSegmentedColormap.from_list("heat", ["#f3efec", "#f9c4a5", "#f47230", "#a83f0a", "#4d1a02"])


def read_result(name):
    """Points (mm), triangles, stress (% of the part's strength), its peak, and largest movement (mm)."""
    text = (HERE / f"{name}.stress.txt").read_text()
    raw = gzip.decompress(base64.b64decode(text.split(",", 1)[1]))
    header, start = json.JSONDecoder().raw_decode(raw.decode("latin-1"))
    start += 1

    def fill(value):  # the arrays follow the header, in the order in which it names them
        nonlocal start
        if isinstance(value, list):
            return [fill(item) for item in value]
        if not isinstance(value, dict):
            return value
        if "$bytes" in value:
            start += value["$bytes"]
            return raw[start - value["$bytes"] : start]
        return {key: fill(item) for key, item in value.items()}

    def decode(array, columns):  # byte planes, zigzag, then differences between rows
        planes = np.frombuffer(array["bytes"], np.uint8).reshape(4, -1).astype(np.int64)
        number = sum(plane << (8 * i) for i, plane in enumerate(planes))
        number = (number >> 1) ^ -(number & 1)
        return np.cumsum(number.reshape(-1, columns), axis=0) * array["step"]

    answer = fill(header)["answer"]
    triangles = decode(answer["skin"]["tri"], 1).reshape(-1, 3).astype(int)
    points, stress = decode(answer["skin"]["xyz"], 3), decode(answer["stress"], 1)[:, 0]
    movement = np.linalg.norm(decode(answer["move"], 3), axis=1).max()
    if abs(stress.max() - answer["peak"]) > 1:  # the peak can be just below the surface
        raise ValueError(f"{name}: the stress field does not match the reported peak")
    return points, triangles, stress, answer["peak"], movement


def draw_part(axis, points, triangles, stress, view, colors):
    """Orthographic view with the far triangles drawn first."""
    view = np.array(view) / np.linalg.norm(view)
    right = np.cross([0, 1, 0], view)
    right /= np.linalg.norm(right)
    screen = points @ np.column_stack([right, np.cross(view, right)])
    corners = points[triangles]
    normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    facing = normal @ view / np.maximum(np.linalg.norm(normal, axis=1), 1e-12)
    order = np.argsort(corners.mean(1) @ view)
    order = order[facing[order] > 0]
    color = colors.to_rgba(stress[triangles].mean(1))[:, :3] * (0.72 + 0.28 * facing[:, None].clip(0))
    axis.add_collection(PolyCollection(screen[triangles[order]], facecolors=color[order], edgecolors=color[order], linewidths=0.3))
    peak = screen[stress.argmax()]
    axis.plot(*peak, "o", markersize=13, markerfacecolor="none", markeredgecolor=INK, markeredgewidth=1.2)
    axis.autoscale_view()
    axis.set_aspect("equal", adjustable="datalim")
    axis.axis("off")


def main():
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.titlesize": 10, "axes.titlelocation": "left"})
    CHARTS.mkdir(parents=True, exist_ok=True)
    results = {name: read_result(name) for name in TESTS}

    colors = ScalarMappable(Normalize(0, 100 / TARGET), HEAT)
    figure, axes = plt.subplots(3, 4, figsize=(10, 8.6), layout="constrained")
    for axis, (name, (part, load, view)) in zip(axes.flat, TESTS.items()):
        points, triangles, stress, peak, _ = results[name]
        draw_part(axis, points, triangles, stress, view, colors)
        axis.set_title(f"{part}\n{load}, peak {peak:.0f}%")
    for axis in axes.flat[len(TESTS) :]:
        axis.axis("off")
    bar = figure.colorbar(colors, ax=axes, location="bottom", shrink=0.5, aspect=40, pad=0.03)
    bar.set_label("Stress, % of the strength of the part. 50% is the design limit (safety factor 2).")
    bar.outline.set_visible(False)
    figure.savefig(CHARTS / "stress.png", dpi=160)

    figure, (left, right) = plt.subplots(1, 2, figsize=(9, 4), sharey=True, layout="constrained")
    names = [f"{part}, {load[0].lower()}{load[1:]}" for part, load, _ in TESTS.values()][::-1]
    peaks = np.array([results[name][3] for name in TESTS])[::-1]
    moves = np.array([results[name][4] for name in TESTS])[::-1]
    for axis, values, label in ((left, peaks, "{:.0f}%"), (right, moves, "{:.2f} mm")):
        axis.barh(names, values, height=0.6, color=BLUE)
        for row, value in enumerate(values):  # keep the labels clear of the limit line
            start = 100 / TARGET if axis is left else value
            axis.text(start + axis.get_xlim()[1] * 0.015, row, label.format(value), va="center", fontsize=9)
        axis.spines[["top", "right", "bottom"]].set_visible(False)
        axis.spines["left"].set_color(GRID)
        axis.tick_params(length=0, colors=MUTED)
        axis.set_xticks([])
    left.tick_params(axis="y", colors=INK)
    left.axvline(100 / TARGET, color=INK, linewidth=1, linestyle="--")
    left.text(100 / TARGET, len(names) - 0.35, "design limit", ha="center", va="bottom", fontsize=8.5)
    left.set_title("Peak stress, % of strength", pad=18)
    right.set_title("Largest movement", pad=18)
    figure.savefig(CHARTS / "margins.png", dpi=160)

    for name, (part, load, _) in TESTS.items():
        print(f"{part}, {load}: peak {results[name][3]:.1f}%, movement {results[name][4]:.2f} mm")


if __name__ == "__main__":
    main()
