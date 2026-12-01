import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from benchmark_data import METHODS, SameNumber, FindBenchmarkRecords
from benchmark_summary import ReadTimeSeries
from plot_style import COLORS, METHOD_NAMES, LINE_STYLES, MARKERS, SaveFigure


"""
Plot energy drift against time at FIXED_N and FIXED_DT. Each solver uses its own recorded initial energy.
"""


#Specify paths to your runs here.
INPUTS = [
    r"D:\Work\Save folder testing\2nd Big run",
    r"D:\Work\Save folder testing\3rd Big run"
]

#Specify your configuration here.
PROBLEM = "Gaussian_Harmonic"
FIXED_N = 32000
FIXED_DT = 1e-17

QUANTITY = "Relative energy drift" #"Energy drift" for absolute drift.
ENERGY_UNIT = "J" #Label for absolute drift. The data use the benchmark's unit so it's actually arbitrary.

LOG_Y = True
PLOT_EVERY = 1

TIME_SCALE = 1e15
TIME_LABEL = "Time (fs)"


def Main():
    if QUANTITY not in ("Energy drift", "Relative energy drift"):
        raise ValueError("Choose Energy drift or Relative energy drift.")
    if type(FIXED_N) is not int or FIXED_N < 3:
        raise ValueError("FIXED_N must be an integer of at least 3.")
    if not np.isfinite(FIXED_DT) or FIXED_DT <= 0:
        raise ValueError("FIXED_DT must be finite and positive.")
    if not np.isfinite(TIME_SCALE) or TIME_SCALE <= 0:
        raise ValueError("TIME_SCALE must be finite and positive.")
    records = FindBenchmarkRecords(INPUTS)

    selected = [record for record in records if record["problem"] in (PROBLEM, None) and record["N"] == FIXED_N and SameNumber(record["dt"], FIXED_DT)]
    if not selected:
        raise ValueError(f"No results for {PROBLEM}, N = {FIXED_N}, dt = {FIXED_DT:g}.")

    configurations = set()
    for record in selected:
        if record["config"]:
            config = dict(record["config"])
            for field in ("N", "dt", "solver"):
                config.pop(field, None)
            if config.get("boundary_condition") is None:
                config["boundary_condition"] = "Periodic"
            configurations.add(json.dumps(config, sort_keys = True))

    if len(configurations) > 1:
        raise ValueError("Selected runs use different physical configurations or T_final.")

    traces = []
    for index, record in enumerate(selected, start = 1):
        print(f"Reading {index}/{len(selected)}: {record['run']}")

        trace = ReadTimeSeries(record, QUANTITY, plot_every = PLOT_EVERY)
        trace["run"] = record["run"]
        trace["problem"] = PROBLEM
        trace["N"] = record["N"]
        trace["dt"] = record["dt"]
        trace["source_csv"] = str(record["path"])
        traces.append(trace)

    final_time = traces[0]["time"].iloc[-1]

    if not all(SameNumber(trace["time"].iloc[-1], final_time) for trace in traces):
        raise ValueError("Selected CSVs end at different times.")

    figure, ax = plt.subplots(figsize = (8, 5))
    plotted = False

    for index, trace in enumerate(traces):
        run_name = trace["run"].iloc[0]
        x = trace["time"].to_numpy() * TIME_SCALE

        for method in METHODS:
            y = trace[method].to_numpy()

            if QUANTITY == "Relative energy drift" and np.isnan(y).all():
                print(f"{run_name}, {method}: relative drift is undefined because E(0) is zero. Use QUANTITY = 'Energy drift'.")
                continue

            valid = np.isfinite(y)

            if LOG_Y:
                valid &= y > 0

            if not valid.any():
                print(f"{run_name}, {method}: no values available for this axis scale. Use LOG_Y = False to display zero drift.")
                continue

            ax.plot(
                x,
                np.where(valid, y, np.nan),
                color = COLORS[method],
                linestyle = LINE_STYLES[index % len(LINE_STYLES)],
                marker = MARKERS[index % len(MARKERS)],
                markevery = max(1, len(trace) // 12),
                markersize = 3,
                label = f"{index + 1}. {run_name} — {METHOD_NAMES[method]}"
            )

            plotted = True

    if not plotted:
        plt.close(figure)
        raise ValueError("No energy-drift values can be shown with these settings. Use absolute drift when E(0) is zero, or LOG_Y = False for zero drift.")

    if LOG_Y:
        ax.set_yscale("log")

    ax.set_xlabel(TIME_LABEL)

    if QUANTITY == "Relative energy drift":
        ax.set_ylabel("Relative energy drift")
    else:
        ax.set_ylabel(f"Absolute energy drift ({ENERGY_UNIT})")

    ax.set_title(f"{PROBLEM} — N = {FIXED_N}, dt = {FIXED_DT:g}")
    ax.grid(True, which = "both", alpha = 0.25)
    ax.legend(fontsize = 8)

    data = pd.concat(traces, ignore_index = True)

    settings = {
        "inputs": [str(item) for item in INPUTS],
        "problem": PROBLEM,
        "fixed_N": FIXED_N,
        "fixed_dt": FIXED_DT,
        "quantity": QUANTITY,
        "energy_unit": ENERGY_UNIT if QUANTITY == "Energy drift" else None,
        "log_y": LOG_Y,
        "plot_every": PLOT_EVERY,
        "time_scale": TIME_SCALE,
        "time_label": TIME_LABEL,
        "configurations": [
            json.loads(value) for value in sorted(configurations)
        ]
    }

    SaveFigure(figure, data, settings, "energy_drift")

    plt.show()


if __name__ == "__main__":
    Main()