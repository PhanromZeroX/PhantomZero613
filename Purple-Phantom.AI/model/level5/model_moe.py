"""
Purple Phantom - the Level 5 model.

A decoder-only transformer written from scratch in pure PyTorch, same
family and code style as the Level 0-4 model - with Kaream's on/off
system built in: every block's feed-forward is a Mixture of Experts
(MoE). Each token is routed to only 2 of the 4 experts, so the brain
owns a lot of neurons but only spends a fraction of them per token.

Architecture (approved Level 5 blueprint, 2026-12-02):
    vocab 6,144 (byte-level BPE), d_model 256, 6 layers, 8 heads,
    context 512, dropout 0.1
    per layer: causal self-attention + MoE(4 experts, top-2,
               each expert MLP 256 -> 512 -> 256, GELU)
    token + position embeddings, final layer norm, output head

Design choices (documented per the build order):
  * TIED embeddings: the output head reuses the token embedding table
    (same choice as the old model - saves ~1.57M params and helps
    small models). Active-parameter counting counts the table once.
  * Router: a learned linear gate (256 -> 4, no bias) + softmax.
    Tokens are dispatched per-token to their top-2 experts and the
    expert outputs are combined weighted by the renormalized gate
    probabilities.
  * Load balancing: a Switch-style auxiliary loss,
        aux = n_expert * sum_i( importance_i * load_i )
    where importance_i is the mean router probability for expert i
    and load_i is the fraction of token-assignments that picked i.
    It is added to the language-model loss with weight
    cfg.aux_loss_weight (default 0.01) whenever targets are given.
    The per-layer assignment fractions from the most recent forward
    pass are kept on model.last_loads so training/inspection code can
    check that no expert is starving.

Parameter counts (this exact config):
    total  ~9.61M   active per token ~6.45M
    (active = everything except the 2 unrouted experts per layer;
     run count_params() for the exact numbers)
"""

from dataclasses import dataclass

import torch
import torch.nn as nn
import torch.nn.functional as F


@dataclass
class MoEModelConfig:
    vocab_size: int = 6144     # set from the tokenizer before building
    max_len: int = 512         # longest sequence the model can handle
    n_layer: int = 6           # number of transformer blocks
    n_head: int = 8            # attention heads per block
    n_embd: int = 256          # width of the model's "thinking space"
    dropout: float = 0.1
    n_expert: int = 4          # experts per MoE layer (the "switches")
    top_k: int = 2             # experts each token actually visits
    expert_hidden: int = 512   # hidden width inside each expert MLP
    aux_loss_weight: float = 0.01  # load-balancing loss strength


class CausalSelfAttention(nn.Module):
    """Multi-head attention where each token can only see the past."""

    def __init__(self, cfg: MoEModelConfig):
        super().__init__()
        assert cfg.n_embd % cfg.n_head == 0, "n_embd must divide evenly into heads"
        self.n_head = cfg.n_head
        self.head_dim = cfg.n_embd // cfg.n_head
        self.qkv = nn.Linear(cfg.n_embd, 3 * cfg.n_embd)
        self.proj = nn.Linear(cfg.n_embd, cfg.n_embd)
        self.attn_drop = nn.Dropout(cfg.dropout)
        self.resid_drop = nn.Dropout(cfg.dropout)

    def forward(self, x):
        B, T, C = x.shape
        q, k, v = self.qkv(x).chunk(3, dim=-1)
        q = q.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        k = k.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        v = v.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        y = F.scaled_dot_product_attention(
            q, k, v, is_causal=True, dropout_p=self.attn_drop.p if self.training else 0.0
        )
        y = y.transpose(1, 2).contiguous().view(B, T, C)
        return self.resid_drop(self.proj(y))


class Expert(nn.Module):
    """One expert: a plain MLP, 256 -> 512 -> 256 with GELU."""

    def __init__(self, cfg: MoEModelConfig):
        super().__init__()
        self.fc = nn.Linear(cfg.n_embd, cfg.expert_hidden)
        self.proj = nn.Linear(cfg.expert_hidden, cfg.n_embd)
        self.drop = nn.Dropout(cfg.dropout)

    def forward(self, x):
        return self.drop(self.proj(F.gelu(self.fc(x))))


class MixtureOfExperts(nn.Module):
    """The on/off system: a learned router sends each token to its
    top-k experts; the rest stay off for that token.

    forward returns (output, aux_loss, load) where load is a vector of
    length n_expert with the fraction of token-assignments each expert
    received in this batch (sums to 1)."""

    def __init__(self, cfg: MoEModelConfig):
        super().__init__()
        self.n_expert = cfg.n_expert
        self.top_k = cfg.top_k
        self.router = nn.Linear(cfg.n_embd, cfg.n_expert, bias=False)
        self.experts = nn.ModuleList([Expert(cfg) for _ in range(cfg.n_expert)])

    def forward(self, x):
        B, T, C = x.shape
        flat = x.view(B * T, C)
        probs = F.softmax(self.router(flat), dim=-1)          # (N, E)
        top_probs, top_idx = probs.topk(self.top_k, dim=-1)   # (N, k)
        weights = top_probs / top_probs.sum(dim=-1, keepdim=True)

        out = torch.zeros_like(flat)
        for e in range(self.n_expert):
            mask = top_idx == e                              # (N, k)
            if not mask.any():
                continue
            token_rows, slots = mask.nonzero(as_tuple=True)
            w = weights[token_rows, slots].unsqueeze(-1)
            out.index_add_(0, token_rows, self.experts[e](flat[token_rows]) * w)

        # Load balancing (Switch-style): importance x load, per expert.
        importance = probs.mean(dim=0)
        load = torch.zeros(self.n_expert, device=x.device)
        load.index_add_(
            0, top_idx.reshape(-1),
            torch.ones(top_idx.numel(), device=x.device),
        )
        load = load / top_idx.numel()
        aux = self.n_expert * (importance * load).sum()
        return out.view(B, T, C), aux, load.detach()


class Block(nn.Module):
    """One transformer block: attention, then MoE. Pre-norm style."""

    def __init__(self, cfg: MoEModelConfig):
        super().__init__()
        self.ln1 = nn.LayerNorm(cfg.n_embd)
        self.attn = CausalSelfAttention(cfg)
        self.ln2 = nn.LayerNorm(cfg.n_embd)
        self.moe = MixtureOfExperts(cfg)

    def forward(self, x):
        x = x + self.attn(self.ln1(x))
        moe_out, aux, load = self.moe(self.ln2(x))
        x = x + moe_out
        return x, aux, load


class PurplePhantomMoE(nn.Module):
    def __init__(self, cfg: MoEModelConfig):
        super().__init__()
        self.cfg = cfg
        self.tok_emb = nn.Embedding(cfg.vocab_size, cfg.n_embd)
        self.pos_emb = nn.Embedding(cfg.max_len, cfg.n_embd)
        self.drop = nn.Dropout(cfg.dropout)
        self.blocks = nn.ModuleList([Block(cfg) for _ in range(cfg.n_layer)])
        self.ln_f = nn.LayerNorm(cfg.n_embd)
        self.head = nn.Linear(cfg.n_embd, cfg.vocab_size, bias=False)
        # Weight tying: the output head reuses the token embedding table.
        self.head.weight = self.tok_emb.weight
        self.apply(self._init_weights)
        # Assignment fractions per layer from the most recent forward.
        self.last_loads = []

    def _init_weights(self, module):
        if isinstance(module, (nn.Linear, nn.Embedding)):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if isinstance(module, nn.Linear) and module.bias is not None:
                nn.init.zeros_(module.bias)

    def num_params(self):
        return sum(p.numel() for p in self.parameters())

    def active_params(self):
        """Parameters a single token actually touches: everything
        except the experts it was NOT routed to (n_expert - top_k per
        layer). Embeddings counted once (tied head shares the table);
        the token embedding lookup itself is included in full, the
        same convention the blueprint's ~6.4M figure used."""
        inactive = 0
        for block in self.blocks:
            per_expert = sum(p.numel() for p in block.moe.experts[0].parameters())
            inactive += per_expert * (self.cfg.n_expert - self.cfg.top_k)
        return self.num_params() - inactive

    def forward(self, idx, targets=None):
        """idx: (B, T) token ids. If targets are given, also return the
        loss: cross-entropy + aux_loss_weight * mean MoE aux loss."""
        B, T = idx.shape
        pos = torch.arange(T, device=idx.device)
        x = self.drop(self.tok_emb(idx) + self.pos_emb(pos))
        aux_total = 0.0
        self.last_loads = []
        for block in self.blocks:
            x, aux, load = block(x)
            aux_total = aux_total + aux
            self.last_loads.append(load)
        logits = self.head(self.ln_f(x))
        loss = None
        if targets is not None:
            loss = F.cross_entropy(
                logits.view(-1, logits.size(-1)), targets.view(-1), ignore_index=-100
            )
            loss = loss + self.cfg.aux_loss_weight * aux_total / self.cfg.n_layer
        return logits, loss

    @torch.no_grad()
    def generate(self, idx, max_new_tokens, temperature=0.8, top_k=40, eos_id=None):
        """Keep predicting one token at a time and feeding it back in.
        Stops early if the model emits the end-of-sequence token."""
        self.eval()
        for _ in range(max_new_tokens):
            window = idx[:, -self.cfg.max_len:]
            logits, _ = self(window)
            next_logits = logits[:, -1, :] / max(temperature, 1e-5)
            if top_k is not None and top_k > 0:
                values, _ = torch.topk(next_logits, min(top_k, next_logits.size(-1)))
                next_logits[next_logits < values[:, [-1]]] = float("-inf")
            probs = F.softmax(next_logits, dim=-1)
            next_id = torch.multinomial(probs, num_samples=1)
            idx = torch.cat([idx, next_id], dim=1)
            if eos_id is not None and next_id.item() == eos_id:
                break
        return idx


def count_params():
    cfg = MoEModelConfig()
    model = PurplePhantomMoE(cfg)
    total = model.num_params()
    active = model.active_params()
    per_expert = sum(p.numel() for p in model.blocks[0].moe.experts[0].parameters())
    print(f"config: vocab {cfg.vocab_size}, d_model {cfg.n_embd}, "
          f"{cfg.n_layer} layers, {cfg.n_head} heads, ctx {cfg.max_len}, "
          f"{cfg.n_expert} experts top-{cfg.top_k}, expert hidden {cfg.expert_hidden}")
    print(f"per-expert params: {per_expert:,}")
    print(f"TOTAL params:  {total:,}")
    print(f"ACTIVE params per token: {active:,}")
    print(f"blueprint targets: total ~9,600,000 / active ~6,400,000")
    return total, active


if __name__ == "__main__":
    count_params()
