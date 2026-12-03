"""
Purple Phantom - Level 5 subword tokenizer.

A byte-level BPE (byte pair encoding) tokenizer, written from scratch.

Why byte-level BPE?
  * The old word-level tokenizer shattered things like
    "sandbox/notes.txt" into fragments and could not even represent a
    glued path as one unit. Byte-level BPE starts from the 256 raw
    bytes, so ANY text - paths, code, times, emoji - can be encoded,
    and frequent chunks (whole words, ".txt", "sandbox/", "🎉") merge
    into single tokens as training discovers them.
  * There is no such thing as an unknown token: worst case a rare
    character falls back to its raw bytes. <unk> is kept in the vocab
    only so the interface matches the old tokenizer.

Interface mirrors the old word-level Tokenizer:
    SubwordTokenizer.build(texts, vocab_size=6144)  (train)
    tok.encode(text, add_eos=False) -> list[int]
    tok.decode(ids) -> str
    tok.save(path) / SubwordTokenizer.load(path)     (JSON)
    tok.itos / tok.stoi / tok.pad_id / tok.unk_id / tok.eos_id

Vocab layout:
    0        <pad>
    1        <unk>   (interface only - byte fallback means it is
                      never produced by encode)
    2        <eos>
    3..258   the 256 single bytes
    259..    BPE merges, in the order they were learned

For JSON storage each token's bytes are written as a latin-1 string
(latin-1 is a bijection between bytes 0-255 and code points 0-255, so
this round-trips exactly).
"""

import json
from collections import Counter, defaultdict

SPECIALS = ["<pad>", "<unk>", "<eos>"]
N_SPECIALS = len(SPECIALS)
BYTE_OFFSET = N_SPECIALS            # id of byte 0
N_BYTES = 256
BASE_VOCAB = N_SPECIALS + N_BYTES   # 259 - merges start here
DEFAULT_VOCAB_SIZE = 6144


class SubwordTokenizer:
    def __init__(self, merges=None):
        """merges: list of (a, b) token-id pairs, in learned order.
        The merged token for merges[i] gets id BASE_VOCAB + i."""
        self.merges = [tuple(p) for p in (merges or [])]
        self._rebuild()

    # -- internal bookkeeping -------------------------------------------

    def _rebuild(self):
        self.token_bytes = [None] * N_SPECIALS
        for b in range(N_BYTES):
            self.token_bytes.append(bytes([b]))
        self._ranks = {}
        for i, (a, b) in enumerate(self.merges):
            new_id = BASE_VOCAB + i
            self.token_bytes.append(self.token_bytes[a] + self.token_bytes[b])
            self._ranks[(a, b)] = i
        self.itos = [
            SPECIALS[i] if tb is None else tb.decode("latin-1")
            for i, tb in enumerate(self.token_bytes)
        ]
        self.stoi = {t: i for i, t in enumerate(self.itos)}

    @property
    def pad_id(self):
        return 0

    @property
    def unk_id(self):
        return 1

    @property
    def eos_id(self):
        return 2

    def __len__(self):
        return len(self.itos)

    # -- training ---------------------------------------------------------

    @classmethod
    def build(cls, texts, vocab_size=DEFAULT_VOCAB_SIZE):
        """Train BPE on texts until the vocab reaches vocab_size tokens
        (or the corpus runs out of pairs seen at least twice)."""
        seqs = [
            [BYTE_OFFSET + b for b in text.encode("utf-8")] for text in texts
        ]
        merges = _train_bpe(seqs, vocab_size)
        return cls(merges)

    # "train" is an alias some callers expect.
    train = build

    # -- encode / decode --------------------------------------------------

    def encode(self, text, add_eos=False):
        ids = [BYTE_OFFSET + b for b in text.encode("utf-8")]
        ranks = self._ranks
        while len(ids) >= 2:
            best_rank, best_pair = None, None
            for a, b in zip(ids, ids[1:]):
                r = ranks.get((a, b))
                if r is not None and (best_rank is None or r < best_rank):
                    best_rank, best_pair = r, (a, b)
            if best_pair is None:
                break
            a, b = best_pair
            new_id = BASE_VOCAB + best_rank
            merged = []
            i = 0
            while i < len(ids):
                if i < len(ids) - 1 and ids[i] == a and ids[i + 1] == b:
                    merged.append(new_id)
                    i += 2
                else:
                    merged.append(ids[i])
                    i += 1
            ids = merged
        if add_eos:
            ids.append(self.eos_id)
        return ids

    def decode(self, ids):
        parts = []
        for i in ids:
            if 0 <= i < len(self.token_bytes):
                tb = self.token_bytes[i]
                if tb is not None:  # skip <pad> / <unk> / <eos>
                    parts.append(tb)
        raw = b"".join(parts)
        try:
            return raw.decode("utf-8")
        except UnicodeDecodeError:
            # Only reachable when decoding a partial generation that cut
            # a multi-byte character in half - never from encode() output.
            return raw.decode("utf-8", errors="replace")

    # -- save / load ------------------------------------------------------

    def save(self, path):
        data = {
            "itos": self.itos,
            "merges": [list(p) for p in self.merges],
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)

    @classmethod
    def load(cls, path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        tok = cls(data["merges"])
        if tok.itos != data["itos"]:
            raise ValueError("saved vocab does not match saved merges")
        return tok


def _train_bpe(seqs, vocab_size):
    """Learn merges over seqs (lists of token ids), mutating seqs in
    place as merges are applied. Returns the merge list.

    Uses a pair -> sequence-index map so each merge only rewrites the
    sequences that actually contain the chosen pair - fast enough to
    train ~5,900 merges on the full seed corpus in plain Python.
    A pair must occur at least twice to be merged. Ties are broken by
    choosing the smallest pair, so training is deterministic.
    """
    pair_counts = Counter()
    pair_locs = defaultdict(set)

    def add_seq(idx, s):
        for a, b in zip(s, s[1:]):
            pair_counts[(a, b)] += 1
            pair_locs[(a, b)].add(idx)

    def sub_seq(idx, s):
        for a, b in zip(s, s[1:]):
            pair_counts[(a, b)] -= 1
            if pair_counts[(a, b)] <= 0:
                del pair_counts[(a, b)]
            locs = pair_locs.get((a, b))
            if locs is not None:
                locs.discard(idx)
                if not locs:
                    del pair_locs[(a, b)]

    for i, s in enumerate(seqs):
        add_seq(i, s)

    merges = []
    while BASE_VOCAB + len(merges) < vocab_size and pair_counts:
        best_pair, best_count = max(
            pair_counts.items(), key=lambda kv: (kv[1], -kv[0][0], -kv[0][1])
        )
        if best_count < 2:
            break
        a, b = best_pair
        new_id = BASE_VOCAB + len(merges)
        merges.append(best_pair)
        for idx in list(pair_locs.get(best_pair, ())):
            s = seqs[idx]
            sub_seq(idx, s)
            merged = []
            i = 0
            while i < len(s):
                if i < len(s) - 1 and s[i] == a and s[i + 1] == b:
                    merged.append(new_id)
                    i += 2
                else:
                    merged.append(s[i])
                    i += 1
            seqs[idx] = merged
            add_seq(idx, merged)
    return merges
