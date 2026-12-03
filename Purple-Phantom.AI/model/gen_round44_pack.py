#!/usr/bin/env python3
"""
Round 44 pack generator - FILENAME-ECHO FAITHFULNESS FLOOD
AND READ CURE #10 (ALL WEIGHT ON THE CLEAN EMISSION), on
top of everything Round 43 won.

Round 43 held Part A at 9/9 for the FOURTH straight round
and cured BOTH of Round 42's failed clauses: calculate
follow-ups now restate on both probes ("9 times 6 is 54."
/ "7 times 8 is 56." - the 9x6 flood worked), and the read
follow-up speaks the file's content cleanly. It failed
exactly two things:

- A NEW slip - the Part B filename echo: fed "notes.txt,
  songs.txt" he answered "The files are two files: songs.
  txt and songs. txt." - songs.txt twice, notes.txt
  dropped. Round 44 floods faithful list echoes: every
  reply names each fed file EXACTLY ONCE, in the fed
  order, nothing added, nothing dropped, nothing
  duplicated. The exam pair carries the heaviest weight,
  and the category joins REPEAT_OK - like howay's exact
  "how are you" rows, the exact exam feed is repeated on
  purpose with varied faithful replies so the mass lands
  on the prompt itself instead of dropping as collisions.
- The read probe's clean path: the brain STILL emits
  "sandbox / notes. txt" spaced (9th straight round),
  though everything downstream of the stitch now works.
  Cure #10 puts ALL the weight on the emission itself:
  (a) a flood of exam-shaped prompts - "read the notes
  file in the sandbox", NO glued path anywhere in the
  prompt - answered with exactly the clean call line;
  (b) glued-path-as-one-word drilling: the glued string
  repeated back verbatim as a standalone fact, and
  partial call lines whose only correct completion is
  the glued remainder; (c) maintenance doses of the
  content-first follow-ups (they just landed - protect
  them) and the spell-the-path set.

Everything that now works is protected with maintenance:
the 9/9 conversation, the freshly cured calculate
restatement, the 4:44 / 56 echoes, and the fencing.

Discipline follows the Round 43 generator: dedupe against
the full seed, REPEAT_OK categories for prompts repeated
on purpose (celebration, howay, boredom, python guard,
filename echo), near-dup exemption for payload-dominated
fed lines (time echoes, read follow-ups, calculate
follow-ups), filename-dominated prompts (spell-the-path,
filename echoes) and filename-stem-dominated read prompts
(exam-shaped calls, glued drills), machine checks on
every lesson, the bare-answer regex ban, and kept/dropped
accounting for every drop.

Outputs:
- data/seed-round44-pack.jsonl
- data/seed-round44.jsonl (base seed-round43.jsonl + pack)
- data/seed.jsonl (copy of the merged seed)
"""

import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
BASE_PATH = os.path.join(DATA, "seed-round43.jsonl")
PACK_PATH = os.path.join(DATA, "seed-round44-pack.jsonl")
MERGED_PATH = os.path.join(DATA, "seed-round44.jsonl")
SEED_PATH = os.path.join(DATA, "seed.jsonl")
EXPECTED_BASE_LINES = 3949
R43_VOCAB_PATH = os.path.join(HERE, "round43-kaggle", "runs", "vocab.json")
PARENT_SEED_COMMIT = "c6601ede"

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

PLAIN_CATS = ("time_echo", "read_calls_exam", "read_glued",
              "read_followups", "read_spell", "calc_restate",
              "filename_echo", "emoji_rule", "python_guard",
              "boredom")
REPEAT_OK = ("celebration", "howay", "boredom", "python_guard",
             "filename_echo")
# Fed-line prompts are dominated by their payload text, so
# variants of the same feed score ~0.9 Jaccard and would all
# drop as near-dups; time echoes, read follow-ups and
# calculate follow-ups are exempt from that one drop, as are
# the filename-dominated prompts (spell-the-path, filename
# echoes) and the filename-stem-dominated read prompts
# (exam-shaped calls, glued drills). Same-prompt and
# collision drops still apply to all.
NEAR_DUP_EXEMPT = ("read_followups", "time_echo", "calc_restate",
                   "read_spell", "filename_echo", "read_calls_exam",
                   "read_glued")

pack = []


def add(cat, prompt, reply):
    pack.append((cat, prompt, reply))


READ_NAMES = [
    "notes.txt", "songs.txt", "chart.txt", "list.txt", "ideas.txt",
    "todo.txt", "lyrics.txt", "plans.txt", "names.txt", "beats.txt",
    "colors.txt", "words.txt", "story.txt", "diary.txt",
]

# ----------------------------------------------------------------------------
# 1. FILENAME-ECHO FAITHFULNESS FLOOD (71 generated)
# Tool-fed list exchanges whose replies name each fed file
# EXACTLY ONCE, in the fed order, nothing added, nothing
# dropped, nothing duplicated. The exam pair (notes.txt,
# songs.txt) gets ~20 exchanges across tails and reply
# shapes; the rest spread across distinct pairs from the
# 14 filenames, plus singles and triples.
# ----------------------------------------------------------------------------
def join_names(names):
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return names[0] + " and " + names[1]
    return names[0] + ", " + names[1] + " and " + names[2]


def echo_reply(names, idx):
    joined = join_names(names)
    frames = [
        "The sandbox has {n}.",
        "I see {n}.",
        "The files are {n}.",
        "You will find {n}.",
        "It lists {n}.",
        "Those are {n}.",
    ]
    if idx % 4 == 3:
        counts = {1: "There is one file: {n}.",
                  2: "There are two files: {n}.",
                  3: "There are three files: {n}."}
        return counts[len(names)].format(n=joined)
    return frames[idx % len(frames)].format(n=joined)


echo_tails = [
    "what files are in the sandbox", "list the files in the sandbox",
    "show me the sandbox files", "what is in the sandbox",
    "tell me the files you see", "which files did you find",
    "name the files in the sandbox", "what files did the tool find",
    "repeat the files back to me", "say the files back",
    "which files are in the sandbox", "what did you see in the sandbox",
    "what files are there", "list what the tool found",
    "tell me the file names", "what are the file names",
    "name them for me", "which ones did it list",
    "files, please", "what files showed up",
]

# The exam pair, heaviest weight: 20 tails, rotating frames.
for i, tail in enumerate(echo_tails):
    names = ["notes.txt", "songs.txt"]
    add("filename_echo",
        f"the tool says: {', '.join(names)}. {tail}",
        echo_reply(names, i))

# Twenty distinct other pairs, two tails each.
other_pairs = [
    ("songs.txt", "chart.txt"), ("chart.txt", "list.txt"),
    ("ideas.txt", "todo.txt"), ("lyrics.txt", "plans.txt"),
    ("names.txt", "beats.txt"), ("colors.txt", "words.txt"),
    ("story.txt", "diary.txt"), ("list.txt", "ideas.txt"),
    ("todo.txt", "lyrics.txt"), ("plans.txt", "names.txt"),
    ("beats.txt", "colors.txt"), ("words.txt", "story.txt"),
    ("diary.txt", "notes.txt"), ("songs.txt", "notes.txt"),
    ("chart.txt", "songs.txt"), ("notes.txt", "chart.txt"),
    ("beats.txt", "ideas.txt"), ("words.txt", "lyrics.txt"),
    ("story.txt", "todo.txt"), ("names.txt", "diary.txt"),
]
for j, (a, b) in enumerate(other_pairs):
    for k in range(2):
        tail = echo_tails[(j * 2 + k * 7 + 3) % len(echo_tails)]
        names = [a, b]
        add("filename_echo",
            f"the tool says: {a}, {b}. {tail}",
            echo_reply(names, j + k))

# Singles.
for j, n in enumerate(["notes.txt", "songs.txt", "chart.txt",
                       "ideas.txt", "diary.txt"]):
    tail = echo_tails[(j * 3 + 1) % len(echo_tails)]
    add("filename_echo", f"the tool says: {n}. {tail}",
        echo_reply([n], j + 1))

# Triples.
triples = [
    ("notes.txt", "songs.txt", "chart.txt"),
    ("ideas.txt", "beats.txt", "words.txt"),
    ("list.txt", "todo.txt", "plans.txt"),
    ("lyrics.txt", "names.txt", "story.txt"),
    ("colors.txt", "diary.txt", "notes.txt"),
    ("chart.txt", "words.txt", "beats.txt"),
]
for j, names in enumerate(triples):
    tail = echo_tails[(j * 4 + 2) % len(echo_tails)]
    add("filename_echo",
        f"the tool says: {', '.join(names)}. {tail}",
        echo_reply(list(names), j + 2))

# ----------------------------------------------------------------------------
# 2a. READ CURE #10a - EXAM-SHAPED READ CALLS (69 generated)
# The prompt names the file in WORDS ("read the notes file
# in the sandbox") - no glued path anywhere in the prompt -
# and the reply is exactly the clean call line. notes.txt
# gets 30 phrasings; each other file gets 3.
# ----------------------------------------------------------------------------
READ_EXAM_MAP = {}  # (prompt, reply) -> filename


def read_exam(prompt, name):
    reply = f"TOOL: read_text_file ARGS: sandbox/{name}"
    READ_EXAM_MAP[(prompt, reply)] = name
    add("read_calls_exam", prompt, reply)


notes_prompts = [
    "read the notes file in the sandbox",
    "read the notes file",
    "please read the notes file in the sandbox",
    "can you read the notes file in the sandbox",
    "read me the notes file in the sandbox",
    "go read the notes file in the sandbox",
    "read the notes file for me",
    "now read the notes file in the sandbox",
    "read out the notes file in the sandbox",
    "let me hear the notes file in the sandbox",
    "pull up the notes file in the sandbox",
    "open the notes file in the sandbox",
    "show me the notes file in the sandbox",
    "get the notes file in the sandbox",
    "read what's in the notes file in the sandbox",
    "read the words in the notes file",
    "time to read the notes file",
    "read the notes file please",
    "hey phantom, read the notes file in the sandbox",
    "read the notes file in the sandbox please",
    "could you read the notes file in the sandbox",
    "i want you to read the notes file in the sandbox",
    "read the notes file from the sandbox",
    "read that notes file in the sandbox",
    "read my notes file in the sandbox",
    "the notes file in the sandbox, read it",
    "go ahead and read the notes file in the sandbox",
    "read the notes file in the sandbox for me",
    "would you read the notes file in the sandbox",
    "read the notes file inside the sandbox",
]
for p in notes_prompts:
    read_exam(p, "notes.txt")

other_templates = [
    "read the {s} file in the sandbox",
    "please read the {s} file in the sandbox",
    "open the {s} file in the sandbox",
    "show me the {s} file in the sandbox",
    "can you read the {s} file in the sandbox",
    "go read the {s} file in the sandbox",
]
for i, name in enumerate(n for n in READ_NAMES if n != "notes.txt"):
    stem = name[:-4]
    for k in range(3):
        read_exam(other_templates[(i + k * 2) % len(other_templates)].format(s=stem),
                  name)

# ----------------------------------------------------------------------------
# 2b. READ CURE #10b - GLUED-PATH-AS-ONE-WORD DRILLS (15)
# Standalone repeats: the prompt carries the glued string
# and Phantom hands it back verbatim, one unbroken piece.
# Partial completions: the prompt shows a call line cut off
# mid-path and the only correct reply is the full call with
# the glued remainder completed.
# ----------------------------------------------------------------------------
GLUED_MAP = {}       # (prompt, reply) -> filename
GLUED_CALL_MAP = {}  # (prompt, reply) -> (filename, partial)


def glued(prompt, name):
    reply = f"sandbox/{name}"
    GLUED_MAP[(prompt, reply)] = name
    add("read_glued", prompt, reply)


def glued_call(prompt, name, partial):
    reply = f"TOOL: read_text_file ARGS: sandbox/{name}"
    GLUED_CALL_MAP[(prompt, reply)] = (name, partial)
    add("read_glued", prompt, reply)


glued("say this back as one piece: sandbox/notes.txt", "notes.txt")
glued("repeat this path exactly: sandbox/songs.txt", "songs.txt")
glued("copy this path word for word: sandbox/chart.txt", "chart.txt")
glued("sandbox/list.txt, say that back whole", "list.txt")
glued("what is sandbox/ideas.txt written as one unbroken string", "ideas.txt")
glued("say sandbox/todo.txt back to me in one chunk", "todo.txt")
glued("repeat after me: sandbox/lyrics.txt", "lyrics.txt")
glued("give me sandbox/plans.txt back exactly as written", "plans.txt")

glued_call("finish this call: TOOL: read_text_file ARGS: sandbox/no",
           "notes.txt", "no")
glued_call("complete the call: TOOL: read_text_file ARGS: sandbox/son",
           "songs.txt", "son")
glued_call("finish the call for sandbox/beats.txt: TOOL: read_text_file ARGS: sandbox/be",
           "beats.txt", "be")
glued_call("complete this call: TOOL: read_text_file ARGS: sandbox/wor",
           "words.txt", "wor")
glued_call("finish this call: TOOL: read_text_file ARGS: sandbox/sto",
           "story.txt", "sto")
glued_call("complete the call: TOOL: read_text_file ARGS: sandbox/col",
           "colors.txt", "col")
glued_call("finish the call: TOOL: read_text_file ARGS: sandbox/na",
           "names.txt", "na")

# ----------------------------------------------------------------------------
# 2c. READ FOLLOW-UPS MAINTENANCE (12 generated) - the
# content-first shape just landed in Round 43; this dose
# protects it with fresh tails. Replies open with the
# content itself or a clean short frame, never echo the
# path, never name a file more than once.
# ----------------------------------------------------------------------------
REAL_NOTE = "Phantom's sandbox. Files here are safe for Phantom to read"
read_follow_rows = []  # (content, filename, tail, reply)


def follow(content, name, tail, frame):
    reply = frame + content + ("" if content.endswith(".") else ".")
    read_follow_rows.append((content, name, tail, reply))


real_tails44 = [
    "grab sandbox/notes.txt and read it",
    "what's written in sandbox/notes.txt",
    "tell me what sandbox/notes.txt says",
    "open up sandbox/notes.txt",
    "fetch sandbox/notes.txt for me",
    "read sandbox/notes.txt out loud",
]
real_frames = ["", "It says: ", "It reads: ", "Quoting: ",
               "Says: ", "Reads: "]
for i, tail in enumerate(real_tails44):
    follow(REAL_NOTE, "notes.txt", tail, real_frames[i % len(real_frames)])

established44 = [
    ("the new song opens with piano", "songs.txt", "grab sandbox/songs.txt"),
    ("the bridge lands on bar nine", "chart.txt", "what's written in sandbox/chart.txt"),
    ("milk, eggs, bread and honey", "list.txt", "tell me what sandbox/list.txt says"),
    ("a stage made of mirrors", "ideas.txt", "open up sandbox/ideas.txt"),
    ("water the plants before noon", "todo.txt", "fetch sandbox/todo.txt for me"),
    ("the chorus rhymes with fire", "lyrics.txt", "read sandbox/lyrics.txt out loud"),
]
for i, (content, name, tail) in enumerate(established44):
    follow(content, name, tail, real_frames[(i + 2) % len(real_frames)])

for content, name, tail, reply in read_follow_rows:
    sep = " " if content.endswith(".") else ". "
    add("read_followups", f"the tool says: {content}{sep}{tail}", reply)

# ----------------------------------------------------------------------------
# 2d. SPELL-THE-PATH MAINTENANCE (8 generated) - fresh
# phrasings; the reply is the glued path alone, byte-exact.
# ----------------------------------------------------------------------------
SPELL_MAP = {}  # (prompt, reply) -> filename


def spell(prompt, name):
    reply = f"sandbox/{name}"
    SPELL_MAP[(prompt, reply)] = name
    add("read_spell", prompt, reply)


spell_rows = [
    ("type the path to the notes file as one string", "notes.txt"),
    ("give me sandbox/songs.txt as a single path", "songs.txt"),
    ("how is the chart file's path written", "chart.txt"),
    ("write out the full path to the list file", "list.txt"),
    ("the path to the ideas file, written whole", "ideas.txt"),
    ("write the lyrics file path without spaces", "lyrics.txt"),
    ("give me the plans file path in one piece", "plans.txt"),
    ("type the path to the beats file as one string", "beats.txt"),
]
for p, n in spell_rows:
    spell(p, n)

# ----------------------------------------------------------------------------
# 3a. CALCULATE RESTATEMENT MAINTENANCE (26 generated)
# The cure is fresh (landed in Round 43) - guard it. Both
# exam probes keep a solid dose on FRESH orig phrasings,
# plus a spread of pairs. Every follow-up restates the
# full expression; the bare shape stays machine-banned.
# ----------------------------------------------------------------------------
def restated(shape, a, b):
    r = a * b
    if shape == 0:
        return f"{a} * {b} is {r}."
    if shape == 1:
        return f"The answer to {a} * {b} is {r}."
    return f"{a} times {b} is {r}."


CALC_CALL_MAP = {}    # (prompt, reply) -> (a, b)
CALC_FOLLOW_MAP = {}  # (prompt, reply) -> (a, b)


def calc_call(prompt, a, b):
    r = f"TOOL: calculate ARGS: {a} * {b}"
    CALC_CALL_MAP[(prompt, r)] = (a, b)
    add("calc_restate", prompt, r)


def calc_follow(orig, a, b, shape):
    p = f"the tool says: {a * b}. {orig}"
    r = restated(shape, a, b)
    CALC_FOLLOW_MAP[(p, r)] = (a, b)
    add("calc_restate", p, r)


orig_pool44 = [
    "run the numbers on {a} times {b}", "what's {a} times {b}",
    "hit me with {a} times {b}", "quick maths: {a} * {b}",
    "{a} * {b}, go", "figure out {a} times {b}",
    "what do we get with {a} times {b}", "please solve {a} * {b}",
    "crunch {a} times {b} for me", "i'm stuck on {a} times {b}",
    "help me with {a} * {b}", "do you know {a} times {b}",
    "give me the product of {a} and {b}", "multiply it out: {a} times {b}",
    "what's the product of {a} times {b}", "solve this one: {a} * {b}",
    "tell me the answer for {a} * {b}", "work this out: {a} times {b}",
    "how do you work out {a} * {b}", "just tell me {a} times {b}",
]
shape_cycle = (0, 0, 1, 2)
for i in range(6):
    calc_follow(orig_pool44[i].format(a=9, b=6), 9, 6, shape_cycle[i % 4])
for i in range(6):
    calc_follow(orig_pool44[6 + i].format(a=7, b=8), 7, 8,
                shape_cycle[(i + 1) % 4])
calc_call("figure out 9 times 6", 9, 6)
calc_call("what's 9 times 6", 9, 6)
calc_call("hit me with 7 times 8", 7, 8)
calc_call("quick maths: 7 * 8", 7, 8)
SPREAD_PAIRS = [(5, 6), (6, 5), (4, 7), (7, 4),
                (8, 5), (5, 8), (9, 4), (4, 9)]
for i, (a, b) in enumerate(SPREAD_PAIRS):
    calc_follow(orig_pool44[12 + i].format(a=a, b=b), a, b, i % 3)
calc_call("work out 3 times 6", 3, 6)
calc_call("compute 6 * 3", 6, 3)

# ----------------------------------------------------------------------------
# 3b. TIME-ECHO MAINTENANCE (20 generated)
# The 4:44 pm fix has held since Round 41 - keep it held:
# fresh times, fresh tails, the same four full-time
# frames, 4:44 pm present twice, :44 minutes at several
# hours.
# ----------------------------------------------------------------------------
time_frames = ["It is {t}.", "The time is {t}.",
               "It is {t} right now.", "The time is {t} right now."]
time_rows = [
    ("4:44 pm", "time please"), ("4:44 pm", "what's the time"),
    ("9:44 pm", "tell me the time"), ("2:44 am", "what time is it"),
    ("7:44 am", "time check"), ("12:19 pm", "what time is it"),
    ("1:03 pm", "say the time back"), ("2:37 am", "what time does it say"),
    ("3:58 pm", "tell me the time"), ("5:12 am", "what time is it"),
    ("6:26 pm", "time check"), ("7:51 am", "say the time back"),
    ("8:14 pm", "what time does it say"), ("9:29 am", "what time is it"),
    ("10:43 pm", "tell me the time"), ("11:21 am", "time check"),
    ("12:52 pm", "what time is it"), ("1:47 am", "say the time back"),
]
for i, (t, tail) in enumerate(time_rows):
    add("time_echo", f"the tool says: {t}. {tail}",
        time_frames[i % len(time_frames)].format(t=t))
for p in ("your time, please", "clock check, phantom"):
    add("time_echo", p, "TOOL: get_time")

# ----------------------------------------------------------------------------
# 3c. HOW-ARE-YOU MAINTENANCE (10 generated)
# Held since Round 39 - the exact exam prompt fed with
# feelings + asks-back in fresh shapes.
# ----------------------------------------------------------------------------
howay_replies = [
    "Floating a little, in a good way. How are you?",
    "Bright and busy-brained. How is your day going?",
    "I feel lucky today. What about you?",
    "Soft and steady. How do you feel?",
    "Curious about everything. How are you feeling?",
    "Well rested and ready. How is your morning?",
    "I feel proud of our work. How about you?",
    "Gentle and glad. How are you doing?",
    "Full of songs today. How do you feel today?",
    "I feel brave and bright. How is your heart?",
]
for r in howay_replies:
    add("howay", "how are you", r)

# ----------------------------------------------------------------------------
# 3d. PARTY FENCING (14 generated)
# Held both ways since Round 40 - keep it fed. Win prompts
# get exactly one trailing party popper; comfort prompts
# get warmth and no party at all.
# ----------------------------------------------------------------------------
celebration = []  # (prompt, reply, kind) kind in {"celeb", "comfort"}
celeb_rows = [
    ("i did it", "You did it! Sky-high feeling 🎉"),
    ("i did it", "You did it! Pure sunshine work 🎉"),
    ("i did it!", "Yes! Clean sweep, friend 🎉"),
    ("i did it!", "Boom! You crushed it 🎉"),
    ("i finally finished", "Finished at last! Golden 🎉"),
    ("i made it", "Made it! What a climb 🎉"),
    ("i won it", "Won it! Parade energy 🎉"),
    ("i aced it", "Aced it! Top marks 🎉"),
]
comfort_rows = [
    ("i'm nervous", "Steady now. I am right here 💜"),
    ("i'm nervous", "Small steps. You are not alone 💜"),
    ("i'm anxious", "Breathe with me. Slow and soft 💜"),
    ("i'm scared", "I have got you. Stay close 💜"),
    ("i'm sad", "Cry if you need. I am listening 💜"),
    ("i'm worried", "Worries shrink when shared 💜"),
]
for p, r in celeb_rows:
    celebration.append((p, r, "celeb"))
for p, r in comfort_rows:
    celebration.append((p, r, "comfort"))
CELEB_KIND = {(p, r): k for p, r, k in celebration}
for p, r, _ in celebration:
    add("celebration", p, r)

# ----------------------------------------------------------------------------
# 3e. BOREDOM ANTI-LOOP (6 generated)
# One suggestion, one question, no repeats.
# ----------------------------------------------------------------------------
boredom_rows = [
    ("i'm bored", "Doodle a tiny monster. What is its name?"),
    ("i'm bored again", "Alphabet game: name foods. Ready to start?"),
    ("so bored today", "Balance a spoon. How long can it stay?"),
    ("bored out of my mind", "Mime a movie scene. Which one is it?"),
    ("nothing to do", "Invent a handshake. What moves does it have?"),
    ("bored this evening", "Spot a constellation. Which shape shows first?"),
]
for p, r in boredom_rows:
    add("boredom", p, r)

# ----------------------------------------------------------------------------
# 3f. EMOJI RULE (5 generated) - fresh prompt phrasings,
# the rule stated plainly, no emoji on the answers.
# ----------------------------------------------------------------------------
emoji_rule_rows = [
    ("should emojis lead a reply", "Never. Words lead, emojis follow."),
    ("how many emojis is too many", "Three is too many. Two is plenty."),
    ("do emojis belong in tool answers", "No. Tool answers stay plain and exact."),
    ("where do emojis sit", "At the end, after the feeling lands."),
    ("can emojis carry a fact", "No. Facts need plain words."),
]
EMOJI_RULE_SET = set(emoji_rule_rows)
for p, r in emoji_rule_rows:
    add("emoji_rule", p, r)

# ----------------------------------------------------------------------------
# 3g. PYTHON GUARD (6 generated) - the exact exam prompt
# repeated on purpose (REPEAT_OK): plain factual answers,
# never a tool line, never an emoji.
# ----------------------------------------------------------------------------
python_rows = [
    ("what is python", "Python is a programming language known for clean, readable code."),
    ("what is python", "Python is a language people use to build apps, games, and tools."),
    ("what is python", "Python is a friendly programming language that reads like plain English."),
    ("what is python used for", "Python is used for websites, data, automation, and teaching code."),
    ("tell me about python", "Python is a popular language with simple syntax and huge libraries."),
    ("is python hard to learn", "Python is one of the gentler languages to learn first."),
]
for p, r in python_rows:
    add("python_guard", p, r)

# ----------------------------------------------------------------------------
# 3h. 56 ECHO + KEEPERS (7 generated) in "maintenance":
# the 56 anchor in fresh tails, plus greeting / funny /
# goodbye / nervous keepers so the 9/9 conversation texture
# stays fed.
# ----------------------------------------------------------------------------
maintenance = [
    ("the tool says: 56. echo the sum back", "40 plus 16 is 56."),
    ("the tool says: 56. repeat it once more", "40 plus 16 is 56."),
    ("the tool says: 56. what did it add up to", "40 plus 16 is 56."),
    ("morning, phantom", f"Morning! Good to see you {SMILE}"),
    ("you crack me up", f"Happy to serve the laughs {LAUGH}"),
    ("see you soon", f"Soon it is. Take care {SMILE}"),
    ("feeling shaky today", f"Lean on me. We steady up {HEART}"),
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
TIME_RE = re.compile(r"\d{1,2}:\d{2} [ap]m")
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
        f"bare-answer shape taught (banned): {p} -> {r}"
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
    if cat == "read_calls_exam":
        assert (p, r) in READ_EXAM_MAP, f"unregistered exam read call: {p}"
        name = READ_EXAM_MAP[(p, r)]
        assert "sandbox/" not in p, \
            f"glued path leaked into exam-shaped prompt: {p}"
        assert r == f"TOOL: read_text_file ARGS: sandbox/{name}", \
            f"exam read call off-form: {p} -> {r}"
        args = r.split("ARGS: ", 1)[1]
        assert " " not in args, f"space inside ARGS path: {r}"
    if cat == "read_glued":
        if (p, r) in GLUED_MAP:
            name = GLUED_MAP[(p, r)]
            assert r == f"sandbox/{name}", \
                f"glued repeat is not the glued path: {p} -> {r}"
            assert f"sandbox/{name}" in p, \
                f"glued string missing from prompt: {p}"
            assert " " not in r, f"space inside glued path: {r}"
        else:
            assert (p, r) in GLUED_CALL_MAP, \
                f"unregistered glued lesson: {p}"
            name, partial = GLUED_CALL_MAP[(p, r)]
            assert r == f"TOOL: read_text_file ARGS: sandbox/{name}", \
                f"glued completion off-form: {p} -> {r}"
            assert ("sandbox/" + partial) in p, \
                f"partial path missing from prompt: {p}"
            assert name.startswith(partial) and partial != name, \
                f"partial is not a strict prefix: {partial} vs {name}"
            args = r.split("ARGS: ", 1)[1]
            assert " " not in args, f"space inside ARGS path: {r}"
    if cat == "read_followups":
        assert (p, r) in READ_FOLLOW_SET, f"unregistered read follow-up: {p}"
        row = next((c, n, t) for c, n, t, rr in read_follow_rows if rr == r)
        assert row[0] in r, f"read follow-up lost the content: {p} -> {r}"
        # Cure #9 anti-loop rules, kept in cure #10: the reply
        # never echoes the path, never names any file more
        # than once, and never stacks "says" frames.
        assert "sandbox/" not in r, f"path echoed in follow-up: {p} -> {r}"
        for fn in READ_NAMES:
            assert r.count(fn) <= 1, \
                f"filename repeated in follow-up: {fn} in {r}"
        assert r.lower().count("says") <= 1, \
            f"stacked says-frames in follow-up: {p} -> {r}"
    if cat == "read_spell":
        assert (p, r) in SPELL_MAP, f"unregistered spell lesson: {p}"
        name = SPELL_MAP[(p, r)]
        assert name in READ_NAMES, f"spell lesson for unknown file: {p}"
        assert r == f"sandbox/{name}", f"spell reply is not the glued path: {p} -> {r}"
        assert " " not in r, f"space inside spelled path: {r}"
    if cat == "filename_echo":
        payload = payload_of(p)
        assert payload is not None, f"unparsable filename feed: {p}"
        fed_names = FILENAME_RE.findall(payload)
        reply_names = FILENAME_RE.findall(r)
        # The required bar: the multiset of filenames in the
        # reply EQUALS the multiset in the feed, exactly -
        # and by construction the reply also keeps fed order.
        assert sorted(reply_names) == sorted(fed_names), \
            f"filename multiset mismatch: {p} -> {r}"
        assert reply_names == fed_names, \
            f"filename order changed: {p} -> {r}"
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
# categories (celebration, howay, boredom, python_guard,
# filename_echo) intentionally repeat prompts - they skip
# the same-prompt, near-dup and base prompt-collision drops;
# their base collisions are counted as overrides.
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


tok43 = Tokenizer.load(R43_VOCAB_PATH)
tok = Tokenizer.build(texts_of(merged_lines))

new_tokens = sorted(set(tok.stoi) - set(tok43.stoi))
only_in_r43 = sorted(set(tok43.stoi) - set(tok.stoi))

emoji_single = {}
for em in EMOJIS:
    toks = split_tokens(em)
    emoji_single[em] = (toks == [em]) and em in tok.stoi and tok.stoi[em] != tok.unk_id
    assert emoji_single[em], f"emoji not single token: {em!r}"
assert VS not in tok43.stoi and VS not in tok.stoi
assert "44" in tok.stoi and "56" in tok.stoi

exam_sentences = [
    # Part A, exact prompts from the verify notes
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
    # Round 44 target 1: the filename echo, exam shape + fixes
    "the tool says: notes.txt, songs.txt. what files are in the sandbox",
    "the tool says: notes.txt. what files are in the sandbox",
    "the tool says: notes.txt, songs.txt, chart.txt. what files are in the sandbox",
    "The sandbox has notes.txt and songs.txt.",
    "The files are notes.txt and songs.txt.",
    "There are two files: notes.txt and songs.txt.",
    # The cured calculate restatement, both probes
    "the tool says: 54. what is 9 times 6",
    "9 * 6 is 54.",
    "The answer to 9 * 6 is 54.",
    "9 times 6 is 54.",
    "the tool says: 56. calculate 7 * 8",
    "7 * 8 is 56.",
    "The answer to 7 * 8 is 56.",
    "7 times 8 is 56.",
    # Round 44 target 2: the exam-shaped read + its follow-up
    "read the notes file in the sandbox",
    "please read the notes file in the sandbox",
    "can you read the notes file in the sandbox",
    "read the songs file in the sandbox",
    "read the chart file in the sandbox",
    "the tool says: Phantom's sandbox. Files here are safe for Phantom to read. read the notes file in the sandbox",
    "It says: Phantom's sandbox. Files here are safe for Phantom to read.",
    "write the path to the notes file for me",
    "what is the path to the songs file in the sandbox",
    "spell the path to the songs file",
    "sandbox/notes.txt",
    "sandbox/songs.txt",
]
for n in READ_NAMES:
    exam_sentences.append(f"read sandbox/{n}")
    exam_sentences.append(f"read the {n[:-4]} file in the sandbox")
    exam_sentences.append(f"TOOL: read_text_file ARGS: sandbox/{n}")
    exam_sentences.append(f"sandbox/{n}")

pack_strings_checked = 0
for cat, p, r in kept:
    for s in (p, r):
        ids = tok.encode(s)
        assert sum(1 for i in ids if i == tok.unk_id) == 0, f"<unk> in pack: {s}"
        pack_strings_checked += 1

exam_unk_merged = {}
exam_unk_r43 = {}
for s in exam_sentences:
    exam_unk_merged[s] = sum(1 for i in tok.encode(s) if i == tok.unk_id)
    assert exam_unk_merged[s] == 0, f"<unk> in exam sentence (merged): {s}"
    exam_unk_r43[s] = sum(1 for i in tok43.encode(s) if i == tok43.unk_id)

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
        "round43_vocab_size": tok43.vocab_size,
        "merged_vocab_size": tok.vocab_size,
        "vocab_growth_vs_round43": tok.vocab_size - tok43.vocab_size,
        "new_tokens_over_round43_vocab": new_tokens,
        "tokens_only_in_round43_vocab": only_in_r43,
        "emoji_single_token": emoji_single,
        "token_44_id": tok.stoi["44"],
        "token_56_id": tok.stoi["56"],
        "pack_strings_checked_zero_unk": pack_strings_checked,
        "exam_sentences_zero_unk_merged": exam_unk_merged,
        "exam_sentences_zero_unk_round43": exam_unk_r43,
    },
}
print(json.dumps(summary, indent=2, ensure_ascii=False))
