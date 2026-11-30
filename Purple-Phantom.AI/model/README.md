# Purple Phantom — the from-scratch model

Purple Phantom is Kaream's personal AI assistant, and this folder is his
brain: a small **decoder-only transformer written from scratch in pure
PyTorch**. No pretrained weights. No GPT-2. No `transformers` library.
Every weight in this model starts random and learns only from data in
this repo — most importantly, it learns **who it is** from the data,
because the identity lessons are in `data/seed.jsonl` from day one.

> The old version fine-tuned GPT-2, and its training script paired
> questions with *random* answers — so it could talk, but it never
> really learned who it was. This rebuild fixes that at the root:
> the model is ours, and the data teaches identity on purpose.

## Purple Phantom lives in the terminal

The interface is the command line — that is the direction, full stop:

- `train.py` — train it from the terminal
- `chat.py` — talk to it in the terminal (type a line, get a reply)

The `mobile_app.py` (Kivy) and `app.py` (Streamlit) files elsewhere in
this repo are **legacy experiments, not the target interface**. They are
not extended or planned around anymore.

## Files

| File | What it does |
| --- | --- |
| `model.py` | The transformer itself: embeddings, multi-head causal self-attention, MLP blocks, layer norms, tied output head. Config at the top. ~830K parameters at default size. |
| `tokenizer.py` | Word-level tokenizer whose vocabulary is built from Purple Phantom's own training data. No external tokenizer. |
| `data.py` | Loads `data/seed.jsonl` (`{"prompt": ..., "reply": ...}` per line) and turns each example into a training row in `User: ... / Phantom: ...` format. |
| `data/seed.jsonl` | The seed lessons: identity (who Purple Phantom is, who made him), greetings, time/date, a joke, thanks, goodbyes. Some of these are Kaream's own examples carried over from the old `train_conversational_model.py` and `app.py` greeting data. |
| `train.py` | Training loop: AdamW, loss printed as it learns, checkpoint save/resume in `runs/`. Runs on CPU. |
| `chat.py` | Terminal REPL. Loads `runs/checkpoint.pt`, generates replies with temperature sampling, fills in `{time}` / `{date}` placeholders (Mississippi time) like the original code did. |

## Run it

You need Python and PyTorch (CPU is fine):

```bash
pip install torch

python train.py                 # train (defaults: 300 steps)
python train.py --steps 1000    # train longer
python train.py --resume        # keep going from the last checkpoint
python chat.py                  # talk to him
```

### In GitHub Codespaces

Open the repo in a Codespace, then in its terminal:

```bash
cd Purple-Phantom.AI/model
pip install torch --index-url https://download.pytorch.org/whl/cpu
python train.py
python chat.py
```

The default model is tiny on purpose (~830K parameters, 4 layers,
width 128) so it trains on low-end hardware: Codespaces, a Chromebook,
a small server. Short runs take minutes, not hours.

## Growing him

The single biggest lever is **data**. Add lines to `data/seed.jsonl`:

```json
{"prompt": "a thing Kaream might say", "reply": "how Phantom should answer"}
```

Then `python train.py --resume` (delete `runs/vocab.json` first if your
new lines use lots of new words, so the vocabulary picks them up).
More steps + more real examples is how he gets smarter — there is no
shortcut and no borrowed brain.

## Roadmap

- **Phase 1 (this folder):** the main transformer, from scratch,
  terminal-first, identity in the data. ✅ started
- **Phase 2:** sub-agent transformers — smaller specialist models that
  co-train with the main model and teach it what they learn, so Purple
  Phantom grows skills without one giant training run.
- **Phase 3:** a reward-and-punishment overseer — a component that
  scores Purple Phantom's replies (good answer = reward, bad answer =
  punishment) and feeds that back into training, so he improves from
  feedback, not just from examples.

Phases 2 and 3 are plans, not code yet. Phase 1 comes first and has to
be solid: a main model that knows who he is.
