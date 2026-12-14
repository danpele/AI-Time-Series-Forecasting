"""
llm_core.py -- local open-weight language models for the forecasts of Chapter 12 (AITS)
=======================================================================================
Pretrained weights only from the official Hugging Face repositories of the authors (Qwen), revisions pinned in LLMS.
No API, no key: every model runs on this machine (Apple MPS in bfloat16, or CUDA / CPU elsewhere).
  * LLMTime (Gruver et al. 2023): the series as a string of digits, the LLaMA settings of the authors' repository
    (github.com/ngruver/llmtime, experiments/run_darts.py, llama_hypers): scaling x -> (x - b) / a with
    b = min - 0.3 (max - min) and a the 0.99-quantile of x - b, three digits of precision without a decimal point,
    "," between time steps, only the tokens 0-9 and "," allowed, temperature 1.0, nucleus 0.9, 20 samples, median as
    the point forecast, the history truncated to fit a context window of 4,096 tokens (LLaMA-2) with 1.2 times the
    expected output length; NLL per dimension of the realised values from the digit probabilities (uniform inside the
    bin of width 10^-3, plus the log Jacobian of the scaling).
  * chat(...): one reply of an instruction-tuned model (Qwen3-8B, thinking switched off unless asked for).
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import time

os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np                                                  # noqa: E402

# key: (display name, Hugging Face repository, revision (commit), parameters in billions, licence, kind)
LLMS = {
    'q17': ('Qwen3-1.7B-Base', 'Qwen/Qwen3-1.7B-Base', 'ea980cb0a6c2ae4b936e82123acc929f1cec04c1', 1.72, 'Apache 2.0', 'base'),
    'q4': ('Qwen3-4B-Base', 'Qwen/Qwen3-4B-Base', '906bfd4b4dc7f14ee4320094d8b41684abff8539', 4.02, 'Apache 2.0', 'base'),
    'q8': ('Qwen3-8B-Base', 'Qwen/Qwen3-8B-Base', '49e3418fbbbca6ecbdf9608b4d22e5a407081db4', 8.19, 'Apache 2.0', 'base'),
    'q8i': ('Qwen3-8B', 'Qwen/Qwen3-8B', 'b968826d9c46dd6066d109eabc6255188de91218', 8.19, 'Apache 2.0', 'instruct'),
}
LLAMA = dict(alpha=0.99, beta=0.3, prec=3, sep=',', temp=1.0, top_p=0.9, n=20, ctx_tokens=4096, step_mult=1.2)
SEED = 2026
_LOADED = {}


def device():
    import torch
    if os.environ.get('AITS_LLM_DEVICE'):
        return os.environ['AITS_LLM_DEVICE']
    return 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'


def load(key):
    """Tokenizer and model of LLMS[key] (one model in memory at a time)."""
    if key in _LOADED:
        return _LOADED[key]
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    _LOADED.clear()
    if torch.backends.mps.is_available():
        torch.mps.empty_cache()
    _, repo, rev, *_ = LLMS[key]
    tok = AutoTokenizer.from_pretrained(repo, revision=rev)
    dt = torch.bfloat16 if device() != 'cpu' else torch.float32
    m = AutoModelForCausalLM.from_pretrained(repo, revision=rev, dtype=dt).to(device()).eval()
    _LOADED[key] = (tok, m)
    return tok, m


# =============================================================================
# LLMTIME: SERIALISATION (data/serialize.py of the authors' repository, base 10, unsigned output)
# =============================================================================
def scaler(hist, alpha=LLAMA['alpha'], beta=LLAMA['beta']):
    """Offset b and scale a of the LLMTime transform x -> (x - b) / a."""
    h = np.asarray(hist, float)
    h = h[~np.isnan(h)]
    b = h.min() - beta * (h.max() - h.min())
    a = np.quantile(h - b, alpha)
    return b, (a if a > 0 else 1.0)


def serialize(z, prec=LLAMA['prec'], sep=LLAMA['sep']):
    """Fixed precision, no decimal point, leading zeros removed: 0.523 -> '523', 1.05 -> '1050'; trailing sep."""
    v = np.floor(np.abs(np.asarray(z, float)) * 10 ** prec + 1e-9).astype(np.int64)
    return sep.join(str(int(x)) for x in v) + sep


def deserialize(s, H, prec=LLAMA['prec'], sep=LLAMA['sep']):
    """First H values of a generated string (half-bin correction); None if no value could be read."""
    out = []
    for part in s.split(sep):
        d = ''
        for ch in part:
            if ch.isdigit():
                d += ch
            else:
                break
        if d:
            out.append(int(d) / 10 ** prec + 0.5 / 10 ** prec)
        if len(out) == H:
            break
    return np.array(out) if out else None


def truncate(tok, z, H, ctx_tokens=LLAMA['ctx_tokens'], step_mult=LLAMA['step_mult']):
    """Longest suffix of the scaled history whose tokens plus 1.2 times the expected output fit the window
    (truncate_input of the authors' code)."""
    n = len(z)
    lo, hi = 1, n
    best = 1
    while lo <= hi:                                                 # token count grows with the suffix length
        k = (lo + hi) // 2
        s = serialize(z[n - k:])
        nt = len(tok(s)['input_ids'])
        if nt + nt / k * H * step_mult <= ctx_tokens:
            best, lo = k, k + 1
        else:
            hi = k - 1
    return n - best


def _allowed(tok, sep=LLAMA['sep']):
    return [tok.convert_tokens_to_ids(c) for c in '0123456789' + sep]


def backend():
    """'mlx' on Apple silicon when mlx-lm is installed (much lower overhead per decoding step), else 'torch'."""
    if os.environ.get('AITS_LLM_BACKEND'):
        return os.environ['AITS_LLM_BACKEND']
    try:
        import mlx_lm                                               # noqa: F401
        return 'mlx'
    except ImportError:
        return 'torch'


def load_mlx(key):
    if ('mlx', key) in _LOADED:
        return _LOADED[('mlx', key)]
    from huggingface_hub import snapshot_download
    from mlx_lm import load as mload
    _LOADED.clear()
    _, repo, rev, *_ = LLMS[key]
    m, tok = mload(snapshot_download(repo, revision=rev))
    tok = getattr(tok, '_tokenizer', tok)                           # the Hugging Face tokenizer
    _LOADED[('mlx', key)] = (tok, m)
    return tok, m


def _sample_mlx(key, p_ids, t_ids, H, n, seed, max_new, allowed, sep_id, temp, top_p):
    """Constrained sampling on Apple silicon: prefill once (prompt and, if given, the realised tokens t_ids), keep the
    prompt part of the cache, copy it n times, then draw the n continuations in one batch from the allowed tokens only
    (temperature, nucleus top_p), until each holds H separators. Returns the decoded strings and the log-probability of
    t_ids under the same restriction (None without t_ids)."""
    import mlx.core as mx
    from mlx_lm.models.cache import make_prompt_cache
    tok, m = load_mlx(key)
    P = len(p_ids)
    gi = mx.array(allowed)
    cache = make_prompt_cache(m)
    lg = m(mx.array([list(p_ids) + list(t_ids)]), cache=cache)[0, P - 1:][:, gi].astype(mx.float32)
    ll = None
    if t_ids:
        lp = lg[:-1] - mx.logsumexp(lg[:-1], axis=-1, keepdims=True)
        pos = {t: j for j, t in enumerate(allowed)}
        ll = float(mx.take_along_axis(lp, mx.array([pos[t] for t in t_ids])[:, None], axis=1).sum())
    alloc = P + max_new + 8
    for c in cache:
        k, v = c.keys[..., :P, :], c.values[..., :P, :]
        K = mx.zeros((n, k.shape[1], alloc, k.shape[3]), k.dtype)
        Vv = mx.zeros((n, v.shape[1], alloc, v.shape[3]), v.dtype)
        K[..., :P, :] = mx.repeat(k, n, axis=0)
        Vv[..., :P, :] = mx.repeat(v, n, axis=0)
        c.keys, c.values, c.offset = K, Vv, P
    mx.random.seed(seed)
    logits = mx.repeat(lg[0:1], n, axis=0)
    sep_j = allowed.index(sep_id)
    gen = []
    for step in range(max_new):
        pr = mx.softmax(logits / temp, axis=-1)
        order = mx.argsort(-pr, axis=-1)
        sp = mx.take_along_axis(pr, order, axis=-1)
        cs = mx.cumsum(sp, axis=-1)
        sp = mx.where((cs - sp) > top_p, 0.0, sp)                 # nucleus: smallest set with mass >= top_p
        j = mx.random.categorical(mx.log(sp + 1e-30), axis=-1)
        nxt = mx.take_along_axis(order, j[:, None], axis=-1)      # index into the allowed tokens
        gen.append(nxt)
        if step % 8 == 7 or step == max_new - 1:
            nsep = (np.array(mx.concatenate(gen, 1)) == sep_j).sum(1)
            if (nsep >= H).all():
                break
        logits = m(gi[nxt], cache=cache)[:, -1, gi].astype(mx.float32)
    G = np.array(allowed)[np.array(mx.concatenate(gen, 1))]
    return tok.batch_decode(G.tolist()), ll


def _llmtime_mlx(key, p_ids, t_ids, H, n, seed, max_new):
    tok, _ = load_mlx(key)
    good = _allowed(tok)
    return _sample_mlx(key, p_ids, t_ids, H, n, seed, max_new, good, good[-1], LLAMA['temp'], LLAMA['top_p'])


def llmtime(key, hist, y_true, H, n=LLAMA['n'], seed=SEED):
    """LLMTime forecast of one origin: samples (n, H) in the original units, the NLL per dimension of y_true (None if
    not given), the number of context values and tokens, the share of samples padded, and the seconds taken."""
    t0 = time.time()
    if backend() == 'mlx':
        tok, _ = load_mlx(key)
    else:
        tok, m = load(key)
    b, a = scaler(hist)
    z = (np.asarray(hist, float) - b) / a
    z = np.where(np.isnan(z), np.nanmean(z), z)
    cut = truncate(tok, z, H)
    zc = z[cut:]
    p_ids = tok(serialize(zc))['input_ids']
    t_ids = tok(serialize(np.maximum((np.asarray(y_true, float) - b) / a, 0)))['input_ids'] if y_true is not None else []
    P = len(p_ids)
    max_new = int(np.ceil(P / len(zc) * H * LLAMA['step_mult']))
    if backend() == 'mlx':
        strs, ll = _llmtime_mlx(key, p_ids, t_ids, H, n, seed, max_new)
        nll = ll / H - LLAMA['prec'] * np.log(10) + np.log(a) if ll is not None else None
        return _finish(strs, nll, zc, a, b, H, n, P, t0)
    import torch
    dev = device()
    good = torch.tensor(_allowed(tok), device=dev)
    mask = torch.full((m.config.vocab_size,), float('-inf'), device=dev)
    mask[good] = 0.0
    torch.manual_seed(seed)
    with torch.no_grad():
        x = torch.tensor([p_ids + t_ids], device=dev)
        out = m(x, use_cache=True, logits_to_keep=len(t_ids) + 1)
        lg = out.logits[0].float()                                  # positions P-1 ... P+len(t)-1
        nll = None
        if t_ids:
            lp = torch.log_softmax(lg[:-1] + mask, dim=-1)
            ll = lp[torch.arange(len(t_ids), device=dev), torch.tensor(t_ids, device=dev)].sum().item()
            nll = -ll / H - LLAMA['prec'] * np.log(10) + np.log(a)    # NLL/D in the original units
        cache = out.past_key_values
        cache.crop(-len(t_ids)) if t_ids else None
        cache.batch_repeat_interleave(n)
        logits = lg[0:1].repeat(n, 1)
        gen = torch.empty((n, 0), dtype=torch.long, device=dev)
        nsep = torch.zeros(n, dtype=torch.long, device=dev)
        sep_id = tok.convert_tokens_to_ids(LLAMA['sep'])
        for _ in range(max_new):
            l = (logits + mask) / LLAMA['temp']
            pr = torch.softmax(l, dim=-1)
            sp, si = torch.sort(pr, dim=-1, descending=True)
            cs = torch.cumsum(sp, dim=-1)
            sp[(cs - sp) > LLAMA['top_p']] = 0.0                     # nucleus: smallest set with mass >= top_p
            nxt = si.gather(1, torch.multinomial(sp / sp.sum(-1, keepdim=True), 1))
            gen = torch.cat([gen, nxt], 1)
            nsep += (nxt[:, 0] == sep_id).long()
            if bool((nsep >= H).all()):
                break
            o = m(nxt, past_key_values=cache, use_cache=True)
            cache = o.past_key_values
            logits = o.logits[:, -1].float()
    strs = tok.batch_decode(gen.cpu().tolist())
    if dev == 'mps':
        torch.mps.synchronize()
    return _finish(strs, nll, zc, a, b, H, n, P, t0)


def _finish(strs, nll, zc, a, b, H, n, P, t0):
    S, padded = [], 0
    for s in strs:
        v = deserialize(s, H)
        if v is None:
            v, padded = np.full(H, zc[-1]), padded + 1
        elif len(v) < H:
            v, padded = np.concatenate([v, np.full(H - len(v), v[-1])]), padded + 1
        S.append(v * a + b)
    return dict(S=np.array(S), nll=nll, n_ctx=len(zc), n_tok=P, padded=padded / n, secs=time.time() - t0,
                text=strs[0])


# =============================================================================
# CHAT (instruction-tuned model)
# =============================================================================
def chat(messages, key='q8i', max_new=512, temp=0.0, think=False, n=1, seed=SEED, tools=None):
    """Replies of the instruction-tuned model to a list of {'role', 'content'} messages: greedy (temp = 0) or sampled
    (n replies); with think=False the Qwen3 chat template switches the reasoning block off. Returns (replies, seconds,
    prompt tokens, generated tokens)."""
    import torch
    tok, m = load(key)
    dev = device()
    t0 = time.time()
    kw = dict(add_generation_prompt=True, enable_thinking=think)
    if tools is not None:
        kw['tools'] = tools
    prompt = tok.apply_chat_template(messages, tokenize=False, **kw)
    ids = tok(prompt, return_tensors='pt')['input_ids'].to(dev)
    torch.manual_seed(seed)
    with torch.no_grad():
        g = m.generate(ids, max_new_tokens=max_new, do_sample=temp > 0, temperature=temp if temp > 0 else None,
                       top_p=0.95 if temp > 0 else None, top_k=None, num_return_sequences=n,
                       pad_token_id=tok.eos_token_id)
    out = [tok.decode(r[ids.shape[1]:], skip_special_tokens=True) for r in g]
    if dev == 'mps':
        torch.mps.synchronize()
    return out, time.time() - t0, int(ids.shape[1]), int(sum(len(r) - ids.shape[1] for r in g))


# =============================================================================
# INSTRUCTION-TUNED MODEL ON APPLE SILICON (MLX)
# =============================================================================
def chat_ids(key, messages, think=False, tools=None, prefix=''):
    """Token ids of a chat prompt (Qwen3 template; think=False switches the reasoning block off), with an optional
    start of the assistant's reply."""
    tok, _ = load_mlx(key)
    kw = dict(add_generation_prompt=True, enable_thinking=think, tokenize=False)
    if tools is not None:
        kw['tools'] = tools
    return tok(tok.apply_chat_template(messages, **kw) + prefix)['input_ids']


def chat_mlx(key, messages, max_new=1024, think=False, tools=None):
    """Greedy reply of the instruction-tuned model; returns (text, seconds, prompt tokens, generated tokens)."""
    from mlx_lm import generate
    tok, m = load_mlx(key)
    t0 = time.time()
    ids = chat_ids(key, messages, think, tools)
    out = generate(m, tok, prompt=ids, max_tokens=max_new, verbose=False)
    return out, time.time() - t0, len(ids), len(tok(out)['input_ids'])


_PREFIX = {}


def chat_mlx_cached(key, messages, max_new=2048, think=False, tools=None, n_prefix_msgs=1):
    """chat_mlx with the key-value cache of a fixed prompt prefix (the system message and the tools) computed once:
    later calls with the same prefix only prefill their own tokens. Returns (text, seconds, prompt tokens, generated
    tokens)."""
    from mlx_lm import generate
    from mlx_lm.models.cache import make_prompt_cache, trim_prompt_cache
    import mlx.core as mx
    tok, m = load_mlx(key)
    t0 = time.time()
    ids = chat_ids(key, messages, think, tools)
    pre = chat_ids(key, messages[:n_prefix_msgs] + [{'role': 'user', 'content': '\x00'}], think, tools)
    n = 0
    while n < min(len(pre), len(ids)) and pre[n] == ids[n]:
        n += 1
    k = (key, tuple(ids[:n]))
    if _PREFIX.get('k') != k:
        cache = make_prompt_cache(m)
        for i in range(0, n, 2048):                      # prefill the shared prefix in chunks
            m(mx.array([ids[i:min(i + 2048, n)]]), cache=cache)
            mx.eval([c.state for c in cache])
        _PREFIX.update(k=k, cache=cache, n=n)
    cache = _PREFIX['cache']
    out = generate(m, tok, prompt=ids[n:], max_tokens=max_new, verbose=False, prompt_cache=cache)
    gen = len(tok(out)['input_ids'])
    trim_prompt_cache(cache, cache[0].offset - n)       # back to the shared prefix for the next call
    return out, time.time() - t0, len(ids), gen


def direct_mlx(key, messages, H, n=10, seed=SEED, temp=0.7, top_p=0.9, digits=6):
    """Direct prompt (Williams et al. 2025): the reply is restricted to the digits and the separator ',', H values,
    n samples; returns the sampled value arrays (n, H) (padded with the last value if short) and the seconds."""
    tok, _ = load_mlx(key)
    t0 = time.time()
    ids = chat_ids(key, messages)
    allowed = [tok.convert_tokens_to_ids(c) for c in '0123456789,']
    strs, _ = _sample_mlx(key, ids, [], H, n, seed, H * (digits + 1), allowed, allowed[-1], temp, top_p)
    S = []
    for s in strs:
        v = [float(x) for x in s.split(',') if x.isdigit()][:H]
        v = v + [v[-1] if v else np.nan] * (H - len(v))
        S.append(v)
    return np.array(S, float), time.time() - t0, strs[0]
