"""Show how hard each servo and printed part works while the arm moves.

    python load_video.py

Writes media/loads.mp4 and docs/charts/loads.png. The color is the share of the design limit:
the rated torque for a servo, and half of the strength for a printed part.
"""

import sys
from pathlib import Path

import imageio.v2 as imageio
import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from plot_loads import CHARTS, RATED, policy_pick, record, scripted_pick

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "CAD"))
from plot_stress import TARGET, read_result  # noqa: E402

FPS, WINDOW = 25, 0.2  # frames per second, and seconds over which the load is averaged
SERVOS = ["Base servo", "Shoulder servos", "Elbow servo", "Wrist servo", "Roll servo", "Gripper servo"]

# Printed parts with a stress result. The stress is scaled with the torque of one servo:
# name: result file, servo, torque in the result (N m), then for each copy: body, and axes and origin of the part in it (m)
X, Y, Z = np.eye(3)
PARTS = {
    "Shoulder plate": ("shoulder_limit", 1, 1.46, [("shoulder", (Z, X, Y), (0, 0.01863, 0.06663))]),
    "Shoulder coupler": ("coupler_torque", 1, 2.94, [("upper_arm", (Z, -X, -Y), (0, -0.02543, 0))]),
    "Upper arm plate": ("upper_arm_stop", 2, 1.08, [("upper_arm", (Z, X, Y), (0, 0.01802, 0))]),
    "Forearm plate": ("forearm_move", 3, 0.99, [("forearm", (Z, X, Y), (0, 0.01742, 0))]),
    "Finger": (
        *("finger_move", 5, 1.65),
        [("finger_left", (Z, -Y, X), (-0.00605, 0, 0)), ("finger_right", (Z, Y, X), (-0.00605, 0, 0))],
    ),
}
SERVO_MESHES = {"shoulder_dark": 1, "upper_arm_dark": 2, "forearm_dark": 3, "wrist_dark": 4, "gripper_dark": 5}

SCALE = [(0, "#efecea"), (0.25, "#fde0c8"), (0.6, "#fba868"), (0.999, "#f47230"), (1, "#d11f1f"), (1.5, "#6d0808")]
INK, MUTED, LINE = "#191919", "#666666", "#c8c8c8"


def color(share):
    """RGB from 0 to 255 for a share of the design limit."""
    stops = [stop for stop, _ in SCALE]
    rgb = np.array([[int(code[i : i + 2], 16) for i in (1, 3, 5)] for _, code in SCALE])
    return np.stack([np.interp(share, stops, rgb[:, i]) for i in range(3)], axis=-1)


def shares(time, torque, peaks):
    """Share of the design limit for each servo and part, one row for each video frame."""
    rows = []
    for now in np.arange(0, time[-1], 1 / FPS):
        near = np.abs(torque[np.abs(time - now) <= WINDOW / 2])
        servos = np.sqrt((near**2).mean(0)) / RATED  # the heat in a motor follows the square of the torque
        parts = [peak * near[:, servo].max() / reference for peak, (_, servo, reference, *_) in zip(peaks, PARTS.values())]
        rows.append([*servos, *parts])
    return np.array(rows)


class Scene:
    """The arm in gray, with colored servos and the stress fields on the printed parts."""

    def __init__(self, width, height):
        spec = mujoco.MjSpec.from_file(str(HERE / "scene_can.xml"))
        spec.delete(spec.geom("target"))
        self.peaks = []
        for name, (result, _, _, copies) in PARTS.items():
            points, triangles, stress, peak, _ = read_result(result)
            self.peaks.append(peak * TARGET / 100)
            texture = spec.add_texture(name=name, type=mujoco.mjtTexture.mjTEXTURE_2D, width=256, height=4, nchannel=3)
            texture.data = bytes(256 * 4 * 3)
            material = spec.add_material(name=name, emission=0.35, specular=0)
            material.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = name
            for body, axes, origin in copies:
                self.add_part(spec, spec.body(body), name, points / 1000 @ np.array(axes) + origin, triangles, stress)
        # The base servo has no mesh of its own
        size, middle = (0.0229, 0.0126, 0.0189), (-0.0125, 0, 0.028)
        spec.body("base").add_geom(name="base_servo", type=mujoco.mjtGeom.mjGEOM_BOX, size=size, pos=middle, contype=0, conaffinity=0, group=2)
        self.model = spec.compile()
        self.data = mujoco.MjData(self.model)
        self.renderer = mujoco.Renderer(self.model, height, width)
        self.camera = mujoco.MjvCamera()
        self.camera.distance, self.camera.elevation = 0.66, -14
        self.renderer.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = False
        self.model.vis.headlight.ambient[:], self.model.vis.headlight.diffuse[:] = 0.55, 0.35

        self.servos = {self.model.geom("base_servo").id: 0}
        for geom in range(self.model.ngeom):
            mesh = self.model.geom_dataid[geom]
            name = self.model.mesh(mesh).name if mesh >= 0 else ""
            if not name or name.split("/")[0] in PARTS:
                continue
            self.model.geom_matid[geom] = -1
            self.model.geom_rgba[geom] = (0.72, 0.72, 0.72, 0.35)  # not tested
            if name in SERVO_MESHES:
                self.servos[geom] = SERVO_MESHES[name]
                self.model.geom_rgba[geom, 3] = 1
        self.model.geom("desk").matid = -1
        self.model.geom("desk").rgba = (0.74, 0.73, 0.71, 1)
        self.model.geom("can").rgba = (0.62, 0.68, 0.72, 1)

    @staticmethod
    def add_part(spec, body, name, points, triangles, stress):
        """Add the surface of a stress result, 0.3 mm outside the part, with the stress as texture position."""
        corners = points[triangles]
        normals = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
        if np.sum(corners[:, 0] * normals) < 0:  # a mirrored copy
            triangles, normals = triangles[:, ::-1], -normals
        outward = np.zeros_like(points)
        np.add.at(outward, triangles.ravel(), normals.repeat(3, axis=0))
        points = points + 0.0003 * outward / np.maximum(np.linalg.norm(outward, axis=1, keepdims=True), 1e-12)
        across = np.clip(stress / stress.max(), 0.01, 0.99)
        mesh = spec.add_mesh(name=f"{name}/{body.name}", inertia=mujoco.mjtMeshInertia.mjMESH_INERTIA_SHELL)
        mesh.uservert, mesh.userface = points.ravel(), triangles.ravel()
        mesh.usertexcoord, mesh.userfacetexcoord = np.column_stack([across, 0 * across + 0.5]).ravel(), triangles.ravel()
        body.add_geom(type=mujoco.mjtGeom.mjGEOM_MESH, meshname=mesh.name, material=name, contype=0, conaffinity=0, group=2, density=0)

    def draw(self, qpos, share):
        for geom, servo in self.servos.items():
            self.model.geom_rgba[geom, :3] = color(share[servo]) / 255
        for i, name in enumerate(PARTS):
            texture = self.model.texture(name).id
            start = self.model.tex_adr[texture]
            row = color(np.linspace(0, share[len(SERVOS) + i], 256)).round().astype(np.uint8)
            self.model.tex_data[start : start + 256 * 4 * 3] = np.tile(row, (4, 1)).ravel()
            mujoco.mjr_uploadTexture(self.model, self.renderer._mjr_context, texture)
        self.data.qpos[:] = qpos
        self.camera.lookat[:] = 0.16 * np.cos(qpos[0]), 0.16 * np.sin(qpos[0]), 0.16  # turn with the arm
        self.camera.azimuth = np.degrees(qpos[0]) - 112
        mujoco.mj_forward(self.model, self.data)
        self.renderer.update_scene(self.data, self.camera)
        return self.renderer.render()


def font(size):
    return ImageFont.load_default(size)


def draw_strips(share, width, seconds):
    """One row for each servo and part, one column for each pixel of time."""
    row, gap = 19, 10
    names = SERVOS + list(PARTS)
    image = Image.new("RGB", (width, len(names) * row + gap), "white")
    columns = (np.arange(width) * seconds * FPS / width).astype(int)
    for i in range(len(names)):
        top = i * row + gap * (i >= len(SERVOS))
        inside = columns < len(share)
        line = np.full((row - 2, width, 3), 255, np.uint8)
        line[:, inside] = color(share[columns[inside], i]).round()
        image.paste(Image.fromarray(line), (0, top))
    return image, [i * row + gap * (i >= len(SERVOS)) + row // 2 - 1 for i in range(len(names))]


def draw_column(title, share, seconds, width, frame=None, view=None):
    """Title, picture of the arm, and strips. Without a frame, the values at the right are the peaks."""
    left, right, names = 148, 52, SERVOS + list(PARTS)
    strips, centers = draw_strips(share, width - left - right, seconds)
    top = 84 + view.height if view else 40
    image = Image.new("RGB", (width, top + strips.height + 34), "white")
    pen = ImageDraw.Draw(image)
    pen.text((16, 10), title, fill=INK, font=font(20))
    now = share.max(0) if frame is None else share[min(frame, len(share) - 1)]
    if view:
        image.paste(view, (0, 72))
        worst = now.argmax()
        pen.text((16, 42), f"Highest now: {names[worst].lower()}, {100 * now[worst]:.0f}% of its design limit", fill=MUTED, font=font(16))
    image.paste(strips, (left, top))
    for name, center, value in zip(names, centers, now):
        pen.text((left - 8, top + center), name, fill=INK, font=font(13), anchor="rm")
        over = {"fill": "#b81414", "stroke_width": 0.4} if value > 1 else {"fill": INK}
        pen.text((width - 8, top + center), f"{100 * value:.0f}%", font=font(13), anchor="rm", **over)
    scale = strips.width / seconds
    pen.text((width - 8, top + strips.height + 4), "peak" if frame is None else "now", fill=MUTED, font=font(12), anchor="ra")
    for second in range(0, int(len(share) / FPS) + 1, 2):
        pen.text((left + second * scale, top + strips.height + 4), f"{second} s", fill=MUTED, font=font(12), anchor="ma")
    if frame is not None:
        x = left + min(frame, len(share) - 1) / FPS * scale
        pen.line([(x, top - 4), (x, top + strips.height)], fill=INK, width=2)
    return image


def draw_key(width):
    image = Image.new("RGB", (width, 59), "white")
    pen, left, long = ImageDraw.Draw(image), width // 2 - 60, 300
    pen.text((left - 14, 17), "Load, % of the design limit", fill=INK, font=font(14), anchor="rm")
    image.paste(Image.fromarray(np.tile(color(np.linspace(0, 1.5, long)), (14, 1, 1)).round().astype(np.uint8)), (left, 10))
    for value in (0, 50, 100, 150):
        pen.text((left + value * long / 150, 28), f"{value}", fill=INK, font=font(12), anchor="ma")
    pen.text((left + long + 14, 17), "Red: above the design limit", fill=INK, font=font(14), anchor="lm")
    return image


def stack(columns, key):
    image = Image.new("RGB", (sum(c.width for c in columns), columns[0].height + key.height), "white")
    for i, column in enumerate(columns):
        image.paste(column, (sum(c.width for c in columns[:i]), 0))
    image.paste(key, (0, columns[0].height))
    return image


def main():
    width, height = 720, 460
    scene = Scene(width, height)
    runs = {"Scripted pick (pick_can.py)": record(scripted_pick), "Trained pick policy (pick.pt)": record(policy_pick)}
    share = {title: shares(time, torque, scene.peaks) for title, (time, torque, *_) in runs.items()}
    seconds, key = max(len(rows) for rows in share.values()) / FPS, draw_key(2 * width)

    stack([draw_column(title, rows, seconds, width) for title, rows in share.items()], key).save(CHARTS / "loads.png")
    with imageio.get_writer(HERE.parent / "media" / "loads.mp4", fps=FPS, macro_block_size=2, quality=8) as video:
        for frame in range(int(seconds * FPS)):
            columns = []
            for title, (time, _, _, qpos) in runs.items():
                now = min(frame, len(share[title]) - 1)
                view = Image.fromarray(scene.draw(qpos[np.abs(time - now / FPS).argmin()], share[title][now]))
                columns.append(draw_column(title, share[title], seconds, width, frame, view))
            video.append_data(np.asarray(stack(columns, key)))


if __name__ == "__main__":
    main()
