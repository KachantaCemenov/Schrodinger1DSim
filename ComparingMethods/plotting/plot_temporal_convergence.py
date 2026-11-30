import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from benchmark_data import METHODS, SameNumber, FindBenchmarkRecords
from benchmark_summary import QUANTITIES, SummarizeCombination
from plot_style import COLORS, METHOD_NAMES, LINE_STYLES, MARKERS, SaveFigure

"""
This script graph QUANTITY at FIXED_N at all dt, using runs from INPUTS
"""


#Specify your paths here
INPUTS = [
    r"D:\Work\Save folder testing\2nd Big run",
    r"D:\Work\Save folder testing\3rd Big run"
]

#Specify your configuration here
PROBLEM = "Gaussian_Harmonic"
FIXED_N = 32000
QUANTITY = "Phase-aligned L2 error" #Get this from QUANTITIES below
STATISTIC = "maximum" #Either "maximum" or "final"

#Big runs use seconds. Multiply by 1e18 to display attoseconds.
DT_SCALE = 1e18
DT_LABEL = "Time step dt (as)"



def Main():
    if QUANTITY not in QUANTITIES or STATISTIC not in ("maximum", "final"):
        raise ValueError("Choose a listed QUANTITY and maximum or final.")

    if not np.isfinite(DT_SCALE) or DT_SCALE <= 0:
        raise ValueError("DT_SCALE must be finite and positive.")

    records = FindBenchmarkRecords(INPUTS)

    selected = [record for record in records if record["problem"] in (PROBLEM, None) and record["N"] == FIXED_N]

    if not selected:
        raise ValueError(f"No results for {PROBLEM}, N = {FIXED_N}.")

    configurations = set() #make problem unique

    for record in selected:
        if record["config"]:
            config = dict(record["config"])

            for field in ("N", "dt", "solver"):
                config.pop(field, None)

            if config.get("boundary_condition") is None:
                config["boundary_condition"] = "Periodic"

            configurations.add(json.dumps(config, sort_keys = True))

        record["problem"] = PROBLEM

    if len(configurations) > 1:
        raise ValueError("Selected runs use different physical configurations or T_final.")

    rows = []

    for index, record in enumerate(selected, start = 1):
        print(f"Reading {index}/{len(selected)}: {record['run']}, dt = {record['dt']:g}")

        rows.extend(SummarizeCombination(record, QUANTITY))

    data = pd.DataFrame(rows)

    if not all(SameNumber(time, data["final_time"].iloc[0]) for time in data["final_time"]):
        raise ValueError("Selected CSVs end at different times.")

    if data.duplicated(["run_path", "method", "dt"]).any():
        raise ValueError("Repeated dt within one run. Keep standalone repeats in separate runs.")

    figure, ax = plt.subplots(figsize = (8, 5))
    plotted = False

    for index, (_, run_data) in enumerate(data.groupby("run_path", sort = False)):
        run_name = run_data["run"].iloc[0]

        for method in METHODS:
            curve = run_data[run_data["method"] == method].sort_values("dt")

            x = curve["dt"].to_numpy() * DT_SCALE
            y = curve[STATISTIC].to_numpy()

            valid = np.isfinite(y) & (y > 0)

            if not valid.all():
                print(f"{run_name}, {method}: omitting {(~valid).sum()} unavailable or zero values.")

            if not valid.any():
                continue

            #NaN leaves a gap instead of joining across missing data.
            ax.plot(
                x,
                np.where(valid, y, np.nan),
                color = COLORS[method],
                linestyle = LINE_STYLES[index % len(LINE_STYLES)],
                marker = MARKERS[index % len(MARKERS)],
                label = f"{index + 1}. {run_name} — {METHOD_NAMES[method]}"
            )

            plotted = True

    if not plotted:
        plt.close(figure)
        raise ValueError("No positive, available values for a log-log plot.")

    ax.set_xscale("log")
    ax.set_yscale("log")

    ax.set_xlabel(DT_LABEL)

    ylabel = f"{STATISTIC.capitalize()} {QUANTITY.lower()}"
    if QUANTITY == "Global phase error":
        ylabel += " (rad)"

    ax.set_ylabel(ylabel)
    ax.set_title(f"{PROBLEM} — N = {FIXED_N}")
    ax.grid(True, which = "both", alpha = 0.25)
    ax.legend(fontsize = 8)

    settings = {
        "inputs": [str(item) for item in INPUTS],
        "problem": PROBLEM,
        "fixed_N": FIXED_N,
        "quantity": QUANTITY,
        "statistic": STATISTIC,
        "dt_scale": DT_SCALE,
        "dt_label": DT_LABEL,
        "configurations": [json.loads(value) for value in sorted(configurations)]
    }

    SaveFigure(figure, data, settings, "temporal_convergence")

    plt.show()


if __name__ == "__main__":
    Main()