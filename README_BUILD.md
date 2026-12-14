# AITS build pipeline

How the materials of *AI for Time Series Forecasting* (AITS; master's and doctoral level, Bucharest University of Economic Studies) are built. The study programme, semester and ECTS are not set yet (TODO). The pipeline is copied from the ATS course (*Advanced Time Series Analysis and Forecasting*), which took it from TSA, SFM and MFM: same slide design, same generators, same data and notebook rules. AITS is **English only**: there are no Romanian decks, pages or strings. Run every command from the repository root. The chapter rules are in `tools/HOUSE_RULES.md`.

This repository is local only (branch `main`, no remote). The future public repository is `danpele/AI-Time-Series-Forecasting`, with the site `https://danpele.github.io/AI-Time-Series-Forecasting/`; all Colab, raw-data, Quantlet and chapter links already point there.

## Layout

| Path | Content |
|---|---|
| `index.html` | Site shell (English only). Everything else comes from `assets/`. |
| `assets/site.js`, `assets/site.css`, `assets/sidemenu.js` | Rendering and quiz engine (shared with the ATS, TSA, MFM and SFM sites). Reads `window.AITS_DATA`, `window.AITS_CONFIG`; the language is fixed to `en` and there is no language switch. |
| `assets/config.js` | Google client ID (shared "MFM Quiz Login" client), Apps Script URLs, instructor e-mails. Values starting with `YOUR_` count as not configured (the quiz-score and attendance backends of AITS are still to be created). |
| `assets/course-data.js` | Course facts, learning outcomes, chapters 1–14 with their links (all `SOON()` for now), project, AI policy, resources, bibliography. |
| `assets/quizzes/<id>.js` | Quiz bank of one chapter (`window.AITS_DATA.quizzes['<id>']`, `draw: 20`), created with the chapter. |
| `latex/preamble.tex` | Shared Beamer preamble: logos, `\quantlet`, `\aitsquantlet`, `\colaburl`, `\nb`, `\itemsize`, `\imgcredit`, `\imgcap`, `\ifsolutions`/`\solonly`/`\propsub`, the appendix and chapter-link macros. |
| `latex/aits_chapters.py` | Chapter registry (TITLES and ids as in `assets/course-data.js`) and the file-naming scheme; chapter 0 is the pipeline smoke test only. |
| `latex/aits_build.py` | Common generator framework: `@{key}` numbers, `Values.put`, the `Deck` class, compilation. The `⟦english‖other⟧` marker of the sister courses is still accepted (the English branch is kept). |
| `latex/build_chapterN.py`, `latex/build_seminarN.py` | One generator per deck (created with each chapter). |
| `latex/build_chapter0_smoketest.py`, `latex/build_seminar0_smoketest.py` | Pipeline smoke tests (output git-ignored). |
| `latex/acronyms.py`, `_acr_scan.py`, `acronyms_extra/chN.py` | Acronym glossary, inserted after the title page. |
| `latex/appendix_links.py` | Appendix buttons and back-buttons; "Chapter N" becomes a link to the AITS PDF on the site (built chapters only); "TSA, Chapter N", "ATS, Chapter N" and "MFM, Chapter N" (or "Chapter N of TSA/ATS/MFM") link to the sister courses (`EXTERNAL`). |
| `latex/exercise_links.py` | Clickable exercise codes and Back / Exercise list buttons in the seminar decks. |
| `data/` | Data saved once: `data/energy/ro_load_hourly.csv` (Romanian load), `data/fredmd/` (FRED-MD vintage), `data/misc/` (small textbook series); later the EODHD market series. |
| `Quantlets/common/aits_data.py` | Data loader: local `data/market` or the raw GitHub URL of this repository; BNR reference rate, FRED, Eurostat, ECB Data Portal (online, no key); statsmodels data sets; Romanian hourly load (Energy-Charts), FRED-MD, ALFRED vintages. |
| `Quantlets/common/aits_backtest.py` | Backtest harness used in every chapter: rolling origin, baselines, error measures. |
| `Quantlets/common/aits_style.py` | Chart style: transparent background, legend below the plot, course palette, no grey; `check_no_grey`; `save_fig` sizes each slide chart for its box on the slides (text at least 6 pt there) and darkens pale confidence bands. |
| `Quantlets/common/fm_core.py` | Shared engine copied from ATS Chapter 13: scoring (pinball, CRPS, WQL), DM/HLN, MCS, baselines, DLinear/N-BEATS, one interface for Chronos-Bolt/Chronos-2/TimesFM 2.5/TiRex, conformal methods. Reused in chapters 4, 5, 10, 11 and 13. |
| `Quantlets/common/chart_boxes.json`, `tools/chart_boxes.py` | The box (width, height) of every chart on the slides, read from the decks; re-run `python3 tools/chart_boxes.py` after changing the size of a chart in a generator, then redraw the chart. |
| `Quantlets/common/aits_quantlets.py` | Quantlet builder: `Metainfo.txt` plus a self-contained Colab notebook plus charts. |
| `Quantlets/Ch_NN/` | Per chapter: `generate_all_charts.py`, `build_quantlets.py`, `AITS_chN_*` folders. |
| `notebooks/aits_notebook.py`, `notebooks/build_notebooks_chN.py` | Notebook builders. Output in `notebooks/EN/`. |
| `notebooks/add_colab_banner.py` | Adds the "Save a copy in Drive" banner and the optional Drive-save cell (`MyDrive/AITS/Chapter_N`). |
| `notebooks/split_seminar_notebooks.py`, `split_quantlet_seminars.py` | Split each seminar notebook and Quantlet into a public student version and a private instructor version (`CHAPTERS = range(1, 15)`). |
| `charts/` | Charts (PDF for the slides, PNG for notebooks and site). |
| `photos/`, `photos/CREDITS.md` | Images with verified free licences and their credits. |
| `logos/`, `pdfjs/` | Logos and the bundled PDF.js viewer (copied from ATS). |
| `tools/HOUSE_RULES.md` | Rules for every chapter (level, slides, data, charts, seminars, quizzes, evaluation, private material). |
| `latex/build_web_lecture.py`, `latex/web_text/chN.md`, `web/` | Web lecture `web/chN.html` generated from the lecture deck, with the course text of `chN.md` (textbook prose per frame, the slide bullets in an "In brief" box); `web/web.css`, `web/web.js`; guide `latex/WEB_GUIDE.md`. |
| `latex/build_interactive_chN.py`, `latex/interactive_common.py`, `interactive/` | Interactive page `interactive/chN.html`: one live block per data chart (slide on the left, the same chart computed in the browser on the right, ▶ button, question for the room); `interactive/common.js` (`window.AITSI`), `interactive.css`, `chN.js`, `chN_data.js` (from `Quantlets/Ch_NN/export_interactive.py`); guide `latex/INTERACTIVE_GUIDE.md`. |
| `latex/check_web_page.sh`, `latex/check_interactive_page.sh` | Headless Chrome checks of the pages (JS errors, MathJax, empty readouts, plots, page width at 1440 or 390 px). |

### File names

To list them all, run `python3 latex/aits_chapters.py`.

| Material | Path |
|---|---|
| Lecture | `EN/Courses/chapterN_<slug>.pdf` |
| Seminar | `EN/Seminars/seminarN_<slug>.pdf` (instructor version: `…_solutions.pdf`, git-ignored) |
| Notebooks | `notebooks/EN/chapterN_lecture_notebook.ipynb`, `notebooks/EN/chapterN_seminar_notebook.ipynb` |
| Quantlets | `Quantlets/Ch_NN/AITS_chN_<name>/` |
| Site | `https://danpele.github.io/AI-Time-Series-Forecasting/<path>` |

## Chapters

| N | id | Title | Status |
|---|---|---|---|
| 1 | workflow | Forecasting workflow, baselines and validation | in preparation |
| 2 | stat-benchmarks | Statistical benchmarks at scale and the M competitions | in preparation |
| 3 | ml-global | Machine learning for forecasting: global models, features and gradient boosting | in preparation |
| 4 | probabilistic | Probabilistic forecasting: quantiles, distributions and proper scoring rules | in preparation |
| 5 | conformal | Conformal prediction for time series | in preparation |
| 6 | neural-seq | Neural networks for sequences: RNN, LSTM, TCN and DeepAR | in preparation |
| 7 | basis-expansion | Neural basis expansion and MLP forecasters: N-BEATS, N-HiTS and TiDE | built: lecture, seminar, notebooks, Quantlets, web, interactive, quiz |
| 8 | transformers | Attention and Transformers for forecasting | built: lecture, seminar, notebooks, Quantlets, web, interactive, quiz |
| 9 | linear-debate | Simple beats complex? Linear and mixer models and the long-horizon benchmark debate | built: lecture, seminar, notebooks, Quantlets, web, interactive, quiz |
| 10 | tsfm-1 | Time series foundation models I: pretraining, tokenisation and zero-shot forecasting | built: lecture, seminar, notebooks, Quantlets, web, interactive, quiz |
| 11 | tsfm-2 | Time series foundation models II: the 2026 generation (multivariate, covariates, scaling, fine-tuning) | built: lecture, seminar, notebooks, Quantlets, web, interactive, quiz |
| 12 | llm-ts | Large language models for time series: prompting, reprogramming, multimodal context and agents | built: lecture, seminar, notebooks, Quantlets, web, interactive, quiz |
| 13 | evaluation | Evaluating AI forecasters: benchmarks, leakage, contamination and statistical comparison | built: lecture, seminar, notebooks, Quantlets, web, interactive, quiz |
| 14 | practice | Forecasting in practice: hierarchies, intermittent demand, decisions and deployment | built: lecture, seminar, notebooks, Quantlets, web, interactive, quiz |

## Building a chapter (commands in order)

```bash
# 1. charts, tables and numbers (Quantlets/Ch_NN)
python3 Quantlets/Ch_NN/generate_all_charts.py
python3 Quantlets/Ch_NN/seminarN.py                    # if the chapter has seminar computations
#    (after changing the size of a chart on a slide: python3 tools/chart_boxes.py, then step 1 again)
# 2. Quantlet folders (Metainfo.txt + Colab notebook + charts)
python3 Quantlets/Ch_NN/build_quantlets.py
# 3. decks (each generator also runs latex/acronyms.py N, which runs appendix_links.py and exercise_links.py)
python3 latex/build_chapterN.py
python3 latex/build_seminarN.py                        # also writes the *_solutions.tex wrapper
# 4. compile: pdflatex twice per deck (and per _solutions wrapper); prints errors and overfull vbox
python3 latex/aits_build.py compile N
# 5. notebooks, then execute them
python3 notebooks/build_notebooks_chN.py
jupyter nbconvert --to notebook --execute --inplace notebooks/EN/chapterN_lecture_notebook.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/EN/chapterN_seminar_notebook.ipynb
# 6. Colab banner + Drive-save cell (idempotent)
python3 notebooks/add_colab_banner.py
# 7. seminars: student version public, full version private (../instructor/Quantlets/Ch_NN)
python3 notebooks/split_seminar_notebooks.py N         # also runs split_quantlet_seminars.py N
python3 notebooks/split_quantlet_seminars.py --write-gitignore   # private answer charts -> .gitignore block
python3 notebooks/split_quantlet_seminars.py --check   # nothing private in public folders or in git
# 8. interactive page (latex/INTERACTIVE_GUIDE.md): data from the chapter's own code, then the page and its slide images
python3 Quantlets/Ch_NN/export_interactive.py          # writes interactive/chN_data.js
python3 latex/build_interactive_chN.py                 # writes interactive/chN.html, chN_text.js, interactive/slides/
# 9. web lecture (latex/WEB_GUIDE.md): needs the compiled deck (step 4); picks up the interactive spec and latex/web_text/chN.md
python3 latex/build_web_lecture.py N                   # writes web/chN.html and web/chN_log.txt (no "text out of date")
python3 latex/refresh_web_text_keys.py N               # only after deck edits that need no new prose, then step 9 again
# 10. checks: serve the repository root, then run the checks one after the other (not in parallel)
python3 -m http.server 8797 &
(cd interactive && ../latex/check_interactive_page.sh chN.html && ../latex/check_interactive_page.sh chN.html 390)
(cd web && ../latex/check_web_page.sh chN.html && ../latex/check_web_page.sh chN.html 390)
```

Step 10 must print `[]` (no JS errors), no empty readouts, plots > 0, `mj=done`, `merror=0`, `w=1440/1440` and `w=390/390`, and an empty `wide=`.

Re-run step 7 after **any** `build_quantlets.py`, because that script rewrites the full seminar notebooks.

Before publishing a chapter, in `assets/course-data.js` replace `SOON()` by the real links (`{ en: [pdf('slides', ...), pdf('seminar', ...), nb(..., NB_LECT), nb(..., NB_SEM), ql('Quantlets/Ch_NN')] }`), create `assets/quizzes/<id>.js` (24 questions) and add its `<script>` to `index.html`, add N to `webReady` and `interactiveReady` in `assets/course-data.js` once the web lecture and the interactive page are built and checked (the "Web page" and "Interactive" buttons appear after the lecture slides only for the chapters listed there; both lists are empty for now), then bump the `?v=` cache keys.

## Writing a generator

`latex/aits_build.py` has a worked example in its docstring; `latex/build_chapter0_smoketest.py` and `latex/build_seminar0_smoketest.py` are the smallest complete generators. The rules:

- Write plain English text (the `⟦english‖other⟧` marker is tolerated, so text copied from ATS generators works).
- Never type numbers by hand. Use `@{key}` with `Values.put(key, x, decimals)`.
- Lecture helpers: `D.section`, `D.frame`, `D.chart` (chart plus Quantlet link), `D.recap`, `D.references`.
- Seminar helpers: `D.route` (opening frames), `D.solved`, `D.proposed` (solution only with `\solutionstrue`), `D.task`, `D.frame(..., instructor_only=True)`.
- Images: `photo(file, caption, url, credit)` adds a visible credit; record the licence in `photos/CREDITS.md`. Citations are `\href` links to the DOI or arXiv page.
- Chapter-specific acronyms go in `latex/acronyms_extra/chN.py` (dictionary `EXTRA`); the glossary step must print no `NOT IN DICTIONARY`.
- Each lecture ends with the section "AI for scientific discovery".

## Data

- Public data read online without a key: FRED (and FRED-MD), Eurostat, ECB Data Portal, BNR reference rate, statsmodels data sets (`aits_data.read_fred`, `read_eurostat`, `read_ecb`, `read_reference_rate`, `load_statsmodels`).
- Benchmark data: M4, M5 (subset), tourism, ETT and Electricity, GIFT-Eval and fev-bench through Hugging Face.
- ENTSO-E / Energy-Charts: the Romanian hourly load is read with `aits_data.ro_load_hourly()` (Energy-Charts API of Fraunhofer ISE, ENTSO-E transparency data; 15-minute values in UTC, converted to local time and averaged within each hour, daylight-saving days mapped to 24 hours). `aits_data.download_ro_load()` downloads it once, month by month (resumable, cache in `data/energy/_parts`, git-ignored), from 1 January 2023 to the last complete day and saves the days x 24 table `data/energy/ro_load_hourly.csv` (MW); later calls read the saved table. Generation and day-ahead prices are added the same way when a chapter needs them.
- FRED-MD: `aits_data.fredmd(vintage)` reads the official monthly file of the St. Louis Fed saved once in `data/fredmd/<vintage>-md.csv` (Chapter 1: vintage 2026-10) with the transformation codes of McCracken and Ng (2016); `fredmd_transform()` applies them. If the official file cannot be downloaded, the loader assembles the FRED-MD series published on FRED under the same mnemonics. `aits_data.read_alfred(id, date)` reads real-time vintages from ALFRED.
- The backtest harness of the course is `Quantlets/common/aits_backtest.py` (rolling origin, windows, refit frequency, gap, baselines, MAE/RMSE/MAPE/sMAPE/MASE/RMSSE, geometric-mean relative errors); `python3 Quantlets/common/aits_backtest.py` runs its checks.
- Daily market data from EODHD: the 91 series saved once in the ATS repository are copied to `data/market` (with `data/manifest.csv`) when a chapter needs them; `aits_data.load_close(...)` reads them locally or from this repository's raw URL. Never call an API with a key.

## Private material (never committed)

- Instructor versions of seminars (`*_solutions.*`), `instructor/`, oral-defence notes, grades and rosters.
- Paid content: the Kafritsas *AI Horizon Forecast* articles and notebooks are for the instructor's reference only and are never copied into this repository; all AITS notebooks are written from scratch.
- Everything listed in the private blocks of `.gitignore` and in `.git/info/exclude`.

## Pipeline smoke test

```bash
python3 latex/build_chapter0_smoketest.py && python3 latex/build_seminar0_smoketest.py && python3 latex/aits_build.py compile 0
```

Writes and compiles `EN/Courses/_smoketest.tex`, `EN/Seminars/_smoketest_seminar.tex` and `_smoketest_seminar_solutions.tex` (all git-ignored); expected: 0 errors, 0 overfull vbox.

Web lecture and interactive page of the smoke test (after the commands above; output `web/ch0*`, `interactive/ch0*`, `latex/web_text/ch0.md`, all git-ignored):

```bash
python3 latex/build_interactive_ch0.py && python3 latex/build_web_lecture.py 0
python3 -m http.server 8797 &
(cd interactive && ../latex/check_interactive_page.sh ch0.html 390) && (cd web && ../latex/check_web_page.sh ch0.html 390)
```

Expected: one live block (seasonal naive forecast, initial MAE 0.584 as on the slide), 0 fallback frames, one numbered equation, one citation, no JS errors, no horizontal overflow at 390 px.

## Note for chapter authors

- Citation macro names cannot contain digits (`\refJoh88` breaks LaTeX); use letters only (`\refJohA`).
- Seminar sources (`latex/build_seminar*.py`, `notebooks/build_notebooks_ch*.py`, seminar `.tex`) contain the instructor-only solutions and are git-ignored: never commit them (the smoke test is the only exception).
