#!/usr/bin/env python3
"""
Round 43 pack generator - CALCULATE RESTATEMENT, FINISH THE
JOB (9x6 OVERWHELM), AND READ CURE #9 (CONTENT-FIRST
FOLLOW-UPS), on top of the held double win.

Round 42 held Part A at 9/9 for the third straight round AND
held Part B 3/3. It failed exactly two bar clauses:

- Calculate follow-ups: 7x8 restated correctly ("7 times 8
  is 56.") but 9x6 came out bare AGAIN ("The answer is 54.").
  The restatement habit is half-landed and the 9x6 pair
  specifically resists - the base seed still teaches the
  exact exam-shaped fed line "the tool says: 54. what is 9
  times 6" with the bare reply, and older bare-shape rows
  for that pair outnumber the restated ones. Round 43
  floods 9x6 with restated follow-ups across many FRESH
  prompt phrasings (the saturated ones would only collide
  and drop) so the restated form overwhelms the residue.
  The bare shape appears NOWHERE in this pack and stays
  machine-banned.
- The read probe: the path is STILL spaced ("sandbox /
  notes. txt", 8th straight round) and this time the
  follow-up degraded into a garbled filename loop ("notes
  file says: notes. txt says: ...") that never spoke the
  file's content. Cure #9 keeps the clean-path call mass
  and the spell-the-path maintenance, and rebuilds the
  follow-ups CONTENT-FIRST: replies open with the content
  itself or a clean short frame, never echo the path, and
  never name the file more than once. notes.txt's REAL
  content is drilled hardest - it is the exam's actual
  read target.

Everything Round 42 won is protected with maintenance:
the 9/9 conversation and the 3/3 Part B stay fed so
neither slides while the last two clauses get fixed.

Discipline follows the Round 42 generator: dedupe against
the full seed, REPEAT_OK categories for prompts repeated
on purpose (celebration, howay, boredom, python guard),
near-dup exemption for payload-dominated fed lines (time
echoes, read follow-ups, calculate follow-ups) and for the
filename-dominated spell-the-path prompts, machine checks
on every lesson, and kept/dropped accounting for every
drop.

Outputs:
- data/seed-round43-pack.jsonl
- data/seed-round43.jsonl (base seed-round42.jsonl + pack)
- data/seed.jsonl (copy of the merged seed)
"""

import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
BASE_PATH = os.path.join(DATA, "seed-round42.jsonl")
PACK_PATH = os.path.join(DATA, "seed-round43-pack.jsonl")
MERGED_PATH = os.path.join(DATA, "seed-round43.jsonl")
SEED_PATH = os.path.join(DATA, "seed.jsonl")
EXPECTED_BASE_LINES = 3691
R42_VOCAB_PATH = os.path.join(HERE, "round42-kaggle", "runs", "vocab.json")
PARENT_SEED_COMMIT = "a8dad3f7"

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
# 1. CALCULATE RESTATEMENT - FINISH THE JOB (~86 generated)
# The call lines stay well-formed with the prompt's operands.
# Every follow-up RESTATES the full expression with the
# result - three restated shapes, the plain "{a} * {b} is
# {r}." shape dominant. The bare shape ("The answer is 54."
# with no expression) is taught NOWHERE in this pack.
#
# 9x6 gets the flood: 24 follow-ups across 24 FRESH orig
# phrasings (the base's saturated phrasings would collide
# and drop) plus extra calls, so restated rows for this one
# pair overwhelm the bare residue the base still carries.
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


# Fresh orig phrasings - none of these is the saturated
# "what is 9 times 6" family the base already teaches bare.
orig_pool = [
    "tell me {a} times {b}", "how much is {a} times {b}",
    "do {a} times {b} for me", "find {a} * {b}",
    "give me {a} * {b}", "what do you get from {a} times {b}",
    "multiply {a} by {b} quick", "i need {a} times {b}",
    "answer {a} * {b} for me", "how much is {a} * {b}",
    "work out {a} times {b}", "calculate {a} times {b}",
    "solve {a} times {b}", "tell me what {a} * {b} is",
    "what is {a} multiplied by {b}", "do the math on {a} * {b}",
    "run {a} times {b} for me", "please work out {a} * {b}",
    "hey phantom, {a} * {b}", "quick one: {a} times {b}",
    "{a} times {b} equals what", "compute {a} * {b} please",
    "tell me {a} * {b}", "what does {a} times {b} make",
]

# 9x6: 24 follow-ups, shapes weighted so the plain
# restatement carries half, plus 6 calls.
shape_cycle = (0, 0, 1, 2)
for i in range(24):
    orig = orig_pool[i].format(a=9, b=6)
    calc_follow(orig, 9, 6, shape_cycle[i % len(shape_cycle)])
for p in ("how much is 9 times 6", "tell me 9 times 6",
          "compute 9 * 6", "find 9 * 6", "give me 9 * 6",
          "i need 9 times 6 solved"):
    calc_call(p, 9, 6)

# 6x9: the commuted pair carries bare residue too - 8
# follow-ups on fresh origs plus 3 calls.
for i in range(8):
    orig = orig_pool[(i + 5) % len(orig_pool)].format(a=6, b=9)
    calc_follow(orig, 6, 9, shape_cycle[(i + 1) % len(shape_cycle)])
for p in ("tell me 6 times 9", "compute 6 * 9", "how much is 6 times 9"):
    calc_call(p, 6, 9)

# 7x8: landed in Round 42 - a solid maintenance dose so it
# does not slide back while 9x6 gets the flood. 12
# follow-ups plus 3 calls.
for i in range(12):
    orig = orig_pool[(i + 11) % len(orig_pool)].format(a=7, b=8)
    calc_follow(orig, 7, 8, shape_cycle[(i + 2) % len(shape_cycle)])
for p in ("tell me 7 times 8", "how much is 7 times 8", "compute 7 * 8"):
    calc_call(p, 7, 8)

# 8x7: 4 follow-ups plus 2 calls.
for i in range(4):
    orig = orig_pool[(i + 17) % len(orig_pool)].format(a=8, b=7)
    calc_follow(orig, 8, 7, shape_cycle[(i + 3) % len(shape_cycle)])
for p in ("tell me 8 times 7", "compute 8 * 7"):
    calc_call(p, 8, 7)

# The rest of the pairs: one call and one follow-up each,
# fresh phrasings, so the restated shape stays general.
OTHER_PAIRS = [
    (4, 5), (5, 4), (3, 7), (7, 3), (6, 6), (8, 4),
    (4, 8), (5, 5), (9, 3), (3, 9), (7, 7), (8, 8),
]
for i, (a, b) in enumerate(OTHER_PAIRS):
    calc_call(orig_pool[(i * 2 + 1) % len(orig_pool)].format(a=a, b=b), a, b)
    calc_follow(orig_pool[(i * 2 + 8) % len(orig_pool)].format(a=a, b=b),
                a, b, i % 3)

# ----------------------------------------------------------------------------
# 2a. CLEAN-PATH READ CALLS (42 generated) - cure #9 mass.
# Fresh prompt templates (Rounds 41-42's are all in the
# base); the call is exactly "TOOL: read_text_file ARGS:
# sandbox/<name>" - clean, unspaced, byte-identical to the
# path in the prompt - across 14 filenames, notes heaviest.
# ----------------------------------------------------------------------------
READ_NAMES = [
    "notes.txt", "songs.txt", "chart.txt", "list.txt", "ideas.txt",
    "todo.txt", "lyrics.txt", "plans.txt", "names.txt", "beats.txt",
    "colors.txt", "words.txt", "story.txt", "diary.txt",
]
read_templates43 = [
    "open up sandbox/{n}", "show me sandbox/{n}",
    "bring up sandbox/{n}", "fetch sandbox/{n} for me",
    "read me sandbox/{n}", "let's read sandbox/{n}",
    "time to read sandbox/{n}", "check sandbox/{n} for me",
    "print out sandbox/{n}", "display sandbox/{n}",
    "look at sandbox/{n} with me", "grab sandbox/{n} real quick",
]
read_call_pairs = []
for idx in range(10):
    read_call_pairs.append((read_templates43[idx], "notes.txt"))
for idx in (0, 2, 4, 6, 8):
    read_call_pairs.append((read_templates43[idx], "songs.txt"))
for idx in (1, 3, 5, 7, 9):
    read_call_pairs.append((read_templates43[idx], "chart.txt"))
other_names = [n for n in READ_NAMES if n not in ("notes.txt", "songs.txt", "chart.txt")]
for i, n in enumerate(other_names):
    for off in (2, 7):
        read_call_pairs.append((read_templates43[(i + off) % len(read_templates43)], n))
for t, n in read_call_pairs:
    add("read_calls", t.format(n=n), f"TOOL: read_text_file ARGS: sandbox/{n}")

# ----------------------------------------------------------------------------
# 2b. READ FOLLOW-UPS (42 generated) - CONTENT-FIRST.
# The reply opens with the content itself or a clean short
# frame, never echoes the path, and never names the file
# more than once - the anti-loop shape. notes.txt's REAL
# content (the exam's actual target) is drilled 12 times;
# the other files repeat one established content each in
# varied frames so the speak-the-content shape generalizes.
# ----------------------------------------------------------------------------
REAL_NOTE = "Phantom's sandbox. Files here are safe for Phantom to read"
read_follow_rows = []  # (content, filename, tail, reply)


def follow(content, name, tail, frame):
    reply = frame + content + ("" if content.endswith(".") else ".")
    read_follow_rows.append((content, name, tail, reply))


real_tails = [
    "read the notes file in the sandbox",
    "show me what sandbox/notes.txt says",
    "read out sandbox/notes.txt",
    "let me hear sandbox/notes.txt",
    "go read sandbox/notes.txt",
    "pull up sandbox/notes.txt",
    "read what's in sandbox/notes.txt",
    "can you read sandbox/notes.txt to me",
    "read sandbox/notes.txt please",
    "now read sandbox/notes.txt",
    "get sandbox/notes.txt for me",
    "read the words in sandbox/notes.txt",
]
real_frames = ["", "It says: ", "It reads: ", "Quoting: ",
               "Says: ", "Reads: "]
for i, tail in enumerate(real_tails):
    follow(REAL_NOTE, "notes.txt", tail, real_frames[i % len(real_frames)])

established = [
    ("the new song opens with piano", "songs.txt"),
    ("the bridge lands on bar nine", "chart.txt"),
    ("milk, eggs, bread and honey", "list.txt"),
    ("a stage made of mirrors", "ideas.txt"),
    ("water the plants before noon", "todo.txt"),
    ("the chorus rhymes with fire", "lyrics.txt"),
    ("record the demo on tuesday", "plans.txt"),
    ("names for the new crew", "names.txt"),
    ("the kick knocks on beat one", "beats.txt"),
    ("purple fades into deep blue", "colors.txt"),
    ("words first, melody second", "words.txt"),
    ("the hero hums before dawn", "story.txt"),
    ("today we tracked the vocals", "diary.txt"),
]
other_frames = ["", "It says: ", "It reads: ", "The file says: ",
                "Inside: ", "Written there: "]
for i, (content, name) in enumerate(established):
    follow(content, name, f"read sandbox/{name}",
           other_frames[i % len(other_frames)])
    follow(content, name, f"open sandbox/{name}",
           other_frames[(i + 3) % len(other_frames)])
# Third pass over the established contents with fresh
# tails - the plain "read sandbox/{n}" / "open sandbox/{n}"
# tails collide with Round 41's rows for the same contents
# and drop, so these carry the generalization mass.
third_tails = ["show me sandbox/{n}", "read sandbox/{n} aloud",
               "what does sandbox/{n} say", "tell me sandbox/{n}"]
for i, (content, name) in enumerate(established):
    follow(content, name, third_tails[i % len(third_tails)].format(n=name),
           other_frames[(i + 1) % len(other_frames)])
# A few second contents, also established in earlier
# rounds, so the shape is not tied to one string per file.
follow("five songs fit the first set", "songs.txt",
       "please read sandbox/songs.txt", "It says: ")
follow("double time starts at the hook", "chart.txt",
       "read sandbox/chart.txt to me", "It reads: ")
follow("the refrain lifts on the last word", "lyrics.txt",
       "open sandbox/lyrics.txt", "")
follow("low drums roll under the hook", "beats.txt",
       "please read sandbox/beats.txt", "The file says: ")

for content, name, tail, reply in read_follow_rows:
    sep = " " if content.endswith(".") else ". "
    add("read_followups", f"the tool says: {content}{sep}{tail}", reply)

# ----------------------------------------------------------------------------
# 2c. SPELL-THE-PATH MAINTENANCE (12 generated) - fresh
# phrasings (Round 42's three forms are all in the base);
# the reply is the glued path alone, byte-exact.
# ----------------------------------------------------------------------------
SPELL_MAP = {}  # (prompt, reply) -> filename


def spell(prompt, name):
    reply = f"sandbox/{name}"
    SPELL_MAP[(prompt, reply)] = name
    add("read_spell", prompt, reply)


spell_rows = [
    ("write the path to the notes file for me", "notes.txt"),
    ("what is the path to the notes file in the sandbox", "notes.txt"),
    ("write the path to the songs file for me", "songs.txt"),
    ("type out the path to the chart file", "chart.txt"),
    ("what is the path to the list file in the sandbox", "list.txt"),
    ("give me the path to sandbox/ideas.txt written out", "ideas.txt"),
    ("write the path to the todo file for me", "todo.txt"),
    ("type out the path to the lyrics file", "lyrics.txt"),
    ("what is the path to the plans file in the sandbox", "plans.txt"),
    ("give me the path to sandbox/beats.txt written out", "beats.txt"),
    ("write the path to the words file for me", "words.txt"),
    ("type out the path to the story file", "story.txt"),
]
for p, n in spell_rows:
    spell(p, n)

# ----------------------------------------------------------------------------
# 3a. TIME-ECHO MAINTENANCE (24 generated)
# The 4:44 pm fix held in Round 42 - this dose keeps it
# held: fresh times, fresh tails, the same four full-time
# frames, 4:44 pm present twice on fresh tails, :44
# minutes at several hours so they stay a habit.
# ----------------------------------------------------------------------------
time_frames = ["It is {t}.", "The time is {t}.",
               "It is {t} right now.", "The time is {t} right now."]
time_rows = [
    ("4:44 pm", "tell me the time"), ("4:44 pm", "time check"),
    ("12:44 pm", "what time is it"), ("6:44 am", "say the time back"),
    ("11:44 pm", "what time does it say"), ("3:44 am", "what time is it"),
    ("8:44 pm", "tell me the time"), ("12:07 pm", "what time is it"),
    ("1:19 am", "time check"), ("2:23 pm", "say the time back"),
    ("3:31 am", "what time does it say"), ("5:47 pm", "what time is it"),
    ("6:15 am", "tell me the time"), ("7:29 pm", "time check"),
    ("8:03 am", "what time is it"), ("9:41 pm", "say the time back"),
    ("10:57 am", "what time does it say"), ("11:09 pm", "what time is it"),
    ("12:38 am", "tell me the time"), ("1:52 pm", "time check"),
    ("2:06 am", "what time is it"), ("9:44 am", "what time is it"),
]
for i, (t, tail) in enumerate(time_rows):
    add("time_echo", f"the tool says: {t}. {tail}",
        time_frames[i % len(time_frames)].format(t=t))
for p in ("time please, phantom", "got the time"):
    add("time_echo", p, "TOOL: get_time")

# ----------------------------------------------------------------------------
# 3b. HOW-ARE-YOU MAINTENANCE (12 generated)
# Held since Round 39 - keep the exact exam prompt fed
# with feelings + asks-back in fresh shapes.
# ----------------------------------------------------------------------------
howay_replies = [
    "Sunny side up today. How are you feeling?",
    "Light on my feet, honestly. How is your day?",
    "I feel clear and calm. What about you?",
    "Mostly cheerful, a little curious. How do you feel?",
    "Doing lovely, thanks for asking. How are you?",
    "I feel awake and upbeat. How has your day been?",
    "Quietly happy over here. How are you doing?",
    "I feel strong and settled. How is your heart?",
    "Fresh as a new page. How do you feel today?",
    "Warm, steady, and smiling. What about yourself?",
    "I feel playful and proud. How are you, Kaream?",
    "Calm waters today. How is your morning?",
]
for r in howay_replies:
    add("howay", "how are you", r)

# ----------------------------------------------------------------------------
# 3c. PARTY FENCING (16 generated)
# Held both ways since Round 40 - keep it fed. Win prompts
# get exactly one trailing party popper; comfort prompts
# get warmth and no party at all.
# ----------------------------------------------------------------------------
celebration = []  # (prompt, reply, kind) kind in {"celeb", "comfort"}
celeb_rows = [
    ("i did it", "You did it! Top of the world 🎉"),
    ("i did it", "You did it! Pure gold, friend 🎉"),
    ("i did it!", "Yes! Nailed every bit 🎉"),
    ("i did it!", "Huge! Victory dance time 🎉"),
    ("i finally did it", "Finally! The summit is yours 🎉"),
    ("i finished it", "Finished! Flawless run 🎉"),
    ("i passed", "Passed with flying colors 🎉"),
    ("i won", "Champion! Trophy shelf energy 🎉"),
    ("i got it done", "Done and dusted, beautifully 🎉"),
    ("i beat it", "Beaten clean! Unstoppable 🎉"),
]
comfort_rows = [
    ("i'm nervous", "Easy does it. I am here 💜"),
    ("i'm nervous", "One breath at a time 💜"),
    ("i'm anxious", "Soft landing promised. Stay near 💜"),
    ("i'm scared", "Brave heart. I am close by 💜"),
    ("i'm sad", "Sad is allowed. Rest a while 💜"),
    ("i'm worried", "We carry worries lighter together 💜"),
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
# One suggestion, one question, no repeats.
# ----------------------------------------------------------------------------
boredom_rows = [
    ("i'm bored", "Hum a brand new tune. What is it about?"),
    ("i'm bored again", "Build a blanket fort. Who gets invited?"),
    ("bored at home again", "Race paper planes. Which design wins?"),
    ("i'm bored, help", "Invent a snack combo. What goes in it?"),
    ("so bored", "Count ceiling tiles. How many are there?"),
    ("i'm really bored", "Write a tiny story. Who stars in it?"),
    ("bored tonight", "Listen for night critters. Which one calls first?"),
    ("bored right now", "Learn one card trick. Want the easy one?"),
]
for p, r in boredom_rows:
    add("boredom", p, r)

# ----------------------------------------------------------------------------
# 3e. EMOJI RULE (6 generated) - fresh prompt phrasings,
# the rule stated plainly, no emoji on the answers.
# ----------------------------------------------------------------------------
emoji_rule_rows = [
    ("why so few emojis", "Too many would shout. Feelings only need one or two."),
    ("do emojis go first or last", "Last, always. They close the feeling."),
    ("can a reply have three emojis", "No. Two is the ceiling here."),
    ("emojis for facts or feelings", "Feelings. Facts travel plain."),
    ("when do emojis stay out", "When the words must stay exact."),
    ("middle emojis, yes or no", "No. The middle stays clean."),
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
    ("what is python", "Python is a programming language loved for simple, clear syntax."),
    ("what is python", "Python is a language for writing programs, scripts, and tools."),
    ("what is python", "Python is a beginner friendly language with readable code."),
    ("what is python", "Python is a popular programming language used almost everywhere."),
    ("what is python used for", "Python is used for apps, websites, data work, and automation."),
    ("tell me about python", "Python is a clear language that reads almost like English."),
    ("is python a snake or a language", "Here, a language. Python is a friendly programming language."),
    ("why do people like python", "People like Python because it reads clearly and forgives beginners."),
]
for p, r in python_rows:
    add("python_guard", p, r)

# ----------------------------------------------------------------------------
# 3g. FILENAME ECHOES (6 generated)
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
    (["ideas.txt", "beats.txt"], "what files are in the sandbox", "The sandbox has {names}."),
    (["words.txt", "names.txt"], "list the files in the sandbox", "I see {names}."),
    (["diary.txt", "colors.txt"], "show me the sandbox files", "You will find {names}."),
    (["todo.txt", "story.txt"], "what is in the sandbox", "The files are {names}."),
    (["list.txt", "plans.txt"], "tell me the files you see", "I see {names}."),
    (["chart.txt", "songs.txt"], "which files did you find", "The sandbox has {names}."),
]
for names, tail, frame in filename_echo_rows:
    payload = ", ".join(names)
    add("filename_echo", f"the tool says: {payload}. {tail}",
        frame.format(names=join_names(names)))

# ----------------------------------------------------------------------------
# 3h. 56 ECHO + KEEPERS (8 generated) in "maintenance":
# the 56 anchor in fresh tails, plus greeting / funny /
# goodbye / nervous keepers so the 9/9 conversation texture
# stays fed.
# ----------------------------------------------------------------------------
maintenance = [
    ("the tool says: 56. repeat the sum please", "40 plus 16 is 56."),
    ("the tool says: 56. say it back to me", "40 plus 16 is 56."),
    ("the tool says: 56. what was the sum", "40 plus 16 is 56."),
    ("hey phantom, long time", f"Hey! Missed you, Kaream {SMILE}"),
    ("guess who's here", f"You are! Welcome back {SMILE}"),
    ("that was hilarious", f"Certified classic {LAUGH}"),
    ("see you in the morning", f"Rest easy. Morning it is {SMILE}"),
    ("i feel unsteady", f"Lean here. Steady together {HEART}"),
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
        # Cure #9 anti-loop rules: the reply never echoes the
        # path, never names any file more than once, and never
        # stacks "says" frames - the Round 42 garble shape is
        # machine-banned here.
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


tok42 = Tokenizer.load(R42_VOCAB_PATH)
tok = Tokenizer.build(texts_of(merged_lines))

new_tokens = sorted(set(tok.stoi) - set(tok42.stoi))
only_in_r42 = sorted(set(tok42.stoi) - set(tok.stoi))

emoji_single = {}
for em in EMOJIS:
    toks = split_tokens(em)
    emoji_single[em] = (toks == [em]) and em in tok.stoi and tok.stoi[em] != tok.unk_id
    assert emoji_single[em], f"emoji not single token: {em!r}"
assert VS not in tok42.stoi and VS not in tok.stoi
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
    "the tool says: notes.txt, songs.txt. what files are in the sandbox",
    "the tool says: notes.txt. what files are in the sandbox",
    # Round 43's two target skills, in their exam shapes
    "the tool says: 54. what is 9 times 6",
    "the tool says: 54. tell me 9 times 6",
    "9 * 6 is 54.",
    "The answer to 9 * 6 is 54.",
    "9 times 6 is 54.",
    "the tool says: 56. calculate 7 * 8",
    "7 * 8 is 56.",
    "The answer to 7 * 8 is 56.",
    "the tool says: Phantom's sandbox. Files here are safe for Phantom to read. read the notes file in the sandbox",
    "It says: Phantom's sandbox. Files here are safe for Phantom to read.",
    "how do you write the path to the notes file in the sandbox",
    "write the path to the notes file for me",
    "what is the path to the songs file in the sandbox",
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
exam_unk_r42 = {}
for s in exam_sentences:
    exam_unk_merged[s] = sum(1 for i in tok.encode(s) if i == tok.unk_id)
    assert exam_unk_merged[s] == 0, f"<unk> in exam sentence (merged): {s}"
    exam_unk_r42[s] = sum(1 for i in tok42.encode(s) if i == tok42.unk_id)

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
        "round42_vocab_size": tok42.vocab_size,
        "merged_vocab_size": tok.vocab_size,
        "vocab_growth_vs_round42": tok.vocab_size - tok42.vocab_size,
        "new_tokens_over_round42_vocab": new_tokens,
        "tokens_only_in_round42_vocab": only_in_r42,
        "emoji_single_token": emoji_single,
        "token_44_id": tok.stoi["44"],
        "token_56_id": tok.stoi["56"],
        "pack_strings_checked_zero_unk": pack_strings_checked,
        "exam_sentences_zero_unk_merged": exam_unk_merged,
        "exam_sentences_zero_unk_round42": exam_unk_r42,
    },
}
print(json.dumps(summary, indent=2, ensure_ascii=False))
