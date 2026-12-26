#!/usr/bin/env python3
"""Render a completed QMX transmit sweep terminal capture as a PNG."""

import argparse
import math
import re
from collections import Counter
from pathlib import Path
from statistics import linear_regression


NUMBER = r"[+-]?\d+(?:\.\d+)?"


def parse_capture(capture):
    if "\x1b" in capture:
        raise ValueError("Use a rendered plain-text capture with terminal spacing preserved.")
    lines = capture.rstrip().splitlines()
    footer = re.fullmatch(
        r"Ctrl-Q:\s*Quit.*\bBAND:\s*(\d+m)\s*", lines[-1].strip() if lines else ""
    )
    if not footer or "Band down" not in footer[0] or "Band up" not in footer[0]:
        raise ValueError("Expected a completed LPF or SWR sweep with a band footer.")
    is_swr = bool(re.search(r"\bT\s+Tune\b", footer[0]))
    plot = lines[:-2]

    ticks = list(re.finditer(NUMBER, lines[-2]))
    y_labels = []
    for row, line in enumerate(plot):
        match = re.match(rf"\s*({NUMBER})([+|])", line)
        if match:
            y_labels.append((row, float(match[1])))
    if len(ticks) < 2 or len(y_labels) < 2:
        raise ValueError("The frequency and response axes must both be visible.")
    frequencies = [float(tick[0]) for tick in ticks]
    tick_rows, tick_values = zip(*y_labels)
    if any(a >= b for a, b in zip(frequencies, frequencies[1:])) or any(
        a <= b for a, b in zip(tick_values, tick_values[1:])
    ):
        raise ValueError("Expected increasing frequency labels and decreasing response labels.")

    scale, offset = linear_regression([tick.end() - 1 for tick in ticks], frequencies)
    points = sorted(
        (column, row)
        for row, line in enumerate(plot)
        if row >= tick_rows[0]
        for column, char in enumerate(line)
        if char == "*"
    )
    if len({column for column, _ in points}) < 2:
        raise ValueError("The capture contains no completed trace.")

    marker_columns = Counter(
        column
        for line in plot
        for column, char in enumerate(line)
        if char == "|" and column > 3
    )
    marker = None
    if marker_columns:
        column, count = marker_columns.most_common(1)[0]
        if count >= 2 and points[0][0] <= column <= points[-1][0]:
            marker = column * scale + offset
    pa = re.search(r"(\d{1,3})%\s*$", plot[tick_rows[0]]) if is_swr else None

    # The trace can extend below the last labeled response gridline.
    bottom = max(row for _, row in points)
    if tick_rows[-1] < bottom:
        step = (tick_values[-1] - tick_values[-2]) / (tick_rows[-1] - tick_rows[-2])
        tick_values += (tick_values[-1] + step * (bottom - tick_rows[-1]),)
        tick_rows += (bottom,)
    return (
        footer[1], is_swr, pa[1] if pa else None, marker,
        [column * scale + offset for column, _ in points],
        [row for _, row in points], tick_rows, tick_values,
    )


def render(capture, output, reference_mhz):
    band, is_swr, pa, marker, frequencies, rows, tick_rows, tick_values = parse_capture(capture)
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    values = np.interp(rows, tick_rows, tick_values)
    sweep = "SWR" if is_swr else "transmit low-pass filter"
    subtitle = "Built-in power bridge measurement into a 50 Ω dummy load"
    if pa:
        subtitle += f" · {pa}% PA voltage"
    fig, ax = plt.subplots(figsize=(10.4, 5.6), facecolor="white")
    fig.subplots_adjust(left=0.10, right=0.96, bottom=0.18, top=0.81)
    fig.text(0.10, 0.93, f"QMX / QMX+ {band[:-1]} m {sweep} sweep",
             fontsize=20, fontweight="bold", color="#142538")
    fig.text(0.10, 0.87, subtitle, fontsize=11, color="#42546a")
    ax.set_facecolor("#f8fbfd")
    ax.grid(color="#dce5ed", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.axhline(1 if is_swr else 0, color="#8d9fb2", linewidth=1)
    if reference_mhz is not None:
        if not min(frequencies) <= reference_mhz <= max(frequencies):
            raise ValueError("The reference frequency must be within the captured trace.")
        marker = reference_mhz
        marker_label = f"{marker:g} MHz reference"
    else:
        marker_label = "Band reference (approx.)"
    if marker is not None:
        ax.axvline(marker, color="#bd6a1b", linewidth=1.3, linestyle="--",
                   label=marker_label)
    ax.plot(frequencies, values, color="#086f8d", linewidth=1.6,
            marker="o", markersize=3, label="Reconstructed terminal trace")
    ax.set(xlabel="Frequency (MHz)", ylabel="SWR (ratio)" if is_swr else "Relative output (dB)")
    ax.set_ylim(min(tick_values) if is_swr else min(tick_values) - 1,
                max(tick_values) + (0.05 if is_swr else 1))
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#dce5ed")
    fig.text(0.10, 0.055, "Values are approximate and reconstructed from the terminal grid.",
             fontsize=9.5, color="#42546a")
    fig.savefig(output, format="png", dpi=180, facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path, help="Completed plain-text terminal screen")
    parser.add_argument("output", type=Path, help="Destination PNG")
    parser.add_argument("--reference-mhz", type=float, help="Exact band reference frequency")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".png":
        parser.error("output must have a .png extension")
    if args.capture.resolve() == args.output.resolve():
        parser.error("capture and output must be different files")
    if args.reference_mhz is not None and not math.isfinite(args.reference_mhz):
        parser.error("reference frequency must be finite")
    try:
        render(args.capture.read_text(encoding="utf-8"), args.output, args.reference_mhz)
    except ModuleNotFoundError as exc:
        parser.exit(1, f"plot-sweep: matplotlib and its dependencies are required ({exc}).\n")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"plot-sweep: {exc}\n")


if __name__ == "__main__":
    main()
