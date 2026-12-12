"""
moirai_runner.py -- zero-shot quantile forecasts of Moirai 2.0 (Salesforce), called by ch10_fm.py
==================================================================================================
Moirai 2.0 needs the uni2ts library of Salesforce (pip install uni2ts), which pins an older PyTorch than the other
models of the chapter, so it runs in its own Python environment and exchanges arrays through an .npz file.
Input file:  contexts (object array of 1-d float arrays), H (horizon), C (context length)
Output file: Q (n, H, 9), the forecasts at the levels 0.1, ..., 0.9
Weights: Salesforce/moirai-2.0-R-small, revision pinned below (official Hugging Face repository of the authors).
Run:  python moirai_runner.py <input.npz> <output.npz>
AI for Time Series Forecasting - Daniel Traian PELE
"""

import os
import sys

import numpy as np
import torch

REPO = 'Salesforce/moirai-2.0-R-small'
REVISION = '30f43ff08c8494f4943ae1521e9d4e94a0fbb389'
BATCH = 64


def main(inp, out):
    torch.set_num_threads(int(os.environ.get('OMP_NUM_THREADS', '4')))
    from uni2ts.model.moirai2 import Moirai2Forecast, Moirai2Module
    z = np.load(inp, allow_pickle=True)
    ctx, H, C = list(z['contexts']), int(z['H']), int(z['C'])
    module = Moirai2Module.from_pretrained(REPO, revision=REVISION)
    model = Moirai2Forecast(prediction_length=H, target_dim=1, feat_dynamic_real_dim=0, past_feat_dynamic_real_dim=0,
                            context_length=C, module=module)
    out_q = []
    for i in range(0, len(ctx), BATCH):
        q = model.predict([np.asarray(c, np.float32)[-C:] for c in ctx[i:i + BATCH]])   # (b, 9, H)
        out_q.append(np.swapaxes(np.asarray(q, np.float32), 1, 2))
    np.savez(out, Q=np.sort(np.concatenate(out_q), axis=-1))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
