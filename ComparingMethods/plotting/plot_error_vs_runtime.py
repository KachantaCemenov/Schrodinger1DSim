import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from benchmark_data import METHODS, SameNumber, FindBenchmarkRecords, ReadRuntime
from benchmark_summary import QUANTITIES, SummarizeCombination
from plot_style import COLORS, METHOD_NAMES, LINE_STYLES, MARKERS, SaveFigure


"""
Plot error against total propagation runtime then try to draw the pareto-like frontier in the graph.
"""


INPUTS = [
    r"D:\Work\Save folder testing\2nd Big run",
    r"D:\Work\Save folder testing\3rd Big run"
]

PROBLEM =  "PlaneWave_Free" #"HO_Excited_n2" #"PlaneWave_Free" #"HO_Ground" #"Gaussian_Harmonic" 
QUANTITY = "L2 error"
STATISTIC = "maximum" #Either "maximum" or "final".

#None includes every available value. Both can be None.
FIXED_N = None
FIXED_DT = None


def FindParetoFrontier(data):
    indices = []
    best_error = np.inf

    #At equal runtime, only the smallest error can qualify. Keep identical points
    for runtime, points in data.groupby("runtime_seconds", sort = True):
        error = points["error"].min()

        if error < best_error:
            indices.extend(points.index[points["error"] == error])
            best_error = error

    return data.loc[indices].sort_values(["runtime_seconds", "error"])


def Main():
    if QUANTITY not in QUANTITIES or STATISTIC not in ("maximum", "final"):
        raise ValueError("Choose a listed QUANTITY and maximum or final.")
    if FIXED_N is not None and (type(FIXED_N) is not int or FIXED_N < 3):
        raise ValueError("FIXED_N must be None or an integer of at least 3.")
    if FIXED_DT is not None and (not np.isfinite(FIXED_DT) or FIXED_DT <= 0):
        raise ValueError("FIXED_DT must be None or finite and positive.")

    records = FindBenchmarkRecords(INPUTS)
    run_paths = list(dict.fromkeys(record["run_path"] for record in records))

    selected = [record for record in records if record["problem"] in (PROBLEM, None) and (FIXED_N is None or record["N"] == FIXED_N) 
                                                                        and (FIXED_DT is None or SameNumber(record["dt"], FIXED_DT))]
    if not selected:
        raise ValueError(f"No matching results for {PROBLEM}.")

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

    rows = []
    skipped = []
    for index, record in enumerate(selected, start = 1):
        print(f"Reading {index}/{len(selected)}: {record['run']}, N = {record['N']}, dt = {record['dt']:g}")
        try:
            timing = ReadRuntime(record)
            summary = SummarizeCombination(record, QUANTITY)

            for row in summary:
                if not SameNumber(row["final_time"], timing["T_final"]):
                    raise ValueError("CSV and runtime file end at different times.")
                row["problem"] = PROBLEM
                row["runtime_seconds"] = timing[row["method"]]
                row["steps"] = timing["steps"]
                row["source_runtime"] = str(record["path"].with_name("runtime_data.txt"))

        except (OSError, ValueError) as error:
            print(f"Skipping {record['path']}: {error}")
            skipped.append({
                "source_csv": str(record["path"]),
                "reason": str(error)
            })
            continue

        rows.extend(summary)
    if not rows:
        raise ValueError("No valid error/runtime pairs were found.")

    data = pd.DataFrame(rows)
    data["error"] = data[STATISTIC]
    if data.duplicated(["run_path", "method", "N", "dt"]).any():
        raise ValueError("Repeated N/dt within one run. Select one result per combination.")

    if not all(SameNumber(time, data["final_time"].iloc[0]) for time in data["final_time"]):
        raise ValueError("Selected CSVs end at different times.")

    #An unavailable reference error must not become zero.
    data["available"] = np.isfinite(data["error"]) & (data["error"] >= 0)
    #Use settings with available data for both solvers in every run.
    setting_sets = []
    for run_path in run_paths:
        for method in METHODS:
            subset = data[(data["run_path"] == run_path) & (data["method"] == method) & data["available"]]
            setting_sets.append(set(zip(subset["N"], subset["dt"])))

    common_settings = set.intersection(*setting_sets)
    if not common_settings:
        raise ValueError("No common N/dt settings have available errors and runtimes for both solvers in every run.")

    data["included"] = data["available"] & np.array([(N, dt) in common_settings for N, dt in zip(data["N"], data["dt"])])
    data["pareto"] = False

    matched = data.loc[data["included"]]

    for _, run_data in matched.groupby("run_path", sort = False):
        frontier = FindParetoFrontier(run_data)
        data.loc[frontier.index, "pareto"] = True

    matched = data.loc[data["included"]].copy()

    print(f"Using {len(common_settings)} matched settings per run.")
    print(f"Excluded {len(data) - len(matched)} solver rows with unavailable or unmatched data.")

    #Zero errors cannot appear on a logarithmic axis
    error_scale = "linear" if (matched["error"] == 0).any() else "log"
    if error_scale == "linear":
        print("Zero error found: using a linear error axis.")

    figure, ax = plt.subplots(figsize = (8, 5))
    for index, (_, run_data) in enumerate(matched.groupby("run_path", sort = False)):
        run_name = run_data["run"].iloc[0]

        for method in METHODS:
            points = run_data[run_data["method"] == method]

            ax.scatter(
                points["runtime_seconds"],
                points["error"],
                color = COLORS[method],
                marker = MARKERS[index % len(MARKERS)],
                alpha = 0.65,
                label = f"{index + 1}. {run_name} — {METHOD_NAMES[method]}"
            )

        frontier = run_data.loc[run_data["pareto"]]
        frontier = frontier.sort_values(["runtime_seconds", "error"])

        #Identical frontier coordinates need only one line vertex.
        curve = frontier.drop_duplicates(["runtime_seconds", "error"])

        ax.plot(
            curve["runtime_seconds"],
            curve["error"],
            color = "black",
            linestyle = LINE_STYLES[index % len(LINE_STYLES)],
            linewidth = 1.2,
            marker = MARKERS[index % len(MARKERS)],
            markerfacecolor = "none",
            label = f"{index + 1}. {run_name} — frontier"
        )

    ax.set_xscale("log")
    ax.set_yscale(error_scale)
    ax.set_xlabel("Total propagation runtime (s)")

    ylabel = f"{STATISTIC.capitalize()} {QUANTITY.lower()}"
    if QUANTITY == "Global phase error":
        ylabel += " (rad)"
    ax.set_ylabel(ylabel)

    filters = []
    if FIXED_N is not None:
        filters.append(f"N = {FIXED_N}")
    if FIXED_DT is not None:
        filters.append(f"dt = {FIXED_DT:g}")

    selection = ", ".join(filters) if filters else "selected N/dt combinations"
    ax.set_title(f"{PROBLEM} — {selection}")
    ax.grid(True, which = "both", alpha = 0.25)
    ax.legend(fontsize = 8)

    settings = {
        "inputs": [str(item) for item in INPUTS],
        "problem": PROBLEM,
        "quantity": QUANTITY,
        "statistic": STATISTIC,
        "fixed_N": FIXED_N,
        "fixed_dt": FIXED_DT,
        "runtime_unit": "seconds",
        "error_axis_scale": error_scale,
        "matched_settings": [{"N": int(N), "dt": float(dt)} for N, dt in sorted(common_settings)],
        "frontier_scope": "Both solvers together, separately within each run",
        "frontier_definition": "No other included point has runtime <= this runtime and error <= this error, with at least one strict inequality.",
        "skipped": skipped,
        "configurations": [json.loads(value) for value in sorted(configurations)]
    }

    SaveFigure(figure, data, settings, "error_vs_runtime")
    plt.show()


if __name__ == "__main__":
    Main()