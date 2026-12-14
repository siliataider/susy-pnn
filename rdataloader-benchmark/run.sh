#!/usr/bin/env bash
# Run the SUSY PNN RDataLoader benchmark. See README.md in this folder.
#
# Trains the same model three times, once per data loading (csv, parquet, root), each in its own process.
#   ./rdataloader-benchmark/run.sh          # 3 epochs per loader
#   EPOCHS=10 ./rdataloader-benchmark/run.sh
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA="$HERE/data"
EPOCHS="${EPOCHS:-3}"
cd "$HERE/.."

# Show which ROOT is used, so a wrong installation is noticed right away
python -c "import ROOT; print('ROOT', ROOT.__version__, 'from', ROOT.__file__)"

for f in SM_SUSY_C1C1_mu_mll-15_MET_both_jets.root SM_SUSY_C1C1_mu_mll-15_MET_both_jets.csv \
         SM_SUSY_C1C1_mu_mll-15_MET_both_jets.parquet dsid_files; do
  if [ ! -e "$DATA/$f" ]; then
    echo "Missing $DATA/$f: see the Data section of rdataloader-benchmark/README.md" >&2
    exit 1
  fi
done

# PNN.py writes its outputs to ../results and its checkpoints to ../PNN_models, relative to src/
mkdir -p results PNN_models
cd src
for type in csv parquet root; do
  python PNN.py --epochs "$EPOCHS" --model C1C1 --lepton mu --name MET_both_jets \
                --imb 2 --lr 0.00001 --wd 0.0001 --type "$type" 2>&1 | tee "$HERE/results/$type.txt"
done
cd ..
python "$HERE/summarize.py" results > "$HERE/results/latest.json"
echo "results written to $HERE/results/latest.json"
