# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "matplotlib"]
# ///
"""Whole-record, Hann-windowed FFT of read-only LIS2DW sweep records.

Run from the project root: uv run scripts/analyze_resonance_fft.py
"""
import argparse
import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

STYLE = {
    "font.family": ["Times New Roman", "SimSun"], "font.size": 10,
    "axes.unicode_minus": False, "pdf.fonttype": 42, "svg.fonttype": "none",
    "axes.spines.top": False, "axes.spines.right": False,
}
COLORS = ["#2464a0", "#c16a25", "#317a55"]
LINES = ["-", "--", "-."]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def amplitude_fft(values, fs):
    """Coherent-gain-corrected single-sided peak amplitudes, per channel."""
    n = len(values)
    window = np.hanning(n)
    weighted = (values - values.mean(axis=0)) * window[:, None]
    transformed = np.fft.rfft(weighted, axis=0)
    weights = np.full(len(transformed), 2.0)
    weights[0] = 1.0
    if n % 2 == 0:
        weights[-1] = 1.0
    # Parseval check independently verifies one-sided endpoint weighting.
    np.testing.assert_allclose(
        (abs(transformed)**2 * weights[:, None]).sum(axis=0) / n,
        (weighted**2).sum(axis=0), rtol=1e-10, atol=1e-8)
    amplitudes = abs(transformed) * weights[:, None] / window.sum()
    return np.fft.rfftfreq(n, 1 / fs), amplitudes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--out-dir", type=Path)
    args = parser.parse_args()
    out = args.out_dir or Path("Figure/resonance_analysis") / (
        "fft_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
    out.mkdir(parents=True, exist_ok=False)
    matplotlib.rcParams.update(STYLE)
    runs, rows = {}, []
    for axis in "xy":
        runs[axis] = []
        for repeat in range(1, 4):
            path = args.data_dir / f"raw_data_{axis}_lis2dw_xy_{repeat:02d}.csv"
            before = sha256(path)
            data = np.loadtxt(path, delimiter=",", comments="#")
            if data.ndim != 2 or data.shape[1] != 4 or not np.isfinite(data).all():
                raise ValueError(f"Invalid data: {path}")
            dt = np.diff(data[:, 0])
            if np.any(dt <= 0):
                raise ValueError(f"Non-increasing time: {path}")
            # FFT requires uniform spacing. Interpolate small timestamp jitter
            # to the same sample count and measured start/end times.
            times = np.linspace(data[0, 0], data[-1, 0], len(data))
            values = np.column_stack([
                np.interp(times, data[:, 0], data[:, channel])
                for channel in (1, 2, 3)])
            fs = (len(data) - 1) / (times[-1] - times[0])
            freq, amplitude = amplitude_fft(values, fs)
            rss = np.sqrt((amplitude**2).sum(axis=1))
            selected = freq <= 200
            np.savetxt(out / f"{path.stem}_fft.csv", np.column_stack([
                freq[selected], amplitude[selected], rss[selected]]),
                delimiter=",", header="frequency_hz,amplitude_x_mm_s2,"
                "amplitude_y_mm_s2,amplitude_z_mm_s2,rss_amplitude_mm_s2",
                comments="")
            row = {
                "file": path.name, "sha256": before, "samples": len(data),
                "duration_s": float(times[-1] - times[0]), "sampling_hz": fs,
                "frequency_bin_hz": float(freq[1]),
                "max_timestamp_gap_over_median": float(dt.max() / np.median(dt)),
            }
            for label, low, high in (("main", 5, 200), ("low", 20, 30),
                                     ("high", 110, 125)):
                indices = np.flatnonzero((freq >= low) & (freq <= high))
                k = indices[np.argmax(rss[indices])]
                row[f"{label}_peak_hz"] = float(freq[k])
                row[f"{label}_peak_rss_mm_s2"] = float(rss[k])
            if sha256(path) != before:
                raise RuntimeError(f"Input changed: {path}")
            rows.append(row)
            runs[axis].append((freq[selected], rss[selected]))
            print(f"{path.name}: main={row['main_peak_hz']:.3f} Hz; "
                  f"low={row['low_peak_hz']:.3f} Hz", flush=True)
    with (out / "fft_metrics.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    fig, axes = plt.subplots(2, 3, figsize=(13, 6.5), layout="constrained")
    bands = [(5, 200, "全频段"), (20, 30, "25 Hz附近"), (110, 125, "117 Hz附近")]
    for i, axis in enumerate("xy"):
        for j, (low, high, title) in enumerate(bands):
            ax = axes[i, j]
            for repeat, (freq, rss) in enumerate(runs[axis]):
                keep = (freq >= low) & (freq <= high)
                ax.semilogy(freq[keep], rss[keep], color=COLORS[repeat],
                            linestyle=LINES[repeat], label=f"第 {repeat+1} 次")
            ax.set(xlim=(low, high), xlabel="频率 / Hz",
                   ylabel="三通道合成幅值 / (mm/s²)",
                   title=f"{axis.upper()} 向扫频 · {title}")
            ax.grid(alpha=0.2)
            ax.legend()
    for suffix in ("png", "pdf", "svg"):
        fig.savefig(out / f"fft_comparison.{suffix}", dpi=300)
    plt.close(fig)
    metadata = {
        "script_sha256": sha256(Path(__file__)), "inputs": rows,
        "method": "Uniform time interpolation; whole-record mean removal; "
                  "symmetric Hann window; rFFT; coherent gain corrected; "
                  "single-sided peak amplitudes; no zero padding.",
        "combined_amplitude": "sqrt(Ax^2+Ay^2+Az^2), calculated after channel "
                              "FFTs; not FFT of acceleration magnitude.",
        "interpretation": "Sweep is nonstationary: full-record bin amplitudes "
                          "are duration/window dependent, not modal FRF or "
                          "instantaneous oscillation amplitudes. Bin spacing "
                          "is not physical frequency accuracy.",
    }
    (out / "fft_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    report = ["# 整段傅里叶变换分析", "",
        "六次扫频记录分别进行整段FFT，先按时间戳均匀插值、去均值，"
        "再加Hann窗并进行相干增益修正。单边幅值单位为mm/s²。",
        "图中合成幅值为三个传感器通道FFT幅值的平方和开根。", "",
        "|记录|5–200 Hz最大峰/Hz|20–30 Hz局部峰/Hz|频率间隔/Hz|",
        "|---|---:|---:|---:|"]
    for row in rows:
        report.append(f"|{row['file']}|{row['main_peak_hz']:.3f}|"
                      f"{row['low_peak_hz']:.3f}|{row['frequency_bin_hz']:.5f}|")
    report += ["", "频率间隔约0.0078 Hz来自约128 s的整段记录，"
        "不等于实际测量精度。整段FFT保留更细的频率结构，"
        "不呈现发生时间；结合时频图解释。",
        "扫频是非平稳过程，加窗位置和各频率持续时间会影响幅值；"
        "不能直接用峰高比较结构的频率响应增益，也不能仅凭峰值判定固有频率。",
        "", "复现：`uv run scripts/analyze_resonance_fft.py`。",
        "原始CSV未修改；输出包含0–200 Hz幅值数据、峰值表、处理元数据及PNG/PDF/SVG图。"]
    (out / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"Completed: {out.resolve()}")


if __name__ == "__main__":
    main()
