# SUSY PNN: RDataLoader benchmark

Original training code by Martin Foll, on the `main` branch.

`src/PNN.py` already contains the three ways of loading the data, chosen with `--type`. This
`rdataloader` branch contains only the changes needed to run it with the current ROOT, plus this
folder. To see them:

```bash
git diff main...rdataloader -- src
```

- `--type` was overridden by `Type = 'parquet'`, so `--type root` never ran RDataLoader;
- `batch_size` is a keyword-only argument of `RDataLoader` in current ROOT;
- the data is read from `rdataloader-benchmark/data/`.

Part of [rdataloader-benchmarks](https://github.com/siliataider/rdataloader-benchmarks).

## What is compared

The same parameterized neural network (13 input features, PyTorch) is trained on 1,749,075 ATLAS Open
Data events (SUSY chargino pairs vs Standard Model background), batch size 1000, 30% of the events used
for validation, with the data loaded in three ways:

- **pandas CSV**: `pd.read_csv` of the whole CSV file into tensors, then a PyTorch `DataLoader`;
- **Hugging Face Parquet**: `datasets.load_dataset("parquet", ...)`, then a PyTorch `DataLoader`;
- **RDataLoader**: `ROOT.Experimental.ML.RDataLoader` on one `RDataFrame` per dataset ID, with
  `train_test_split(test_size=0.30)`.

An epoch is one pass over the training events plus one over the validation events. `PNN.py` writes the
time of each epoch to `results/epoch_times_<type>.csv`.

## Data

The data is not distributed with this repository. Put the following in `rdataloader-benchmark/data/`:

| File | Size | Used by |
|---|---|---|
| `SM_SUSY_C1C1_mu_mll-15_MET_both_jets.root` | 178 MB | all (event counts) |
| `SM_SUSY_C1C1_mu_mll-15_MET_both_jets.csv` | 525 MB | `--type csv` |
| `SM_SUSY_C1C1_mu_mll-15_MET_both_jets.parquet` | 84 MB | `--type parquet` (made from the CSV by `src/csv_to_parquet.py`) |
| `dsid_files/` (193 ROOT files, one per dataset ID) | 170 MB | `--type root` |

All are made from ATLAS Open Data; ask Martin Foll for the skimmed files.

## Run

```bash
git clone -b rdataloader https://github.com/siliataider/susy-pnn.git
cd susy-pnn
python3 -m venv .venv
source .venv/bin/activate
pip install -r rdataloader-benchmark/requirements.txt
# put the data files in rdataloader-benchmark/data/
./rdataloader-benchmark/run.sh            # 3 epochs per loader; EPOCHS=10 ./rdataloader-benchmark/run.sh for more
```

`run.sh` trains once per loader, each in its own process, and writes the numbers to
`rdataloader-benchmark/results/latest.json`.

## Results

Run on 2026-12-14 with ROOT 6.42.00 (`pip install root`), Python 3.13, CPU only, 11th Gen Intel Core
i5-11500 (12 cores, 31 GB RAM), 3 epochs per loader:

| Loader | Epoch 1 [s] | Mean epoch [s] | Relative to RDataLoader |
|---|---|---|---|
| pandas CSV + PyTorch DataLoader | 16.37 | 17.36 | 2.5× slower |
| Hugging Face Parquet + PyTorch DataLoader | 48.88 | 49.13 | 7.2× slower |
| RDataLoader | 7.14 | 6.87 | 1× |

Epochs with RDataLoader are 2.5× faster than with CSV and 7.2× faster than with Parquet.

`import ROOT` with the pip wheel prints a warning that the distribution is in alpha stage, and
`ERROR in cling::CIFactory::createCI(): cannot extract standard library include paths!`. Neither affects
this benchmark.
