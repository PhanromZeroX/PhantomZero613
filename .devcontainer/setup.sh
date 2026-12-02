#!/usr/bin/env bash
# Purple Phantom - codespace auto-setup.
# Runs once when a codespace is created from this branch (postCreateCommand),
# and can be run by hand any time:  bash .devcontainer/setup.sh
set -e
cd "$(dirname "$0")/.."
echo "== Purple Phantom IDE setup =="
python3 --version
python3 -m pip install --upgrade pip
echo "-- installing CPU PyTorch (codespaces have no GPU) --"
python3 -m pip install torch --index-url https://download.pytorch.org/whl/cpu
cd "Purple-Phantom.AI/model"
echo "-- seed check (expect 3224 lines) --"
wc -l data/seed.jsonl
python3 -c "import torch; print('torch', torch.__version__, '| threads:', torch.get_num_threads())"
echo "== READY =="
echo "Train:  cd Purple-Phantom.AI/model && python3 train.py --steps 20000"
echo "Chat:   cd Purple-Phantom.AI/model && python3 chat.py"
