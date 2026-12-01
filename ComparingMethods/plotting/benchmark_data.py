from pathlib import Path
import csv
import json
import math
import re

import numpy as np
import pandas as pd


"""
This script is for reading CSVs and generate data for other graphing 
"""



METHODS = ("CN", "SSF")


def SameNumber(first, second): #The tol can change later
    return math.isclose(float(first), float(second), rel_tol = 1e-10, abs_tol = 0)


def ReadCSVSettings(path):
    with Path(path).open("r", encoding = "utf-8-sig", newline = "") as file:
        first = next(csv.reader(file), [])

    if not first or first[0].strip() != "Setting:":
        raise ValueError(f"Missing Setting row in {path}.")

    N = None
    dt = None
    for cell in first[1:]:
        name, separator, value = cell.partition("=")
        if separator:
            if name.strip() == "N":
                N = int(value.strip())
            if name.strip() == "dt":
                dt = float(value.strip())

    if N is None or dt is None:
        raise ValueError(f"Setting row in CSV must contain both N and dt: {path}")
    if N < 3 or not math.isfinite(dt) or dt <= 0:
        raise ValueError(f"Invalid N or dt in {path}.")
    return N, dt

#Make a record out of a run manifest
def ReadRunFolder(folder):
    folder = Path(folder).resolve()

    with (folder / "run.json").open("r", encoding = "utf-8-sig") as file:
        manifest = json.load(file)

    if manifest.get("status", "completed") not in ("completed", "stopped"):
        raise ValueError(f"Use a completed or stopped run: {folder}")

    records = []
    seen = set()

    #Only include combinations listed in the manifest.
    for result in manifest["results"]:
        path = (folder / result["folder"] / "comparison_data.csv").resolve()

        if not path.is_relative_to(folder):
            raise ValueError(f"CSV path is outside its run folder: {path}")
        if path in seen: #dont read again
            raise ValueError(f"Duplicate result in run.json: {path}")

        seen.add(path)

        N = result["N"]
        dt = float(result["dt"])

        if type(N) is not int or N < 3 or not math.isfinite(dt) or dt <= 0:
            raise ValueError(f"Invalid N or dt in run.json: {path}")

        records.append({
            "path": path,
            "run": folder.name,
            "run_path": str(folder),
            "problem": result["problem"],
            "N": N,
            "dt": dt,
            "config": manifest["configuration"]["problems"][result["problem"]]
        })

    return records


#Get record when inputted a directory, or a CSV
def FindBenchmarkRecords(inputs):
    records = {}
    runs = {}

    for item in inputs:
        path = Path(item).expanduser().resolve()

        if path.is_dir():
            if path not in runs:
                runs[path] = ReadRunFolder(path)

            selected = runs[path]

        elif path.is_file() and path.suffix.lower() == ".csv":
            #find the folder with run.json
            folder = next((parent for parent in path.parents if (parent / "run.json").is_file()), None)

            if folder is not None:
                if folder not in runs:
                    runs[folder] = ReadRunFolder(folder)

                selected = [record for record in runs[folder] if record["path"] == path]

                if not selected:
                    raise ValueError(f"CSV is not listed in run.json: {path}")

            else: #if gotten a standalone CSV
                N, dt = ReadCSVSettings(path)

                selected = [{
                    "path": path,
                    "run": "Standalone CSVs",
                    "run_path": "standalone",
                    "problem": None,
                    "N": N,
                    "dt": dt,
                    "config": {}
                }]

                print(f"No run.json: confirm this CSV represents the selected problem: {path}")

        else:
            raise ValueError(f"Not a CSV file or run folder: {path}")

        #prevent duplicating
        for record in selected:
            records[record["path"]] = record

    if not records:
        raise ValueError("No completed combinations were found.")

    return list(records.values())

#Read 50_000 rows each time
def ReadDataChunks(record, columns, chunk_size = 50_000):
    path = record["path"]
    N, dt = ReadCSVSettings(path)

    if N != record["N"] or not SameNumber(dt, record["dt"]):
        raise ValueError(f"CSV settings disagree with run.json: {path}")

    columns = list(dict.fromkeys(["step", "time"] + list(columns)))

    row_count = 0
    final_time = None

    with pd.read_csv(
        path,
        skiprows = 1,
        usecols = columns,
        dtype = float,
        chunksize = chunk_size,
        float_precision = "round_trip",
        na_values = ["N/A", "Not applicable"]
    ) as reader:

        for chunk in reader:
            if chunk.empty:
                continue

            expected_steps = np.arange(row_count, row_count + len(chunk))

            if not np.array_equal(chunk["step"].to_numpy(), expected_steps):
                raise ValueError(f"Missing, duplicate, or out-of-order steps: {path}")

            times = chunk["time"].to_numpy()

            if not np.all(np.isfinite(times)) or not np.allclose(times, expected_steps * dt, rtol = 1e-10, atol = 0):
                raise ValueError(f"CSV times disagree with dt: {path}")

            if np.isinf(chunk.to_numpy()).any():
                raise ValueError(f"Infinite values in {path}.")

            row_count += len(chunk)
            final_time = float(times[-1])

            yield chunk

    if row_count < 2:
        raise ValueError(f"CSV needs an initial state and at least one step: {path}")

    expected_time = record["config"].get("T_final")

    if expected_time is not None and not SameNumber(final_time, expected_time):
        raise ValueError(f"CSV does not reach T_final: {path}")


def ReadRuntime(record):
    csv_path = Path(record["path"])
    path = csv_path.with_name("runtime_data.txt")
    text = path.read_text(encoding = "utf-8-sig")

    fields = {}

    for name in ("N", "dt", "T_final", "steps"):
        matches = re.findall(rf"^{name}\s*=\s*(\S+)\s*$", text, flags = re.MULTILINE)
        if len(matches) != 1:
            raise ValueError(f"Expected one {name} field in {path}.")
        fields[name] = matches[0]

    N = int(fields["N"])
    dt = float(fields["dt"])
    T_final = float(fields["T_final"])
    steps = int(fields["steps"])

    if not math.isfinite(dt) or dt <= 0 or not math.isfinite(T_final) or T_final <= 0:
        raise ValueError(f"Invalid dt or T_final in {path}.")
    csv_N, csv_dt = ReadCSVSettings(csv_path)
    if N != csv_N or N != record["N"]:
        raise ValueError(f"Runtime N disagrees with the CSV or manifest: {path}")
    if not SameNumber(dt, csv_dt) or not SameNumber(dt, record["dt"]):
        raise ValueError(f"Runtime dt disagrees with the CSV or manifest: {path}")
    expected_time = record["config"].get("T_final")
    if expected_time is not None and not SameNumber(T_final, expected_time):
        raise ValueError(f"Runtime T_final disagrees with the manifest: {path}")
    ratio = T_final / dt

    if not math.isfinite(ratio):
        raise ValueError(f"Invalid number of time steps in {path}.")
    tolerance = max(1e-10, 8 * math.ulp(ratio))
    if steps < 1 or abs(ratio - steps) > tolerance:
        raise ValueError(f"Runtime steps disagree with T_final / dt: {path}")

    runtimes = {"steps": steps,
                "T_final": T_final}

    for method in METHODS:
        matches = re.findall(rf"^{method} runtime:\s*(\S+)\s+seconds\s*$", text, flags = re.MULTILINE)
        if len(matches) != 1:
            raise ValueError(f"Expected one {method} runtime in {path}.")
        value = float(matches[0])

        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{method} runtime must be finite and positive in {path}. A value rounded to zero cannot give a reliable ratio.")

        runtimes[method] = value
    return runtimes