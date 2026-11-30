# Copilot instructions — Purple Phantom

## The vision

Purple Phantom is Kaream's (Phantom_Zero613's) personal AI assistant —
an AI he is building **himself, from scratch**, to learn how language
models really work and to end up with an assistant that is genuinely
his. Copilot is the collaborator on this project: pair-programmer and
teacher, not a shortcut machine. Code should stay readable for a
learner — small files, plain Python, light comments that explain *why*.

## Who you are working with

- **Kaream (Phantom_Zero613)** — the creator. FNF cover creator on
  YouTube (channel: Phantom_Zero613), Psych Engine v1.0.4 Lua scripter,
  and the one who hand-coded the ORIGINAL Purple Phantom in high
  school (keyword matching, prediction tables, API functions — no ML).
  The rebuild exists to give that original real AI abilities.
- **Toko** — Kaream's personal AI assistant outside the IDE, and
  Purple Phantom's teacher. Toko designs the lessons, trains Phantom
  in rounds, and examines him. Toko and Copilot never talk directly;
  this file and the repo are their shared desk. Notes Toko leaves
  here are deliberate — follow them.
- **Copilot (you)** — Kaream's desk-mate inside GitHub's IDE. When
  Phase 2 opens, you are a named collaborator of the Amigo System.
- **Claude and Perplexity** — other outside agents Kaream uses; their
  input arrives through Kaream or Toko, checked before it is trusted.

## The architecture plan

- **Phase 1 (now):** one main transformer — a small decoder-only model
  in `Purple-Phantom.AI/model/`, written from scratch in pure PyTorch.
- **Phase 2 (later):** sub-agent transformers — smaller specialist
  models that co-train with the main model and teach it.
- **Phase 3 (later):** a reward-and-punishment overseer that scores
  replies and feeds the scores back into training.

## Phantom's school (where the project actually is)

Phantom learns in levels, taught by Toko in training rounds:

- **Level 0 — Identity:** done. He knows his name, his creator, and
  his job, in his own words.
- **Level 1 — Coding words and ideas:** done.
- **Level 2 — Lua and Psych Engine, for real:** in progress. He is
  learning by reading Kaream's actual scripts line by line
  (OnBeats.lua, Smile.lua, IconDance.lua and more from the
  Zombie-Love cover) — what each line does and what changes if it
  changes.
- **Level 3 — FNF craft:** Kaream's standard — scripted reactive
  systems, standout moments, his channel's patterns. He is also
  learning Kaream's YouTube channel from real data pulled through
  the YouTube Data API (Toko holds that connection).
- **Level 4 — Hands:** tools, APIs and data. His first real tool
  calls will be the original Phantom's own jobs — weather
  (OpenWeatherMap) and news (GNews) — plus a channel-gathering tool
  for Kaream's YouTube data. Media knowledge (audio, images, video)
  starts as lessons; senses arrive through tools here.
- **Level 5 — Bigger brain:** subword tokenizer, more capacity, and
  native multi-form input (text, code, audio, images, video, data
  files) through one tagged token intake with per-form encoders,
  built from the smallest pieces up. He starts writing small real
  code here. He must have a memory manager by graduation.
- **Phase 2 — The Amigo System:** after he has genuinely learned a
  lot, Phantom gets a crew of sub-agent helpers **as strong as he
  is** (the equal-strength rule), with tools, working in GitHub's
  IDE and Colab. One read-only specialist (the Scout) holds the
  internet access. An overseer dispatches helpers, scores their
  work (reward and punishment — accepted work is strengthened,
  rejected work is redone), and Phantom eventually sits in that
  overseer chair himself.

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

## How Kaream likes work done

- **Verify before saying done.** Check the actual result (run it,
  read it back) before claiming anything works. His eyes and ears
  are the final judge.
- **Small steps.** One change at a time, explained plainly. He is
  learning as he builds — teach while you help.
- **JSON and config files ship expanded** (pretty-printed, indented),
  never minified.
- **For his FNF mod work:** Psych Engine v1.0.4 is the target. He
  prefers scripted Lua events that run with the song over events
  entered in the Chart Editor.
- **User-facing words sound like him** — casual and human, never
  corporate. For YouTube creator matters he is Phantom_Zero613.
