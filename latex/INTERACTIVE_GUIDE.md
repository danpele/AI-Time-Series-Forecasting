# Interactive chapter pages (AITS): how to build chapter N

The AITS infrastructure is a port of the TSA and MFM ones, English only (one page per chapter, no language switch). AITS has
no finished interactive chapter yet; the reference implementations are (read them, never edit them):
- MFM Chapter 4: `/Users/danpele/Documents/2026 MFM/MFM/interactive/ch4.html`, `interactive/ch4.js`, `interactive/ch4_data.js`,
  `latex/build_interactive_ch4.py` (the chapter spec), `Quantlets/Ch_04/export_interactive.py`; the reference spec of the rules
  is `MFM/latex/INTERACTIVE_GUIDE.md`.
- TSA Chapter 2: `/Users/danpele/Documents/Teaching/TSA - Serii de timp/repo/interactive/ch2.html`, `ch2.js`, `ch2_data.js`,
  `latex/build_interactive_ch2.py`, `Quantlets/Ch_02/export_interactive.py`. The TSA specs are bilingual: in AITS, `L`,
  `SECTIONS`, `QA` and `TEXT_JS` have no language level and `widgets()` takes no argument (see below).
- AITS chapter 0 (pipeline smoke test): `latex/build_interactive_ch0.py`, the smallest complete spec.

AITS files (paths relative to the repository root):
- `interactive/common.js`: shared helpers exposed as `window.AITSI`: linear algebra (`dot, mv, quad, solve, chol, eigSym,
  cov2corr`), time series (`diff, acf, pacf` (Durbin–Levinson), `ljungBox, armaSim, garchSim`), `normCdf, normPpf, quantile`,
  seeded Normal draws `rng(seed)`, `mean, sdev, median`, formatting `nf, pct` (decimal point), Plotly helpers `layout, AX, ttl,
  plot, vline, hline, CFG` (no gridlines by default, as on the slides), `Player` (▶ button), `range`, and the opt-in `predict`
  and `exitTicket`. **Do not edit it**; put chapter helpers in `chN.js`. If a helper belongs in common.js, say so in your report.
- `interactive/interactive.css`: layout of the interactive pages (do not edit).
- `latex/interactive_common.py`: builds the page and the slide images from a spec (do not edit). Its docstring lists the
  spec fields.
- `latex/check_interactive_page.sh`: headless check (below).

## What a chapter page is
- One block per **data chart in the lecture body** (before the appendix and the references), in slide order, grouped by the
  lecture's sections. Skip portraits, photos, historic images and figures copied from papers. If a chart cannot be made
  interactive in a meaningful way, still give it a block where the user can at least hover and change one meaningful
  parameter (series, horizon, window, origin, quantile level, model); never skip silently: list skipped charts in the report
  with the reason.
- Left: the slide image (built automatically from the .nav file). Right: the same figure computed in the browser. **Its initial
  state reproduces the slide chart** (same data, same parameters, same numbers).
- Every block has a ▶ button (`Player`) that moves one meaningful parameter step by step (the forecast horizon, the rolling
  origin, the training window, the seasonal lag, the quantile level, the coverage target of a conformal interval, the context
  length of a foundation model, the number of lags …). Choose the parameter that shows the mechanism of the slide.
- Under each block: one "Question for the room" and its "Answer", taken from what the slide teaches, with the numbers of the
  chapter.
- Page `interactive/chN.html`; texts in the spec, chart text in English.
- Forecasts of neural networks, foundation models and LLMs are not recomputed in the browser: export them (per origin, horizon,
  quantile) from the chapter's own code and let the page choose among the exported runs (series, model, origin, horizon);
  scores, intervals, combinations and tests on top of them may be computed in the browser.
- The web lecture (`latex/build_web_lecture.py`) picks the spec up automatically: every chart of BLOCKS is replaced in its
  frame by the live block, and the nav bar of `web/chN.html` gets the "Interactive page" link. Rebuild the web page after
  building the interactive page.

## Spec (`latex/build_interactive_chN.py`)
```
from interactive_common import slider, select, play, charts
N = 4
TEX = 'EN/Courses/chapter4_probabilistic_forecasting_scoring_rules'       # optional; default from latex/aits_chapters.py
QL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_04'   # optional; this is the default
BLOCKS = [('pinball', 'aits_ch4_pinball', 'scores'), ...]                # (anchor, chart file, section key), slide order
PFX = {'pinball': 'pb', ...}                                              # readout list id: <prefix>-out
SECTIONS = {'scores': '<section title as in the deck>', ...}
L = dict(h1='Chapter 4 · Probabilistic forecasting', note='<lead paragraph>', src='<data sources>')
def widgets(): return {'pinball': (slider('pb-q', 'Quantile level', 0.05, 0.95, 0.05, 0.9) + play('pb-q'), charts('pb-c')), ...}
QA = {'pinball': ('<question for the room>', '<answer>'), ...}
TEXT_JS = """window.CH4_TEXT = { ... };"""                                 # readout texts -> interactive/ch4_text.js
PREDICT = {...}; TICKET = [...]                                            # optional
if __name__ == '__main__':
    import interactive_common, sys
    interactive_common.build(sys.modules[__name__])
```
The chapter script `interactive/chN.js` starts with `const { ... } = window.AITSI;` and reads `window.CHN_DATA` (written by
`Quantlets/Ch_NN/export_interactive.py` to `interactive/chN_data.js`) and the readout texts.

## Steps
1. Read the chapter's lecture .tex (body only): `EN/Courses/chapterN_<slug>.tex` (exact name: `python3 latex/aits_chapters.py`).
   Read `Quantlets/Ch_NN/` (`generate_all_charts.py`, `chN_numbers.json`, the CSV tables).
2. Write `Quantlets/Ch_NN/export_interactive.py`: call the chapter's own functions; export only what the page needs (series,
   forecasts, quantiles, scores, test results). Re-use the numbers JSON; do not re-implement the chapter's estimation
   differently. Reading `data/` files is fine; never call a data API that needs a key. **Never run `build_quantlets.py`**
   (it rewrites every Quantlet folder of the chapter).
3. Write `interactive/chN.js` and `latex/build_interactive_chN.py` (structure above).
4. `python3 latex/build_interactive_chN.py` (writes the page, the readouts and the slide images), then
   `python3 latex/build_web_lecture.py N`.
5. Check (server: `python3 -m http.server 8797` from the repository root; 8765 is the MFM server, 8791 the TSA server):
   `cd interactive && ../latex/check_interactive_page.sh chN.html` and `... chN.html 390`. Must print `[]` errors, `empty=`
   nothing, plots > 0, page width = window width (`w=1440/1440`, `w=390/390`) and an empty `wide=`. Then
   `cd web && ../latex/check_web_page.sh chN.html` and `... 390` (see WEB_GUIDE.md). Run the checks one after the other, not
   in parallel (parallel runs give false widths).
6. Verify numbers: compare the page's initial readouts with `chN_numbers.json` / the slide numbers (node script that loads
   `chN_data.js` + `common.js` + `chN.js` with `window`/`document` stubs and calls the exported functions).
7. Look at it: headless Chrome screenshots, crop and inspect every block: labels must not overlap, legends below the chart,
   nothing cut.
8. Publishing (only when the lecturer asks): add N to `interactiveReady` (and `webReady`) in `assets/course-data.js` and bump
   the `?v=` keys in `index.html`.

## Rules
- Language: no AI tone. No slogan titles, no promotional intro, no punchlines, no meta remarks about the page
  ("every number is recomputed …"). Block titles = slide titles (automatic). Readouts state results plainly, with numbers that
  say what they are ("MASE of the seasonal naive forecast over 52 origins: 0.91").
- Register: precise technical wording, as on the slides; hypotheses stated in technical terms.
- Risk levels: "VaR 1%", never "VaR 99%"; VaR_α = −q_α.
- Charts: transparent background, legend outside at the bottom, no gridlines, no grey series or grey text (navy #1F2A44 for
  reference lines), the chapter's own series colours (from its `generate_all_charts.py` and `Quantlets/common/aits_style.py`),
  four-digit years on time axes, English text, confidence and quantile bands with opacity at least 0.3.
- Data and numbers must match the lecture: never substitute another series, never rescale to match. A simulation shown by
  the page must default to the chapter's parameters. If something cannot be reproduced, say so in the report.
- Leakage-free evaluation holds on the page too: a control that moves the forecast origin never lets the page use data after
  the origin for fitting, scaling or selection.
- Do not modify lecture decks, `build_chapterN.py`, seminar files, `common.js`, `interactive_common.py`, `assets/*`, or other
  chapters' files. Seminar sources (`.tex` with solutions, `build_seminar*.py`, seminar scripts in Quantlets) are private:
  never copy solutions into the pages, never link them. Student seminar PDFs may be linked.
- Do not add buttons to the course site (`index.html` / `course-data.js`) unless asked. No git commit / push unless asked.

## Predictions and exit tickets
Same rules as MFM (opt-in `AITSI.predict`, `AITSI.exitTicket`; spec fields `PREDICT`, `TICKET`, `QA`):
- The question must not be answerable by reading the page; otherwise ask what ▶ will do, or veil the slide, the readout and
  the charts (`veil: { out: true, charts: true }`).
- Ask exactly one thing; every wrong option encodes one identifiable misconception (e.g. a lower in-sample error read as a
  better forecaster, a random K-fold split on a time series read as valid validation, sMAPE treated as symmetric, a quantile
  forecast scored with squared error, marginal coverage read as conditional coverage, a zero-shot win on a benchmark that
  overlaps the pretraining data read as generalisation, Granger causality read as economic causality); numeric distractors
  come from a real mistake, named in the feedback.
- The key is verified against what the page computes (node script), not against memory.
- "Not significant" never means "equal" or "no structure", only "not separated from noise by this test".
- Exit ticket: 3–5 questions from the chapter's own check-yourself ("Checks") slides, with their answers; every option gets a
  "why".
- Prompts: "What do you think? Pick an option" (built in), never "predict".

## Report (final message)
Files created, number of blocks, skipped charts with reason, check output (1440 and 390 px), numbers verified against which
results, anything left open.
