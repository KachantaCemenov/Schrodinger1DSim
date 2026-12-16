"""Draw the temporal and spatial relation to the maximum absolute energy and norm drifts for Solver Report 1."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
import json
from pathlib import Path
from unittest.mock import patch

from benchmark_data import METHODS, ReadDataChunks, ReadRunFolder
from benchmark_summary import CalculateQuantity, QUANTITIES


INPUTS = [
    r"D:\Work\Save folder testing\2nd Big run",
    r"D:\Work\Save folder testing\3rd Big run"
]
OUTPUT_FOLDER = Path(__file__).resolve().parent / "Figures" / "SolverReport_1_Conservation"

PROBLEMS = {
    "Gaussian_Harmonic": "G_H",
    "HO_Ground": "HO_G",
    "HO_Excited_n2": "HO_N2",
    "PlaneWave_Free": "PW_F"
}
DRIFTS = {"Energy drift": "MaxEnergyDrift", "Norm drift": "MaxNormDrift"}


def ReadRuns(folders):
    if folders[0] == folders[1]:
        raise ValueError("Choose two different run folders.")

    records = []
    config = None
    for folder in folders:
        with (folder / "run.json").open(encoding = "utf-8-sig") as file:
            current = json.load(file)["configuration"]
        if config is not None and current != config:
            raise ValueError("The two benchmark configurations differ.")
        config = current
        if set(config["problems"]) != set(PROBLEMS):
            raise ValueError(f"Expected the four report problems in {folder}.")

        run = ReadRunFolder(folder)
        expected = set(product(PROBLEMS, config["N_values"], config["dt_values"]))
        found = {(r["problem"], r["N"], r["dt"]) for r in run}
        if not expected or found != expected or len(run) != len(expected):
            raise ValueError(f"Missing, repeated or unexpected combinations in {folder}.")
        records.extend(run)

    return records, sorted(config["N_values"]), sorted(config["dt_values"])


def SummarizeDrifts(record):
    #Read all four columns together. Keep each solver's initial value across chunks.
    columns = {(q, m): f"{m}_{QUANTITIES[q]}" for q in DRIFTS for m in METHODS}
    initial = {}
    maxima = dict.fromkeys(columns, 0.0)
    for chunk in ReadDataChunks(record, columns.values()):
        for key, column in columns.items():
            values = chunk[column].to_numpy()
            initial.setdefault(key, float(values[0]))
            drift = CalculateQuantity(values, key[0], initial[key], record["path"])
            maxima[key] = max(maxima[key], float(drift.max()))
        final_time = float(chunk["time"].iloc[-1])

    #The existing convergence plots use log axes. No silently omit a zero.
    rows = {q: [] for q in DRIFTS}
    for (quantity, method), maximum in maxima.items():
        if maximum == 0:
            raise ValueError(f"Zero {quantity} for {method} cannot be plotted on a log axis: {record['path']}")
        rows[quantity].append({
            "run": record["run"], "run_path": record["run_path"], "problem": record["problem"],
            "N": record["N"], "dt": record["dt"], "method": method,
            "final_time": final_time, "maximum": maximum
        })
    return rows


def SavePNG(figure, data, settings, name, folder):
    import matplotlib.pyplot as plt

    problem = settings["problem"]
    quantity = settings["quantity"]
    spatial = "fixed_dt" in settings
    fixed = f"SpaCon_{settings['fixed_dt']:g}" if spatial else f"TempCon_{settings['fixed_N']}"
    path = folder / f"{PROBLEMS[problem]}_{fixed}_{DRIFTS[quantity]}.png"

    try:
        ax, slope_ax = figure.axes
        if spatial:
            ax.set_title(f"{problem} — dt = {settings['fixed_dt']:g} s")
        else:
            steps = sorted(data["dt"].unique() * settings["dt_scale"])
            slope_ax.set_xticks(steps, [f"{step:g}" for step in steps])
        if quantity == "Energy drift":
            ax.set_ylabel("Maximum energy drift (J)")

        #Drift need not follow a second-order law. Keep only the measured slopes and zero line.
        for line in list(slope_ax.lines):
            if line.get_label().startswith("Second order"):
                line.remove()
        slope_ax.get_legend().remove()
        spacing = "Δx" if spatial else "Δt"
        slope_ax.set_ylabel(f"Local log slope\nvs. {spacing}")

        #The runs often coincide. Leave the first run's circle visible around the square.
        for panel in (ax, slope_ax):
            for line in panel.lines:
                if line.get_marker() == "o":
                    line.set(markersize = 8, markerfacecolor = "none", markeredgewidth = 1.3)
                elif line.get_marker() == "s":
                    line.set(markersize = 4)
        handles, labels = ax.get_legend_handles_labels()
        ax.legend(handles, [s.split(". ", 1)[-1] for s in labels], ncol = 2,
                  fontsize = 8, loc = "lower center", bbox_to_anchor = (0.5, 1.08))
        figure.tight_layout()
        figure.savefig(path, dpi = 220, bbox_inches = "tight")
    finally:
        plt.close(figure)


def Main():
    parser = argparse.ArgumentParser(description = __doc__)
    parser.add_argument("--output", type = Path, default = OUTPUT_FOLDER)
    parser.add_argument("--runs", nargs = 2, default = INPUTS, metavar = ("RUN2", "RUN3"))
    parser.add_argument("--workers", type = int, default = 4)
    args = parser.parse_args()

    import matplotlib
    matplotlib.use("Agg")
    import plot_spatial_convergence as spatial
    import plot_temporal_convergence as temporal

    folders = [Path(item).expanduser().resolve() for item in args.runs]
    folder = args.output.expanduser().resolve()
    records, N_values, dt_values = ReadRuns(folders)
    folder.mkdir(parents = True, exist_ok = True)

    summaries = {}
    print(f"Reading {len(records)} combinations from both runs...", flush = True)
    with ProcessPoolExecutor(max_workers = args.workers) as pool:
        for record, rows in zip(records, pool.map(SummarizeDrifts, records)):
            summaries[record["path"]] = rows
            if len(summaries) % 20 == 0 or len(summaries) == len(records):
                print(f"Read {len(summaries)}/{len(records)}", flush = True)

    #Both plotters take settings from their module. Override them only during each call.
    def Save(figure, data, settings, name):
        SavePNG(figure, data, settings, name, folder)

    count = 0
    for problem, quantity in product(PROBLEMS, DRIFTS):
        for plotter, field, values in [(spatial, "FIXED_DT", dt_values), (temporal, "FIXED_N", N_values)]:
            for value in values:
                with patch.multiple(plotter, INPUTS = folders, PROBLEM = problem, QUANTITY = quantity,
                                    STATISTIC = "maximum", SHOW_SECOND_ORDER = False, SaveFigure = Save,
                                    FindBenchmarkRecords = lambda inputs: records,
                                    SummarizeCombination = lambda r, q: summaries[r["path"]][q],
                                    **{field: value}):
                    with redirect_stdout(StringIO()):
                        plotter.Main()
                count += 1
        print(f"Saved {count} PNGs so far — {problem}, {quantity}", flush = True)
    print(f"Saved {count} PNGs in {folder}")


if __name__ == "__main__":
    Main()
