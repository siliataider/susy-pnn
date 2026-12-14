"""Turn the epoch times written by src/PNN.py (results/epoch_times_<type>.csv) into results/latest.json.

    python summarize.py <results directory> > results/latest.json
"""

import csv
import datetime
import json
import os
import platform
import re
import sys

import ROOT

NAMES = {"csv": "pandas CSV + PyTorch DataLoader", "parquet": "Hugging Face Parquet + PyTorch DataLoader",
         "root": "RDataLoader"}


def machine():
    cpu = platform.processor() or platform.machine()
    try:
        with open("/proc/cpuinfo") as f:
            cpu = re.search(r"model name\s*:\s*(.+)", f.read()).group(1).strip()
        with open("/proc/meminfo") as f:
            ram = int(re.search(r"MemTotal:\s*(\d+)", f.read()).group(1)) / 1024 ** 2
        return f"{cpu}, {os.cpu_count()} cores, {ram:.0f} GB RAM"
    except (OSError, AttributeError):
        return f"{cpu}, {os.cpu_count()} cores"


times = {}
for kind in NAMES:
    with open(os.path.join(sys.argv[1], f"epoch_times_{kind}.csv")) as f:
        times[kind] = [float(row["time_seconds"]) for row in csv.DictReader(f)]

mean = {k: sum(v) / len(v) for k, v in times.items()}
rows = [[NAMES[k], len(v), round(v[0], 2), round(mean[k], 2), round(mean[k] / mean["root"], 2)]
        for k, v in times.items()]
speedups = [mean["csv"] / mean["root"], mean["parquet"] / mean["root"]]

json.dump({
    "date": datetime.date.today().isoformat(),
    "root_version": ROOT.__version__,
    "machine": machine(),
    "summary": f"RDataLoader epochs {min(speedups):.1f}–{max(speedups):.1f}× faster than CSV and Parquet",
    "speedup": {"min": round(min(speedups), 1), "max": round(max(speedups), 1)},
    "table": {
        "columns": ["loader", "epochs", "epoch 1 [s]", "mean epoch [s]", "relative to RDataLoader"],
        "rows": rows,
    },
}, sys.stdout, indent=2)
print()
