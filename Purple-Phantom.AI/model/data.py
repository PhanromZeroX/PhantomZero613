"""
Purple Phantom's data loading.

Training data lives in data/seed.jsonl - one JSON object per line:

    {"prompt": "who are you", "reply": "I am Purple Phantom, ..."}

Each example is turned into one training text in the format the model
learns to speak:

    User: who are you
    Phantom: I am Purple Phantom, ... <eos>

During training the model reads the whole thing and learns to predict
each next token. During chat, we give it "User: ... / Phantom:" and let
it generate the reply.
"""

import json

import torch
from torch.utils.data import Dataset

USER_TAG = "User:"
BOT_TAG = "Phantom:"


def format_example(prompt, reply):
    return f"{USER_TAG} {prompt}\n{BOT_TAG} {reply}"


def format_prompt(prompt):
    """The half of the conversation we feed the model when chatting."""
    return f"{USER_TAG} {prompt}\n{BOT_TAG}"


def load_examples(path):
    examples = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                examples.append(json.loads(line))
    return examples


def load_texts(path):
    """All examples as formatted training texts (used to build the vocab)."""
    return [format_example(e["prompt"], e["reply"]) for e in load_examples(path)]


class ConversationDataset(Dataset):
    """Every example becomes one fixed-length training row.

    input_ids: the token ids, padded with <pad>
    targets:   the same ids shifted by one (what the model must predict),
               with <pad> positions set to -100 so they don't count
               toward the loss.
    """

    def __init__(self, examples, tokenizer, max_len=128):
        self.rows = []
        for e in examples:
            ids = tokenizer.encode(format_example(e["prompt"], e["reply"]), add_eos=True)
            ids = ids[:max_len]
            input_ids = ids + [tokenizer.pad_id] * (max_len - len(ids))
            targets = input_ids[1:] + [tokenizer.pad_id]
            targets = [t if t != tokenizer.pad_id else -100 for t in targets]
            # The position that predicts <eos> must survive: it is only
            # masked if the eos token itself got padded away, which the
            # -100 conversion above handles via the shifted pad check.
            self.rows.append(
                (
                    torch.tensor(input_ids, dtype=torch.long),
                    torch.tensor(targets, dtype=torch.long),
                )
            )

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, idx):
        return self.rows[idx]
