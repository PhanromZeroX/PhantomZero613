"""
Purple Phantom's tokenizer - built from Purple Phantom's own data.

A tokenizer chops text into pieces (tokens) and gives each piece a number,
because the model only understands numbers. This one is word-level: it
splits on spaces and punctuation, and its vocabulary is learned ONLY from
the training data in data/ - no external or pretrained tokenizer.

Special tokens:
    <pad>  filler so short examples can be padded to the same length
    <unk>  any word the model has never seen
    <eos>  end of a reply (the model learns to emit this to stop talking)
"""

import json
import re

SPECIALS = ["<pad>", "<unk>", "<eos>"]

# Words and individual punctuation marks become separate tokens - with one
# exception: path-like and filename-like strings stay together as single
# tokens. The old pattern shattered every path into pieces
# (sandbox / notes . txt), and since decode() joins tokens with spaces and
# its glue rule never touches "/", the model could not say a file path out
# loud no matter how well it learned. A filename match needs letters
# immediately after the dot, so sentence ends (". " - dot, then a space),
# decimals like 3.14, times (4:44) and apostrophes (I'm) all tokenize
# exactly as before.
_SEGMENT = r"[\w]+(?:[-.][\w]+)*"
_TOKEN_RE = re.compile(
    _SEGMENT + r"(?:/" + _SEGMENT + r")+"  # paths: sandbox/notes.txt
    r"|" + _SEGMENT + r"\.[A-Za-z]+"  # filenames: notes.txt, Smile.lua
    r"|\w+"  # plain words
    r"|[^\w\s]",  # individual punctuation marks
    re.UNICODE,
)


def split_tokens(text):
    return _TOKEN_RE.findall(text)


class Tokenizer:
    def __init__(self, vocab=None):
        # vocab: dict token -> id. Specials always take the first ids.
        self.itos = list(SPECIALS)
        self.stoi = {t: i for i, t in enumerate(self.itos)}
        if vocab:
            for tok in vocab:
                if tok not in self.stoi:
                    self.stoi[tok] = len(self.itos)
                    self.itos.append(tok)

    @property
    def vocab_size(self):
        return len(self.itos)

    @property
    def pad_id(self):
        return self.stoi["<pad>"]

    @property
    def unk_id(self):
        return self.stoi["<unk>"]

    @property
    def eos_id(self):
        return self.stoi["<eos>"]

    @classmethod
    def build(cls, texts):
        """Create a tokenizer whose vocab covers every token in texts."""
        seen = set()
        for text in texts:
            seen.update(split_tokens(text))
        # Sorted for a stable, reproducible vocab order.
        return cls(sorted(seen))

    def encode(self, text, add_eos=False):
        ids = [self.stoi.get(tok, self.unk_id) for tok in split_tokens(text)]
        if add_eos:
            ids.append(self.eos_id)
        return ids

    def decode(self, ids):
        words = []
        for i in ids:
            tok = self.itos[i] if 0 <= i < len(self.itos) else "<unk>"
            if tok in ("<pad>", "<eos>"):
                continue
            words.append(tok)
        # Glue punctuation back onto the word before it ("field !" -> "field!").
        text = " ".join(words)
        return re.sub(r" ([.,!?;:'\"%\)\]])", r"\1", text).replace("( ", "(").strip()

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"itos": self.itos}, f, ensure_ascii=False, indent=1)

    @classmethod
    def load(cls, path):
        with open(path, "r", encoding="utf-8") as f:
            itos = json.load(f)["itos"]
        tok = cls()
        tok.itos = list(itos)
        tok.stoi = {t: i for i, t in enumerate(tok.itos)}
        return tok
