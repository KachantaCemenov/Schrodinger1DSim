import numpy as np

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

            if suffix in ("norm", "expected_energy"):
                if not np.isfinite(values).all():
                    raise ValueError(f"Missing {method} norm/energy values: {record['path']}")
                values = np.abs(values - initial[method])

                if quantity == "Relative energy drift":
                    energy = abs(initial[method])

                    if energy > 0:
                        values = values / energy
                    else:
                        values = np.full(len(values), np.nan)

            else:
                if suffix != "phase_difference" and np.any(values < 0):
                    raise ValueError(f"Negative L2 error: {record['path']}")

                #Phase summaries use the magnitude of the stored angle.
                values = np.abs(values)

            if np.isinf(values).any():
                raise ValueError(f"Overflow calculating {quantity}: {record['path']}")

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