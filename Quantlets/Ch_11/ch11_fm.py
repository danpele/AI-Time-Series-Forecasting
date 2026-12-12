"""
ch11_fm.py -- forecasts of the 2026 time series foundation models of Chapter 11 (AITS)
====================================================================================
Pretrained weights only from the official Hugging Face repositories of the authors, revisions pinned in MODELS
(downloaded with huggingface_hub.snapshot_download at that commit). Every task caches its result in
Quantlets/Ch_11/cache (one file per model and task), so that a stopped run resumes; generate_all_charts.py only reads
the caches. Inference runs on the processor (4 threads), so that the recorded times are comparable.
  * cov <model> <variant>  Romanian load, the 73 rolling origins of Chapter 10 (13 November 2025 - 12 November 2026,
                           every 5 days, 24 hours ahead, context 2048 hours), with or without covariates known over
                           the horizon: U = none, C = temperature + day-ahead price + holiday, T = temperature +
                           holiday, P = price + holiday, H = holiday only.
  * ser <model> <series>   the seven series of Chapter 10 (same origins, context 2048, univariate), for the scaling
                           curves and the cost/accuracy frontier on the processor.
  * ft <mode>              Chronos-2 fine-tuned on the Romanian load before the first origin (1 January 2023 -
                           12 November 2025): lora_U, lora_C (LoRA, Hu et al. 2022) and full_U (all weights), then the
                           same 73 forecasts as the cov task.
  * tab <backbone> <variant> TabPFN-TS featurisation (Hoo et al. 2025): running index, calendar sine/cosine pairs and
                           the five largest periodogram peaks of the context, plus the covariates; TabPFN v2 regressor
                           and TabICLv2 regressor (checkpoints pinned in TAB), context of 4096 hours, 73 origins.
  * all [kind ...]         every task whose cache is missing.
Library defaults of each model are kept, except cross_learning=False for Chronos-2 and Chronos-3 (each origin is
forecast on its own: a batch never mixes the histories of different origins).
Environment: Python 3.13 with chronos-forecasting 3.0.0, timesfm 3.0.2 (timesfm3), tirex-2 0.5.0, tfc-t0 0.6.1,
timestral (github.com/mistralai/timestral), toto-2 (github.com/DataDog/toto, toto2), peft 0.22.0; tirex-2 runs with
TORCHDYNAMO_DISABLE=1 (its compiled kernels load a second OpenMP runtime on macOS).
Run:  TORCHDYNAMO_DISABLE=1 OMP_NUM_THREADS=4 nice -n 15 python3 Quantlets/Ch_11/ch11_fm.py all
AI for Time Series Forecasting - Daniel Traian PELE
"""

import json
import os
import sys
import time
import warnings

os.environ.setdefault('OMP_NUM_THREADS', '4')
os.environ.setdefault('TORCHDYNAMO_DISABLE', '1')
import numpy as np                                                  # noqa: E402
import pandas as pd                                                 # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CACHE = os.path.join(HERE, 'cache')
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
sys.path.insert(0, os.path.join(HERE, '..', 'Ch_10'))
from ch10_fm import SERIES, load_series, origins, CTX_MAX, TAUS    # noqa: E402

warnings.filterwarnings('ignore')
SEED = 2026
# key: (display name, library, Hugging Face repository, revision (commit), licence on the model page,
#       parameters in millions (safetensors metadata), covariates known over the horizon)
MODELS = {
    'chronos2': ('Chronos-2', 'chronos', 'amazon/chronos-2', '29ec3766d36d6f73f0696f85560a422f50e8498c', 'Apache 2.0', 119.5, True),
    'c3_tiny': ('Chronos-3 tiny', 'chronos', 'amazon/chronos-3-tiny', '2e83f1493447bff4ff28c9e810298afca3d52273', 'Apache 2.0', 24.7, True),
    'c3_mini': ('Chronos-3 mini', 'chronos', 'amazon/chronos-3-mini', '5cb6b99d5bc3d8c2817dd54045e683835aba4746', 'Apache 2.0', 46.4, True),
    'c3_small': ('Chronos-3 small', 'chronos', 'amazon/chronos-3-small', '807c03969daac1d7048aa2af2b7dadcee11d4747', 'Apache 2.0', 155.6, True),
    'c3_base': ('Chronos-3 base', 'chronos', 'amazon/chronos-3-base', '82143e8cca0640097599f53020829e66423e1f20', 'Apache 2.0', 473.4, True),
    'timesfm3': ('TimesFM-3', 'timesfm3', 'google/timesfm-3.0-pytorch', '297aa8f81ab7e152fa70c00de64e2da596d50572', 'TimesFM Non-Commercial License v1.0', 330.7, True),
    'tirex2': ('TiRex-2', 'tirex2', 'NX-AI/TiRex-2', '352636173653592b6dceb3fbeee9224ca97952a9', 'Apache 2.0', 82.5, True),
    't0gamma': ('t0-gamma', 't0', 'theforecastingcompany/t0-gamma', 'fef67abad3eed4f227c7b536a6e8ee4e9ab1080d', 'Apache 2.0', 255.6, True),
    'ts_5m': ('Timestral 5M', 'timestral', 'mistralai/Timestral-5M', 'bdd20cfc15a3fea0e4cb5ccef37f8d3ca7aa335f', 'Modified MIT (revenue cap)', 5.2, True),
    'ts_28m': ('Timestral 28M', 'timestral', 'mistralai/Timestral-28M', '49b26409ac87b5935539a5d8ffe7f397b720db47', 'Modified MIT (revenue cap)', 27.8, True),
    'ts_123m': ('Timestral 123M', 'timestral', 'mistralai/Timestral-123M', '5a147287addda85f6acd8da3fb8858fe9af7e8f7', 'Modified MIT (revenue cap)', 122.6, True),
    'ts_209m': ('Timestral 209M', 'timestral', 'mistralai/Timestral-209M', '9874d252ab0aae16f7f7c999f98f98d6ad7d8365', 'Modified MIT (revenue cap)', 209.3, True),
    'toto_4m': ('Toto 2.0 4M', 'toto2', 'Datadog/Toto-2.0-4m', '8306a9801cf98c0f5ffe4b2dcc8f496e616d84d9', 'Apache 2.0', 4.1, False),
    'toto_22m': ('Toto 2.0 22M', 'toto2', 'Datadog/Toto-2.0-22m', '685e4ae3e2be8d8998025e53dd98e7fdcb296a89', 'Apache 2.0', 21.9, False),
    'toto_313m': ('Toto 2.0 313M', 'toto2', 'Datadog/Toto-2.0-313m', 'a7bab288f5e95f8606f8306f86659357e1c001ef', 'Apache 2.0', 312.7, False),
    'toto_1b': ('Toto 2.0 1B', 'toto2', 'Datadog/Toto-2.0-1B', '1604e1a5242884fb9848f88c4ced14f4dc62d9d3', 'Apache 2.0', 1041.0, False),
}
FAMILIES = {'Chronos-3': ['c3_tiny', 'c3_mini', 'c3_small', 'c3_base'],
            'Timestral': ['ts_5m', 'ts_28m', 'ts_123m', 'ts_209m'],
            'Toto 2.0': ['toto_4m', 'toto_22m', 'toto_313m', 'toto_1b']}
COV_MODELS = ['chronos2', 'c3_small', 'c3_base', 'timesfm3', 'tirex2', 't0gamma', 'ts_123m']
VARIANTS = {'U': [], 'C': ['temp', 'price', 'hol'], 'T': ['temp', 'hol'], 'P': ['price', 'hol'], 'H': ['hol']}
ABLATION = ['chronos2', 'c3_base']                  # the models of the T, P and H variants

# =============================================================================
# DATA: ROMANIAN LOAD AND ITS COVARIATES
# =============================================================================
CITIES = ['Bucharest', 'Cluj-Napoca', 'Iasi', 'Timisoara', 'Constanta', 'Craiova', 'Brasov']
PRICE_API = 'https://api.energy-charts.info/price?bzn=RO&start={a}&end={b}'
PRICE_FILE = os.path.join(ROOT, 'data', 'energy', '_parts', 'ro_price_hourly.csv')   # local cache (as in Chapter 5)
TEMP_FILE = os.path.join(ROOT, 'data', 'weather', 'ro_temperature_hourly.csv.gz')
TRAIN = ('2023-01-01', '2025-11-12')                # fine-tuning sample: every hour before the first origin


def _table_to_series(tab):
    s = tab.stack()
    s.index = [d + pd.Timedelta(hours=int(str(h).lstrip('h'))) for d, h in s.index]
    return s.astype(float).sort_index()


def ro_price_hourly():
    """Romanian day-ahead price (EUR/MWh), days x 24, local time: the local cache of Chapter 5, downloaded from
    Energy-Charts (no key) when missing; hourly means of the quarter-hourly prices from 1 October 2025."""
    if not os.path.exists(PRICE_FILE):
        sys.path.insert(0, os.path.join(HERE, '..', 'Ch_05'))
        from generate_all_charts import download_ro_price                                   # noqa: E402
        download_ro_price()
    return pd.read_csv(PRICE_FILE, index_col='date', parse_dates=True)


def covariates():
    """Hourly covariates on the time axis of the load: mean 2-metre temperature of seven Romanian cities (ERA5),
    day-ahead price of day D (cleared at noon of day D-1, before the issue time of the forecast), holiday flag."""
    y = load_series('ro_load')
    t = pd.read_csv(TEMP_FILE, index_col='time', parse_dates=True)[CITIES].mean(axis=1)
    p = _table_to_series(ro_price_hourly())
    days = pd.DatetimeIndex(y.index.normalize())
    from aits_data import ro_holidays
    hol = days.isin(ro_holidays(range(2023, 2027))).astype(float)
    X = pd.DataFrame({'temp': t.reindex(y.index).values, 'price': p.reindex(y.index).values, 'hol': hol}, index=y.index)
    return y, X.interpolate(limit_direction='both')


def cov_task_inputs(variant, C=CTX_MAX):
    y, X = covariates()
    pos = origins('ro_load', y)
    H = SERIES['ro_load'][3]
    ctx = [y.values[p - C:p] for p in pos]
    cov = [X[VARIANTS[variant]].values[p - C:p + H].T for p in pos] if VARIANTS[variant] else None
    Y = np.stack([y.values[p:p + H] for p in pos])
    return pos, ctx, cov, Y, VARIANTS[variant]


# =============================================================================
# MODELS
# =============================================================================
_LOADED = {}


def _torch():
    import torch
    torch.set_num_threads(int(os.environ.get('OMP_NUM_THREADS', '4')))
    torch.manual_seed(SEED)
    return torch


def snap(key):
    from huggingface_hub import snapshot_download
    _, _, repo, rev, *_ = MODELS[key]
    return snapshot_download(repo, revision=rev)


def load(key):
    if key in _LOADED:
        return _LOADED[key]
    _LOADED.clear()
    torch = _torch()
    lib = MODELS[key][1]
    t0 = time.time()
    if lib == 'chronos':
        from chronos import BaseChronosPipeline
        m = BaseChronosPipeline.from_pretrained(snap(key), device_map='cpu', torch_dtype=torch.float32)
    elif lib == 'timesfm3':
        from timesfm3 import TimesFM3Forecaster
        m = TimesFM3Forecaster.from_pretrained(snap(key), device='cpu')
    elif lib == 'tirex2':
        from tirex2 import load_model
        m = load_model(snap(key), device='cpu')
    elif lib == 't0':
        from t0 import T0Forecaster
        m = T0Forecaster.from_pretrained(snap(key)).eval()
    elif lib == 'timestral':
        from timestral import TimestralForecaster
        m = TimestralForecaster.from_pretrained(snap(key), device='cpu')
    elif lib == 'toto2':
        from toto2 import Toto2Model
        m = Toto2Model.from_pretrained(snap(key)).eval()
    else:
        raise KeyError(key)
    _LOADED[key] = m
    _LOADED['load_secs'] = time.time() - t0
    return m


def forecast(key, contexts, H, cov=None, names=None, batch=16):
    """Zero-shot forecasts (n, H, 9) at the levels TAUS. cov: list of (F, C + H) arrays known over the context and
    the horizon (None: univariate). The model is given the context and, if any, the covariates; nothing else."""
    torch = _torch()
    m = load(key)
    lib = MODELS[key][1]
    n = len(contexts)
    ctx = [np.asarray(c, np.float32) for c in contexts]
    cov = [np.asarray(c, np.float32) for c in cov] if cov is not None else None
    names = names or [f'x{j}' for j in range(0 if cov is None else cov[0].shape[0])]
    out = []
    with torch.no_grad():
        for i in range(0, n, batch):
            idx = range(i, min(n, i + batch))
            if lib == 'chronos':
                inp = []
                for j in idx:
                    d = {'target': ctx[j]}
                    if cov is not None:
                        C = len(ctx[j])
                        d['past_covariates'] = {nm: cov[j][f, :C] for f, nm in enumerate(names)}
                        d['future_covariates'] = {nm: cov[j][f, C:] for f, nm in enumerate(names)}
                    inp.append(d)
                q, _ = m.predict_quantiles(inp, prediction_length=H, quantile_levels=TAUS, cross_learning=False)
                out += [np.asarray(x.cpu())[0] for x in q]
            elif lib == 'timesfm3':
                r = m.predict_batch([ctx[j] for j in idx], H, return_quantiles=True,
                                    past_future_covariates=[cov[j] for j in idx] if cov is not None else None)
                out += [np.asarray(o.quantiles)[:H] for o in r]
            elif lib == 'tirex2':
                from tirex2 import TimeseriesType
                ts = [TimeseriesType(target=torch.tensor(ctx[j])[None], past_covariates=None,
                                     future_covariates=torch.tensor(cov[j]) if cov is not None else None) for j in idx]
                f = m.forecast(ts, prediction_length=H, output_type='numpy')
                out += [np.asarray(x)[0].T for x in f]                               # (1, 9, H) -> (H, 9)
            elif lib == 't0':
                x = torch.tensor(np.stack([ctx[j] for j in idx]))
                fc = torch.tensor(np.stack([cov[j] for j in idx])) if cov is not None else None
                o = m.predict(x, horizon=H, quantile_levels=TAUS, future_covariates=fc)
                out += list(np.asarray(o.quantiles.cpu()))
            elif lib == 'timestral':
                x = np.stack([ctx[j] for j in idx])
                kc = np.stack([cov[j] for j in idx]) if cov is not None else None
                f = m.forecast(x, H, known_covariates=kc)
                Qs = np.stack([np.asarray(f.quantile(t).cpu()).reshape(len(idx), H) for t in TAUS], axis=-1)
                out += list(Qs)
            elif lib == 'toto2':
                tg = torch.tensor(np.stack([ctx[j] for j in idx]))[:, None]
                q = m.forecast({'target': tg, 'target_mask': torch.ones_like(tg, dtype=torch.bool),
                                'series_ids': torch.zeros(len(idx), 1, dtype=torch.long)},
                               horizon=H, decode_block_size=768, has_missing_values=False)
                out += list(np.asarray(q.cpu())[:, :, 0, :H].transpose(1, 2, 0))       # (9, B, 1, H) -> (B, H, 9)
    return np.sort(np.stack(out).astype(float), axis=-1)


# =============================================================================
# FINE-TUNING (Chronos-2, official fit method of chronos-forecasting)
# =============================================================================
FT = {   # mode: (finetune_mode, variant, learning rate, steps, batch size)
    'lora_U': ('lora', 'U', 1e-5, 1000, 32),
    'lora_C': ('lora', 'C', 1e-5, 1000, 32),
    'full_U': ('full', 'U', 1e-6, 1000, 32),
}
FT_CTX = 2048


def ft_task(mode):
    torch = _torch()
    fmode, variant, lr, steps, bs = FT[mode]
    from chronos import BaseChronosPipeline
    from chronos.chronos2.preprocess import from_list_of_dicts
    y, X = covariates()
    tr = (y.index >= TRAIN[0]) & (y.index < pd.Timestamp(TRAIN[1]) + pd.Timedelta(days=1))
    names = VARIANTS[variant]
    d = {'target': y.values[tr].astype(np.float32)}
    if names:
        d['past_covariates'] = {nm: X[nm].values[tr].astype(np.float32) for nm in names}
    H = SERIES['ro_load'][3]
    inputs = from_list_of_dicts([d], prediction_length=H, known_covariates_names=names or None)
    pipe = BaseChronosPipeline.from_pretrained(snap('chronos2'), device_map='cpu', torch_dtype=torch.float32)
    out_dir = os.path.join(CACHE, f'ft_{mode}')
    t0 = time.time()
    ft = pipe.fit(inputs, prediction_length=H, finetune_mode=fmode, context_length=FT_CTX, learning_rate=lr,
                  num_steps=steps, batch_size=bs, output_dir=out_dir, seed=SEED, report_to='none',
                  use_cpu=True, save_strategy='no', logging_steps=50, remove_printer_callback=False)
    secs_fit = time.time() - t0
    _LOADED.clear()
    _LOADED['ft'] = ft
    pos, ctx, cov, Y, nm = cov_task_inputs(variant)
    MODELS['ft'] = ('Chronos-2 fine-tuned', 'chronos', '', '', '', 0, True)
    t1 = time.time()
    Q = forecast('ft', ctx, H, cov, nm)
    n_train = sum(p.numel() for p in ft.model.parameters() if p.requires_grad) if fmode == 'full' else \
        sum(p.numel() for n_, p in ft.model.named_parameters() if 'lora' in n_)
    return {'Q': Q, 'pos': pos, 'Y': Y, 'secs_fit': secs_fit, 'secs_pred': time.time() - t1,
            'n_train_obs': int(tr.sum()), 'n_trainable': int(n_train)}


# =============================================================================
# TABULAR FOUNDATION MODELS: THE TabPFN-TS FEATURISATION (Hoo et al. 2025, Section 3.1 and Appendix A)
# =============================================================================
TAB = {   # backbone: (display name, Hugging Face repository, revision, checkpoint file)
    'tabpfn': ('TabPFN-TS (TabPFN-v2)', 'Prior-Labs/TabPFN-v2-reg', '02a44705ff7790b50cded404bc59adb94da456a1',
               'tabpfn-v2-regressor-2noar4o2.ckpt'),
    'tabicl': ('TabICLv2 with the TabPFN-TS features', 'jingang/TabICL', '4dcd344ece2c00be9e831fdd35bed57b5ad83e19',
               'tabicl-regressor-v2-20260212.ckpt'),
}
TAB_CTX = 4096                                       # the most recent 4096 observations (Appendix A.3)
CAL = [('second', 60), ('minute', 60), ('hour', 24), ('dayofweek', 7), ('day', 30.5), ('dayofyear', 365),
       ('week', 52), ('month', 12)]                  # the eight cyclic calendar components and their periods


def tab_features(idx, ctx_vals, k=5):
    """Rows of the TabPFN-TS design matrix for the time stamps idx (context then horizon): running index, sin/cos of
    the eight calendar components, the calendar year, and sin/cos of the k largest spectral peaks of the context
    (linear detrending, Hann window, zero padding, DC removed; Algorithm 1)."""
    n = len(idx)
    t = np.arange(n, dtype=float)
    cols = [t]
    iso = idx.isocalendar()
    for name, P in CAL:
        v = (np.asarray(iso.week, float) if name == 'week' else np.asarray(getattr(idx, name), float))
        cols += [np.sin(2 * np.pi * v / P), np.cos(2 * np.pi * v / P)]
    cols.append(np.asarray(idx.year, float))
    x = np.asarray(ctx_vals, float)
    C = len(x)
    tt = np.arange(C)
    x = x - np.polyval(np.polyfit(tt, x, 1), tt)
    nfft = 2 ** int(np.ceil(np.log2(4 * C)))
    amp = np.abs(np.fft.rfft(x * np.hanning(C), n=nfft))
    amp[0] = 0
    freqs = np.fft.rfftfreq(nfft)
    peaks = [i for i in range(1, len(amp) - 1) if amp[i] >= amp[i - 1] and amp[i] >= amp[i + 1]]
    top = sorted(peaks, key=lambda i: -amp[i])[:k]
    for i in top:
        cols += [np.sin(2 * np.pi * freqs[i] * t), np.cos(2 * np.pi * freqs[i] * t)]
    return np.column_stack(cols)


TAB_STEP = int(os.environ.get('AITS_TAB_STEP', '1'))   # every TAB_STEP-th origin (1: all 73)


def task_tab(backbone, variant, step=None, limit=None):
    torch = _torch()
    from huggingface_hub import hf_hub_download
    _, repo, rev, ck = TAB[backbone]
    ckpt = hf_hub_download(repo, ck, revision=rev)
    y, X = covariates()
    pos = origins('ro_load', y)[::step or TAB_STEP][:limit]
    H = SERIES['ro_load'][3]
    names = VARIANTS[variant]
    Q, t0 = [], time.time()
    for p in pos:
        idx = y.index[p - TAB_CTX:p + H]
        F = tab_features(idx, y.values[p - TAB_CTX:p])
        if names:
            F = np.column_stack([F, X[names].values[p - TAB_CTX:p + H]])
        Xtr, Xte, ytr = F[:TAB_CTX], F[TAB_CTX:], y.values[p - TAB_CTX:p]
        if backbone == 'tabpfn':
            from tabpfn import TabPFNRegressor
            m = TabPFNRegressor(model_path=ckpt, device='cpu', random_state=SEED, ignore_pretraining_limits=True)
            m.fit(Xtr, ytr)
            q = np.column_stack(m.predict(Xte, output_type='quantiles', quantiles=TAUS))
        else:
            from tabicl import TabICLRegressor
            m = TabICLRegressor(model_path=ckpt, allow_auto_download=False, device='cpu', random_state=SEED)
            m.fit(Xtr, ytr)
            q = np.asarray(m.predict(Xte, output_type='quantiles', alphas=TAUS))
        Q.append(np.sort(q, axis=-1))
    return {'Q': np.stack(Q), 'pos': pos, 'Y': np.stack([y.values[p:p + H] for p in pos]),
            'secs_pred': time.time() - t0, 'secs_load': 0.0}


# =============================================================================
# DRIVER
# =============================================================================
def path(name):
    return os.path.join(CACHE, name + '.npz')


def run(name, fn, *a):
    if os.path.exists(path(name)):
        return
    t0 = time.time()
    out = fn(*a)
    out['secs_total'] = time.time() - t0
    out.setdefault('secs_load', _LOADED.get('load_secs', np.nan))
    np.savez(path(name), **{k: np.asarray(v) for k, v in out.items()})
    print(f'{name}: {time.time() - t0:.0f} s', flush=True)


def task_cov(key, variant):
    pos, ctx, cov, Y, nm = cov_task_inputs(variant)
    load(key)
    t0 = time.time()
    Q = forecast(key, ctx, SERIES['ro_load'][3], cov, nm)
    return {'Q': Q, 'pos': pos, 'Y': Y, 'secs_pred': time.time() - t0}


def task_ser(key, s):
    y = load_series(s)
    pos = origins(s, y)
    H = SERIES[s][3]
    ctx = [y.values[max(0, p - CTX_MAX):p] for p in pos]
    if len({len(c) for c in ctx}) > 1:                          # left-pad short contexts with their first value
        ctx = [np.concatenate([np.full(CTX_MAX - len(c), c[0]), c]) for c in ctx]
    load(key)
    t0 = time.time()
    Q = forecast(key, ctx, H)
    return {'Q': Q, 'pos': pos, 'Y': np.stack([y.values[p:p + H] for p in pos]), 'secs_pred': time.time() - t0}


SER_ORDER = ['chronos2', 'timesfm3', 'tirex2', 't0gamma', 'c3_tiny', 'c3_mini', 'c3_small', 'c3_base',
             'ts_5m', 'ts_28m', 'ts_123m', 'ts_209m', 'toto_4m', 'toto_22m', 'toto_313m', 'toto_1b']
TASKS = {
    'cov': [(f'cov_{k}_{v}', task_cov, k, v) for k in COV_MODELS for v in ('U', 'C')]
    + [(f'cov_{k}_{v}', task_cov, k, v) for k in ABLATION for v in ('T', 'P', 'H')],
    'ser': [(f'ser_{k}_{s}', task_ser, k, s) for k in SER_ORDER for s in SERIES],
    'ft': [(f'ft_{m}', ft_task, m) for m in FT],
    'tab': [(f'tab_{b}_{v}', task_tab, b, v) for b in TAB for v in ('U', 'C')],
}


def main(argv):
    os.makedirs(CACHE, exist_ok=True)
    if argv and argv[0] == 'all':
        for k in argv[1:] or list(TASKS):
            for name, fn, *a in TASKS[k]:
                run(name, fn, *a)
        return
    kind, *a = argv
    for name, fn, *args in TASKS[kind]:
        if list(args) == a or not a:
            run(name, fn, *args)


if __name__ == '__main__':
    main(sys.argv[1:])
