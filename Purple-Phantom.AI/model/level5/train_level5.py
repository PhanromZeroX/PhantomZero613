"""
Train Purple Phantom LEVEL 5 - the MoE body relearns the full
accumulated curriculum from scratch.

    python train_level5.py                    # 20,000 steps, defaults
    python train_level5.py --steps 500        # shorter run
    python train_level5.py --resume           # continue from <out>/checkpoint.pt

What it does:
  1. Loads the conversation examples from the Round 44 seed (the full
     4,202-lesson accumulated curriculum) in the parent folder.
  2. Loads the TRAINED Level 5 subword tokenizer (subword_vocab.json
     next to this script) - it is never retrained here; checkpoint and
     vocab stay a matched pair.
  3. Trains the MoE transformer (model_moe.py) with AdamW. The loss
     the model returns is cross-entropy + aux_loss_weight x the
     load-balancing auxiliary loss (the MoE forward adds the aux term
     itself; --aux-weight sets the weight on the config).
  4. Saves <out>/checkpoint.pt along the way in the house style
     {model, optimizer, config, step, loss}, so a stopped run can be
     resumed instead of starting over. All loading uses
     weights_only=True (safe loading rule).

Data handling: one sequence per lesson, padded per batch to that
batch's longest sequence (never packed). NO lesson is ever truncated:
if any example exceeded the 512 context the script stops and names it
instead of cutting a reply. (Readiness check, 2026-12-02: longest
lesson is 78 tokens - everything fits whole.)

Device: CUDA when available, CPU otherwise - the script is
device-aware by default, no venue-specific patch needed.

Expert balance: every --loads-every steps (default 1,000) the script
prints the per-layer expert assignment fractions from the last batch,
so a starving expert is visible during the run, not after it.
"""

import argparse
import os
import random
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.dirname(HERE)
sys.path.insert(0, MODEL_DIR)
sys.path.insert(0, HERE)

import torch  # noqa: E402
from torch.utils.data import DataLoader, Dataset  # noqa: E402

from data import format_example, load_examples  # noqa: E402
from model_moe import MoEModelConfig, PurplePhantomMoE  # noqa: E402
from subword_tokenizer import SubwordTokenizer  # noqa: E402

DEFAULT_DATA = os.path.join(MODEL_DIR, "data", "seed-round44.jsonl")
VOCAB_PATH = os.path.join(HERE, "subword_vocab.json")
DEFAULT_OUT = os.path.join(HERE, "runs")
MAX_LEN = 512


class LessonDataset(Dataset):
    """One row per lesson: the encoded ids (with <eos>), unpadded.
    Padding happens per batch in collate(). Refuses any lesson longer
    than max_len - a truncated reply is never taught silently."""

    def __init__(self, examples, tokenizer, max_len=MAX_LEN):
        self.rows = []
        for i, e in enumerate(examples):
            ids = tokenizer.encode(
                format_example(e["prompt"], e["reply"]), add_eos=True
            )
            if len(ids) > max_len:
                raise ValueError(
                    f"lesson {i} is {len(ids)} tokens > ctx {max_len} "
                    f"(prompt {e['prompt'][:60]!r}) - refusing to truncate"
                )
            self.rows.append(ids)
        self.pad_id = tokenizer.pad_id

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, idx):
        return self.rows[idx]

    def collate(self, batch):
        width = max(len(ids) for ids in batch)
        inputs, targets = [], []
        for ids in batch:
            padded = ids + [self.pad_id] * (width - len(ids))
            tgt = padded[1:] + [self.pad_id]
            tgt = [t if t != self.pad_id else -100 for t in tgt]
            inputs.append(padded)
            targets.append(tgt)
        return (
            torch.tensor(inputs, dtype=torch.long),
            torch.tensor(targets, dtype=torch.long),
        )


def main():
    ap = argparse.ArgumentParser(
        description="Train Purple Phantom Level 5 (MoE body, full curriculum)"
    )
    ap.add_argument("--data", default=DEFAULT_DATA,
                    help="path to a .jsonl of {prompt, reply}")
    ap.add_argument("--steps", type=int, default=20000, help="total training steps")
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--lr", type=float, default=3e-3, help="learning rate")
    ap.add_argument("--aux-weight", type=float, default=0.01,
                    help="load-balancing auxiliary loss weight")
    ap.add_argument("--out", default=DEFAULT_OUT, help="checkpoint directory")
    ap.add_argument("--resume", action="store_true",
                    help="continue from <out>/checkpoint.pt")
    ap.add_argument("--log-every", type=int, default=100,
                    help="print loss every N steps")
    ap.add_argument("--loads-every", type=int, default=1000,
                    help="print per-layer expert loads every N steps")
    ap.add_argument("--save-every", type=int, default=1000,
                    help="save a checkpoint every N steps")
    ap.add_argument("--seed", type=int, default=613)
    args = ap.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.manual_seed(args.seed)
    random.seed(args.seed)
    os.makedirs(args.out, exist_ok=True)
    ckpt_path = os.path.join(args.out, "checkpoint.pt")

    # --- data + tokenizer (tokenizer is LOADED, never retrained) -------
    tokenizer = SubwordTokenizer.load(VOCAB_PATH)
    shutil.copy(VOCAB_PATH, os.path.join(args.out, "subword_vocab.json"))
    examples = load_examples(args.data)
    print(f"loaded {len(examples)} conversation examples from {args.data}")
    print(f"tokenizer: {len(tokenizer)} tokens (loaded from {VOCAB_PATH})")
    dataset = LessonDataset(examples, tokenizer, max_len=MAX_LEN)
    loader = DataLoader(
        dataset, batch_size=args.batch_size, shuffle=True,
        collate_fn=dataset.collate,
    )
    print(f"dataset: {len(dataset)} sequences, ctx {MAX_LEN}, no truncation")

    # --- model + optimizer ---------------------------------------------
    cfg = MoEModelConfig(
        vocab_size=len(tokenizer), max_len=MAX_LEN,
        aux_loss_weight=args.aux_weight,
    )
    model = PurplePhantomMoE(cfg).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    print(f"device: {device}")
    print(f"model: {model.num_params():,} total parameters, "
          f"{model.active_params():,} active per token "
          f"({cfg.n_layer} layers, {cfg.n_expert} experts top-{cfg.top_k}, "
          f"aux weight {cfg.aux_loss_weight})")

    start_step = 0
    if args.resume and os.path.exists(ckpt_path):
        ckpt = torch.load(ckpt_path, map_location=device, weights_only=True)
        model.load_state_dict(ckpt["model"])
        optimizer.load_state_dict(ckpt["optimizer"])
        start_step = ckpt["step"]
        print(f"resumed checkpoint at step {start_step} (loss was {ckpt['loss']:.4f})")
    elif args.resume:
        print(f"--resume given but no checkpoint at {ckpt_path}; starting fresh")

    def save(step, loss):
        torch.save(
            {
                "model": model.state_dict(),
                "optimizer": optimizer.state_dict(),
                "config": vars(cfg),
                "step": step,
                "loss": loss,
            },
            ckpt_path,
        )

    def print_loads(step):
        if not model.last_loads:
            return
        for li, load in enumerate(model.last_loads):
            pcts = "  ".join(
                f"e{e} {v * 100:.1f}%" for e, v in enumerate(load.tolist())
            )
            print(f"  expert loads @ step {step} layer {li}: {pcts}")

    # --- training loop ---------------------------------------------------
    model.train()
    step = start_step
    loss = None
    t0 = time.time()
    done = step >= args.steps
    while not done:
        for input_ids, targets in loader:
            input_ids = input_ids.to(device)
            targets = targets.to(device)
            _, loss = model(input_ids, targets=targets)
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            step += 1
            if step % args.log_every == 0 or step == 1:
                print(f"step {step:5d} / {args.steps}   loss {loss.item():.4f}",
                      flush=True)
            if step % args.loads_every == 0:
                print_loads(step)
            if step % args.save_every == 0:
                save(step, loss.item())
            if step >= args.steps:
                done = True
                break

    elapsed = time.time() - t0
    save(step, loss.item() if loss is not None else -1)
    print(f"done. final step {step}, loss {loss.item():.4f}")
    print(f"trained {step - start_step} steps in {elapsed:.1f}s "
          f"({(step - start_step) / max(elapsed, 1e-9):.2f} steps/s)")
    print(f"checkpoint saved to {ckpt_path}")


if __name__ == "__main__":
    main()
