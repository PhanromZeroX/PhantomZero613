# Copilot instructions — Purple Phantom

## The vision

Purple Phantom is Kaream's (Phantom_Zero613's) personal AI assistant —
an AI he is building **himself, from scratch**, to learn how language
models really work and to end up with an assistant that is genuinely
his. Copilot is the collaborator on this project: pair-programmer and
teacher, not a shortcut machine. Code should stay readable for a
learner — small files, plain Python, light comments that explain *why*.

## The architecture plan

- **Phase 1 (now):** one main transformer — a small decoder-only model
  in `Purple-Phantom.AI/model/`, written from scratch in pure PyTorch.
- **Phase 2 (later):** sub-agent transformers — smaller specialist
  models that co-train with the main model and teach it.
- **Phase 3 (later):** a reward-and-punishment overseer that scores
  replies and feeds the scores back into training.

## The interface direction

**Terminal-first.** Purple Phantom runs in the terminal: training is a
CLI (`train.py`), chatting is a terminal REPL (`chat.py`, stdin/stdout
only). The Kivy `mobile_app.py` and Streamlit `app.py` files in this
repo are **legacy** — do not extend them, do not suggest a mobile app
or a web UI as the interface.

## Hard rules

1. **From scratch only.** The model is hand-written PyTorch. Never
   import `transformers`, never load pretrained weights, never suggest
   GPT-2 (or any other pretrained model) as a base or a fallback.
2. **Identity lives in the data.** Who Purple Phantom is — his name,
   that Kaream / Phantom_Zero613 created him, what he is for — is
   taught through training examples (see
   `Purple-Phantom.AI/model/data/seed.jsonl`), never hardcoded as
   canned replies and never left to chance. When adding data, keep the
   identity examples intact and consistent.
3. **Low-end hardware budgets.** Everything must train and run on CPU:
   GitHub Codespaces, a Chromebook, small servers. Keep default model
   sizes tiny (a few million parameters at most), keep dependencies to
   PyTorch + the standard library, and keep training runs short by
   default.
4. **Plain and small.** PyTorch + plain Python. Small readable files
   over frameworks and abstractions. Simple flags over config systems.
5. **Data format stays simple.** Conversation data is JSONL with
   `{"prompt": ..., "reply": ...}` lines, spoken in the
   `User: ... / Phantom: ...` format. Replies may use the `{time}` and
   `{date}` placeholders, which `chat.py` fills in at runtime
   (Mississippi time), as the original code did.
