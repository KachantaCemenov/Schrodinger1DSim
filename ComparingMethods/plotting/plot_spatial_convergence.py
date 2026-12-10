import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from benchmark_data import METHODS, SameNumber, FindBenchmarkRecords
from benchmark_summary import QUANTITIES, SummarizeCombination, CalculateObservedOrder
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
PROBLEM = "Gaussian_Harmonic"  #"HO_Ground" #"HO_Excited_n2" #"PlaneWave_Free" #"Gaussian_Harmonic" 
FIXED_DT = 2e-19
QUANTITY = "Norm drift" #"L2 error"
STATISTIC = "maximum" #Either "maximum" or "final"

#Reference line in the upper graph
SHOW_SECOND_ORDER = True
REFERENCE_METHOD = "CN"
REFERENCE_FACTOR = 0.5

#Only used when standalone CSVs have no run.json.
STANDALONE_BOUNDARY = "Periodic" #Or "Dirichlet"


def Main():
    if QUANTITY not in QUANTITIES or STATISTIC not in ("maximum", "final"):
        raise ValueError("Choose a listed QUANTITY and maximum or final.")

    if not np.isfinite(FIXED_DT) or FIXED_DT <= 0:
        raise ValueError("FIXED_DT must be finite and positive.")

    if SHOW_SECOND_ORDER:
        if REFERENCE_METHOD not in METHODS:
            raise ValueError("REFERENCE_METHOD must be CN or SSF.")
        if not np.isfinite(REFERENCE_FACTOR) or REFERENCE_FACTOR <= 0:
            raise ValueError("REFERENCE_FACTOR must be finite and positive.")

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

    boundary = STANDALONE_BOUNDARY

    if configurations:
        boundary = json.loads(next(iter(configurations)))["boundary_condition"]
    else:
        print(f"No saved boundary condition: using {boundary}.")
    if boundary not in ("Periodic", "Dirichlet"):
        raise ValueError("Boundary condition must be Periodic or Dirichlet.")
    #Periodic spacing is proportional to 1/N.
    #Dirichlet spacing is proportional to 1/(N - 1).
    grid_offset = 0 if boundary == "Periodic" else 1
    plot_scale = 1.0

    data["order_start"] = np.nan
    data["order_midpoint"] = np.nan
    data["observed_order"] = np.nan

    figure, (ax, order_ax) = plt.subplots(2, 1, figsize = (8, 7), sharex = True, gridspec_kw = {"height_ratios": [3, 1.5]})
    plotted = False
    reference = None

    for index, (_, run_data) in enumerate(data.groupby("run_path", sort = False)):
        run_name = run_data["run"].iloc[0]

        for method in METHODS:
            curve = run_data[
                run_data["method"] == method
            ].sort_values("N")

            values = curve["N"].to_numpy(dtype = float)
            spacing = 1.0 / (values - grid_offset)

            x = values * plot_scale
            y = curve[STATISTIC].to_numpy(dtype = float)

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

            #Dealing with convergence calculations
            midpoints, orders = CalculateObservedOrder(values, y, spacing)

            order_ax.plot(midpoints * plot_scale, orders,
                color = COLORS[method],
                linestyle = LINE_STYLES[index % len(LINE_STYLES)],
                marker = MARKERS[index % len(MARKERS)]
            )

            #Each saved order belongs to the interval ending at this row.
            data.loc[curve.index[1:], "order_start"] = values[:-1]
            data.loc[curve.index[1:], "order_midpoint"] = midpoints
            data.loc[curve.index[1:], "observed_order"] = orders

            if (SHOW_SECOND_ORDER and reference is None and method == REFERENCE_METHOD and valid.sum() >= 2):

                anchor = np.flatnonzero(valid)[0]
                anchor_error = float(y[anchor]) * REFERENCE_FACTOR

                #Both plots use error proportional to spacing squared.
                guide = anchor_error * (spacing / spacing[anchor]) ** 2

                ax.plot(
                    x,
                    guide,
                    color = "black",
                    linestyle = "--",
                    linewidth = 1.5,
                    label = "Second-order reference"
                )

                reference = {
                    "run": run_name,
                    "run_path": str(run_data["run_path"].iloc[0]),
                    "method": method,
                    "anchor_coordinate": float(values[anchor]),
                    "anchor_spacing": float(spacing[anchor]),
                    "anchor_error": anchor_error,
                    "factor": REFERENCE_FACTOR,
                    "spacing_power": 2
                }

    if not plotted:
        plt.close(figure)
        raise ValueError("No positive, available values for a log-log plot.")

    ax.set_xscale("log")
    ax.set_yscale("log")

    #Show the actual grid sizes on the logarithmic axis.
    N_values = sorted(data["N"].unique())

    order_ax.set_xticks(N_values)
    order_ax.set_xticklabels([str(N) for N in N_values])

    order_ax.set_xlabel("N (grid points)")

    ylabel = f"{STATISTIC.capitalize()} {QUANTITY.lower()}"
    if QUANTITY == "Global phase error":
        ylabel += " (rad)"

    ax.set_ylabel(ylabel)
    ax.set_title(f"{PROBLEM} — dt = {FIXED_DT:g}")
    ax.grid(True, which = "both", alpha = 0.25)
    ax.legend(fontsize = 8)

    order_ax.set_ylabel("Local observed order p")
    order_ax.set_yscale("linear")
    order_ax.axhline(2, color = "black", linestyle = "--", linewidth = 1.2, label = "Second order: p = 2")
    order_ax.axhline(0, color = "gray", linestyle = ":", linewidth = 0.8)
    order_ax.grid(True, which = "both", alpha = 0.25)
    order_ax.legend(fontsize = 8)

    if not np.isfinite(data["observed_order"]).any():
        order_ax.text(0.5, 0.5, "No valid neighboring pairs", transform = order_ax.transAxes, ha = "center")
    if SHOW_SECOND_ORDER and reference is None:
        print(f"No reference line: {REFERENCE_METHOD} needs two positive values.")

    settings = {
        "inputs": [str(item) for item in INPUTS],
        "problem": PROBLEM,
        "fixed_dt": FIXED_DT,
        "quantity": QUANTITY,
        "statistic": STATISTIC,
        "configurations": [json.loads(value) for value in sorted(configurations)],
        "order_coordinate": "N",
        "order_spacing": "1/N" if boundary == "Periodic" else "1/(N - 1)",
        "boundary_condition": boundary,
        "order_definition": "log(error_end/error_start) / log(spacing_end/spacing_start)",
        "second_order_reference": reference,
    }

    SaveFigure(figure, data, settings, "spatial_convergence")

    plt.show()


if __name__ == "__main__":
    Main()