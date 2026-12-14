"""Lesson B3.3: build a small GPT from scratch and train it on Shakespeare, character by character.

Run:  python b3_03_tiny_gpt.py [figure_folder]
Needs: pip install torch matplotlib
Takes about 5 minutes on a laptop CPU, under 1 minute on a GPU.
"""
import math, os, sys, time, urllib.request
import torch
from torch import nn
from torch.nn import functional as F

torch.manual_seed(1337)
device = "cuda" if torch.cuda.is_available() else "cpu"

# ---------------------------------------------------------------- 1. data: about 1.1 million characters
url = "https://raw.githubusercontent.com/karpathy/char-rnn/master/data/tinyshakespeare/input.txt"
if not os.path.exists("tinyshakespeare.txt"):
    urllib.request.urlretrieve(url, "tinyshakespeare.txt")
text = open("tinyshakespeare.txt", encoding="utf-8").read()
chars = sorted(set(text))
stoi = {c: i for i, c in enumerate(chars)}
encode = lambda s: [stoi[c] for c in s]
decode = lambda ids: "".join(chars[i] for i in ids)
data = torch.tensor(encode(text))
n = int(0.9 * len(data))
train, val = data[:n], data[n:]                   # last 10% of the text is held out
print(f"characters: {len(text):,}; vocabulary: {len(chars)} symbols (our tokenizer is one token per character)")

# ---------------------------------------------------------------- 2. settings
cfg = dict(ctx=128, d=128, n_head=4, n_layer=4, dropout=0.1)
batch, steps, lr = 32, 3000, 3e-3

def get_batch(split):
    src = train if split == "train" else val
    ix = torch.randint(len(src) - cfg["ctx"] - 1, (batch,))
    x = torch.stack([src[i:i + cfg["ctx"]] for i in ix])
    y = torch.stack([src[i + 1:i + cfg["ctx"] + 1] for i in ix])  # the target is the input shifted by one
    return x.to(device), y.to(device)

# ---------------------------------------------------------------- 3. the model: the same block as GPT-2
class Block(nn.Module):
    def __init__(self, d, n_head, ctx, dropout):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(d), nn.LayerNorm(d)
        self.qkv = nn.Linear(d, 3 * d)
        self.proj = nn.Linear(d, d)
        self.mlp = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d), nn.Dropout(dropout))
        self.n_head, self.drop = n_head, nn.Dropout(dropout)
        self.register_buffer("mask", torch.triu(torch.ones(ctx, ctx, dtype=torch.bool), 1))

    def forward(self, x):
        B, T, d = x.shape
        q, k, v = self.qkv(self.ln1(x)).split(d, dim=2)
        q, k, v = (t.view(B, T, self.n_head, d // self.n_head).transpose(1, 2) for t in (q, k, v))
        att = (q @ k.transpose(-2, -1)) / math.sqrt(d // self.n_head)
        att = self.drop(torch.softmax(att.masked_fill(self.mask[:T, :T], float("-inf")), -1))
        x = x + self.drop(self.proj((att @ v).transpose(1, 2).reshape(B, T, d)))   # attention, added back
        return x + self.mlp(self.ln2(x))                                            # MLP, added back

class TinyGPT(nn.Module):
    def __init__(self, vocab, ctx, d, n_head, n_layer, dropout):
        super().__init__()
        self.tok = nn.Embedding(vocab, d)
        self.pos = nn.Embedding(ctx, d)
        self.blocks = nn.Sequential(*[Block(d, n_head, ctx, dropout) for _ in range(n_layer)])
        self.ln_f = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab, bias=False)
        self.head.weight = self.tok.weight                          # weight tying, as in GPT-2
        self.apply(self._init)

    @staticmethod
    def _init(m):
        # GPT-2's initialisation: small random weights (std 0.02), zero biases. With PyTorch's
        # default embedding init (std 1) and weight tying, the first logits would be huge.
        if isinstance(m, (nn.Linear, nn.Embedding)):
            nn.init.normal_(m.weight, 0.0, 0.02)
        if isinstance(m, nn.Linear) and m.bias is not None:
            nn.init.zeros_(m.bias)

    def forward(self, idx, targets=None):
        T = idx.shape[1]
        x = self.tok(idx) + self.pos(torch.arange(T, device=idx.device))
        logits = self.head(self.ln_f(self.blocks(x)))
        loss = None if targets is None else F.cross_entropy(logits.view(-1, logits.size(-1)), targets.view(-1))
        return logits, loss

    @torch.no_grad()
    def generate(self, idx, n_new, temperature=1.0):
        for _ in range(n_new):
            logits, _ = self(idx[:, -cfg["ctx"]:])
            probs = torch.softmax(logits[:, -1] / temperature, -1)
            idx = torch.cat([idx, torch.multinomial(probs, 1)], dim=1)   # sample one token, append, repeat
        return idx

model = TinyGPT(len(chars), **cfg).to(device)
print(f"parameters: {sum(p.numel() for p in model.parameters()):,}")
start = torch.tensor([encode("ROMEO:\n")], device=device)

@torch.no_grad()
def evaluate(k=20):
    model.eval(); out = {}
    for split in ("train", "val"):
        out[split] = torch.stack([model(*get_batch(split))[1] for _ in range(k)]).mean().item()
    model.train(); return out

print(f"\nloss before training: {evaluate()['val']:.3f}   (a uniform guess over {len(chars)} symbols gives ln {len(chars)} = {math.log(len(chars)):.3f})")
print("sample before training:\n" + decode(model.generate(start, 120)[0].tolist()))

# ---------------------------------------------------------------- 4. training
opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=steps, pct_start=0.05)   # warm-up, then decay
hist, t0 = [], time.time()
for step in range(steps + 1):
    if step % 250 == 0:
        e = evaluate(); hist.append((step, e["train"], e["val"]))
        print(f"step {step:>5}  train {e['train']:.3f}  val {e['val']:.3f}  ({time.time() - t0:.0f} s)")
        if step == steps: break
    x, y = get_batch("train")
    _, loss = model(x, y)
    opt.zero_grad(set_to_none=True)
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)     # gradient clipping
    opt.step(); sched.step()

model.eval()
torch.manual_seed(7)
for temp in (0.5, 1.0):
    print(f"\nsample after training, temperature {temp}:\n" + decode(model.generate(start, 300, temperature=temp)[0].tolist()))

if len(sys.argv) > 1:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    s, tr, va = zip(*hist)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(s, tr, "o-", color="#2563eb", label="training text")
    ax.plot(s, va, "o-", color="#dc2626", label="held-out text (last 10%)")
    ax.axhline(math.log(len(chars)), color="#64748b", ls="--", lw=1); ax.text(steps * 0.55, math.log(len(chars)) - 0.18, "uniform guess", color="#64748b")
    ax.set_xlabel("training step (32 sequences of 128 characters each)"); ax.set_ylabel("cross-entropy, nats per character")
    ax.set_title(f"Training a {sum(p.numel() for p in model.parameters())/1e6:.2f} M-parameter GPT on Shakespeare", fontsize=12)
    ax.legend(frameon=False); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(f"{sys.argv[1]}/tiny-gpt-training.png", dpi=150)
