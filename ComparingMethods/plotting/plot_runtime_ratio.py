import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from benchmark_data import SameNumber, FindBenchmarkRecords, ReadRuntime
from plot_style import LINE_STYLES, MARKERS, SaveFigure


"""
Plot the median paired CN / SSF runtime ratio against N or dt. The ratio basically shows which one is faster
"""


INPUTS = [
    r"D:\Work\Save folder testing\2nd Big run",
    r"D:\Work\Save folder testing\3rd Big run"
]

PROBLEM = "Gaussian_Harmonic"

PLOT_MODE = "Vary N" #Either "Vary N" or "Vary dt".

#Used only in Vary N mode. None takes the median across matched dt values
FIXED_DT = None

#Used only in Vary dt mode
FIXED_N = 32000

#Convert seconds to attoseconds for the dt axis.
DT_SCALE = 1e18
DT_LABEL = "Time step dt (as)"


def Main():
    if PLOT_MODE == "Vary N":
        x_field = "N"
        if FIXED_DT is not None and (not np.isfinite(FIXED_DT) or FIXED_DT <= 0):
            raise ValueError("FIXED_DT must be None or finite and positive.")

    elif PLOT_MODE == "Vary dt":
        x_field = "dt"
        if type(FIXED_N) is not int or FIXED_N < 3:
            raise ValueError("FIXED_N must be an integer of at least 3.")
        if not np.isfinite(DT_SCALE) or DT_SCALE <= 0:
            raise ValueError("DT_SCALE must be finite and positive.")
    else:
        raise ValueError("PLOT_MODE must be Vary N or Vary dt.")

    records = FindBenchmarkRecords(INPUTS)

    run_paths = list(dict.fromkeys(record["run_path"] for record in records))

    selected = [record for record in records if record["problem"] in (PROBLEM, None)]

    if x_field == "N":
        selected = [record for record in selected if FIXED_DT is None or SameNumber(record["dt"], FIXED_DT)]
    else:
        selected = [record for record in selected if record["N"] == FIXED_N]

    if not selected:
        raise ValueError(f"No matching results for {PROBLEM} with the selected plot settings.")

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
    print(f"Reading timing files for {len(selected)} combinations.")
    for record in selected:
        try:
            timing = ReadRuntime(record)

            ratio = timing["CN"] / timing["SSF"]

            if not np.isfinite(ratio) or ratio <= 0:
                raise ValueError("The runtime ratio is not finite and positive.")

        except (OSError, ValueError) as error:
            print(f"Skipping {record['path']}: {error}")

            skipped.append({
                "source_csv": str(record["path"]),
                "reason": str(error)
            })

            continue

        rows.append({
            "run": record["run"],
            "run_path": record["run_path"],
            "problem": PROBLEM,
            "N": record["N"],
            "dt": record["dt"],
            "T_final": timing["T_final"],
            "steps": timing["steps"],
            "CN_seconds": timing["CN"],
            "SSF_seconds": timing["SSF"],
            "ratio": ratio,
            "source_csv": str(record["path"]),
            "source_runtime": str(
                record["path"].with_name("runtime_data.txt")
            )
        })

    if not rows:
        raise ValueError("No valid paired runtimes were found.")

    data = pd.DataFrame(rows)

    if data.duplicated(["run_path", "N", "dt"]).any():
        raise ValueError("Repeated N/dt within one run. Select only one timing per combination.")

    if not all(SameNumber(time, data["T_final"].iloc[0]) for time in data["T_final"]):
        raise ValueError("Selected runtime files use different final times.")

    #Match complete (N, dt) pairs across all selected runs.
    setting_sets = []
    for run_path in run_paths:
        run_data = data[data["run_path"] == run_path]

        setting_sets.append(set(zip(run_data["N"], run_data["dt"])))

    common_settings = set.intersection(*setting_sets)

    if not common_settings:
        raise ValueError("The selected runs have no common valid N/dt timings for this problem.")

    if x_field == "N":
        #Use the same dt set at every N.
        N_values = sorted({N for N, dt in common_settings})

        dt_sets = [{dt for n, dt in common_settings if n == N} for N in N_values]

        common_dt = set.intersection(*dt_sets)

        if not common_dt:
            raise ValueError("No dt is shared by every matched N. Set FIXED_DT to one available value.")
    else:
        #N was already fixed, so keep all dt values shared by the runs.
        common_dt = {dt for N, dt in common_settings}
    keep = [(N, dt) in common_settings and dt in common_dt for N, dt in zip(data["N"], data["dt"])]

    pairs = data.loc[keep].copy()

    N_values = sorted({int(N) for N in pairs["N"]})
    dt_values = sorted({float(dt) for dt in pairs["dt"]})

    print(f"Using {len(N_values)} N values and {len(dt_values)} dt values per run.")
    print(f"Excluded {len(data) - len(pairs)} valid timings without a matching setting.")

    #With a fixed parameter, each group contains one ratio.
    #With FIXED_DT = None in Vary N mode, take the median across dt.
    group_columns = ["run_path", "run", x_field]

    summary = pairs.groupby(group_columns, sort = False).agg(plot_ratio = ("ratio", "median"), pair_count = ("ratio", "count")).reset_index()
    output_data = pairs.merge(summary, on = group_columns, validate = "many_to_one")
    uses_median = bool((summary["pair_count"] > 1).any())
    figure, ax = plt.subplots(figsize = (8, 5))

    for index, (_, run_data) in enumerate(summary.groupby("run_path", sort = False)):
        curve = run_data.sort_values(x_field)
        run_name = curve["run"].iloc[0]
        x = curve[x_field].to_numpy()
        if x_field == "dt":
            x = x * DT_SCALE

        ax.plot(
            x,
            curve["plot_ratio"],
            linestyle = LINE_STYLES[index % len(LINE_STYLES)],
            marker = MARKERS[index % len(MARKERS)],
            label = f"{index + 1}. {run_name}"
        )

    ax.axhline(
        1.0,
        color = "gray",
        linestyle = ":",
        linewidth = 1,
        label = "Equal runtime"
    )
    ax.set_xscale("log")

    if x_field == "N":
        ax.set_xticks(N_values)
        ax.set_xticklabels([str(N) for N in N_values])
        ax.set_xlabel("N (grid points)")

        if len(dt_values) == 1:
            ax.set_title(f"{PROBLEM} — dt = {dt_values[0]:g}")
        else:
            ax.set_title(f"{PROBLEM} — median across {len(dt_values)} matched dt values")

    else:
        ax.set_xlabel(DT_LABEL)
        ax.set_title(f"{PROBLEM} — N = {FIXED_N}")

    if uses_median:
        ax.set_ylabel("Median paired runtime ratio (CN / SSF)")
        statistic = "Median of paired CN_seconds / SSF_seconds ratios"
    else:
        ax.set_ylabel("Paired runtime ratio (CN / SSF)")
        statistic = "Paired CN_seconds / SSF_seconds ratio"

    ax.grid(True, which = "both", alpha = 0.25)
    ax.legend(fontsize = 8)

    settings = {
        "inputs": [str(item) for item in INPUTS],
        "problem": PROBLEM,
        "plot_mode": PLOT_MODE,
        "x_field": x_field,
        "fixed_dt": FIXED_DT if x_field == "N" else None,
        "fixed_N": FIXED_N if x_field == "dt" else None,
        "N_values": N_values,
        "matched_dt_values": dt_values,
        "dt_scale": DT_SCALE if x_field == "dt" else None,
        "dt_label": DT_LABEL if x_field == "dt" else None,
        "statistic": statistic,
        "skipped": skipped,
        "configurations": [
            json.loads(value) for value in sorted(configurations)
        ]
    }

    SaveFigure(
        figure,
        output_data,
        settings,
        f"runtime_ratio_vs_{x_field}"
    )

    plt.show()


if __name__ == "__main__":
    Main()