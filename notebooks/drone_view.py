"""Watch the simulated drone fly in 3-D inside a Jupyter notebook.

How to use it in your own loop:

    from drone_view import draw_drone, show

    while ...:
        ...
        draw_drone(t, h)          # time in s, height in m
    show()                        # after the loop

draw_drone(t, h, thrust) also turns the propellers while there is thrust.
draw_drone(t, h, thrust, measured_h=measured_h) also draws measured_h into the
plot. This works with any name, so you can compare as many values as you like.
show(goal=1) also marks the height that the drone should reach.

Needs: pip install "rerun-sdk[notebook]"
The shape of the drone is stored in drone_model.npz, next to this file.
"""

import contextlib
import io
import math
import os
import uuid
from pathlib import Path

import numpy as np

# Load the 3-D viewer from this computer, so that it also works without internet.
os.environ.setdefault("RERUN_NOTEBOOK_ASSET", "serve-local")
with contextlib.redirect_stdout(io.StringIO()):  # hides the start messages
    import rerun as rr
    import rerun.blueprint as rrb
    from rerun.notebook import Viewer

MODEL = np.load(Path(__file__).with_name("drone_model.npz"))
PROPELLER_TURNS = 4  # per second, much slower than in reality so that you can see it

EXTRA_COLORS = [[255, 140, 0], [220, 60, 140], [150, 110, 230], [0, 170, 170]]

_flight = []  # one (time, height, thrust) for every step of the current flight
_extras = {}  # name -> [(time, value), ...] for further lines in the plot


def draw_drone(t, h, thrust=0, **extras):
    """Remember where the drone is at time t, and any further values for the plot."""
    if _flight and t <= _flight[-1][0]:
        _flight.clear()  # the time starts again, so this is a new flight
        _extras.clear()
    _flight.append((float(t), float(h), float(thrust)))
    for name, value in extras.items():
        _extras.setdefault(name, []).append((float(t), float(value)))


def show(goal=None):
    """Play the flight again and again, next to a plot of the height."""
    if not _flight:
        raise RuntimeError("No flight yet: call draw_drone(t, h) inside your loop first.")
    times, heights, thrusts = np.array(_flight).T
    top = max(2, math.ceil(max(heights.max(), goal or 0)))
    size = max(1, top / 2.2)  # high flights show the drone bigger than real, or it is only a dot

    rr.init("drone", recording_id=uuid.uuid4())
    _draw_scene(top, size, goal)
    _draw_flight(times, heights, thrusts, size, goal)

    viewer = Viewer(width="auto", height=480, blueprint=_layout(top))
    viewer.update_panels(top="hidden", blueprint="hidden", selection="hidden", time="collapsed")
    viewer.display()
    viewer.set_time_ctrl(timeline="time", duration=times[0], play=True)


def _draw_scene(top, size, goal):
    """Everything that does not move: ground, ruler, goal and the shape of the drone."""
    rr.log("world", rr.ViewCoordinates.RIGHT_HAND_Z_UP, static=True)
    rr.log("world/ground", rr.Cylinders3D(lengths=[0.01], radii=[0.45 * size], centers=[[0, 0, -0.005]],
                                          colors=[[120, 130, 140]], fill_mode="solid"), static=True)
    side = 0.6 * size
    marks = np.arange(0, top + 1, max(1, round(top / 10)))
    rr.log("world/ruler", rr.LineStrips3D([[[0, side, 0], [0, side, top]]], radii=0.004 * top,
                                          colors=[[150, 150, 150]]), static=True)
    rr.log("world/ruler/marks", rr.Points3D([[0, side, z] for z in marks], radii=0.01 * top,
                                            labels=[f"{z} m" for z in marks], colors=[[150, 150, 150]]), static=True)
    if goal is not None:
        rr.log("world/goal", rr.LineStrips3D([[[0, -side, goal], [0, side, goal]]], radii=0.004 * top,
                                             colors=[[60, 180, 75]]), static=True)
    rr.log("world/drone/model", rr.Transform3D(scale=size), static=True)
    rr.log("world/drone/model/body", rr.Mesh3D(vertex_positions=MODEL["body_v"], triangle_indices=MODEL["body_f"],
                                               vertex_normals=MODEL["body_n"] / 127.0,
                                               vertex_colors=MODEL["body_c"]), static=True)
    for i in range(4):
        rr.log(f"world/drone/model/propeller{i}", rr.Mesh3D(
            vertex_positions=MODEL[f"prop{i}_v"], triangle_indices=MODEL[f"prop{i}_f"],
            vertex_normals=MODEL[f"prop{i}_n"], albedo_factor=[255, 150, 40]), static=True)


def _draw_flight(times, heights, thrusts, size, goal):
    """Everything that moves: the drone, its propellers and the line in the plot."""
    time = [rr.TimeColumn("time", duration=times)]
    places = np.column_stack([np.zeros_like(heights), np.zeros_like(heights), heights])
    rr.send_columns("world/drone", time, rr.Transform3D.columns(translation=places))
    steps = np.diff(times, prepend=times[0])
    angle = 2 * np.pi * PROPELLER_TURNS * np.cumsum(steps * (thrusts > 0))
    for i in range(4):
        half = MODEL["prop_turn"][i] * angle / 2
        zero = np.zeros_like(half)
        rr.send_columns(f"world/drone/model/propeller{i}", time, rr.Transform3D.columns(
            translation=np.tile(MODEL["prop_pos"][i], (len(times), 1)),
            quaternion=np.column_stack([zero, zero, np.sin(half), np.cos(half)])))
    for i, (name, points) in enumerate(_extras.items()):
        extra_times, values = np.array(points).T
        path = f"height/_{name}"  # the _ puts these lines behind the line of the drone
        rr.log(path, rr.SeriesLines(colors=[EXTRA_COLORS[i % len(EXTRA_COLORS)]], names=[name], widths=[1]),
               static=True)
        rr.send_columns(path, [rr.TimeColumn("time", duration=extra_times)], rr.Scalars.columns(scalars=values))
    rr.log("height/drone", rr.SeriesLines(colors=[[30, 100, 220]], names=["height in m"], widths=[3]), static=True)
    rr.send_columns("height/drone", time, rr.Scalars.columns(scalars=heights))
    if goal is not None:
        rr.log("height/goal", rr.SeriesLines(colors=[[60, 180, 75]], names=["goal"], widths=[2]), static=True)
        rr.send_columns("height/goal", time, rr.Scalars.columns(scalars=np.full_like(heights, goal)))


def _layout(top):
    """The drone on the left, the plot on the right, and the film starts again at the end."""
    camera = rrb.EyeControls3D(position=[1.08 * top, -0.45 * top, 0.62 * top],
                               look_target=[0, 0.1 * top, 0.47 * top], eye_up=[0, 0, 1])
    return rrb.Blueprint(
        rrb.Horizontal(rrb.Spatial3DView(origin="world", name="Drone", eye_controls=camera),
                       rrb.TimeSeriesView(origin="height", name="Height over time"), column_shares=[3, 2]),
        rrb.TimePanel(timeline="time", loop_mode="all"))
