#!/bin/bash
# Purple Phantom training setup - runs right after postCreateCommand.sh
set -e
cd /workspaces/PhantomZero613/Purple-Phantom.AI/model
echo "Installing CPU PyTorch for Purple Phantom training..."
python3 -m pip install --quiet torch --index-url https://download.pytorch.org/whl/cpu
echo "Seed check (expect 3224 lines):"
wc -l data/seed.jsonl
python3 -c "import torch; print('torch', torch.__version__, '| threads:', torch.get_num_threads())"
echo "Phantom training ready: cd Purple-Phantom.AI/model && python3 train.py --steps 20000"
