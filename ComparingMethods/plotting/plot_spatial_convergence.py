import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from benchmark_data import METHODS, SameNumber, FindBenchmarkRecords
from benchmark_summary import QUANTITIES, SummarizeCombination
from plot_style import COLORS, METHOD_NAMES, LINE_STYLES, MARKERS, SaveFigure


"""
This script graphs QUANTITY at FIXED_DT for all N, using runs from INPUTS.
"""


#Specify your paths here.
INPUTS = [
    r"D:\Work\Save folder testing\2nd Big run",
    r"D:\Work\Save folder testing\3rd Big run"
]

#Specify your configuration here.
PROBLEM = "Gaussian_Harmonic"
FIXED_DT = 2e-19
QUANTITY = "L2 error"
STATISTIC = "maximum" #Either "maximum" or "final"


def Main():
    if QUANTITY not in QUANTITIES or STATISTIC not in ("maximum", "final"):
        raise ValueError("Choose a listed QUANTITY and maximum or final.")

    if not np.isfinite(FIXED_DT) or FIXED_DT <= 0:
        raise ValueError("FIXED_DT must be finite and positive.")

    records = FindBenchmarkRecords(INPUTS)

    selected = [record for record in records if record["problem"] in (PROBLEM, None) and SameNumber(record["dt"], FIXED_DT)]

    if not selected:
        raise ValueError(f"No results for {PROBLEM}, dt = {FIXED_DT:g}.")

    configurations = set()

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
        raise ValueError(
            "Selected runs use different physical configurations or T_final."
        )

    rows = []

    for index, record in enumerate(selected, start = 1):
        print(f"Reading {index}/{len(selected)}: {record['run']}, N = {record['N']}")

        rows.extend(SummarizeCombination(record, QUANTITY))

    data = pd.DataFrame(rows)

    if not all(SameNumber(time, data["final_time"].iloc[0]) for time in data["final_time"]):
        raise ValueError("Selected CSVs end at different times.")

    if data.duplicated(["run_path", "method", "N"]).any():
        raise ValueError("Repeated N within one run. Keep standalone repeats in separate runs.")

    figure, ax = plt.subplots(figsize = (8, 5))
    plotted = False

    for index, (_, run_data) in enumerate(data.groupby("run_path", sort = False)):
        run_name = run_data["run"].iloc[0]

        for method in METHODS:
            curve = run_data[
                run_data["method"] == method
            ].sort_values("N")

            x = curve["N"].to_numpy()
            y = curve[STATISTIC].to_numpy()

            valid = np.isfinite(y) & (y > 0)

            if not valid.all():
                print(f"{run_name}, {method}: omitting {(~valid).sum()} unavailable or zero values.")

            if not valid.any():
                continue

            if valid.sum() < 2:
                print(f"{run_name}, {method}: only one point; this cannot show a convergence trend.")

            #Leave gaps where an error is unavailable or zero.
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

    #Show the actual grid sizes on the logarithmic axis.
    N_values = sorted(data["N"].unique())

    ax.set_xticks(N_values)
    ax.set_xticklabels([str(N) for N in N_values])

    ax.set_xlabel("N (grid points)")

    ylabel = f"{STATISTIC.capitalize()} {QUANTITY.lower()}"
    if QUANTITY == "Global phase error":
        ylabel += " (rad)"

    ax.set_ylabel(ylabel)
    ax.set_title(f"{PROBLEM} — dt = {FIXED_DT:g}")
    ax.grid(True, which = "both", alpha = 0.25)
    ax.legend(fontsize = 8)

    settings = {
        "inputs": [str(item) for item in INPUTS],
        "problem": PROBLEM,
        "fixed_dt": FIXED_DT,
        "quantity": QUANTITY,
        "statistic": STATISTIC,
        "configurations": [
            json.loads(value) for value in sorted(configurations)
        ]
    }

    SaveFigure(figure, data, settings, "spatial_convergence")

    plt.show()


if __name__ == "__main__":
    Main()