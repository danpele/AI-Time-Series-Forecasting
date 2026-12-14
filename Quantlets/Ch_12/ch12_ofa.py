"""
ch12_ofa.py -- One Fits All (OFA, GPT4TS) and the ablations of Tan et al. (2024) on ETTh1 (AITS, Chapter 12)
============================================================================================================
OFA (Zhou et al. 2023): instance normalisation, patches of length 16 with stride 8 (the context of 336 values padded by
replication, 42 patches), a linear patch embedding into dimension 768, the first 6 blocks of the pretrained GPT-2
(openai-community/gpt2, revision pinned) with attention and feed-forward weights frozen (layer norms and position
embeddings trained), a linear head from the 42 x 768 outputs to the horizon; channel independence (every channel is a
sample). Ablations of Tan et al. (2024, Section 3 and the scripts of their repository, OFA/script/ETTh_GPT2.sh):
  * ori        OFA as published, learning rate 1e-4;
  * removeLLM  the GPT-2 blocks removed (embedding straight into the head), learning rate 1e-3;
  * llm2attn   the GPT-2 blocks replaced by one randomly initialised multi-head attention layer (8 heads, residual,
               layer norm), learning rate 1e-3;
  * llm2trsf   the GPT-2 blocks replaced by one randomly initialised Transformer encoder layer (12 heads, feed-forward
               2,048, post-norm), learning rate 1e-3.
Training as in those scripts: batch 256, Adam, MSE, 10 epochs, cosine annealing of the learning rate over 20 epochs
(stepped every epoch), early stopping with patience 3 on the validation MSE.
Data: ETTh1 with the protocol of Chapters 7-9 (first 14,400 rows, 12/4/4 months, standardised with the training mean
and standard deviation, every rolling window of the test split, MSE and MAE over the 7 channels).
Each run caches its result in Quantlets/Ch_12/cache (ofa_<method>_<H>_<seed>.npz).
Run:  OMP_NUM_THREADS=4 nice -n 15 python3 Quantlets/Ch_12/ch12_ofa.py all
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import sys
import time

os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np                                                  # noqa: E402
import torch                                                        # noqa: E402
import torch.nn as nn                                               # noqa: E402
import torch.nn.functional as F                                     # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'cache')
sys.path.insert(0, os.path.join(HERE, '..', 'Ch_07'))
torch.set_num_threads(int(os.environ.get('OMP_NUM_THREADS', '4')))
DEV = os.environ.get('AITS_DEVICE', 'cuda' if torch.cuda.is_available() else
                     'mps' if torch.backends.mps.is_available() else 'cpu')
GPT2 = ('openai-community/gpt2', '607a30d783dfa663caf39e06633721c8d4cfcd7e')
ROWS = ('rows', 8640, 11520, 14400)
HP = dict(L=336, P=16, S=8, d=768, layers=6, batch=256, epochs=10, tmax=20, patience=3)
LR = {'ori': 1e-4, 'removeLLM': 1e-3, 'llm2attn': 1e-3, 'llm2trsf': 1e-3}
METHODS = list(LR)
HS = [96, 192, 336, 720]
SEEDS = [2026, 2027, 2028]


class MHA(nn.Module):
    """Multi-head attention with residual and layer norm (OFA/models/Attention.py of Tan et al.)."""

    def __init__(self, d, h=8, dropout=0.1):
        super().__init__()
        self.h, self.dk = h, d // h
        self.q, self.k, self.v = (nn.Linear(d, d, bias=False) for _ in range(3))
        self.fc = nn.Linear(d, d, bias=False)
        self.drop_a, self.drop = nn.Dropout(dropout), nn.Dropout(dropout)
        self.ln = nn.LayerNorm(d, eps=1e-6)

    def forward(self, x):
        B, N, _ = x.shape
        q, k, v = (f(x).view(B, N, self.h, self.dk).transpose(1, 2) for f in (self.q, self.k, self.v))
        a = self.drop_a(F.softmax(q @ k.transpose(2, 3) / self.dk ** 0.5, dim=-1))
        o = (a @ v).transpose(1, 2).reshape(B, N, -1)
        return self.ln(self.drop(self.fc(o)) + x)


class OFA(nn.Module):
    def __init__(self, H, method, L=HP['L'], P=HP['P'], S=HP['S'], d=HP['d']):
        super().__init__()
        self.P, self.S, self.method = P, S, method
        self.n = (L - P) // S + 2                                   # 42 patches for L = 336
        self.pad = nn.ReplicationPad1d((0, S))
        self.inp = nn.Linear(P, d)
        self.out = nn.Linear(d * self.n, H)
        if method == 'ori':
            from transformers import GPT2Model
            g = GPT2Model.from_pretrained(GPT2[0], revision=GPT2[1])
            g.h = g.h[:HP['layers']]
            for name, p in g.named_parameters():
                p.requires_grad = ('ln' in name) or ('wpe' in name)
            self.body = g
        elif method == 'llm2attn':
            self.body = MHA(d)
        elif method == 'llm2trsf':
            self.body = nn.TransformerEncoder(nn.TransformerEncoderLayer(d_model=d, nhead=12), num_layers=1,
                                              enable_nested_tensor=False)
        else:
            self.body = None

    def forward(self, x):                                           # x (B, L): one channel per sample
        mu = x.mean(1, keepdim=True)
        sd = torch.sqrt(x.var(1, keepdim=True, unbiased=False) + 1e-5)
        z = (x - mu) / sd
        z = self.pad(z[:, None])[:, 0].unfold(-1, self.P, self.S)    # (B, 42, 16)
        h = self.inp(z)
        if self.method == 'ori':
            h = self.body(inputs_embeds=h).last_hidden_state
        elif self.method == 'llm2attn':
            h = self.body(h)
        elif self.method == 'llm2trsf':
            h = self.body(h.transpose(0, 1)).transpose(0, 1)
        return self.out(h.reshape(len(x), -1)) * sd + mu


def n_params(net):
    return sum(p.numel() for p in net.parameters()), sum(p.numel() for p in net.parameters() if p.requires_grad)


def windows(Z, ch, s, L, H):
    ch, s = torch.as_tensor(ch, device=DEV)[:, None], torch.as_tensor(s, device=DEV)[:, None]
    return Z[ch, s + torch.arange(-L, 0, device=DEV)], Z[ch, s + torch.arange(0, H, device=DEV)]


def evaluate(net, Z, starts, L, H, batch=2048, keep=None):
    """MSE and MAE over channels, steps and windows; window losses (mean over channels and steps); the forecast of the
    window `keep` (all channels)."""
    net.eval()
    C = Z.shape[0]
    se_w, ae_w, ex = np.zeros(len(starts)), np.zeros(len(starts)), None
    with torch.no_grad():
        for i in range(0, len(starts), batch // C):
            s = np.repeat(starts[i:i + batch // C], C)
            ch = np.tile(np.arange(C), len(s) // C)
            x, y = windows(Z, ch, s, L, H)
            e = (net(x) - y).view(-1, C, H)
            se_w[i:i + len(s) // C] = (e ** 2).mean((1, 2)).cpu().numpy()
            ae_w[i:i + len(s) // C] = e.abs().mean((1, 2)).cpu().numpy()
        if keep is not None:
            x, _ = windows(Z, np.arange(C), np.full(C, keep), L, H)
            ex = net(x).cpu().numpy()
    net.train()
    return float(se_w.mean()), float(ae_w.mean()), se_w, ae_w, ex


def run_one(method, H, seed):
    from ch7_nets import ett_data, ett_starts
    D = ett_data('ETTh1', ROWS)
    L = HP['L']
    Z = torch.tensor(D['Z'], device=DEV)
    C = Z.shape[0]
    tr, va, te = (ett_starts(D, p, L, H) for p in ('train', 'val', 'test'))
    torch.manual_seed(seed)
    np.random.seed(seed)
    net = OFA(H, method).to(DEV)
    tot, trn = n_params(net)
    opt = torch.optim.Adam([p for p in net.parameters() if p.requires_grad], lr=LR[method])
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=HP['tmax'], eta_min=1e-8)
    pairs = np.array([(c, s) for s in tr for c in range(C)])
    rng = np.random.default_rng(seed)
    best, state, wait, hist, t0 = np.inf, None, 0, [], time.time()
    for ep in range(1, HP['epochs'] + 1):
        perm = rng.permutation(len(pairs))
        for i in range(0, len(perm), HP['batch']):
            b = pairs[perm[i:i + HP['batch']]]
            x, y = windows(Z, b[:, 0], b[:, 1], L, H)
            loss = F.mse_loss(net(x), y)
            opt.zero_grad()
            loss.backward()
            opt.step()
        v = evaluate(net, Z, va, L, H)[0]
        hist.append(v)
        sched.step()
        if v < best:
            best, wait, best_ep = v, 0, ep
            state = {k: t.detach().to('cpu').clone() for k, t in net.state_dict().items()}
        else:
            wait += 1
            if wait >= HP['patience']:
                break
        print(f'      ofa {method} H={H} seed={seed} epoch {ep}: val MSE {v:.4f} ({time.time() - t0:.0f} s)', flush=True)
    if DEV == 'mps':
        torch.mps.synchronize()
    secs = time.time() - t0
    net.load_state_dict(state)
    keep = int(te[len(te) // 2])
    mse, mae, se_w, ae_w, ex = evaluate(net, Z, te, L, H, keep=keep)
    print(f'   ofa {method} H={H} seed={seed}: test MSE {mse:.4f} MAE {mae:.4f}, {len(hist)} epochs, {secs:.0f} s, '
          f'{trn}/{tot} trainable', flush=True)
    return dict(test_mse=mse, test_mae=mae, se_w=se_w.astype(np.float32), ae_w=ae_w.astype(np.float32), ex=ex,
                ex_start=keep, test_first=int(te[0]), val_mse=best, hist=np.array(hist), best_epoch=best_ep,
                epochs=len(hist), secs=secs, secs_epoch=secs / len(hist), n_params=tot, n_train=trn, H=H, L=L)


def path(name):
    return os.path.join(CACHE, name + '.npz')


def tasks(seeds=SEEDS):
    return [(m, H, s) for s in seeds for H in HS for m in METHODS]


def main(argv):
    os.makedirs(CACHE, exist_ok=True)
    todo = tasks() if (not argv or argv[0] == 'all') else [(argv[0], int(argv[1]), int(argv[2]))]
    for m, H, s in todo:
        name = f'ofa_{m}_{H}_{s}'
        if os.path.exists(path(name)):
            continue
        out = run_one(m, H, s)
        tmp = path(name)[:-4] + '.tmp.npz'
        np.savez(tmp, **{k: np.asarray(v) for k, v in out.items() if v is not None})
        os.replace(tmp, path(name))


if __name__ == '__main__':
    main(sys.argv[1:])
