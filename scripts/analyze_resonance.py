# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "matplotlib"]
# ///
"""Read-only LIS2DW analysis using local Kalico PSD and shaper fitting.

uv run scripts/analyze_resonance.py --kalico D:/DJTU/h_tem3dprinter/kalico
"""
import argparse
import csv
import hashlib
import importlib
import json
import sys
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
import numpy as np
from scipy import signal

COLORS = ["#2464a0", "#c16a25", "#317a55"]
STYLES = ["-", "--", "-."]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def save_plot(fig, stem):
    fig.savefig(stem.with_suffix(".png"), dpi=240)
    fig.savefig(stem.with_suffix(".pdf"))
    fig.savefig(stem.with_suffix(".svg"))
    plt.close(fig)


def peak_in_band(freq, psd, low, high):
    indices = np.flatnonzero((freq >= low) & (freq <= high))
    peak = indices[np.argmax(psd[indices])]
    return float(freq[peak]), float(psd[peak])


def inspect_run(path, helper, max_freq):
    data = np.loadtxt(path, comments="#", delimiter=",")
    if data.ndim != 2 or data.shape[1] != 4:
        raise ValueError(f"{path}: expected time and three acceleration columns")
    if not np.isfinite(data).all():
        raise ValueError(f"{path}: nonfinite values")
    intervals = np.diff(data[:, 0])
    if np.any(intervals <= 0):
        raise ValueError(f"{path}: timestamps must increase")
    calibration = helper.calc_freq_response(data)
    if calibration is None:
        raise ValueError(f"{path}: too few samples")
    calibration.set_numpy(np)
    # Match Kalico's N/T convention and PSD window exactly.
    sampling_rate = len(data) / (data[-1, 0] - data[0, 0])
    nfft = 1 << int(sampling_rate * 0.5 - 1).bit_length()
    freq, times, spectra = signal.spectrogram(
        data[:, 1:], fs=sampling_rate, window=np.kaiser(nfft, 6.0),
        nperseg=nfft, noverlap=nfft // 2, detrend="constant",
        scaling="density", mode="psd", axis=0,
    )
    # scipy returns frequency, sensor channel, time.
    total = spectra.sum(axis=1)
    np.testing.assert_allclose(
        total.mean(axis=1), calibration.psd_sum, rtol=1e-10, atol=1e-8,
    )
    selected = (freq >= 5) & (freq <= max_freq)
    dominant = freq[selected][np.argmax(total[selected], axis=0)]
    fine_freq, fine_psd = signal.welch(
        data[:, 1:], fs=sampling_rate, window=np.kaiser(4096, 6.0),
        nperseg=4096, noverlap=2048, detrend="constant", axis=0,
    )
    main_freq, main_height = peak_in_band(
        calibration.freq_bins, calibration.psd_sum, 5, max_freq)
    fine_peak, _ = peak_in_band(fine_freq, fine_psd.sum(axis=1), 110, 125)
    low_freq, low_height = peak_in_band(
        calibration.freq_bins, calibration.psd_sum, 15, 40)
    metrics = {
        "file": path.name, "sha256": digest(path),
        "samples": len(data), "duration_s": float(data[-1, 0] - data[0, 0]),
        "fs_kalico_hz": sampling_rate,
        "dt_median_s": float(np.median(intervals)),
        "dt_max_over_median": float(intervals.max() / np.median(intervals)),
        "nfft": nfft, "frequency_bin_hz": sampling_rate / nfft,
        "strongest_peak_hz": main_freq,
        "peak_110_125_fine_hz": fine_peak, "peak_15_40_hz": low_freq,
        "low_peak_over_strongest": low_height / main_height,
        "windows_dominant_110_125_fraction": float(
            np.mean((dominant >= 110) & (dominant <= 125))),
    }
    for channel, values in zip("xyz", data[:, 1:].T):
        metrics[f"mean_accel_{channel}_mm_s2"] = float(values.mean())
        metrics[f"rms_ac_{channel}_mm_s2"] = float(values.std())
    return {
        "path": path, "calibration": calibration, "metrics": metrics,
        "spec_freq": freq[selected], "spec_time": times,
        "spec_psd": total[selected],
    }


def copy_calibration(module, calibration):
    result = module.CalibrationData(
        calibration.freq_bins.copy(), calibration.psd_sum.copy(),
        calibration.psd_x.copy(), calibration.psd_y.copy(),
        calibration.psd_z.copy(),
    )
    result.set_numpy(np)
    return result


def fit_shapers(helper, module, calibration, name, out, scv, max_freq):
    # Normalization mutates arrays, so preserve unnormalized PSDs.
    normalized = copy_calibration(module, calibration)
    normalized.normalize_to_frequencies()
    messages = []
    best, candidates = helper.find_best_shaper(
        normalized, scv=scv, max_freq=max_freq, logger=messages.append)
    messages.append(f"Recommended: {best.name} @ {best.freq:.1f} Hz")
    (out / f"{name}_kalico_fit.txt").write_text(
        "\n".join(messages) + "\n", encoding="utf-8")
    return [{
        "dataset": name, "shaper": item.name, "frequency_hz": item.freq,
        "predicted_residual_fraction": item.vibrs,
        "smoothing": item.smoothing, "score": item.score,
        "suggested_max_accel_mm_s2": item.max_accel,
        "selected": item.name == best.name,
    } for item in candidates]


def plot_repeat_psd(groups, out, max_freq):
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.8), layout="constrained")
    for row, (axis, runs) in enumerate(groups.items()):
        for number, run in enumerate(runs):
            c = run["calibration"]
            for col, limits in enumerate([(5, max_freq), (15, 40)]):
                axes[row, col].semilogy(
                    c.freq_bins, c.psd_sum, color=COLORS[number],
                    linestyle=STYLES[number], label=f"第 {number + 1} 次")
                axes[row, col].set_xlim(*limits)
        for col in range(2):
            ax = axes[row, col]
            ax.set_title(f"{axis.upper()} 向激励 · " + ["全频段", "低频局部"][col])
            ax.set_xlabel("频率 / Hz")
            ax.set_ylabel("加速度 PSD / (mm²·s⁻⁴·Hz⁻¹)")
            ax.grid(alpha=0.2)
            ax.legend()
    save_plot(fig, out / "repeat_psd")


def plot_spectrograms(groups, out):
    flat = [(axis, number, run) for axis, runs in groups.items()
            for number, run in enumerate(runs)]
    low = min(float(np.quantile(r["spec_psd"], 0.05)) for _, _, r in flat)
    high = max(float(r["spec_psd"].max()) for _, _, r in flat)
    fig, axes = plt.subplots(
        2, 3, figsize=(12, 6), layout="constrained", sharex=True, sharey=True)
    for ax, (axis, number, run) in zip(axes.flat, flat):
        mesh = ax.pcolormesh(
            run["spec_time"], run["spec_freq"], run["spec_psd"],
            norm=LogNorm(vmin=max(low, 1e-12), vmax=high),
            shading="auto", cmap="magma", rasterized=True)
        ax.axhline(117, color="#5fe4ed", linewidth=0.6, linestyle="--")
        ax.set_title(f"{axis.upper()} 向激励 · 第 {number + 1} 次")
        ax.set_xlabel("距记录开始 / s")
        ax.set_ylabel("频率 / Hz")
    fig.colorbar(mesh, ax=axes, label="加速度 PSD（同频谱图单位）", shrink=0.88)
    save_plot(fig, out / "spectrograms")


def plot_sensor_channels(groups, out, max_freq):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7), layout="constrained")
    for ax, (axis, runs) in zip(axes, groups.items()):
        grid = runs[0]["calibration"].freq_bins
        for number, channel in enumerate("xyz"):
            psds = [np.interp(
                grid, r["calibration"].freq_bins,
                getattr(r["calibration"], f"psd_{channel}")) for r in runs]
            ax.semilogy(
                grid, np.mean(psds, axis=0), color=COLORS[number],
                linestyle=STYLES[number], label=f"传感器 {channel}")
        ax.set_xlim(5, max_freq)
        ax.set_title(f"{axis.upper()} 向激励 · 三次平均")
        ax.set_xlabel("频率 / Hz")
        ax.set_ylabel("加速度 PSD / (mm²·s⁻⁴·Hz⁻¹)")
        ax.grid(alpha=0.2)
        ax.legend()
    save_plot(fig, out / "sensor_channels")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kalico", type=Path, required=True)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--out-dir", type=Path)
    parser.add_argument("--max-freq", type=float, default=200.0)
    parser.add_argument("--scv", type=float, default=5.0)
    parser.add_argument("--skip-fit", action="store_true")
    args = parser.parse_args()
    if args.max_freq < 125 or args.scv < 0:
        parser.error("--max-freq must be >=125 and --scv must be nonnegative")
    source = args.kalico / "klippy/extras/shaper_calibrate.py"
    if not source.is_file():
        parser.error(f"Kalico source missing: {source}")
    # Load the offline extras package without importing printer/serial drivers.
    sys.path.insert(0, str((args.kalico / "klippy").resolve()))
    module = importlib.import_module("extras.shaper_calibrate")
    helper = module.ShaperCalibrate(printer=None)
    out = args.out_dir or Path("temp/resonance_analysis") / datetime.now().strftime(
        "%Y%m%d_%H%M%S")
    if out.resolve() == args.data_dir.resolve():
        parser.error("output directory must differ from the raw data directory")
    out.mkdir(parents=True, exist_ok=False)
    matplotlib.rcParams.update({
        "font.family": ["Times New Roman", "SimSun"], "font.size": 10,
        "axes.unicode_minus": False, "pdf.fonttype": 42,
        "svg.fonttype": "none", "axes.spines.top": False,
        "axes.spines.right": False,
    })
    groups = {}
    metrics, fits = [], []
    for axis in "xy":
        groups[axis] = []
        for repeat in range(1, 4):
            path = args.data_dir / f"raw_data_{axis}_lis2dw_xy_{repeat:02d}.csv"
            print(f"Analyzing {path.name}", flush=True)
            run = inspect_run(path, helper, args.max_freq)
            groups[axis].append(run)
            metrics.append(run["metrics"])
            c = run["calibration"]
            np.savetxt(
                out / f"{path.stem}_psd.csv",
                np.column_stack([c.freq_bins, c.psd_x, c.psd_y, c.psd_z, c.psd_sum]),
                delimiter=",", header="freq_hz,psd_x,psd_y,psd_z,psd_sum",
                comments="")
            if not args.skip_fit:
                fits.extend(fit_shapers(
                    helper, module, c, path.stem, out, args.scv, args.max_freq))
        if not args.skip_fit:
            runs = groups[axis]
            merged = copy_calibration(module, runs[0]["calibration"])
            for run in runs[1:]:
                merged.add_data(run["calibration"])
            fits.extend(fit_shapers(
                helper, module, merged, f"{axis}_combined",
                out, args.scv, args.max_freq))
    write_csv(out / "run_metrics.csv", metrics)
    if fits:
        write_csv(out / "shaper_candidates.csv", fits)
    plot_repeat_psd(groups, out, args.max_freq)
    plot_spectrograms(groups, out)
    plot_sensor_channels(groups, out, args.max_freq)
    metadata = {
        "kalico_source": str(source.resolve()), "source_sha256": digest(source),
        "shaper_defs_sha256": digest(source.with_name("shaper_defs.py")),
        "script_sha256": digest(Path(__file__)),
        "max_freq_hz": args.max_freq, "scv_mm_s": args.scv,
        "psd": "Kalico calc_freq_response; Kaiser beta=6; 0.5s rounded up "
               "to power of two; 50% overlap; segment mean removed",
        "spectrogram": "same window and scaling as Kalico PSD; exact "
                       "time-average consistency checked",
        "inputs": metrics,
        "limitations": [
            "Same conditions and toolboard-mounted sensor confirmed by user.",
            "CSV omits commanded sweep input, temperatures, pump/fan speeds "
            "and stationary baseline.",
            "Sensor xyz labels are not automatically machine xyz.",
            "Shaper estimates use assumed SCV and default damping ratios. "
            "Print validation is required.",
            "Fine-band peak uses nfft=4096 with longer averaging windows.",
        ],
    }
    (out / "analysis_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    report = [
        "# XY共振原始记录分析", "",
        "六次同工况记录，LIS2DW板载于随喷头运动的工具板。", "",
        "## 原始数据与时频诊断", "",
        "| 文件 | 时长/s | 主峰/Hz | 15–40 Hz局部峰/Hz | "
        "110–125 Hz为最强频率的时间窗占比 |",
        "|---|---:|---:|---:|---:|",
    ]
    for row in metrics:
        report.append(
            f"| {row['file']} | {row['duration_s']:.3f} | "
            f"{row['strongest_peak_hz']:.2f} | {row['peak_15_40_hz']:.2f} | "
            f"{row['windows_dominant_110_125_fraction']:.1%} |")
    report += [
        "", "功率谱和时频图均保留117 Hz附近的强响应。"
        "跨时段持续存在的频带需要结合静止基线和扫频指令时序判断来源。",
        "原始记录未包含激励输入，响应PSD的峰高同时受激励和结构影响。"
        "局部峰及共同强峰均作为响应特征报告。",
        "", "## Kalico整形器拟合", "",
        f"SCV假定为{args.scv:g} mm/s，拟合上限{args.max_freq:g} Hz。"
        "保留Kalico默认阻尼假设与平滑评价。", "",
        "| 数据集 | 推荐类型 | 频率/Hz | 预测残振/% | 平滑量 | "
        "平滑约束加速度/(mm/s²) |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for row in fits:
        if row["selected"]:
            report.append(
                f"| {row['dataset']} | {row['shaper']} | "
                f"{row['frequency_hz']:.1f} | "
                f"{100*row['predicted_residual_fraction']:.2f} | "
                f"{row['smoothing']:.3f} | "
                f"{row['suggested_max_accel_mm_s2']:.0f} |")
    report += [
        "", "这些是对当前原始频谱的算法拟合。共同强响应的来源尚需"
        "静止基线核查，最终参数用相同运动条件的打印对照确认。",
        "表中加速度来自整形器平滑约束，不代表电机、传动或整机允许加速度。",
        "", "## 复现", "",
        "uv run scripts/analyze_resonance.py --kalico "
        "D:/DJTU/h_tem3dprinter/kalico", "",
        "输出包括各次PSD、六次时频图、三通道平均PSD、"
        "逐次与合并拟合候选表、算法日志和校验元数据。",
        "PNG供预览，PDF和SVG保留曲线矢量；时频图颜色矩阵为栅格。",
    ]
    (out / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    for run in [r for runs in groups.values() for r in runs]:
        if digest(run["path"]) != run["metrics"]["sha256"]:
            raise RuntimeError(f"Raw input changed: {run['path']}")
    print(f"Completed: {out.resolve()}", flush=True)


if __name__ == "__main__":
    main()
