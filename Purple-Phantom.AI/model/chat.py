"""
Talk to Purple Phantom - in the terminal.

    python chat.py

Type a line, press Enter, get a reply. Type 'quit' (or press Ctrl-C)
to leave. This is a plain stdin/stdout REPL on purpose: Purple Phantom
lives in the terminal, not in a web page or a phone app.

It loads runs/checkpoint.pt (train first with train.py) and the matching
runs/vocab.json. Just like Kaream's original Purple_Phantom.py, replies
may contain {time} and {date} placeholders, which are filled in with the
current Mississippi time before being shown.
"""

import datetime
import os

import torch

from data import format_prompt
from model import ModelConfig, PurplePhantom
from tokenizer import Tokenizer

HERE = os.path.dirname(os.path.abspath(__file__))
CKPT_PATH = os.path.join(HERE, "runs", "checkpoint.pt")
VOCAB_PATH = os.path.join(HERE, "runs", "vocab.json")


def mississippi_time():
    tz = datetime.timezone(datetime.timedelta(hours=-6))
    return datetime.datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")


def fill_placeholders(text):
    text = text.replace("{time}", mississippi_time())
    text = text.replace("{date}", datetime.datetime.now().strftime("%Y-%m-%d"))
    return text


def load_model():
    if not os.path.exists(CKPT_PATH):
        raise SystemExit("No checkpoint found. Train first:  python train.py")
    tokenizer = Tokenizer.load(VOCAB_PATH)
    ckpt = torch.load(CKPT_PATH, map_location="cpu", weights_only=False)
    cfg = ModelConfig(**ckpt["config"])
    model = PurplePhantom(cfg)
    model.load_state_dict(ckpt["model"])
    model.eval()
    return model, tokenizer


def reply(model, tokenizer, prompt, temperature=0.8, max_new_tokens=48):
    ids = tokenizer.encode(format_prompt(prompt))
    x = torch.tensor([ids], dtype=torch.long)
    out = model.generate(
        x, max_new_tokens=max_new_tokens, temperature=temperature,
        top_k=40, eos_id=tokenizer.eos_id,
    )
    new_ids = out[0][len(ids):].tolist()
    return fill_placeholders(tokenizer.decode(new_ids))


def main():
    model, tokenizer = load_model()
    print("Purple Phantom is awake. Type 'quit' to leave.")
    while True:
        try:
            line = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nPhantom: See you later, Kaream.")
            break
        if not line:
            continue
        if line.lower() in ("quit", "exit"):
            print("Phantom: See you later, Kaream.")
            break
        print("Phantom:", reply(model, tokenizer, line))


if __name__ == "__main__":
    main()
