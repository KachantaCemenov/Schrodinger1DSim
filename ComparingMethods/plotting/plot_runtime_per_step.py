import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from benchmark_data import METHODS, SameNumber, FindBenchmarkRecords, ReadRuntime
from plot_style import COLORS, METHOD_NAMES, LINE_STYLES, MARKERS, SaveFigure

"""
Plot mean propagation time per step against N or dt, the other is fixed. Each point uses one recorded timing.
"""


INPUTS = [
    r"D:\Work\Save folder testing\2nd Big run",
    r"D:\Work\Save folder testing\3rd Big run"
]

PROBLEM = "Gaussian_Harmonic"
PLOT_MODE = "Vary N" #Either "Vary N" or "Vary dt".

FIXED_DT = 1e-17 #Required in Vary N mode.
FIXED_N = 32000 #Required in Vary dt mode.

DT_SCALE = 1e18
DT_LABEL = "Time step dt (as)"

#Recorded runtimes are in seconds. Display microseconds per step.
RUNTIME_SCALE = 1e6
RUNTIME_LABEL = "Mean propagation time per step (µs)"


def Main():
    if PLOT_MODE == "Vary N":
        x_field = "N"
        if FIXED_DT is None or not np.isfinite(FIXED_DT) or FIXED_DT <= 0:
            raise ValueError("FIXED_DT must be finite and positive.")
    elif PLOT_MODE == "Vary dt":
        x_field = "dt"
        if type(FIXED_N) is not int or FIXED_N < 3:
            raise ValueError("FIXED_N must be an integer of at least 3.")
        if not np.isfinite(DT_SCALE) or DT_SCALE <= 0:
            raise ValueError("DT_SCALE must be finite and positive.")
    else:
        raise ValueError("PLOT_MODE must be Vary N or Vary dt.")
    if not np.isfinite(RUNTIME_SCALE) or RUNTIME_SCALE <= 0:
        raise ValueError("RUNTIME_SCALE must be finite and positive.")

    records = FindBenchmarkRecords(INPUTS)
    run_paths = list(dict.fromkeys(record["run_path"] for record in records))
    selected = [record for record in records if record["problem"] in (PROBLEM, None)]

    if x_field == "N":
        selected = [record for record in selected if SameNumber(record["dt"], FIXED_DT)]
    else:
        selected = [record for record in selected if record["N"] == FIXED_N]
    if not selected:
        raise ValueError(f"No matching results for {PROBLEM} with these plot settings.")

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

            #Get mean propagation time per step
            #This is because I only record runtime per problem, not per step
            per_step = {method: timing[method] / timing["steps"] for method in METHODS}

            if not all(np.isfinite(value) and value > 0 for value in per_step.values()):
                raise ValueError("Time per step must be finite and positive.")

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
            "CN_seconds_per_step": per_step["CN"],
            "SSF_seconds_per_step": per_step["SSF"],
            "source_csv": str(record["path"]),
            "source_runtime": str(
                record["path"].with_name("runtime_data.txt")
            )
        })

    if not rows:
        raise ValueError("No valid paired runtimes were found.")
    data = pd.DataFrame(rows)
    if data.duplicated(["run_path", x_field]).any():
        raise ValueError("More than one timing matches an x value within a run. Select one fixed parameter.")
    if not all(SameNumber(time, data["T_final"].iloc[0]) for time in data["T_final"]):
        raise ValueError("Selected runtime files use different final times.")

    setting_sets = []
    for run_path in run_paths:
        run_data = data[data["run_path"] == run_path]
        setting_sets.append(set(zip(run_data["N"], run_data["dt"])))
    common_settings = set.intersection(*setting_sets)
    if not common_settings: #Only use common setting
        raise ValueError(
            "The selected runs have no common valid N/dt timings for this problem.")

    keep = [(N, dt) in common_settings for N, dt in zip(data["N"], data["dt"])]
    matched = data.loc[keep].copy()
    print(f"Using {len(common_settings)} matched settings per run.")
    print(f"Excluded {len(data) - len(matched)} valid timings without a matching setting.")

    figure, ax = plt.subplots(figsize = (8, 5))
    for index, (_, run_data) in enumerate(matched.groupby("run_path", sort = False)):
        curve = run_data.sort_values(x_field)
        run_name = curve["run"].iloc[0]

        x = curve[x_field].to_numpy()
        if x_field == "dt":
            x = x * DT_SCALE

        for method in METHODS:
            y = (curve[f"{method}_seconds_per_step"].to_numpy() * RUNTIME_SCALE)
            ax.plot(
                x,
                y,
                color = COLORS[method],
                linestyle = LINE_STYLES[index % len(LINE_STYLES)],
                marker = MARKERS[index % len(MARKERS)],
                label = f"{index + 1}. {run_name} — {METHOD_NAMES[method]}"
            )

    ax.set_xscale("log")
    ax.set_yscale("log")
    if x_field == "N":
        N_values = sorted({int(N) for N in matched["N"]})
        ax.set_xticks(N_values)
        ax.set_xticklabels([str(N) for N in N_values])
        ax.set_xlabel("N (grid points)")
        ax.set_title(f"{PROBLEM} — dt = {FIXED_DT:g}")
    else:
        ax.set_xlabel(DT_LABEL)
        ax.set_title(f"{PROBLEM} — N = {FIXED_N}")

    ax.set_ylabel(RUNTIME_LABEL)
    ax.grid(True, which = "both", alpha = 0.25)
    ax.legend(fontsize = 8)

    settings = {
        "inputs": [str(item) for item in INPUTS],
        "problem": PROBLEM,
        "plot_mode": PLOT_MODE,
        "fixed_dt": FIXED_DT if x_field == "N" else None,
        "fixed_N": FIXED_N if x_field == "dt" else None,
        "N_values": sorted({int(N) for N in matched["N"]}),
        "dt_values": sorted({float(dt) for dt in matched["dt"]}),
        "dt_scale": DT_SCALE if x_field == "dt" else None,
        "dt_label": DT_LABEL if x_field == "dt" else None,
        "runtime_scale": RUNTIME_SCALE,
        "runtime_label": RUNTIME_LABEL,
        "statistic": "Recorded propagation runtime / number of propagation steps",
        "skipped": skipped,
        "configurations": [
            json.loads(value) for value in sorted(configurations)
        ]
    }

    SaveFigure(
        figure,
        matched,
        settings,
        f"runtime_per_step_vs_{x_field}"
    )

    plt.show()


if __name__ == "__main__":
    Main()