import numpy as np
import pandas as pd

from benchmark_data import METHODS, ReadDataChunks

"""
This script is for reading the CSV
"""



QUANTITIES = {
    "L2 error": "L2Error",
    "Phase-aligned L2 error": "phase_aligned_L2Error",
    "Global phase error": "phase_difference",
    "Norm drift": "norm",
    "Energy drift": "expected_energy",
    "Relative energy drift": "expected_energy"
}

def CalculateQuantity(values, quantity, initial_value, path): #The quantities need check differently
    suffix = QUANTITIES[quantity]
    values = np.asarray(values, dtype = float)

    if np.isinf(values).any():
        raise ValueError(f"Infinite values in {path}.")
    if suffix in ("norm", "L2Error", "phase_aligned_L2Error") and np.any(values < 0):
        raise ValueError(f"Negative norm or L2 error in {path}.")

    if suffix in ("norm", "expected_energy"):
        if not np.isfinite(values).all():
            raise ValueError(f"Missing norm/energy values in {path}.")
        values = np.abs(values - initial_value)  #if conservative value get the abs difference
        if quantity == "Relative energy drift":
            energy = abs(initial_value)
            if energy > 0:
                values = values / energy
            else:
                values = np.full(len(values), np.nan)
    else:                                            
        values = np.abs(values)                 #if not just abs them

    if np.isinf(values).any():
        raise ValueError(f"Overflow calculating {quantity}: {path}")

    return values

def ReadTimeSeries(record, quantity, plot_every = 1):
    if type(plot_every) is not int or plot_every < 1:
        raise ValueError("plot_every must be a positive integer.")

    suffix = QUANTITIES[quantity]
    columns = [f"{method}_{suffix}" for method in METHODS]

    initial = {}
    previous_available = {}
    pieces = []
    last = None

    for chunk in ReadDataChunks(record, columns):
        frame = chunk[["step", "time"]].copy()

        keep = frame["step"].to_numpy() % plot_every == 0

        for method in METHODS:
            raw = chunk[f"{method}_{suffix}"].to_numpy()
            initial.setdefault(method, float(raw[0]))
            values = CalculateQuantity(raw, quantity, initial[method], record["path"])
            frame[method] = values
            available = np.isfinite(values)
            previous = np.r_[previous_available.get(method, available[0]), available[:-1]]
            keep |= available != previous
            previous_available[method] = bool(available[-1])

        if keep.any():
            pieces.append(frame.loc[keep].copy())

        last = frame.iloc[[-1]].copy()

    if last is None:
        raise ValueError(f"No time-series data in {record['path']}.")

    #Always include the final time, even if its step was not selected.
    pieces.append(last)

    data = pd.concat(pieces, ignore_index = True)
    data = data.drop_duplicates("step").sort_values("step")

    return data.reset_index(drop = True)


def SummarizeCombination(record, quantity):
    suffix = QUANTITIES[quantity]
    columns = [f"{method}_{suffix}" for method in METHODS]

    initial = {}
    maximum = {method: 0.0 for method in METHODS}
    final = {}
    missing = {method: 0 for method in METHODS}

    final_time = None

    #Process one chunk at a time
    for chunk in ReadDataChunks(record, columns):
        final_time = float(chunk["time"].iloc[-1])

        for method in METHODS:
            values = chunk[f"{method}_{suffix}"].to_numpy()

            #Keep the initial value from the first chunk.
            initial.setdefault(method, float(values[0]))

            values = CalculateQuantity(values, quantity, initial[method], record["path"])

            valid = np.isfinite(values)
            missing[method] += int((~valid).sum())

            if valid.any():
                maximum[method] = max(maximum[method], float(values[valid].max()))

            final[method] = float(values[-1])

    rows = []

    for method in METHODS:
        rows.append({
            "run": record["run"],
            "run_path": record["run_path"],
            "problem": record["problem"],
            "N": record["N"],
            "dt": record["dt"],
            "method": method,
            "final_time": final_time,
            "maximum": maximum[method] if missing[method] == 0 else np.nan,
            "final": final[method],
            "missing_rows": missing[method],
            "source_csv": str(record["path"])
        })

    return rows