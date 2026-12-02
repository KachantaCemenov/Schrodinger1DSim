from pathlib import Path
from datetime import datetime
from uuid import uuid4
import json
import math
import numpy as np
import pandas as pd

from benchmark_data import ReadRunFolder
from benchmark_summary import QUANTITIES, SummarizeCombination


"""
Count which solver has the smaller selected error. Use problem/N/dt combinations present in every selected run.
"""


INPUTS = [
    r"D:\Work\Save folder testing\2nd Big run",
    r"D:\Work\Save folder testing\3rd Big run"
]

QUANTITY = "Norm drift" #"Energy drift" #"L2 error" #"Phase-aligned L2 error"
STATISTIC = "maximum" #Either "maximum" or "final".

PROBLEMS = None #None uses all problems, or use ["Gaussian_Harmonic"].

#Zero means strict comparison. Increase only if you want near-ties.
REL_TOL = 0.0
ABS_TOL = 0.0


def GetWinner(cn_error, ssf_error):
    if not all(math.isfinite(value) and value >= 0 for value in (cn_error, ssf_error)):
        return "Unavailable"

    if math.isclose(cn_error, ssf_error, rel_tol = REL_TOL, abs_tol = ABS_TOL):
        return "Tie"

    return "CN" if cn_error < ssf_error else "SSF"


def CountResults(data, outcomes):
    rows = []

    #Show the total first, then each problem.
    groups = [("TOTAL", data)] + list(data.groupby("problem", sort = True))

    for problem, group in groups:
        row = {"problem": problem, "comparisons": len(group)}
        for outcome in outcomes:
            row[outcome] = int((group["winner"] == outcome).sum())
        rows.append(row)
    return pd.DataFrame(rows)

def BuildTextSummary(tables, settings):
    problems = settings["problems"]
    problem_text = "All shared problems" if problems is None else ", ".join(problems)

    parts = [
        f'{settings["statistic"].capitalize()} {settings["quantity"]}',
        "=" * 72,
        f"Problems: {problem_text}",
        f'Runs: {len(settings["inputs"])}',
        f'Shared configurations: {settings["shared_configuration_count"]}',
        f'Relative tie tolerance: {settings["relative_tie_tolerance"]:g}',
        f'Absolute tie tolerance: {settings["absolute_tie_tolerance"]:g}',
        "",
        "CN / SSF: number of comparisons where that solver has smaller error.",
        "Tie: equal within the tolerances above.",
        "Unavailable: missing, invalid, or unreadable error data.",
        "",
        "TOTAL ACROSS RUNS: each run/problem/N/dt counts once.",
        tables["total_and_by_problem"].to_string(index = False)
    ]

    for index, (run_path, counts) in enumerate(tables["per_run_counts"].groupby("run_path", sort = False), start = 1):
        run_name = counts["run"].iloc[0]
        excluded = settings["excluded_unmatched"][run_path]
        display = counts.drop(columns = ["run", "run_path"])

        parts.extend([
            "",
            f"RUN {index}: {run_name}",
            f"Folder: {run_path}",
            f"Unmatched combinations excluded: {excluded}",
            display.to_string(index = False)
        ])

    parts.extend([
        "",
        "AGREEMENT ACROSS RUNS: each unique problem/N/dt counts once.",
        "CN / SSF / Tie means that outcome occurs in every run.",
        "Mixed means the outcome changes between runs.",
        "Unavailable means at least one run could not be compared.",
        tables["agreement_counts"].to_string(index = False),
        "",
        "See configuration_results.csv for individual errors and source files."
    ])

    return "\n".join(parts) + "\n"


def SaveCounts(tables, settings):
    folder = Path(__file__).resolve().parent / "Summaries"
    folder = folder / (f"error_counts_{datetime.now():%Y%m%d_%H%M%S}_{uuid4().hex[:6]}")
    folder.mkdir(parents = True, exist_ok = False)

    for name, table in tables.items():
        table.to_csv(folder / f"{name}.csv", index = False, na_rep = "N/A")
    with (folder / "settings.json").open("w", encoding = "utf-8") as file:
        json.dump(settings, file, indent = 2)
    summary_path = folder / "summary.txt"
    summary_path.write_text(BuildTextSummary(tables, settings), encoding = "utf-8")

    print(f"Saved counts and configuration details to: {folder}")
    print(f"Text summary saved to: {summary_path}")

def Main():
    if QUANTITY not in QUANTITIES or STATISTIC not in ("maximum", "final"):
        raise ValueError("Choose a listed QUANTITY and maximum or final.")

    if not math.isfinite(REL_TOL) or not 0 <= REL_TOL < 1:
        raise ValueError("REL_TOL must be finite and between 0 and 1, excluding 1.")
    if not math.isfinite(ABS_TOL) or ABS_TOL < 0:
        raise ValueError("ABS_TOL must be finite and non-negative.")
    if PROBLEMS is not None and (not isinstance(PROBLEMS, (list, tuple)) or not PROBLEMS or not all(isinstance(name, str) and name for name in PROBLEMS)):
        raise ValueError("PROBLEMS must be None or a non-empty list of names.")

    folders = [Path(item).expanduser().resolve() for item in INPUTS]
    if len(folders) < 2 or len(set(folders)) != len(folders):
        raise ValueError("Select at least two distinct run folders, each listed once.")

    runs = {}
    excluded = {}
    for folder in folders:
        records = ReadRunFolder(folder)

        if PROBLEMS is not None:
            records = [record for record in records if record["problem"] in PROBLEMS]

        indexed = {}
        for record in records:
            key = (record["problem"], record["N"], record["dt"])
            if key in indexed:
                raise ValueError(f"Repeated problem/N/dt in {folder}: {key}")
            indexed[key] = record
        runs[str(folder)] = indexed

    common = set.intersection(*(set(indexed) for indexed in runs.values()))

    if not common:
        raise ValueError("No problem/N/dt combinations are shared by every run.")

    if PROBLEMS is not None:
        missing = set(PROBLEMS) - {problem for problem, N, dt in common}
        if missing:
            raise ValueError(f"No shared settings for requested problems: {sorted(missing)}")

    #The same problem name must describe the same configuration.
    configurations = {}
    for run_path, indexed in runs.items():
        excluded[run_path] = len(indexed) - len(common)
        print(f"{run_path}: excluding {excluded[run_path]} unmatched combinations.")

        for key in sorted(common):
            config = dict(indexed[key]["config"])
            for field in ("N", "dt", "solver"):
                config.pop(field, None)
            if config.get("boundary_condition") is None:
                config["boundary_condition"] = "Periodic"

            signature = json.dumps(config, sort_keys = True)
            signatures = configurations.setdefault(key[0], set())
            signatures.add(signature)

    for problem, signatures in configurations.items():
        if len(signatures) > 1:
            raise ValueError(f"{problem} uses different physical configurations or T_final.")

    rows = []
    total = len(common) * len(runs)
    for run_path, indexed in runs.items():
        for key in sorted(common):
            record = indexed[key]

            print(f"Reading {len(rows) + 1}/{total}: {record['run']}, {record['problem']}, N = {record['N']}, dt = {record['dt']:g}")

            row = {
                "run": record["run"],
                "run_path": run_path,
                "problem": record["problem"],
                "N": record["N"],
                "dt": record["dt"],
                "CN_error": np.nan,
                "SSF_error": np.nan,
                "winner": "Unavailable",
                "reason": "",
                "source_csv": str(record["path"])
            }

            try:
                summary = {item["method"]: item for item in SummarizeCombination(record, QUANTITY)}

                row["CN_error"] = summary["CN"][STATISTIC]
                row["SSF_error"] = summary["SSF"][STATISTIC]
                row["winner"] = GetWinner(row["CN_error"], row["SSF_error"])

                if row["winner"] == "Unavailable":
                    row["reason"] = ("Selected error is unavailable for one or both solvers.")

            except (OSError, ValueError) as error:
                row["reason"] = str(error)
                print(f"Unavailable: {error}")

            rows.append(row)

    data = pd.DataFrame(rows)
    outcomes = ("CN", "SSF", "Tie", "Unavailable")
    pooled = CountResults(data, outcomes)

    print(f"\n{STATISTIC.capitalize()} {QUANTITY.lower()}")
    print("TOTAL ACROSS RUNS: each run/problem/N/dt counts once.")
    print(pooled.to_string(index = False))

    per_run = []

    for index, (run_path, group) in enumerate(data.groupby("run_path", sort = False), start = 1):
        run_name = group["run"].iloc[0]
        counts = CountResults(group, outcomes)

        print(f"\nRUN {index}: {run_name}")
        print(counts.to_string(index = False))

        counts.insert(0, "run_path", run_path)
        counts.insert(0, "run", run_name)
        per_run.append(counts)

    #Count each unique configuration once to check agreement across runs.
    agreement_rows = []

    for (problem, N, dt), group in data.groupby(["problem", "N", "dt"], sort = True):
        winners = set(group["winner"])

        if "Unavailable" in winners:
            winner = "Unavailable"
        elif len(winners) == 1:
            winner = next(iter(winners))
        else:
            winner = "Mixed"

        agreement_rows.append({
            "problem": problem,
            "N": N,
            "dt": dt,
            "winner": winner
        })

    agreement = pd.DataFrame(agreement_rows)
    agreement_counts = CountResults(agreement, ("CN", "SSF", "Tie", "Mixed", "Unavailable"))

    print("\nAGREEMENT ACROSS RUNS: each unique problem/N/dt counts once.")
    print("CN/SSF/Tie means that outcome occurs in every run; Mixed means it changes.")
    print(agreement_counts.to_string(index = False))

    settings = {
        "inputs": [str(folder) for folder in folders],
        "quantity": QUANTITY,
        "statistic": STATISTIC,
        "problems": PROBLEMS,
        "relative_tie_tolerance": REL_TOL,
        "absolute_tie_tolerance": ABS_TOL,
        "shared_configuration_count": len(common),
        "excluded_unmatched": excluded,
        "pooled_count_unit": "One run/problem/N/dt comparison",
        "agreement_count_unit": "One unique problem/N/dt configuration",
        "configurations": {problem: json.loads(next(iter(signatures))) for problem, signatures in sorted(configurations.items())}
    }

    SaveCounts({
        "configuration_results": data,
        "total_and_by_problem": pooled,
        "per_run_counts": pd.concat(per_run, ignore_index = True),
        "agreement_details": agreement,
        "agreement_counts": agreement_counts
    }, settings)



if __name__ == "__main__":
    Main()