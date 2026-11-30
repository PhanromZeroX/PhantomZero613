"""
Train Purple Phantom - from the terminal.

    python train.py                  # train with the defaults below
    python train.py --steps 500      # train longer
    python train.py --resume         # continue from the last checkpoint

What it does:
  1. Loads the conversation examples from data/seed.jsonl
  2. Builds the tokenizer vocabulary from those examples (saved to
     runs/vocab.json so chat.py uses the exact same one)
  3. Trains the from-scratch transformer in model.py with AdamW
  4. Saves runs/checkpoint.pt along the way (model + optimizer + step),
     so a stopped run can be resumed instead of starting over

Everything runs on CPU by default - this model is tiny on purpose.
"""

import argparse
import os
import random

import torch
from torch.utils.data import DataLoader

from data import ConversationDataset, load_examples, load_texts
from model import ModelConfig, PurplePhantom
from tokenizer import Tokenizer

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = os.path.join(HERE, "data", "seed.jsonl")
RUN_DIR = os.path.join(HERE, "runs")
CKPT_PATH = os.path.join(RUN_DIR, "checkpoint.pt")
VOCAB_PATH = os.path.join(RUN_DIR, "vocab.json")


def main():
    ap = argparse.ArgumentParser(description="Train Purple Phantom (from scratch, CPU-friendly)")
    ap.add_argument("--data", default=DEFAULT_DATA, help="path to a .jsonl of {prompt, reply}")
    ap.add_argument("--steps", type=int, default=300, help="total training steps")
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--lr", type=float, default=3e-3, help="learning rate")
    ap.add_argument("--max-len", type=int, default=128)
    ap.add_argument("--log-every", type=int, default=25, help="print loss every N steps")
    ap.add_argument("--save-every", type=int, default=100, help="save a checkpoint every N steps")
    ap.add_argument("--resume", action="store_true", help="continue from runs/checkpoint.pt")
    ap.add_argument("--seed", type=int, default=613)
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    random.seed(args.seed)
    os.makedirs(RUN_DIR, exist_ok=True)

    # --- data + tokenizer -------------------------------------------------
    examples = load_examples(args.data)
    print(f"loaded {len(examples)} conversation examples from {args.data}")
    if args.resume and os.path.exists(VOCAB_PATH):
        tokenizer = Tokenizer.load(VOCAB_PATH)
        print(f"resumed tokenizer from {VOCAB_PATH}")
    else:
        tokenizer = Tokenizer.build(load_texts(args.data))
        tokenizer.save(VOCAB_PATH)
        print(f"built tokenizer: {tokenizer.vocab_size} tokens -> {VOCAB_PATH}")

    dataset = ConversationDataset(examples, tokenizer, max_len=args.max_len)
    loader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True)

    # --- model + optimizer ------------------------------------------------
    cfg = ModelConfig(vocab_size=tokenizer.vocab_size, max_len=args.max_len)
    model = PurplePhantom(cfg)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    print(f"model: {model.num_params():,} parameters "
          f"({cfg.n_layer} layers, {cfg.n_head} heads, width {cfg.n_embd})")

    start_step = 0
    if args.resume and os.path.exists(CKPT_PATH):
        ckpt = torch.load(CKPT_PATH, map_location="cpu", weights_only=False)
        model.load_state_dict(ckpt["model"])
        optimizer.load_state_dict(ckpt["optimizer"])
        start_step = ckpt["step"]
        print(f"resumed checkpoint at step {start_step} (loss was {ckpt['loss']:.4f})")

    def save(step, loss):
        torch.save(
            {
                "model": model.state_dict(),
                "optimizer": optimizer.state_dict(),
                "config": vars(cfg),
                "step": step,
                "loss": loss,
            },
            CKPT_PATH,
        )

    # --- training loop ------------------------------------------------------
    model.train()
    step = start_step
    loss = None
    while step < args.steps:
        for input_ids, targets in loader:
            logits, loss = model(input_ids, targets=targets)
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            step += 1
            if step % args.log_every == 0 or step == 1:
                print(f"step {step:4d} / {args.steps}   loss {loss.item():.4f}")
            if step % args.save_every == 0:
                save(step, loss.item())
            if step >= args.steps:
                break

    save(step, loss.item() if loss is not None else -1)
    print(f"done. final step {step}, loss {loss.item():.4f}")
    print(f"checkpoint saved to {CKPT_PATH}")
    print("talk to it with:  python chat.py")


if __name__ == "__main__":
    main()
