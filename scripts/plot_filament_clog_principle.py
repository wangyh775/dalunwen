# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib"]
# ///
"""Render the conceptual nozzle restriction schematic as editable SVG and print assets."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle

ROOT = Path(__file__).resolve().parent.parent
NAME = "filament_clog_principle"
STYLE = {
    "font.family": ["Times New Roman", "SimSun"],
    "font.size": 8.8,
    "pdf.fonttype": 42,
    "svg.fonttype": "none",
}
INK = "#26313b"
MELT = "#9cc9dd"
FEED = "#236188"
AMBER = "#b65924"


def panel(ax, blocked):
    ax.set(xlim=(0, 510), ylim=(505, 0))
    ax.axis("off")

    def label(x, y, value, *, color=INK, align="left", size=None):
        return ax.text(x, y, value, color=color, ha=align, va="center",
                       fontsize=size)

    def rect(x, y, w, h, fill, edge=INK, lw=.85):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor=edge,
                               linewidth=lw))

    def line(points, color=INK, lw=.7, dashed=False):
        x, y = zip(*points)
        ax.plot(x, y, color=color, linewidth=lw, linestyle="--" if dashed else "-",
                solid_capstyle="round")

    def poly(points, fill, edge=INK, lw=.85):
        ax.add_patch(Polygon(points, closed=True, facecolor=fill, edgecolor=edge,
                             linewidth=lw))

    def arrow(start, end, color, *, lw=1.2, dashed=False):
        ax.add_patch(FancyArrowPatch(
            start, end, arrowstyle="-|>", mutation_scale=9, linewidth=lw,
            color=color, linestyle="--" if dashed else "-", shrinkA=0, shrinkB=0,
        ))

    title = "(b) 喷嘴通道部分堵塞" if blocked else "(a) 正常送料与熔融流动"
    label(255, 23, title, align="center", size=10)

    # Hotend envelope, solid filament, and melt path. The geometry is conceptual.
    rect(173, 148, 76, 117, "#eef0f1")
    rect(148, 263, 126, 104, "#e6e9eb")
    poly([(153, 367), (269, 367), (231, 423), (231, 439),
          (191, 439), (191, 423)], "#e6e9eb")
    poly([(194, 255), (228, 255), (228, 361), (217, 414),
          (217, 439), (205, 439), (205, 414), (194, 361)], MELT, FEED, .65)
    rect(204, 85, 14, 179, FEED, FEED, .65)
    for x in (184, 238):
        ax.add_patch(Circle((x, 121), 20, facecolor="#fafafa", edgecolor=INK,
                            linewidth=.85))
        ax.add_patch(Circle((x, 121), 4, facecolor="#ffffff", edgecolor=INK,
                            linewidth=.65))
    arrow((211, 52), (211, 81), FEED)
    label(227, 63, "丝材进给")
    label(26, 121, "送料轮")
    line([(104, 121), (164, 121)])
    label(26, 203, "固态丝材")
    line([(122, 203), (204, 203)])
    label(26, 304, "熔融区")
    line([(100, 304), (194, 304)])
    label(26, 398, "喷嘴")
    line([(78, 398), (174, 398)])

    # Simplified support: the bracket attaches to the hotend, and its load
    # transfers to the sensing beam. Dashed arrows denote the load path.
    rect(481, 149, 13, 102, "#c8ced3")
    label(483, 135, "固定支架", align="right")
    rect(319, 182, 162, 41, "#f6f8f9")
    label(400, 202, "称重传感器", align="center")
    poly([(249, 237), (334, 237), (334, 223), (351, 223),
          (351, 254), (249, 254)], "#c8ced3")
    color = AMBER if blocked else FEED
    line([(274, 287), (347, 287)], color, 1.15, True)
    arrow((347, 287), (347, 227), color, lw=1.15, dashed=True)
    label(364, 268, "载荷传递", color=color)
    label(364, 301, "受力升高" if blocked else "正常受力", color=color)

    if blocked:
        poly([(216, 400), (220, 403), (217, 414), (217, 433),
              (211, 431), (211, 414), (213, 406)], "#e49860", AMBER, .7)
        line([(216, 418), (276, 418), (321, 390)], AMBER)
        label(331, 389, "通道局部堵塞", color=AMBER)
        arrow((208, 440), (208, 459), FEED, lw=.95)
        label(211, 482, "出料受限", align="center")
    else:
        arrow((211, 441), (211, 471), FEED)
        label(211, 491, "熔体流出", align="center")


def main():
    with plt.rc_context(STYLE):
        fig = plt.figure(figsize=(6.20, 3.12))
        axes = fig.add_gridspec(1, 2, left=.015, right=.985, bottom=.025, top=.99,
                               wspace=.045)
        panel(fig.add_subplot(axes[0, 0]), False)
        panel(fig.add_subplot(axes[0, 1]), True)
        fig.savefig(ROOT / "Figure" / "diagram" / f"{NAME}.svg")
        output = ROOT / "latex" / "fig" / "chapter3" / NAME
        fig.savefig(output.with_suffix(".pdf"))
        fig.savefig(output.with_suffix(".png"), dpi=300)
        plt.close(fig)


if __name__ == "__main__":
    main()
