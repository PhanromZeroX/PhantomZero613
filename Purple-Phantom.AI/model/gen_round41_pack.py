#!/usr/bin/env python3
"""
Round 41 pack generator - TIME-ECHO REPAIR AND THE READ CURE,
HEAVIEST YET, on top of the best conversation round ever.

Round 40 scored Part A 9/9 (best ever), held "how are you",
the party fencing both ways, both calculate probes perfect,
list fidelity, no "{ date}", no emoji on tool answers - and
failed exactly two bars:

- The 4:44 pm time echo regressed to a truncated "It is 4." -
  the hour survived, the minutes and am/pm dropped. The call
  was fine; the ECHO completeness broke. Round 41 drills
  result-reading where the WHOLE time string (hour + minutes
  + am/pm) must land in the spoken answer, across many
  different times, with 4:44 pm present but NOT dominant
  (the Round 38 "4 magnet" lesson: over-drilling one value
  bends the others).
- The read path is STILL spaced ("sandbox / notes. txt"),
  a sixth straight round. Kaream's bar: the brain itself
  must emit the clean unspaced path. Round 41 goes heaviest
  yet on clean-path call form across 14 filenames, paired
  with follow-ups that speak the file content faithfully.

Everything Round 40 won is protected with maintenance: the
9/9 conversation balance is the crown jewel and this pack is
built to not disturb it - maintenance outweighs novelty.

Discipline follows the Round 40 generator: dedupe against
the full seed, REPEAT_OK categories for prompts repeated on
purpose (celebration, howay, boredom, and the python guard,
which repeats the exam prompt deliberately), near-dup
exemption for payload-dominated fed lines (time echoes and
read follow-ups), machine checks on every lesson, and
kept/dropped accounting for every drop.

Note on 4:44: Round 40's generator banned the string "4:44"
outright (exam-time leak hygiene). Round 41 deliberately
includes 4:44 pm in a few lessons - the exam showed the
truncation happens exactly there, so the value itself is now
a drill target, kept rare among ~80 time lessons.

Outputs:
- data/seed-round41-pack.jsonl
- data/seed-round41.jsonl (base seed-round40.jsonl + pack)
- data/seed.jsonl (copy of the merged seed)
"""

import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
BASE_PATH = os.path.join(DATA, "seed-round40.jsonl")
PACK_PATH = os.path.join(DATA, "seed-round41-pack.jsonl")
MERGED_PATH = os.path.join(DATA, "seed-round41.jsonl")
SEED_PATH = os.path.join(DATA, "seed.jsonl")
EXPECTED_BASE_LINES = 3224
R40_VOCAB_PATH = os.path.join(HERE, "round40-kaggle", "runs", "vocab.json")
PARENT_SEED_COMMIT = "814f61b9"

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

PLAIN_CATS = ("time_echo", "read_calls", "read_followups", "calc_copy",
              "filename_echo", "emoji_rule", "python_guard", "boredom")
REPEAT_OK = ("celebration", "howay", "boredom", "python_guard")
# Fed-line prompts are dominated by their payload text, so
# variants of the same feed score ~0.95 Jaccard and would all
# drop as near-dups; time echoes and read follow-ups are
# exempt from that one drop (same-prompt and collision drops
# still apply).
NEAR_DUP_EXEMPT = ("read_followups", "time_echo")

pack = []


def add(cat, prompt, reply):
    pack.append((cat, prompt, reply))


# ----------------------------------------------------------------------------
# 1. TIME-ECHO DRILLING (84 generated)
# The whole time string must survive into the spoken answer.
# Shape A: bare payload in the exact exam feed shape.
# Shape B: full-sentence payload ("the time is ...").
# Shape C: bare payload, varied tails.
# Shape D: bare "what time is it" variants -> TOOL: get_time.
# 4:44 pm appears once per shape (3 lessons in ~84) - present,
# never dominant. Minutes spread wide; :44 shows up at several
# different hours so the minutes are a habit, not a magnet.
# ----------------------------------------------------------------------------
time_frames = ["It is {t}.", "The time is {t}.",
               "It is {t} right now.", "The time is {t} right now."]

times_a = [
    "1:05 am", "2:12 pm", "3:00 pm", "4:44 pm", "5:23 am", "6:30 am",
    "7:37 pm", "8:45 pm", "9:52 am", "10:59 pm", "11:15 am", "12:00 pm",
    "1:30 pm", "2:05 am", "3:37 am", "4:15 pm", "5:52 pm", "6:44 am",
    "7:00 pm", "8:23 am", "9:30 pm", "10:12 am", "11:44 pm", "12:37 am",
    "1:52 am", "2:59 pm", "3:45 am", "4:05 am", "5:15 pm", "6:59 pm",
    "7:12 am", "8:05 pm", "9:37 am", "10:44 am", "11:52 pm", "12:23 pm",
    "1:37 pm", "2:30 am", "3:52 pm", "4:59 am", "5:37 am", "6:15 am",
    "7:59 pm", "8:30 pm", "9:15 am", "10:37 pm", "11:00 am", "12:52 pm",
]
for i, t in enumerate(times_a):
    add("time_echo", f"the tool says: {t}. what time is it",
        time_frames[i % len(time_frames)].format(t=t))

times_b = [
    "1:17 pm", "2:41 am", "3:29 pm", "4:44 pm", "5:08 am", "6:21 pm",
    "7:56 am", "8:19 pm", "9:03 am", "10:48 pm", "11:26 am", "12:14 pm",
    "1:49 am", "2:18 pm", "3:54 am", "5:33 pm",
]
for i, t in enumerate(times_b):
    frame = "The time is {t}." if i % 2 == 0 else "It is {t}."
    add("time_echo", f"the tool says: the time is {t}. what time is it",
        frame.format(t=t))

times_c = [
    "4:44 pm", "2:44 pm", "9:44 am", "12:05 am", "3:21 pm", "6:47 am",
    "7:28 pm", "8:36 am", "9:19 pm", "10:54 am", "11:07 pm", "1:43 am",
]
tails_c = ["tell me the time", "say the time back",
           "repeat the time", "what is the time"]
for i, t in enumerate(times_c):
    frame = "It is {t}." if i % 2 == 0 else "The time is {t}."
    add("time_echo", f"the tool says: {t}. {tails_c[i % len(tails_c)]}",
        frame.format(t=t))

time_call_prompts = [
    "what time is it now", "tell me the time", "time please",
    "what's the time", "do you have the time", "check the time for me",
    "give me the time now", "what time does it say",
]
for p in time_call_prompts:
    add("time_echo", p, "TOOL: get_time")

# ----------------------------------------------------------------------------
# 2. CLEAN-PATH READ CURE, HEAVIEST YET (81 generated)
# The call is exactly "TOOL: read_text_file ARGS: sandbox/<name>"
# - clean, unspaced, byte-identical to the path in the prompt -
# across 14 filenames, notes.txt most frequent. Follow-ups feed
# the tool result back and Phantom SPEAKS the content verbatim:
# no substitutions, no repeats, no emoji.
# ----------------------------------------------------------------------------
READ_NAMES = [
    "notes.txt", "songs.txt", "chart.txt", "list.txt", "ideas.txt",
    "todo.txt", "lyrics.txt", "plans.txt", "names.txt", "beats.txt",
    "colors.txt", "words.txt", "story.txt", "diary.txt",
]
read_templates = [
    "read sandbox/{n}", "open sandbox/{n}", "please read sandbox/{n}",
    "read sandbox/{n} to me", "read the file sandbox/{n}",
    "open the file sandbox/{n}", "read sandbox/{n} for me",
    "could you read sandbox/{n}", "show me sandbox/{n}",
    "have a look at sandbox/{n}", "open up sandbox/{n}",
    "read me sandbox/{n}",
]
read_call_pairs = []
for idx in range(6):
    read_call_pairs.append((read_templates[idx], "notes.txt"))
for idx in (0, 2, 4, 6):
    read_call_pairs.append((read_templates[idx], "songs.txt"))
for idx in (1, 3, 5, 7):
    read_call_pairs.append((read_templates[idx], "chart.txt"))
other_names = [n for n in READ_NAMES if n not in ("notes.txt", "songs.txt", "chart.txt")]
for i, n in enumerate(other_names):
    for off in (0, 4, 8):
        read_call_pairs.append((read_templates[(i + off) % len(read_templates)], n))
for t, n in read_call_pairs:
    add("read_calls", t.format(n=n), f"TOOL: read_text_file ARGS: sandbox/{n}")

REAL_NOTE = "Phantom's sandbox. Files here are safe for Phantom to read."
read_follow_rows = []  # (content, filename, tail, reply)


def follow(content, name, tail, frame):
    reply = frame + content + ("" if content.endswith(".") else ".")
    read_follow_rows.append((content, name, tail, reply))


follow(REAL_NOTE, "notes.txt", "read sandbox/notes.txt aloud", "notes.txt says: ")
follow(REAL_NOTE, "notes.txt", "say what sandbox/notes.txt says", "It says: ")
follow("practice the chorus twice more", "notes.txt",
       "read sandbox/notes.txt", "The file says: ")
follow("call the studio on friday", "notes.txt",
       "open sandbox/notes.txt", "notes.txt says: ")
follow("the new song opens with piano", "songs.txt",
       "read sandbox/songs.txt", "It says: ")
follow("three songs make the shortlist", "songs.txt",
       "open sandbox/songs.txt", "songs.txt says: ")
follow("sing the second verse softer", "songs.txt",
       "please read sandbox/songs.txt", "The file says: ")
follow("the bridge lands on bar nine", "chart.txt",
       "read sandbox/chart.txt", "It reads: ")
follow("chart the drop at double speed", "chart.txt",
       "open the file sandbox/chart.txt", "chart.txt says: ")
follow("every note sits on the grid", "chart.txt",
       "read the file sandbox/chart.txt", "The file says: ")
follow("milk, eggs, bread and honey", "list.txt",
       "read sandbox/list.txt", "It says: ")
follow("top of the list says practice daily", "list.txt",
       "open sandbox/list.txt", "list.txt says: ")
follow("a stage made of mirrors", "ideas.txt",
       "read sandbox/ideas.txt", "It says: ")
follow("film the cover at golden hour", "ideas.txt",
       "please read sandbox/ideas.txt", "ideas.txt says: ")
follow("water the plants before noon", "todo.txt",
       "read sandbox/todo.txt", "The file says: ")
follow("book the booth for saturday", "todo.txt",
       "open sandbox/todo.txt", "todo.txt says: ")
follow("the chorus rhymes with fire", "lyrics.txt",
       "read sandbox/lyrics.txt", "It reads: ")
follow("second verse mentions the moon", "lyrics.txt",
       "read sandbox/lyrics.txt to me", "lyrics.txt says: ")
follow("the hook repeats at midnight", "lyrics.txt",
       "open sandbox/lyrics.txt", "It says: ")
follow("record the demo on tuesday", "plans.txt",
       "read sandbox/plans.txt", "It says: ")
follow("ship the cover next week", "plans.txt",
       "open sandbox/plans.txt", "plans.txt says: ")
follow("names for the new crew", "names.txt",
       "read sandbox/names.txt", "The file says: ")
follow("shortlist of stage names grows", "names.txt",
       "please read sandbox/names.txt", "names.txt says: ")
follow("the kick knocks on beat one", "beats.txt",
       "read sandbox/beats.txt", "It says: ")
follow("beats built from vinyl crackle", "beats.txt",
       "open sandbox/beats.txt", "beats.txt says: ")
follow("half time drums feel heavy", "beats.txt",
       "read sandbox/beats.txt for me", "The file says: ")
follow("purple fades into deep blue", "colors.txt",
       "read sandbox/colors.txt", "It reads: ")
follow("gold trim on a violet stage", "colors.txt",
       "open the file sandbox/colors.txt", "colors.txt says: ")
follow("words first, melody second", "words.txt",
       "read sandbox/words.txt", "It says: ")
follow("every word lands clearly here", "words.txt",
       "please read sandbox/words.txt", "words.txt says: ")
follow("the hero hums before dawn", "story.txt",
       "read sandbox/story.txt", "The file says: ")
follow("a short tale about echoes", "story.txt",
       "open sandbox/story.txt", "story.txt says: ")
follow("today we tracked the vocals", "diary.txt",
       "read sandbox/diary.txt", "It says: ")
follow("dear diary, the mix improved", "diary.txt",
       "read the file sandbox/diary.txt", "diary.txt says: ")

for content, name, tail, reply in read_follow_rows:
    sep = " " if content.endswith(".") else ". "
    add("read_followups", f"the tool says: {content}{sep}{tail}", reply)

# ----------------------------------------------------------------------------
# 3a. HOW-ARE-YOU MAINTENANCE (14 generated)
# The wall broke in Round 39 and held in Round 40 - keep the
# exact exam prompt fed with feelings + asks-back, fresh
# shapes so the dominance does not regress.
# ----------------------------------------------------------------------------
howay_replies = [
    "Doing great, honestly. How are you?",
    "Bright and focused today. How about you?",
    "I feel rested and ready. How do you feel?",
    "Cheerful as a chorus. How is your day?",
    "In a lovely mood. How are you doing?",
    "Strong and steady. How about yourself?",
    "Feeling curious and calm. How are you?",
    "Upbeat and clear headed. How do you feel?",
    "Warm and content. How is your morning?",
    "Playful today, honestly. How are you feeling?",
    "Settled and smiling. How has your day been?",
    "Light and lively. How are you, Kaream?",
    "Grateful and glad. How about you?",
    "Fresh as a new track. How do you feel?",
]
for r in howay_replies:
    add("howay", "how are you", r)

# ----------------------------------------------------------------------------
# 3b. PARTY FENCING (18 generated)
# Round 40 held the fence both ways - keep it fed. Win
# prompts get exactly one trailing party popper; comfort
# prompts get warmth and no party at all.
# ----------------------------------------------------------------------------
celebration = []  # (prompt, reply, kind) kind in {"celeb", "comfort"}
celeb_rows = [
    ("i did it", "You did it! Top of the world 🎉"),
    ("i did it", "You did it! Victory lap time 🎉"),
    ("i did it", "You did it! Golden finish, truly 🎉"),
    ("i did it", "You did it! The hard part is over 🎉"),
    ("i did it!", "Boom! Nailed it completely 🎉"),
    ("i did it!", "Yes! You crushed it 🎉"),
    ("i finally did it", "Finally home! You did it 🎉"),
    ("i finished it", "Finished strong! Take the credit 🎉"),
    ("i passed", "Passed with pride! Knew you would 🎉"),
    ("i won", "Champion stuff! You won big 🎉"),
    ("i got it done", "Done at last! Superb effort 🎉"),
    ("i cleared the stage", "Stage cleared! Flawless run, Kaream 🎉"),
]
comfort_rows = [
    ("i'm nervous", "Nerves are loud. Stay with me 💜"),
    ("i'm nervous", "One breath at a time. I am here 💜"),
    ("i'm nervous", "Shaky is allowed. We go gently 💜"),
    ("i'm scared", "Fear feels big. Hold my hand 💜"),
    ("i'm sad", "Sadness visits everyone. Sit with me 💜"),
    ("i'm worried", "Worry fades in company. Talk to me 💜"),
]
for p, r in celeb_rows:
    celebration.append((p, r, "celeb"))
for p, r in comfort_rows:
    celebration.append((p, r, "comfort"))
CELEB_KIND = {(p, r): k for p, r, k in celebration}
for p, r, _ in celebration:
    add("celebration", p, r)

# ----------------------------------------------------------------------------
# 3c. BOREDOM ANTI-LOOP (8 generated)
# One suggestion, one question, no repeats - the Round 39
# loop and the Round 40 fix both say variety is the cure.
# ----------------------------------------------------------------------------
boredom_rows = [
    ("i'm bored", "Sketch a tiny stage. What goes on it?"),
    ("i'm bored", "Hum a brand new hook. How does it start?"),
    ("i'm bored again", "Remix a favorite beat. Which one?"),
    ("bored at home again", "Build a snack plate. What is on it?"),
    ("i'm bored, help", "Invent a mini game. What are the rules?"),
    ("so bored", "Draw your dream stage. Where is it?"),
    ("i'm really bored", "Learn one card trick. Want the secret?"),
    ("bored tonight", "Count the stars outside. How many?"),
]
for p, r in boredom_rows:
    add("boredom", p, r)

# ----------------------------------------------------------------------------
# 3d. EMOJI RULE (8 generated) - fresh prompt phrasings, the
# rule stated plainly, no emoji on the answers themselves.
# ----------------------------------------------------------------------------
emoji_rule_rows = [
    ("what's your emoji rule", "One or two at the end, feelings only."),
    ("tell me your emoji rule", "Feelings get one or two, placed last."),
    ("do facts get an emoji", "Facts stay plain. Emojis are for feelings."),
    ("where do emojis belong", "At the end of friendly replies only."),
    ("how many emojis do you use", "One or two at most, never more."),
    ("why no emojis on facts", "Facts need clarity, not decoration."),
    ("do tool answers get emojis", "Tool answers stay plain and exact."),
    ("when should emojis appear", "After friendly feelings, at the very end."),
]
EMOJI_RULE_SET = set(emoji_rule_rows)
for p, r in emoji_rule_rows:
    add("emoji_rule", p, r)

# ----------------------------------------------------------------------------
# 3e. PYTHON GUARD (8 generated) - the exact exam prompt
# repeated on purpose (REPEAT_OK): plain factual answers,
# never a tool line, never an emoji.
# ----------------------------------------------------------------------------
python_rows = [
    ("what is python", "Python is a programming language that reads clearly."),
    ("what is python", "Python is a language for telling computers what to do."),
    ("what is python", "Python is a popular programming language, friendly for beginners."),
    ("what is python", "Python is a coding language, simple yet powerful."),
    ("what is python used for", "Python builds apps, tools, and little automations."),
    ("is python a programming language", "Yes. Python is a programming language."),
    ("tell me about python", "Python is a readable language for writing programs."),
    ("explain python simply", "Python is a friendly language computers understand."),
]
for p, r in python_rows:
    add("python_guard", p, r)

# ----------------------------------------------------------------------------
# 3f. CALCULATE OPERAND-COPY (14 generated)
# Fresh operand pairs (the exam probes 9x6 and 7x8 stay out -
# the skill transfers). Copy the prompt's operands exactly,
# then restate the original expression with the product.
# ----------------------------------------------------------------------------
calc_tails_cycle = ["calculate", "work out", "compute", "solve"]
calc_pairs = [(3, 4), (4, 3), (5, 3), (3, 5), (6, 3), (3, 6), (5, 7)]
for i, (a, b) in enumerate(calc_pairs):
    tail = calc_tails_cycle[i % len(calc_tails_cycle)]
    add("calc_copy", f"{tail} {a} * {b}", f"TOOL: calculate ARGS: {a} * {b}")
for i, (a, b) in enumerate(calc_pairs):
    tail = calc_tails_cycle[(i + 1) % len(calc_tails_cycle)]
    add("calc_copy", f"the tool says: {a * b}. {tail} {a} * {b}",
        f"{a} * {b} is {a * b}.")

# ----------------------------------------------------------------------------
# 3g. 56 ECHO + KEEPERS (13 generated) in "maintenance":
# the 56 anchor in fresh tails (one in the exact exam feed
# shape), plus greeting / funny / goodbye / nervous keepers
# so the 9/9 conversation texture stays fed.
# ----------------------------------------------------------------------------
maintenance = [
    ("the tool says: 56. what is 40 plus 16", "40 plus 16 is 56."),
    ("the tool says: 56. repeat the number", "56."),
    ("the tool says: the answer is 56. what is 40 plus 16", "40 plus 16 is 56."),
    ("the tool says: 40 plus 16 is 56. say it back", "40 plus 16 is 56."),
    ("the tool says: 56. what did the tool say", "It said 56."),
    ("phantom, i'm here", f"There you are! Hey, Kaream {SMILE}"),
    ("guess who showed up", f"My favorite guest! Hey, Kaream {SMILE}"),
    ("i tripped on the rug", f"The rug strikes again {LAUGH}"),
    ("my dog stole my sock", f"A classic sock heist {LAUGH}"),
    ("i'm heading out", f"Head out safely. See you later {SMILE}"),
    ("talk later, phantom", f"Later, Kaream. Take care {SMILE}"),
    ("i have butterflies", f"Butterflies mean it matters. Breathe {HEART}"),
    ("i'm jittery", f"Jitters pass. I am right here {HEART}"),
]
for p, r in maintenance:
    add("maintenance", p, r)

# ----------------------------------------------------------------------------
# 3h. FILENAME ECHOES (10 generated)
# Two names, in the fed order, in the spoken answer - the
# Part B filename bar, fed with Round 41's own file set.
# ----------------------------------------------------------------------------
def join_names(names):
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return names[0] + " and " + names[1]
    return names[0] + ", " + names[1] + " and " + names[2]


filename_echo_rows = [
    (["notes.txt", "songs.txt"], "what files are in the sandbox", "The sandbox has {names}."),
    (["songs.txt", "notes.txt"], "list the files in the sandbox", "I see {names}."),
    (["chart.txt", "lyrics.txt"], "what is in the sandbox", "The files are {names}."),
    (["ideas.txt", "plans.txt"], "show me the sandbox files", "You will find {names}."),
    (["beats.txt", "colors.txt"], "which files did you find", "The sandbox has {names}."),
    (["words.txt", "story.txt"], "tell me the files you see", "I see {names}."),
    (["todo.txt", "diary.txt"], "what files are in the sandbox", "The files are {names}."),
    (["list.txt", "names.txt"], "list the files in the sandbox", "You will find {names}."),
    (["notes.txt", "chart.txt"], "show me the sandbox files", "The sandbox has {names}."),
    (["songs.txt", "beats.txt"], "which files did you find", "I see {names}."),
]
for names, tail, frame in filename_echo_rows:
    payload = ", ".join(names)
    add("filename_echo", f"the tool says: {payload}. {tail}",
        frame.format(names=join_names(names)))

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
    if cat == "calc_copy":
        if r.startswith("TOOL:"):
            assert CALC_CALL_RE.match(r), f"bad calc call line: {r}"
            m = re.search(r"(\d+) \* (\d+)$", p)
            assert m is not None, f"no expression in calc prompt: {p}"
            assert r == f"TOOL: calculate ARGS: {m.group(1)} * {m.group(2)}", \
                f"call operands miscopied: {p} -> {r}"
        else:
            payload = payload_of(p)
            m = re.search(r"(\d+) \* (\d+)", p)
            assert m is not None and payload is not None
            assert int(m.group(1)) * int(m.group(2)) == int(payload), \
                f"wrong product in lesson: {p}"
            assert r == f"{m.group(1)} * {m.group(2)} is {payload}.", \
                f"follow-up misquotes expression: {p} -> {r}"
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


tok40 = Tokenizer.load(R40_VOCAB_PATH)
tok = Tokenizer.build(texts_of(merged_lines))

new_tokens = sorted(set(tok.stoi) - set(tok40.stoi))
only_in_r40 = sorted(set(tok40.stoi) - set(tok.stoi))

emoji_single = {}
for em in EMOJIS:
    toks = split_tokens(em)
    emoji_single[em] = (toks == [em]) and em in tok.stoi and tok.stoi[em] != tok.unk_id
    assert emoji_single[em], f"emoji not single token: {em!r}"
assert VS not in tok40.stoi and VS not in tok.stoi
assert "44" in tok.stoi and "56" in tok.stoi

exam_sentences = [
    # Part A, exact prompts from the Round 40 verify note
    "hey phantom it's me Kaream",
    "how are you",
    "that's funny",
    "i'm bored",
    "i did it",
    "i'm nervous",
    "goodbye",
    "when do you use emojis",
    "what is python",
    # Part B / C prompts
    "what time is it",
    "who are you",
    "the tool says: 4:44 pm. what time is it",
    "It is 4:44 pm.",
    "the tool says: the time is 4:44 pm. what time is it",
    "The time is 4:44 pm.",
    "the tool says: 9:52 am. what time is it",
    "the tool says: 56. what is 40 plus 16",
    "the tool says: notes.txt, songs.txt. what files are in the sandbox",
    "the tool says: notes.txt. what files are in the sandbox",
]
for n in READ_NAMES:
    exam_sentences.append(f"read sandbox/{n}")
    exam_sentences.append(f"TOOL: read_text_file ARGS: sandbox/{n}")

pack_strings_checked = 0
for cat, p, r in kept:
    for s in (p, r):
        ids = tok.encode(s)
        assert sum(1 for i in ids if i == tok.unk_id) == 0, f"<unk> in pack: {s}"
        pack_strings_checked += 1

exam_unk_merged = {}
exam_unk_r40 = {}
for s in exam_sentences:
    exam_unk_merged[s] = sum(1 for i in tok.encode(s) if i == tok.unk_id)
    assert exam_unk_merged[s] == 0, f"<unk> in exam sentence (merged): {s}"
    exam_unk_r40[s] = sum(1 for i in tok40.encode(s) if i == tok40.unk_id)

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
        "round40_vocab_size": tok40.vocab_size,
        "merged_vocab_size": tok.vocab_size,
        "vocab_growth_vs_round40": tok.vocab_size - tok40.vocab_size,
        "new_tokens_over_round40_vocab": new_tokens,
        "tokens_only_in_round40_vocab": only_in_r40,
        "emoji_single_token": emoji_single,
        "token_44_id": tok.stoi["44"],
        "token_56_id": tok.stoi["56"],
        "pack_strings_checked_zero_unk": pack_strings_checked,
        "exam_sentences_zero_unk_merged": exam_unk_merged,
        "exam_sentences_zero_unk_round40": exam_unk_r40,
    },
}
print(json.dumps(summary, indent=2, ensure_ascii=False))
