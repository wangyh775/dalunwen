# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib", "numpy"]
# ///
"""Plot saved Kalico probe nodes as a surface and plan view.

Usage: uv run scripts/plot_bed_mesh.py INPUT.cfg OUTPUT_STEM
"""

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.ticker import MaxNLocator
import numpy as np

STYLE = {
    "font.family": ["Times New Roman", "SimSun"],
    "font.size": 9,
    "axes.titlesize": 10,
    "pdf.fonttype": 42,
    "axes.unicode_minus": False,
    "svg.fonttype": "none",
}


def read_profile(path):
    params = {}
    rows = []
    reading_points = False
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.startswith("#*#"):
            continue
        line = line.removeprefix("#*#").strip()
        if "=" in line:
            key, value = (part.strip() for part in line.split("=", 1))
            reading_points = key == "points"
            params[key] = value
        elif reading_points and line:
            rows.append([float(value) for value in line.split(",")])
    z = np.array(rows, dtype=float)
    shape = (int(params["y_count"]), int(params["x_count"]))
    if z.shape != shape or not np.isfinite(z).all():
        raise ValueError(f"Expected finite probe matrix {shape}, got {z.shape}")
    x = np.linspace(float(params["min_x"]), float(params["max_x"]), shape[1])
    y = np.linspace(float(params["min_y"]), float(params["max_y"]), shape[0])
    return x, y, z


def make_figure(x, y, z, output):
    xx, yy = np.meshgrid(x, y)
    low = np.floor(z.min() * 10) / 10
    high = np.ceil(z.max() * 10) / 10
    high = max(high, low + .1)
    norm = Normalize(low, high)
    cmap = "viridis"
    with plt.rc_context(STYLE):
        fig = plt.figure(figsize=(6.23, 3.02))
        surface = fig.add_axes((.064, .10, .426, .82), projection="3d")
        plan = fig.add_axes((.555, .14, .335, .76))
        color_axis = fig.add_axes((.908, .248, .011, .544))
        for ax, title in ((surface, "(a) 三维床面网格"), (plan, "(b) 网格俯视图")):
            box = ax.get_position(original=True)
            fig.text((box.x0 + box.x1) / 2, .955, title,
                     ha="center", va="center", fontsize=STYLE["axes.titlesize"])

        surface.plot_surface(xx, yy, z, cmap=cmap, norm=norm,
                             rstride=1, cstride=1, shade=False,
                             edgecolor=(0.12, 0.12, 0.12, .24), linewidth=.24)
        surface.set(xlabel="X / mm", ylabel="Y / mm", zlim=(low, high),
                    xticks=np.linspace(x[0], x[-1], 3),
                    yticks=np.linspace(y[0], y[-1], 3))
        surface.zaxis.set_major_locator(MaxNLocator(5))
        surface.set_box_aspect((1, (y[-1]-y[0])/(x[-1]-x[0]), .53), zoom=.90)
        surface.view_init(elev=32, azim=-128)
        surface.tick_params(pad=0)
        surface.text2D(-.04, .77, "Z / mm", transform=surface.transAxes)

        contour = plan.contourf(xx, yy, z, levels=np.linspace(low, high, 26),
                               cmap=cmap, norm=norm)
        # Match adjacent fill boundaries so PDF renderers do not show hairline gaps.
        contour.set_edgecolor("face")
        contour.set_linewidth(.24)
        plan.scatter(xx, yy, s=6, facecolors="white", edgecolors="#262626",
                     linewidths=.30, alpha=.85, clip_on=False)
        plan.set(xlabel="X / mm", ylabel="Y / mm",
                 xlim=(x[0], x[-1]), ylim=(y[0], y[-1]),
                 xticks=np.linspace(x[0], x[-1], 4),
                 yticks=np.linspace(y[0], y[-1], 4), aspect="equal")
        for axis in (surface.xaxis, surface.yaxis, plan.xaxis, plan.yaxis):
            axis.set_major_formatter("{x:.0f}")
        bar = fig.colorbar(contour, cax=color_axis, ticks=np.linspace(low, high, 6))
        bar.set_label("网格 Z 值 / mm", labelpad=5)

        output.parent.mkdir(parents=True, exist_ok=True)
        for suffix in (".pdf", ".svg", ".png"):
            fig.savefig(output.with_suffix(suffix), dpi=300)
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    x, y, z = read_profile(args.profile)
    make_figure(x, y, z, args.output)
    print(f"{len(x)} x {len(y)}: {z.size} nodes")
    print(f"Spacing: dX={(x[1]-x[0]):.4f} mm, dY={(y[1]-y[0]):.4f} mm")
    for name, extreme in (("Minimum", np.argmin), ("Maximum", np.argmax)):
        row, col = np.unravel_index(extreme(z), z.shape)
        print(f"{name}: Z={z[row,col]:.6f} at X={x[col]:.4f}, Y={y[row]:.4f} mm")
    print(f"Peak-to-valley: {np.ptp(z):.6f} mm")


if __name__ == "__main__":
    main()
