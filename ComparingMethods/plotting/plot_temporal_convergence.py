import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from benchmark_data import METHODS, SameNumber, FindBenchmarkRecords
from benchmark_summary import QUANTITIES, SummarizeCombination, CalculateObservedOrder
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
PROBLEM =  "HO_Ground" #"HO_Excited_n2" #"PlaneWave_Free" #"HO_Ground" #"Gaussian_Harmonic" 
FIXED_N = 32000
QUANTITY = "Norm drift" #"Phase-aligned L2 error" #"L2 error" #Get this from QUANTITIES in benchmark_summary.py
STATISTIC = "maximum" #Either "maximum" or "final"

#Big runs use seconds. Multiply by 1e18 to display attoseconds.
DT_SCALE = 1e18
DT_LABEL = "Time step dt (as)"

#Reference line in the upper graph
SHOW_SECOND_ORDER = True
REFERENCE_METHOD = "SSF"
REFERENCE_FACTOR = 0.5


def Main():
    if QUANTITY not in QUANTITIES or STATISTIC not in ("maximum", "final"):
        raise ValueError("Choose a listed QUANTITY and maximum or final.")

    if not np.isfinite(DT_SCALE) or DT_SCALE <= 0:
        raise ValueError("DT_SCALE must be finite and positive.")
    
    if SHOW_SECOND_ORDER:
        if REFERENCE_METHOD not in METHODS:
            raise ValueError("REFERENCE_METHOD must be CN or SSF.")
        if not np.isfinite(REFERENCE_FACTOR) or REFERENCE_FACTOR <= 0:
            raise ValueError("REFERENCE_FACTOR must be finite and positive.")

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

    plot_scale = DT_SCALE

    data["order_start"] = np.nan
    data["order_midpoint"] = np.nan
    data["observed_order"] = np.nan

    figure, (ax, order_ax) = plt.subplots(2, 1, figsize = (8, 7), sharex = True, gridspec_kw = {"height_ratios": [3, 1.5]})
    plotted = False
    reference = None

    for index, (_, run_data) in enumerate(data.groupby("run_path", sort = False)):
        run_name = run_data["run"].iloc[0]

        for method in METHODS:
            curve = run_data[run_data["method"] == method].sort_values("dt")

            values = curve["dt"].to_numpy(dtype = float)
            spacing = values

            x = values * plot_scale
            y = curve[STATISTIC].to_numpy(dtype = float)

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

    order_ax.set_xlabel(DT_LABEL)

    ylabel = f"{STATISTIC.capitalize()} {QUANTITY.lower()}"
    if QUANTITY == "Global phase error":
        ylabel += " (rad)"

    ax.set_ylabel(ylabel)
    ax.set_title(f"{PROBLEM} — N = {FIXED_N}")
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
        "fixed_N": FIXED_N,
        "quantity": QUANTITY,
        "statistic": STATISTIC,
        "dt_scale": DT_SCALE,
        "dt_label": DT_LABEL,
        "configurations": [json.loads(value) for value in sorted(configurations)],
        "order_coordinate": "dt (seconds)",
        "order_spacing": "dt",
        "order_definition": "log(error_end/error_start) / log(spacing_end/spacing_start)",
        "second_order_reference": reference,
    }

    SaveFigure(figure, data, settings, "temporal_convergence")

    plt.show()


if __name__ == "__main__":
    Main()