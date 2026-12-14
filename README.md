# SUSY PNN: SM vs SUSY event classification

Training of a parameterized neural network (PNN) that separates SUSY chargino-pair signal from Standard
Model background in ATLAS Open Data, by Martin Foll. `src/PNN.py` trains the same PyTorch model with the
data loaded in one of three ways, chosen with `--type`:

- `csv`: pandas reads the CSV file, then a PyTorch `DataLoader`;
- `parquet`: Hugging Face `datasets` reads the Parquet file (made by `src/csv_to_parquet.py`), then a
  PyTorch `DataLoader`;
- `root`: ROOT's `RDataLoader` reads one ROOT file per dataset ID (`data/dsid_files/`).

The epoch times are written to `results/epoch_times_<type>.csv`; `src/run_grid_training.sh` and
`src/run_grid_plot.sh` run a training grid and plot it.

The benchmark set-up is on the
[`rdataloader` branch](https://github.com/siliataider/susy-pnn/tree/rdataloader/rdataloader-benchmark).
