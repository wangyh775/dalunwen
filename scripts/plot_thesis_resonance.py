# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "matplotlib"]
# ///
"""Plot the chapter 5 FFT comparison from analyze_resonance_fft.py outputs."""

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fft_dir", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    plt.rcParams.update({
        "font.family": ["Times New Roman", "SimSun"], "font.size": 9,
        "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False,
    })
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 2.65), sharey=True)
    fig.subplots_adjust(left=.105, right=.982, bottom=.30, top=.87, wspace=.12)
    for axis, panel, letter in zip("xy", axes, "ab"):
        for repeat, (color, style) in enumerate(zip(
                ["#2464a0", "#bc6026", "#258264"], ["-", "--", "-."]), 1):
            path = args.fft_dir / f"raw_data_{axis}_lis2dw_xy_{repeat:02d}_fft.csv"
            frequency, amplitude = np.loadtxt(
                path, delimiter=",", skiprows=1, usecols=(0, 4), unpack=True)
            shown = (frequency >= 5) & (frequency <= 130)
            panel.semilogy(frequency[shown], amplitude[shown], color=color,
                           linestyle=style, linewidth=.55, alpha=.76, label=f"第{repeat}次")
        for frequency in (24.7, 117):
            panel.axvline(frequency, color="0.32", linestyle=":", linewidth=.65)
            panel.text(frequency, .97, f"{frequency:g} Hz", ha="center", va="top",
                       fontsize=8.5, transform=panel.get_xaxis_transform())
        panel.set(xlim=(5, 130), ylim=(.05, 950), xlabel="频率 / Hz",
                  xticks=[25, 50, 75, 100, 125], title=f"({letter}) {axis.upper()}向扫频")
        panel.grid(axis="y", which="major", alpha=.2)
    axes[0].set_ylabel("三通道合成幅值 / (mm/s²)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.53, .005),
               ncol=3, frameon=False)
    for extension in ("pdf", "png"):
        fig.savefig(args.output.with_suffix(f".{extension}"), dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main()
