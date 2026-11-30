import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from benchmark_data import METHODS, SameNumber, FindBenchmarkRecords
from benchmark_summary import ReadTimeSeries
from plot_style import COLORS, METHOD_NAMES, SaveFigure


"""
This script draw raw and phase-aligned L2 errors against time
"""


#Specify paths to your runs here.
INPUTS = [
    r"D:\Work\Save folder testing\2nd Big run",
    r"D:\Work\Save folder testing\3rd Big run"
]

#Specify your configuration here.
PROBLEM = "HO_Excited_n2"
FIXED_N = 32000
FIXED_DT = 1e-17


LOG_Y = True
PLOT_EVERY = 1       #1 keeps all rows. 10 keeps every tenth row

TIME_SCALE = 1e15
TIME_LABEL = "Time (fs)"

#Quantity name: (legend text, line style)
ERRORS = {
    "L2 error": ("Raw L2", "-"),
    "Phase-aligned L2 error": ("Phase-aligned L2", "--")
}


def Main():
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
            if config.get("boundary_condition") is None:  #some old runs I've been running doesn't have this field
                config["boundary_condition"] = "Periodic"

            configurations.add(json.dumps(config, sort_keys = True))

    if len(configurations) > 1:
        raise ValueError("Selected runs use different physical configurations or T_final.")

    groups = []
    all_traces = []
    for index, record in enumerate(selected, start = 1):
        print(f"Reading {index}/{len(selected)}: {record['run']}")

        curves = {}

        for quantity in ERRORS:
            #Read each diagnostic with shared time-series reader.
            trace = ReadTimeSeries(record, quantity, plot_every = PLOT_EVERY)

            trace["run"] = record["run"]
            trace["problem"] = PROBLEM
            trace["N"] = record["N"]
            trace["dt"] = record["dt"]
            trace["quantity"] = quantity
            trace["source_csv"] = str(record["path"])

            curves[quantity] = trace
            all_traces.append(trace)

        groups.append((record, curves))

    final_time = all_traces[0]["time"].iloc[-1]

    if not all(SameNumber(trace["time"].iloc[-1], final_time)for trace in all_traces):
        raise ValueError("Selected CSVs end at different times.")

    figure, axes = plt.subplots(len(groups), 1, figsize = (9, 3.5 * len(groups)), sharex = True, sharey = True, squeeze = False)

    plotted = False

    for index, (record, curves) in enumerate(groups):
        ax = axes[index, 0]
        panel_plotted = False

        for method in METHODS:
            for quantity, (label, style) in ERRORS.items():
                trace = curves[quantity]

                x = trace["time"].to_numpy() * TIME_SCALE
                y = trace[method].to_numpy()

                valid = np.isfinite(y)

                if LOG_Y:
                    valid &= y > 0

                if not valid.any():
                    print(f"{record['run']}, {method}, {label}: no values available for this axis scale.")
                    continue

                ax.plot(
                    x,
                    np.where(valid, y, np.nan),
                    color = COLORS[method],
                    linestyle = style,
                    linewidth = 1.3,
                    label = f"{METHOD_NAMES[method]} — {label}"
                )

                panel_plotted = True
                plotted = True

        if LOG_Y:
            ax.set_yscale("log")

        ax.set_title(f"{index + 1}. {record['run']}")
        ax.set_ylabel("L2 error")
        ax.grid(True, which = "both", alpha = 0.25)

        if panel_plotted:
            ax.legend(fontsize = 8, ncol = 2)

        else:
            ax.text(0.5, 0.5, "No values available for this axis scale.", ha = "center", va = "center", transform = ax.transAxes)

    if not plotted:
        plt.close(figure)
        raise ValueError("No raw or phase-aligned L2 values available for this axis scale.")

    axes[-1, 0].set_xlabel(TIME_LABEL)

    figure.suptitle(f"{PROBLEM} — N = {FIXED_N}, dt = {FIXED_DT:g}")

    data = pd.concat(all_traces, ignore_index = True)

    settings = {
        "inputs": [str(item) for item in INPUTS],
        "problem": PROBLEM,
        "fixed_N": FIXED_N,
        "fixed_dt": FIXED_DT,
        "quantities": list(ERRORS),
        "log_y": LOG_Y,
        "plot_every": PLOT_EVERY,
        "time_scale": TIME_SCALE,
        "time_label": TIME_LABEL,
        "configurations": [
            json.loads(value) for value in sorted(configurations)
        ]
    }

    SaveFigure(figure, data, settings, "phase_comparison")

    plt.show()


if __name__ == "__main__":
    Main()