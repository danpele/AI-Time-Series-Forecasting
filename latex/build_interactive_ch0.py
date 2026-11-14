"""Pipeline smoke test of the interactive page and of the web lecture (chapter 0 is not a course chapter).

    python3 latex/build_chapter0_smoketest.py && python3 latex/aits_build.py compile 0
    python3 latex/build_interactive_ch0.py        # interactive/ch0.html (+ ch0.js, ch0_data.js, ch0_text.js), latex/web_text/ch0.md
    python3 latex/build_web_lecture.py 0          # web/ch0.html with the live block and the course text

One block for the chart of the smoke-test deck (aits_ch0_smoketest): the synthetic hourly series and its lag-k naive
forecast; the initial state (k = 24, last 96 hours) reproduces the slide and its MAE (0.584). Unlike a chapter spec, this file
also writes the chapter script, the data file and a short course text, so that the whole test lives in one committed file;
everything it writes is git-ignored (.gitignore, "Pipeline smoke test output").
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from interactive_common import slider, play, charts, ROOT  # noqa: E402

N = 0
TEX = 'EN/Courses/_smoketest'
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets'

BLOCKS = [('snaive', 'aits_ch0_smoketest', 'check')]
PFX = {'snaive': 'sn'}
SECTIONS = {'check': 'Pipeline check'}
L = dict(h1='Pipeline smoke test',
         note='The slide of the lecture is on the left, the same figure on the right, computed in the browser from the same data. '
              'The ▶ button moves the lag of the naive forecast from 1 to 48 hours.',
         src='Data: a synthetic hourly series with daily seasonality (seed 2026), as in latex/build_chapter0_smoketest.py.')


def widgets():
    return {'snaive': (slider('sn-k', 'Lag k of the naive forecast (hours)', 1, 48, 1, 24) + play('sn-k'), charts('sn-c'))}


QA = {'snaive': ('Which lag gives the smaller mean absolute error on this series, 1 or 24 hours?',
                 'The lag of 24 hours: the series repeats every 24 hours, so the value one day earlier is closer to the current '
                 'value than the value one hour earlier (MAE 0.584 against 0.728).')}

TEXT_JS = """window.CH0_TEXT = {
  mae: (k, v) => `MAE of the lag-${k} naive forecast over the whole sample: ${v}`,
  ratio: (v) => `ratio to the MAE of the one-step naive forecast: ${v}`
};
"""

CH0_JS = r"""// Smoke-test chapter script, written by latex/build_interactive_ch0.py.
(function () {
'use strict';
const { C, $, AX, layout, plot, out, nf, mean, Player, range } = window.AITSI;
const D = window.CH0_DATA, T = window.CH0_TEXT;
const mae = k => mean(D.y.slice(k).map((v, i) => Math.abs(v - D.y[i])));
function draw() {
  const k = +$('sn-k').value, n = D.y.length, t0 = n - 96;
  $('sn-k-v').textContent = k;
  const t = range(t0, n - 1, 1), f = t.map(i => (i >= k ? D.y[i - k] : null));
  plot('sn-c', [
    { x: t, y: D.y.slice(t0), name: 'Synthetic hourly series', mode: 'lines', line: { color: C.blue, width: 2 } },
    { x: t, y: f, name: `Naive forecast (lag ${k})`, mode: 'lines', line: { color: C.red, width: 2, dash: 'dash' } }
  ], layout({ xaxis: AX('Hour'), yaxis: AX('') }));
  out('sn-out', [T.mae(k, nf(mae(k), 3)), T.ratio(nf(mae(k) / mae(1), 2))]);
}
$('sn-k').addEventListener('input', draw);
new Player('sn-k-play', $('sn-k'), range(1, 48, 1), 120);
draw();
window.CH0 = { mae };
})();
"""

WEB_TEXT = """<!-- Course text of the pipeline smoke test, written by latex/build_interactive_ch0.py (git-ignored). -->
## @intro
@text
This page tests the web-lecture pipeline: course text, the "In brief" box, a live block, a numbered equation and a citation.

@goals
- check that every element of the page renders

# Pipeline check
A short section introduction.

## Numbers from code {h=0}
The mean absolute error of a forecast $\\hat y_t$ is

$$ \\mathrm{MAE} = \\frac{1}{n}\\sum_{t=1}^{n} |y_t - \\hat y_t| $$ {#eq:mae}

and @eq:mae is the measure in the bullets below; @PetropoulosEtAl2022 review the forecasting workflow.

## A chart from the style module {h=0}
The chart shows the last 96 hours of the series and the naive forecast with lag 24.
@after
Moving the lag away from 24 raises the error, because the forecast no longer lines up with the daily cycle.

## @end
A one-paragraph section summary.
"""


def series():
    """The series of latex/build_chapter0_smoketest.py (same seed and draws)."""
    rng = np.random.default_rng(2026)
    t = np.arange(24 * 14)
    return 10 + 3 * np.sin(2 * np.pi * t / 24) + rng.normal(0, 0.5, t.size)


if __name__ == '__main__':
    import types
    import interactive_common
    y = series()
    out = os.path.join(ROOT, 'interactive')
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'ch0_data.js'), 'w', encoding='utf-8') as f:
        f.write('window.CH0_DATA = ' + json.dumps({'y': [round(float(v), 6) for v in y]}) + ';\n')
    with open(os.path.join(out, 'ch0.js'), 'w', encoding='utf-8') as f:
        f.write(CH0_JS)
    os.makedirs(os.path.join(HERE, 'web_text'), exist_ok=True)
    with open(os.path.join(HERE, 'web_text', 'ch0.md'), 'w', encoding='utf-8') as f:
        f.write(WEB_TEXT)
    import subprocess                                     # the {h=...} hashes of the frames of the current deck
    subprocess.run([sys.executable, os.path.join(HERE, 'refresh_web_text_keys.py'), '0'], check=True)
    print('MAE lag 24:', round(float(np.mean(np.abs(y[24:] - y[:-24]))), 3), ' lag 1:', round(float(np.mean(np.abs(np.diff(y)))), 3))
    interactive_common.build(types.SimpleNamespace(**{k: globals()[k] for k in
                                                      ('N', 'TEX', 'QL', 'BLOCKS', 'PFX', 'SECTIONS', 'L', 'QA', 'TEXT_JS', 'widgets')}))
