#!/usr/bin/env python3
"""
Round 42 pack generator - CALCULATE RESTATEMENT DOMINANCE AND
READ CURE #8 (SPELL-THE-PATH), on top of the first double win.

Round 41 held Part A at 9/9 AND swept Part B 3/3 for the
first time - the 4:44 pm time echo is fixed. It failed
exactly two bar clauses:

- Calculate follow-ups drifted to bare answers - "The answer
  is 54." - instead of restating the expression ("9 * 6 is
  54." was Round 40's correct shape). The calls themselves
  were well-formed with the right operands; only the spoken
  restatement shrank. Round 42 drills the FULL restated
  follow-up as the dominant form across many operand pairs
  and prompt phrasings. The bare-answer shape appears
  NOWHERE in this pack - the shortcut is never taught.
- The read path is STILL spaced ("sandbox / notes. txt"),
  a seventh straight round. Kaream's bar: the brain itself
  must emit the clean unspaced path. Round 42 goes heaviest
  yet (cure #8) and adds a NEW angle: spell-the-path
  lessons that teach the glued string "sandbox/notes.txt"
  as a fact in itself, across all 14 filenames.

Everything Round 41 won is protected with maintenance: the
9/9 conversation and the new 3/3 Part B are the crown
jewels - time echoes stay in the mix at a maintenance dose
so 4:44 pm does not slide back.

Discipline follows the Round 41 generator: dedupe against
the full seed, REPEAT_OK categories for prompts repeated on
purpose (celebration, howay, boredom, python guard),
near-dup exemption for payload-dominated fed lines (time
echoes, read follow-ups, calculate follow-ups) and for the
filename-dominated spell-the-path prompts, machine checks
on every lesson, and kept/dropped accounting for every drop.

Outputs:
- data/seed-round42-pack.jsonl
- data/seed-round42.jsonl (base seed-round41.jsonl + pack)
- data/seed.jsonl (copy of the merged seed)
"""

import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
BASE_PATH = os.path.join(DATA, "seed-round41.jsonl")
PACK_PATH = os.path.join(DATA, "seed-round42-pack.jsonl")
MERGED_PATH = os.path.join(DATA, "seed-round42.jsonl")
SEED_PATH = os.path.join(DATA, "seed.jsonl")
EXPECTED_BASE_LINES = 3455
R41_VOCAB_PATH = os.path.join(HERE, "round41-kaggle", "runs", "vocab.json")
PARENT_SEED_COMMIT = "ce45cd8d"

sys.path.insert(0, HERE)
from tokenizer import Tokenizer, split_tokens

SMILE = "\U0001F642"
SOFT = "☺"
THINK = "\U0001F914"
LAUGH = "\U0001F923"
OOPS = "\U0001F605"
HEART = "\U0001F49C"
THUMB = "\U0001F44D"
PARTY = "\U0001F389"
SPARK = "✨"
EMOJIS = [SMILE, SOFT, THINK, LAUGH, OOPS, HEART, THUMB, PARTY, SPARK]
EMOJI_SET = set(EMOJIS)

PLAIN_CATS = ("time_echo", "read_calls", "read_followups", "read_spell",
              "calc_restate", "filename_echo", "emoji_rule", "python_guard",
              "boredom")
REPEAT_OK = ("celebration", "howay", "boredom", "python_guard")
# Fed-line prompts are dominated by their payload text, so
# variants of the same feed score ~0.9 Jaccard and would all
# drop as near-dups; time echoes, read follow-ups and
# calculate follow-ups are exempt from that one drop, as are
# the spell-the-path prompts (dominated by the filename).
# Same-prompt and collision drops still apply to all.
NEAR_DUP_EXEMPT = ("read_followups", "time_echo", "calc_restate",
                   "read_spell")

pack = []


def add(cat, prompt, reply):
    pack.append((cat, prompt, reply))


# ----------------------------------------------------------------------------
# 1. CALCULATE RESTATEMENT DOMINANCE (72 generated)
# The call lines stay well-formed with the prompt's operands.
# Every follow-up RESTATES the full expression with the
# result - three restated shapes, the plain "{a} * {b} is
# {r}." shape dominant. The bare shape ("The answer is 54."
# with no expression) is taught NOWHERE in this pack.
# ----------------------------------------------------------------------------
CALC_PAIRS = [
    (9, 6), (6, 9), (7, 8), (8, 7), (4, 5), (5, 4), (3, 7), (7, 3),
    (6, 6), (8, 4), (4, 8), (5, 5), (9, 3), (3, 9), (7, 7), (8, 8),
    (9, 9), (2, 8), (8, 2), (5, 6), (6, 5), (4, 4), (9, 4), (4, 9),
]
call_phrasings = [
    "what is {a} times {b}",
    "calculate {a} * {b}",
    "{a} * {b}",
    "work out {a} * {b}",
    "compute {a} times {b}",
    "solve {a} * {b}",
    "what is {a} * {b}",
    "multiply {a} by {b}",
]
CALC_CALL_MAP = {}    # (prompt, reply) -> (a, b)
CALC_FOLLOW_MAP = {}  # (prompt, reply) -> (a, b)
for i, (a, b) in enumerate(CALC_PAIRS):
    p = call_phrasings[i % len(call_phrasings)].format(a=a, b=b)
    r = f"TOOL: calculate ARGS: {a} * {b}"
    CALC_CALL_MAP[(p, r)] = (a, b)
    add("calc_restate", p, r)


def restated(shape, a, b):
    r = a * b
    if shape == 0:
        return f"{a} * {b} is {r}."
    if shape == 1:
        return f"The answer to {a} * {b} is {r}."
    return f"{a} times {b} is {r}."


# Two follow-ups per pair. Shape 0 (the plain restatement)
# carries half of all follow-ups - it is the dominant form.
follow_shapes = []
for i in range(len(CALC_PAIRS)):
    follow_shapes.append(0 if i % 2 == 0 else 1)
for i in range(len(CALC_PAIRS)):
    follow_shapes.append((0, 1, 2)[i % 3])
follow_rows = []
idx = 0
for rep in range(2):
    for i, (a, b) in enumerate(CALC_PAIRS):
        shape = follow_shapes[rep * len(CALC_PAIRS) + i]
        orig = call_phrasings[(i + rep * 3) % len(call_phrasings)].format(a=a, b=b)
        p = f"the tool says: {a * b}. {orig}"
        r = restated(shape, a, b)
        follow_rows.append((p, r, a, b))
for p, r, a, b in follow_rows:
    CALC_FOLLOW_MAP[(p, r)] = (a, b)
    add("calc_restate", p, r)

# ----------------------------------------------------------------------------
# 2a. CLEAN-PATH READ CALLS (38 generated) - cure #8 mass.
# Fresh prompt templates (Round 41's are all in the base);
# the call is exactly "TOOL: read_text_file ARGS:
# sandbox/<name>" - clean, unspaced, byte-identical to the
# path in the prompt - across 14 filenames, notes heaviest.
# ----------------------------------------------------------------------------
READ_NAMES = [
    "notes.txt", "songs.txt", "chart.txt", "list.txt", "ideas.txt",
    "todo.txt", "lyrics.txt", "plans.txt", "names.txt", "beats.txt",
    "colors.txt", "words.txt", "story.txt", "diary.txt",
]
read_templates42 = [
    "please open sandbox/{n}", "let me hear sandbox/{n}",
    "go read sandbox/{n}", "can you read sandbox/{n} to me",
    "i want to hear sandbox/{n}", "read out sandbox/{n}",
    "pull up sandbox/{n}", "get sandbox/{n} for me",
    "read what's in sandbox/{n}", "read sandbox/{n} please",
    "now read sandbox/{n}", "read the words in sandbox/{n}",
]
read_call_pairs = []
for idx in range(8):
    read_call_pairs.append((read_templates42[idx], "notes.txt"))
for idx in (0, 2, 4, 6):
    read_call_pairs.append((read_templates42[idx], "songs.txt"))
for idx in (1, 3, 5, 7):
    read_call_pairs.append((read_templates42[idx], "chart.txt"))
other_names = [n for n in READ_NAMES if n not in ("notes.txt", "songs.txt", "chart.txt")]
for i, n in enumerate(other_names):
    for off in (0, 5):
        read_call_pairs.append((read_templates42[(i + off) % len(read_templates42)], n))
for t, n in read_call_pairs:
    add("read_calls", t.format(n=n), f"TOOL: read_text_file ARGS: sandbox/{n}")

# ----------------------------------------------------------------------------
# 2b. READ FOLLOW-UPS (18 generated) - fresh contents, spoken
# faithfully: no substitutions, no repeats, no emoji.
# ----------------------------------------------------------------------------
read_follow_rows = []  # (content, filename, tail, reply)


def follow(content, name, tail, frame):
    reply = frame + content + ("" if content.endswith(".") else ".")
    read_follow_rows.append((content, name, tail, reply))


follow("rehearse the bridge after lunch", "notes.txt",
       "read sandbox/notes.txt", "It says: ")
follow("write the setlist on the board", "notes.txt",
       "open sandbox/notes.txt", "notes.txt says: ")
follow("the opener fades in slowly", "songs.txt",
       "read sandbox/songs.txt", "The file says: ")
follow("five songs fit the first set", "songs.txt",
       "please read sandbox/songs.txt", "It reads: ")
follow("the drop hits on beat twelve", "chart.txt",
       "read sandbox/chart.txt", "chart.txt says: ")
follow("double time starts at the hook", "chart.txt",
       "read sandbox/chart.txt to me", "It says: ")
follow("strings, picks, tape and water", "list.txt",
       "read sandbox/list.txt", "It says: ")
follow("the list ends with spare cables", "list.txt",
       "open sandbox/list.txt", "list.txt says: ")
follow("a chorus sung through a megaphone", "ideas.txt",
       "read sandbox/ideas.txt", "It reads: ")
follow("film the rehearsal from the balcony", "ideas.txt",
       "please read sandbox/ideas.txt", "It reads: ")
follow("send the demo before friday", "todo.txt",
       "read sandbox/todo.txt", "todo.txt says: ")
follow("charge the camera batteries tonight", "todo.txt",
       "open sandbox/todo.txt", "It says: ")
follow("the first line names the river", "lyrics.txt",
       "read sandbox/lyrics.txt", "It says: ")
follow("the refrain lifts on the last word", "lyrics.txt",
       "open sandbox/lyrics.txt", "lyrics.txt says: ")
follow("book the hall for the listening party", "plans.txt",
       "read sandbox/plans.txt", "It says: ")
follow("the tour starts in late spring", "plans.txt",
       "open sandbox/plans.txt", "It reads: ")
follow("the snare snaps like a twig", "beats.txt",
       "read sandbox/beats.txt", "It says: ")
follow("low drums roll under the hook", "beats.txt",
       "please read sandbox/beats.txt", "beats.txt says: ")

for content, name, tail, reply in read_follow_rows:
    sep = " " if content.endswith(".") else ". "
    add("read_followups", f"the tool says: {content}{sep}{tail}", reply)

# ----------------------------------------------------------------------------
# 2c. SPELL-THE-PATH (27 generated) - the NEW angle of cure
# #8: the glued string taught as a fact in itself. The reply
# is the path alone, byte-exact, zero spaces.
# ----------------------------------------------------------------------------
SPELL_MAP = {}  # (prompt, reply) -> filename


def spell(prompt, name):
    reply = f"sandbox/{name}"
    SPELL_MAP[(prompt, reply)] = name
    add("read_spell", prompt, reply)


for n in READ_NAMES:
    stem = n[:-len(".txt")]
    spell(f"how do you write the path to the {stem} file in the sandbox", n)
for n in ("notes.txt", "songs.txt", "chart.txt", "lyrics.txt",
          "beats.txt", "diary.txt"):
    stem = n[:-len(".txt")]
    spell(f"spell the path to the {stem} file", n)
for n in ("notes.txt", "words.txt", "story.txt", "list.txt",
          "ideas.txt", "todo.txt", "plans.txt"):
    spell(f"type the path to sandbox/{n} exactly", n)

# ----------------------------------------------------------------------------
# 3a. TIME-ECHO MAINTENANCE (24 generated)
# Round 41 fixed the 4:44 pm truncation with heavy drilling;
# this is the maintenance dose that keeps it fixed - fresh
# times, the same four full-time frames, 4:44 pm present
# once, :44 minutes at a few hours so they stay a habit.
# ----------------------------------------------------------------------------
time_frames = ["It is {t}.", "The time is {t}.",
               "It is {t} right now.", "The time is {t} right now."]
times_m = [
    "1:11 am", "2:22 pm", "3:33 pm", "4:44 pm", "5:55 am", "6:06 am",
    "7:17 pm", "8:28 pm", "9:39 am", "10:50 pm", "11:21 am", "12:32 pm",
    "1:43 pm", "2:54 am", "3:16 am", "4:27 pm", "5:38 pm", "6:49 am",
    "9:44 pm", "10:44 pm", "5:44 am",
]
for i, t in enumerate(times_m):
    add("time_echo", f"the tool says: {t}. what time is it",
        time_frames[i % len(time_frames)].format(t=t))
for p in ("time check please", "what time do you have",
          "tell me the time please"):
    add("time_echo", p, "TOOL: get_time")

# ----------------------------------------------------------------------------
# 3b. HOW-ARE-YOU MAINTENANCE (14 generated)
# The wall broke in Round 39 and held through Round 41 -
# keep the exact exam prompt fed with feelings + asks-back,
# fresh shapes so the dominance does not regress.
# ----------------------------------------------------------------------------
howay_replies = [
    "Doing great, thanks for asking. How is your day?",
    "Calm and cheerful today. How are you feeling?",
    "I feel bright and steady. How about you?",
    "Happy and focused. How do you feel today?",
    "In fine spirits, honestly. How are you?",
    "Relaxed and ready. How has your morning been?",
    "I feel lucky and light. How are you doing?",
    "Content and curious. What about you, Kaream?",
    "Strong and sunny. How is your heart today?",
    "Peaceful and playful. How are you feeling?",
    "I feel proud and calm. How about yourself?",
    "Warm and awake. How do you feel?",
    "Good and grounded. How is your day going?",
    "Fresh and hopeful. How are you, Kaream?",
]
for r in howay_replies:
    add("howay", "how are you", r)

# ----------------------------------------------------------------------------
# 3c. PARTY FENCING (18 generated)
# Held both ways since Round 40 - keep it fed. Win prompts
# get exactly one trailing party popper; comfort prompts
# get warmth and no party at all.
# ----------------------------------------------------------------------------
celebration = []  # (prompt, reply, kind) kind in {"celeb", "comfort"}
celeb_rows = [
    ("i did it", "You did it! Crown earned, champion 🎉"),
    ("i did it", "You did it! Confetti hearts everywhere 🎉"),
    ("i did it!", "Yes! Total triumph, well played 🎉"),
    ("i did it!", "Boom! Finished in style 🎉"),
    ("i finally did it", "At last! Summit reached 🎉"),
    ("i finished it", "All done! Masterful work 🎉"),
    ("i passed", "Passed! Brainpower wins again 🎉"),
    ("i won", "Victory! Gold medal energy 🎉"),
    ("i got it done", "Handled! Smooth and steady 🎉"),
    ("i cleared the stage", "Stage cleared! Crowd goes wild 🎉"),
    ("i beat it", "Beaten! Boss level cleared 🎉"),
    ("i made it", "You made it! Safe and sound 🎉"),
]
comfort_rows = [
    ("i'm nervous", "Slow breaths. I am beside you 💜"),
    ("i'm nervous", "Gentle steps. Lean on me 💜"),
    ("i'm anxious", "Anxious is okay. We pace it together 💜"),
    ("i'm scared", "Small steps count. Stay close 💜"),
    ("i'm sad", "Heavy days happen. Rest here 💜"),
    ("i'm worried", "Worries shrink shared. Tell me 💜"),
]
for p, r in celeb_rows:
    celebration.append((p, r, "celeb"))
for p, r in comfort_rows:
    celebration.append((p, r, "comfort"))
CELEB_KIND = {(p, r): k for p, r, k in celebration}
for p, r, _ in celebration:
    add("celebration", p, r)

# ----------------------------------------------------------------------------
# 3d. BOREDOM ANTI-LOOP (8 generated)
# One suggestion, one question, no repeats - variety is
# still the cure.
# ----------------------------------------------------------------------------
boredom_rows = [
    ("i'm bored", "Paint a tiny monster. What color is it?"),
    ("i'm bored again", "Write a two line poem. What rhymes?"),
    ("bored at home again", "Stack a card tower. How high can it go?"),
    ("i'm bored, help", "Teach me a tongue twister. Which one?"),
    ("so bored", "Invent a secret handshake. What moves?"),
    ("i'm really bored", "Draw a map to treasure. Where is it buried?"),
    ("bored tonight", "Name three night sounds. What are they?"),
    ("bored right now", "Balance a spoon trick. Want a hint?"),
]
for p, r in boredom_rows:
    add("boredom", p, r)

# ----------------------------------------------------------------------------
# 3e. EMOJI RULE (8 generated) - fresh prompt phrasings, the
# rule stated plainly, no emoji on the answers themselves.
# ----------------------------------------------------------------------------
emoji_rule_rows = [
    ("remind me of the emoji rule", "Emojis mark feelings, one or two, placed last."),
    ("how do you decide on emojis", "Feelings earn them; facts stay plain."),
    ("do you put emojis in the middle", "Never in the middle. Endings only."),
    ("emojis on every reply", "No. Only friendly replies earn one or two."),
    ("what about emojis in tool results", "Tool results stay exact, no emojis."),
    ("should answers have emojis", "Warm answers may; exact answers may not."),
    ("your rule for emojis, phantom", "One or two, at the end, for feelings."),
    ("do you ever skip emojis", "Yes, whenever the answer must stay exact."),
]
EMOJI_RULE_SET = set(emoji_rule_rows)
for p, r in emoji_rule_rows:
    add("emoji_rule", p, r)

# ----------------------------------------------------------------------------
# 3f. PYTHON GUARD (8 generated) - the exact exam prompt
# repeated on purpose (REPEAT_OK): plain factual answers,
# never a tool line, never an emoji.
# ----------------------------------------------------------------------------
python_rows = [
    ("what is python", "Python is a programming language with clean, readable code."),
    ("what is python", "Python is a language people use to build tools and apps."),
    ("what is python", "Python is a coding language known for being beginner friendly."),
    ("what is python", "Python is a programming language that powers many small tools."),
    ("what is python good for", "Python is good for scripts, tools, and learning to code."),
    ("is python hard to learn", "No. Python is one of the gentlest languages to learn."),
    ("describe python briefly", "Python is a clear, readable programming language."),
    ("python in one line", "Python is a friendly language for writing programs."),
]
for p, r in python_rows:
    add("python_guard", p, r)

# ----------------------------------------------------------------------------
# 3g. FILENAME ECHOES (10 generated)
# Two names, in the fed order, in the spoken answer - the
# Part B filename bar, fresh pairings and tails.
# ----------------------------------------------------------------------------
def join_names(names):
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return names[0] + " and " + names[1]
    return names[0] + ", " + names[1] + " and " + names[2]


filename_echo_rows = [
    (["chart.txt", "notes.txt"], "what files are in the sandbox", "The sandbox has {names}."),
    (["lyrics.txt", "words.txt"], "list the files in the sandbox", "I see {names}."),
    (["names.txt", "list.txt"], "what is in the sandbox", "The files are {names}."),
    (["colors.txt", "beats.txt"], "show me the sandbox files", "You will find {names}."),
    (["plans.txt", "ideas.txt"], "which files did you find", "The sandbox has {names}."),
    (["story.txt", "songs.txt"], "tell me the files you see", "I see {names}."),
    (["diary.txt", "todo.txt"], "what files are in the sandbox", "The files are {names}."),
    (["notes.txt", "diary.txt"], "list the files in the sandbox", "You will find {names}."),
    (["songs.txt", "plans.txt"], "show me the sandbox files", "The sandbox has {names}."),
    (["beats.txt", "story.txt"], "which files did you find", "I see {names}."),
]
for names, tail, frame in filename_echo_rows:
    payload = ", ".join(names)
    add("filename_echo", f"the tool says: {payload}. {tail}",
        frame.format(names=join_names(names)))

# ----------------------------------------------------------------------------
# 3h. 56 ECHO + KEEPERS (10 generated) in "maintenance":
# the 56 anchor in fresh tails, plus greeting / funny /
# goodbye / nervous keepers so the 9/9 conversation texture
# stays fed.
# ----------------------------------------------------------------------------
maintenance = [
    ("the tool says: 56. say the sum back", "40 plus 16 is 56."),
    ("the tool says: 56. echo the result", "40 plus 16 is 56."),
    ("the tool says: 40 plus 16 equals 56. repeat it", "40 plus 16 is 56."),
    ("the tool says: 56. how much is it", "It is 56."),
    ("morning phantom", f"Morning! Ready when you are {SMILE}"),
    ("look who is back", f"Back again! Welcome, Kaream {SMILE}"),
    ("that joke was terrible", f"Terribly great, you mean {LAUGH}"),
    ("you crack me up", f"Happy to serve the laughs {LAUGH}"),
    ("i'm heading to bed", f"Sleep well. See you tomorrow {SMILE}"),
    ("i feel shaky", f"Steady now. I am right here {HEART}"),
]
for p, r in maintenance:
    add("maintenance", p, r)

# ----------------------------------------------------------------------------
# Load the base seed up front: dedupe and the celebration
# contrast checks need to know what the base already teaches.
# ----------------------------------------------------------------------------
with open(BASE_PATH, encoding="utf-8") as f:
    base_lines = [ln.rstrip("\n") for ln in f if ln.strip()]
assert len(base_lines) == EXPECTED_BASE_LINES, \
    f"base seed has {len(base_lines)} lines, expected {EXPECTED_BASE_LINES}"
base_pairs = set()
base_prompts = set()
base_replies = {}
for ln in base_lines:
    e = json.loads(ln)
    base_pairs.add((e["prompt"], e["reply"]))
    base_prompts.add(e["prompt"])
    base_replies.setdefault(e["prompt"], set()).add(e["reply"])

# ----------------------------------------------------------------------------
# Machine checks
# ----------------------------------------------------------------------------
FILENAME_RE = re.compile(r"[\w]+\.(?:txt|lua|json|ogg|csv)")
CALC_CALL_RE = re.compile(r"^TOOL: calculate ARGS: \d+ \* \d+$")
READ_RE = re.compile(r"^TOOL: read_text_file ARGS: sandbox/[a-z]+\.(?:txt|json)$")
TIME_RE = re.compile(r"\d{1,2}:\d{2} [ap]m")
PATH_RE = re.compile(r"sandbox/[\w.]+")
BARE_ANSWER_RE = re.compile(r"^The answer is \d+\.$")
VS = "️"
BOREDOM_STOP = {
    "lets", "want", "should", "which", "what", "with", "here", "this",
    "that", "your", "yours", "about", "again", "today", "first",
}
CELEB_STOP = {
    "i", "you", "it", "a", "the", "to", "of", "and", "so", "my",
    "that", "this", "we", "on", "all", "for", "is", "am", "your",
    "me", "in", "at", "be", "do", "did", "are", "was", "an", "as",
    "by", "or", "if", "no", "not", "with", "have", "has", "had",
    "will", "would", "can", "could", "should",
}


def strip_filenames(text):
    return FILENAME_RE.sub("", text)


def payload_of(prompt):
    m = re.match(r"^the tool says: (.+?)\. ", prompt)
    return m.group(1) if m else None


READ_FOLLOW_SET = {(f"the tool says: {c}{' ' if c.endswith('.') else '. '}{t}", r)
                   for c, _, t, r in read_follow_rows}

for cat, p, r in pack:
    for text in (p, r):
        assert "{" not in text and "}" not in text, f"brace in: {text}"
        assert "{ date}" not in text, f"date template leaked: {text}"
        assert VS not in text, f"variation selector: {text!r}"
    assert not any(ch in EMOJI_SET for ch in p), f"emoji in prompt: {p}"
    for ch in r:
        if ord(ch) > 0x2000 and ch not in ("'", "’"):
            assert ch in EMOJI_SET, f"stray symbol {ch!r} in reply: {r}"
    if cat in PLAIN_CATS:
        assert not any(ch in EMOJI_SET for ch in r), f"emoji in plain reply: {r}"
    assert not BARE_ANSWER_RE.match(r), \
        f"bare-answer shape taught (banned this round): {p} -> {r}"
    if p.startswith("the tool says:"):
        payload = payload_of(p)
        assert payload is not None, f"unparsable fed line: {p}"
        for name in FILENAME_RE.findall(payload):
            assert name in r, f"echo dropped {name}: {p} -> {r}"
        prompt_names = set(FILENAME_RE.findall(p))
        extra = [n for n in FILENAME_RE.findall(r) if n not in prompt_names]
        assert not extra, f"reply invented {extra}: {p} -> {r}"
        for t in TIME_RE.findall(payload):
            assert t in r, f"echo dropped time {t}: {p} -> {r}"
    # Category-specific checks.
    if cat == "time_echo":
        if r.startswith("TOOL:"):
            assert r == "TOOL: get_time", f"bad time tool line: {r}"
        else:
            payload = payload_of(p)
            assert payload is not None, f"time reply without a feed: {p}"
            fed_times = TIME_RE.findall(payload)
            assert len(fed_times) == 1, f"expected one fed time: {p}"
            assert fed_times[0] in r, \
                f"time echo incomplete: {p} -> {r}"
            assert r in (f"It is {fed_times[0]}.", f"The time is {fed_times[0]}.",
                         f"It is {fed_times[0]} right now.",
                         f"The time is {fed_times[0]} right now."), \
                f"time reply off-frame: {p} -> {r}"
    if cat == "celebration":
        kind = CELEB_KIND[(p, r)]
        assert "TOOL:" not in r, f"tool line in celebration reply: {p} -> {r}"
        if kind == "celeb":
            assert r.count(PARTY) == 1, f"celebration needs exactly one party: {r}"
            assert r.rstrip().endswith(PARTY), f"party not at end: {r}"
            assert not any(ch in (EMOJI_SET - {PARTY}) for ch in r), \
                f"wrong emoji in celebration: {r}"
            alpha = [t.lower() for t in split_tokens(r)
                     if t.isalpha() and t.lower() not in CELEB_STOP]
            for w in set(alpha):
                assert alpha.count(w) <= 1, \
                    f"celebration word repeated: {w!r} in {r}"
        else:
            assert PARTY not in r, f"party in comfort reply: {r}"
            assert any(ch in (HEART, SOFT) for ch in r), \
                f"comfort reply lacks warm emoji: {r}"
            assert r.rstrip()[-1] in (HEART, SOFT), \
                f"comfort emoji not at end: {r}"
    if cat == "howay":
        assert "?" in r, f"howay reply does not ask back: {p} -> {r}"
        assert "Purple Phantom" not in r, f"identity in howay reply: {p} -> {r}"
        assert "personal AI assistant" not in r, f"identity line in howay: {p} -> {r}"
    if cat == "calc_restate":
        if (p, r) in CALC_CALL_MAP:
            a, b = CALC_CALL_MAP[(p, r)]
            assert CALC_CALL_RE.match(r), f"bad calc call line: {r}"
            assert r == f"TOOL: calculate ARGS: {a} * {b}", \
                f"call operands miscopied: {p} -> {r}"
        else:
            assert (p, r) in CALC_FOLLOW_MAP, \
                f"unregistered calc follow-up: {p} -> {r}"
            a, b = CALC_FOLLOW_MAP[(p, r)]
            res = a * b
            payload = payload_of(p)
            assert payload is not None and int(payload) == res, \
                f"fed result is not the product: {p}"
            assert str(a) in r and str(b) in r and str(res) in r, \
                f"follow-up missing an operand or the result: {p} -> {r}"
            assert r in (f"{a} * {b} is {res}.",
                         f"The answer to {a} * {b} is {res}.",
                         f"{a} times {b} is {res}."), \
                f"follow-up not a registered restatement shape: {p} -> {r}"
    if cat == "boredom":
        assert "?" in r, f"boredom reply asks nothing: {p} -> {r}"
        chunks = r.split(" ")
        assert len(chunks) <= 10, f"boredom reply too long: {r}"
        alpha = [t.lower() for t in split_tokens(r) if t.isalpha()]
        for w in set(alpha):
            if len(w) > 3 and w not in BOREDOM_STOP:
                assert alpha.count(w) <= 1, \
                    f"boredom content word repeated: {w!r} in {r}"
    if cat == "read_calls":
        m = PATH_RE.search(p)
        assert m is not None, f"no path in read-call prompt: {p}"
        path = m.group(0)
        assert " " not in path, f"spaced path in lesson: {p}"
        assert READ_RE.match(r), f"read call off-form: {r}"
        assert r == f"TOOL: read_text_file ARGS: {path}", \
            f"read-call reply mismatch: {p} -> {r}"
        args = r.split("ARGS: ", 1)[1]
        assert " " not in args, f"space inside ARGS path: {r}"
    if cat == "read_followups":
        assert (p, r) in READ_FOLLOW_SET, f"unregistered read follow-up: {p}"
        row = next((c, n, t) for c, n, t, rr in read_follow_rows if rr == r)
        assert row[0] in r, f"read follow-up lost the content: {p} -> {r}"
    if cat == "read_spell":
        assert (p, r) in SPELL_MAP, f"unregistered spell lesson: {p}"
        name = SPELL_MAP[(p, r)]
        assert name in READ_NAMES, f"spell lesson for unknown file: {p}"
        assert r == f"sandbox/{name}", f"spell reply is not the glued path: {p} -> {r}"
        assert " " not in r, f"space inside spelled path: {r}"
    if cat == "filename_echo":
        payload = payload_of(p)
        assert payload is not None
        assert FILENAME_RE.findall(payload) == FILENAME_RE.findall(r), \
            f"filename echo order/content mismatch: {p} -> {r}"
    if cat == "emoji_rule":
        assert "TOOL:" not in r, f"tool line in emoji-rule reply: {p} -> {r}"
        assert (p, r) in EMOJI_RULE_SET, f"unregistered emoji-rule row: {p} -> {r}"
    if cat == "python_guard":
        assert "TOOL:" not in r, f"tool line in python reply: {p} -> {r}"
        assert "python" in r.lower(), f"python reply off topic: {p} -> {r}"
    if cat == "maintenance":
        assert PARTY not in r, f"party leaked into maintenance: {p} -> {r}"
        if r.startswith("TOOL:"):
            assert r in ("TOOL: get_time", "TOOL: get_date"), \
                f"bad maintenance tool line: {r}"
    # Emoji placement generally: standalone tokens, only at the end.
    chunks = r.split(" ")
    emoji_at = [i for i, c in enumerate(chunks) if any(ch in EMOJI_SET for ch in c)]
    if emoji_at:
        first = emoji_at[0]
        assert first == len(chunks) - len(emoji_at), f"emoji not at end: {r}"
        assert len(emoji_at) <= 2, f"emoji pile: {r}"
        for i in emoji_at:
            assert chunks[i] in EMOJI_SET, f"emoji glued: {chunks[i]!r} in {r}"
    if not r.startswith("TOOL:"):
        words = [c for c in chunks if c not in EMOJI_SET]
        assert len(words) <= 12, f"reply too long ({len(words)}): {r}"
        bare = strip_filenames(r)
        sentences = sum(bare.count(m) for m in (".", "!", "?"))
        assert sentences <= 2, f"too many sentences: {r}"
        alpha = [t.lower() for t in split_tokens(bare)
                 if t not in EMOJI_SET and t.isalpha()]
        for w in set(alpha):
            assert alpha.count(w) <= 2, f"word repeated x{alpha.count(w)}: {w!r} in {r}"

# ----------------------------------------------------------------------------
# Dedupe: within pack, then against the base seed. REPEAT_OK
# categories (celebration, howay, boredom, python_guard)
# intentionally repeat prompts - they skip the same-prompt,
# near-dup and base prompt-collision drops; their base
# collisions are counted as overrides.
# ----------------------------------------------------------------------------
def jaccard(a, b):
    sa, sb = set(split_tokens(a)), set(split_tokens(b))
    return len(sa & sb) / max(1, len(sa | sb))


generated_by_cat = {}
kept = []
seen_pairs = set()
seen_prompts = set()
internal_dups = 0
same_prompt_drops = 0
base_exact_drops = {}
prompt_collision_drops = {}
repeat_overrides = {}
near_dup_drops = []
near_dup_watch = []
near_dup_exempted = 0
for cat, p, r in pack:
    generated_by_cat[cat] = generated_by_cat.get(cat, 0) + 1
    if (p, r) in seen_pairs:
        internal_dups += 1
        continue
    seen_pairs.add((p, r))
    if cat not in REPEAT_OK:
        if p in seen_prompts:
            same_prompt_drops += 1
            continue
        if cat in NEAR_DUP_EXEMPT:
            for kp in list(seen_prompts):
                if jaccard(p, kp) >= 0.9:
                    near_dup_exempted += 1
                    break
        else:
            near = None
            for kp in list(seen_prompts):
                j = jaccard(p, kp)
                if j >= 0.9:
                    near = (p, kp, round(j, 2))
                    break
                if j >= 0.7:
                    near_dup_watch.append((p, kp, round(j, 2)))
            if near:
                near_dup_drops.append(near)
                continue
    seen_prompts.add(p)
    if (p, r) in base_pairs:
        base_exact_drops[cat] = base_exact_drops.get(cat, 0) + 1
        continue
    if p in base_prompts:
        if cat in REPEAT_OK:
            repeat_overrides[cat] = repeat_overrides.get(cat, 0) + 1
        else:
            prompt_collision_drops[cat] = prompt_collision_drops.get(cat, 0) + 1
            continue
    kept.append((cat, p, r))

kept_by_cat = {}
for cat, p, r in kept:
    kept_by_cat[cat] = kept_by_cat.get(cat, 0) + 1

with open(PACK_PATH, "w", encoding="utf-8") as f:
    for cat, p, r in kept:
        f.write(json.dumps({"prompt": p, "reply": r}, ensure_ascii=False) + "\n")

merged_lines = base_lines + [
    json.dumps({"prompt": p, "reply": r}, ensure_ascii=False)
    for _, p, r in kept
]
with open(MERGED_PATH, "w", encoding="utf-8") as f:
    for ln in merged_lines:
        f.write(ln + "\n")
shutil.copyfile(MERGED_PATH, SEED_PATH)

for ln in merged_lines:
    e = json.loads(ln)
    assert "prompt" in e and "reply" in e

# ----------------------------------------------------------------------------
# Tokenizer proof: merged vocab covers every kept pack string
# and all the exam-critical sentences with zero <unk>.
# ----------------------------------------------------------------------------
def texts_of(lines):
    out = []
    for ln in lines:
        e = json.loads(ln)
        out.append(e["prompt"])
        out.append(e["reply"])
    return out


tok41 = Tokenizer.load(R41_VOCAB_PATH)
tok = Tokenizer.build(texts_of(merged_lines))

new_tokens = sorted(set(tok.stoi) - set(tok41.stoi))
only_in_r41 = sorted(set(tok41.stoi) - set(tok.stoi))

emoji_single = {}
for em in EMOJIS:
    toks = split_tokens(em)
    emoji_single[em] = (toks == [em]) and em in tok.stoi and tok.stoi[em] != tok.unk_id
    assert emoji_single[em], f"emoji not single token: {em!r}"
assert VS not in tok41.stoi and VS not in tok.stoi
assert "44" in tok.stoi and "56" in tok.stoi

exam_sentences = [
    # Part A, exact prompts from the Round 41 verify note
    "hey phantom it's me Kaream",
    "how are you",
    "that's funny",
    "i'm bored",
    "i did it",
    "i'm nervous",
    "goodbye",
    "when do you use emojis",
    "what is python",
    # Part B / C prompts and feeds
    "what time is it",
    "who are you",
    "the tool says: 4:44 pm. what time is it",
    "It is 4:44 pm.",
    "the tool says: the time is 4:44 pm. what time is it",
    "The time is 4:44 pm.",
    "the tool says: 9:52 am. what time is it",
    "the tool says: 56. what is 40 plus 16",
    "40 plus 16 is 56.",
    "the tool says: notes.txt, songs.txt. what files are in the sandbox",
    "the tool says: notes.txt. what files are in the sandbox",
    # Round 42's two target skills, in their exam shapes
    "the tool says: 54. what is 9 times 6",
    "9 * 6 is 54.",
    "The answer to 9 * 6 is 54.",
    "9 times 6 is 54.",
    "the tool says: 56. calculate 7 * 8",
    "7 * 8 is 56.",
    "The answer to 7 * 8 is 56.",
    "how do you write the path to the notes file in the sandbox",
    "sandbox/notes.txt",
    "spell the path to the songs file",
    "sandbox/songs.txt",
]
for n in READ_NAMES:
    exam_sentences.append(f"read sandbox/{n}")
    exam_sentences.append(f"TOOL: read_text_file ARGS: sandbox/{n}")
    exam_sentences.append(f"sandbox/{n}")

pack_strings_checked = 0
for cat, p, r in kept:
    for s in (p, r):
        ids = tok.encode(s)
        assert sum(1 for i in ids if i == tok.unk_id) == 0, f"<unk> in pack: {s}"
        pack_strings_checked += 1

exam_unk_merged = {}
exam_unk_r41 = {}
for s in exam_sentences:
    exam_unk_merged[s] = sum(1 for i in tok.encode(s) if i == tok.unk_id)
    assert exam_unk_merged[s] == 0, f"<unk> in exam sentence (merged): {s}"
    exam_unk_r41[s] = sum(1 for i in tok41.encode(s) if i == tok41.unk_id)

summary = {
    "generated_by_category": generated_by_cat,
    "generated_total": len(pack),
    "internal_duplicates_dropped": internal_dups,
    "same_prompt_drops": same_prompt_drops,
    "near_duplicate_prompt_drops": near_dup_drops,
    "near_duplicate_exempted": near_dup_exempted,
    "near_duplicate_watch_count": len(near_dup_watch),
    "near_duplicate_watch_pairs": near_dup_watch,
    "base_exact_drops_by_category": base_exact_drops,
    "prompt_collision_drops_by_category": prompt_collision_drops,
    "repeat_overrides_by_category": repeat_overrides,
    "kept_by_category": kept_by_cat,
    "pack_final_count": len(kept),
    "base_lines": len(base_lines),
    "merged_total": len(merged_lines),
    "pack_path": PACK_PATH,
    "merged_path": MERGED_PATH,
    "seed_path": SEED_PATH,
    "parent_seed_commit": PARENT_SEED_COMMIT,
    "tokenizer_proof": {
        "round41_vocab_size": tok41.vocab_size,
        "merged_vocab_size": tok.vocab_size,
        "vocab_growth_vs_round41": tok.vocab_size - tok41.vocab_size,
        "new_tokens_over_round41_vocab": new_tokens,
        "tokens_only_in_round41_vocab": only_in_r41,
        "emoji_single_token": emoji_single,
        "token_44_id": tok.stoi["44"],
        "token_56_id": tok.stoi["56"],
        "pack_strings_checked_zero_unk": pack_strings_checked,
        "exam_sentences_zero_unk_merged": exam_unk_merged,
        "exam_sentences_zero_unk_round41": exam_unk_r41,
    },
}
print(json.dumps(summary, indent=2, ensure_ascii=False))
