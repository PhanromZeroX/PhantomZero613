"""
Purple Phantom - the main model.

A small decoder-only transformer written FROM SCRATCH in pure PyTorch.
No pretrained weights, no GPT-2, no `transformers` library. Every piece
(embeddings, attention, MLP blocks) is defined right here so it can be
read, learned from, and changed.

Architecture (same family as GPT, just tiny):
    tokens -> token embedding + position embedding
           -> N x (causal self-attention block + MLP block)
           -> final layer norm -> output head -> next-token scores

Default size is ~1-2 million parameters so it can train on a plain CPU
(Codespaces, a Chromebook, a low-end server) in short runs.
"""

from dataclasses import dataclass

import torch
import torch.nn as nn
import torch.nn.functional as F


@dataclass
class ModelConfig:
    vocab_size: int = 0        # set from the tokenizer before building
    max_len: int = 128         # longest sequence the model can handle
    n_layer: int = 4           # number of transformer blocks
    n_head: int = 8            # attention heads per block (Round 27 mind upgrade: was 4)
    n_embd: int = 256          # width of the model's "thinking space" (Round 27: was 128)
    dropout: float = 0.1


class CausalSelfAttention(nn.Module):
    """Multi-head attention where each token can only see the past.

    The causal mask is what makes this a *language* model: when predicting
    the next word, the model is not allowed to peek at future words.
    """

    def __init__(self, cfg: ModelConfig):
        super().__init__()
        assert cfg.n_embd % cfg.n_head == 0, "n_embd must divide evenly into heads"
        self.n_head = cfg.n_head
        self.head_dim = cfg.n_embd // cfg.n_head
        # One linear layer produces queries, keys and values all at once.
        self.qkv = nn.Linear(cfg.n_embd, 3 * cfg.n_embd)
        self.proj = nn.Linear(cfg.n_embd, cfg.n_embd)
        self.attn_drop = nn.Dropout(cfg.dropout)
        self.resid_drop = nn.Dropout(cfg.dropout)

    def forward(self, x):
        B, T, C = x.shape  # batch, time (sequence length), channels
        q, k, v = self.qkv(x).chunk(3, dim=-1)
        # Split each into heads: (B, n_head, T, head_dim)
        q = q.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        k = k.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        v = v.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        # Scaled dot-product attention. is_causal=True applies the mask
        # that hides future positions.
        y = F.scaled_dot_product_attention(
            q, k, v, is_causal=True, dropout_p=self.attn_drop.p if self.training else 0.0
        )
        y = y.transpose(1, 2).contiguous().view(B, T, C)  # glue heads back together
        return self.resid_drop(self.proj(y))


class MLP(nn.Module):
    """The block's 'thinking' layer: expand 4x, GELU, project back down."""

    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.fc = nn.Linear(cfg.n_embd, 4 * cfg.n_embd)
        self.proj = nn.Linear(4 * cfg.n_embd, cfg.n_embd)
        self.drop = nn.Dropout(cfg.dropout)

    def forward(self, x):
        return self.drop(self.proj(F.gelu(self.fc(x))))


class Block(nn.Module):
    """One transformer block: attention (mix info between tokens), then
    MLP (process each token). Pre-norm style: layer norm goes BEFORE each
    sub-layer, and the input is added back after (the residual stream)."""

    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.ln1 = nn.LayerNorm(cfg.n_embd)
        self.attn = CausalSelfAttention(cfg)
        self.ln2 = nn.LayerNorm(cfg.n_embd)
        self.mlp = MLP(cfg)

    def forward(self, x):
        x = x + self.attn(self.ln1(x))
        x = x + self.mlp(self.ln2(x))
        return x


class PurplePhantom(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.cfg = cfg
        self.tok_emb = nn.Embedding(cfg.vocab_size, cfg.n_embd)
        self.pos_emb = nn.Embedding(cfg.max_len, cfg.n_embd)
        self.drop = nn.Dropout(cfg.dropout)
        self.blocks = nn.ModuleList([Block(cfg) for _ in range(cfg.n_layer)])
        self.ln_f = nn.LayerNorm(cfg.n_embd)
        self.head = nn.Linear(cfg.n_embd, cfg.vocab_size, bias=False)
        # Weight tying: the output head reuses the token embedding table.
        # Saves parameters and usually helps small models.
        self.head.weight = self.tok_emb.weight
        self.apply(self._init_weights)

    def _init_weights(self, module):
        if isinstance(module, (nn.Linear, nn.Embedding)):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if isinstance(module, nn.Linear) and module.bias is not None:
                nn.init.zeros_(module.bias)

    def num_params(self):
        return sum(p.numel() for p in self.parameters())

    def forward(self, idx, targets=None):
        """idx: (B, T) token ids. If targets are given, also return the
        cross-entropy loss (targets use -100 for positions to ignore)."""
        B, T = idx.shape
        pos = torch.arange(T, device=idx.device)
        x = self.drop(self.tok_emb(idx) + self.pos_emb(pos))
        for block in self.blocks:
            x = block(x)
        logits = self.head(self.ln_f(x))
        loss = None
        if targets is not None:
            loss = F.cross_entropy(
                logits.view(-1, logits.size(-1)), targets.view(-1), ignore_index=-100
            )
        return logits, loss

    @torch.no_grad()
    def generate(self, idx, max_new_tokens, temperature=0.8, top_k=40, eos_id=None):
        """Keep predicting one token at a time and feeding it back in.
        Stops early if the model emits the end-of-sequence token."""
        self.eval()
        for _ in range(max_new_tokens):
            window = idx[:, -self.cfg.max_len:]  # crop to the model's memory
            logits, _ = self(window)
            next_logits = logits[:, -1, :] / max(temperature, 1e-5)
            if top_k is not None and top_k > 0:
                # Only sample from the top_k most likely tokens.
                values, _ = torch.topk(next_logits, min(top_k, next_logits.size(-1)))
                next_logits[next_logits < values[:, [-1]]] = float("-inf")
            probs = F.softmax(next_logits, dim=-1)
            next_id = torch.multinomial(probs, num_samples=1)
            idx = torch.cat([idx, next_id], dim=1)
            if eos_id is not None and next_id.item() == eos_id:
                break
        return idx
