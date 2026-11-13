r"""
aits_chapters.py -- chapter registry of AITS and the naming scheme of the generated files
=========================================================================================
The titles are those of assets/course-data.js (chapters 1-14, one lecture and one seminar each). English only:

  lecture       EN/Courses/chapterN_<slug>.tex/.pdf
  seminar       EN/Seminars/seminarN_<slug>.tex/.pdf        (+ seminarN_<slug>_solutions.tex, private)
  notebooks     notebooks/EN/chapterN_lecture_notebook.ipynb, notebooks/EN/chapterN_seminar_notebook.ipynb
  Quantlets     Quantlets/Ch_NN/AITS_chN_<name>/
  site          https://danpele.github.io/AI-Time-Series-Forecasting/<path>.pdf

Chapter 0 is NOT a course chapter: it is the pipeline smoke test (latex/build_chapter0_smoketest.py,
latex/build_seminar0_smoketest.py), written to EN/Courses/_smoketest.tex and EN/Seminars/_smoketest_seminar.tex
(git-ignored output).

A deck belongs to the pipeline if it exists at the path above AND contains "\input{../../latex/preamble}"
(is_new_pipeline). Only those decks get the acronym glossary (acronyms.py) and the chapter links (appendix_links.py).

Check:  python3 latex/aits_chapters.py        (table of file names; warns if a title differs from the site)
"""

import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = 'https://danpele.github.io/AI-Time-Series-Forecasting/'
REPO = 'https://github.com/danpele/AI-Time-Series-Forecasting'
COLAB = 'https://colab.research.google.com/github/danpele/AI-Time-Series-Forecasting/blob/main/'

COURSE = 'AI for Time Series Forecasting'
PRESET_MARK = r'\input{../../latex/preamble}'

# N -> title, exactly as in SYLLABUS.md and assets/course-data.js
TITLES = {
    1: 'Forecasting as a learning problem: workflow, baselines and leakage-free validation',
    2: 'Statistical benchmarks at scale and the M competitions',
    3: 'Machine learning for forecasting: global models, features and gradient boosting',
    4: 'Probabilistic forecasting: quantiles, distributions and proper scoring rules',
    5: 'Conformal prediction for time series',
    6: 'Neural networks for sequences: RNN, LSTM, TCN and DeepAR',
    7: 'Neural basis expansion and MLP forecasters: N-BEATS, N-HiTS and TiDE',
    8: 'Attention and Transformers for forecasting',
    9: 'Simple beats complex? Linear and mixer models and the long-horizon benchmark debate',
    10: 'Time series foundation models I: pretraining, tokenisation and zero-shot forecasting',
    11: 'Time series foundation models II: the 2026 generation (multivariate, covariates, scaling, fine-tuning)',
    12: 'Large language models for time series: prompting, reprogramming, multimodal context and agents',
    13: 'Evaluating AI forecasters: benchmarks, leakage, contamination and statistical comparison',
    14: 'Forecasting in practice: hierarchies, intermittent demand, decisions and deployment',
}
IDS = {1: 'workflow', 2: 'stat-benchmarks', 3: 'ml-global', 4: 'probabilistic', 5: 'conformal', 6: 'neural-seq',
       7: 'basis-expansion', 8: 'transformers', 9: 'linear-debate', 10: 'tsfm-1', 11: 'tsfm-2', 12: 'llm-ts',
       13: 'evaluation', 14: 'practice'}

# file slugs (short forms with the key words of the title)
SHORT = {
    1: 'forecasting_workflow_baselines_validation',
    2: 'statistical_benchmarks_m_competitions',
    3: 'machine_learning_global_models_boosting',
    4: 'probabilistic_forecasting_scoring_rules',
    5: 'conformal_prediction_time_series',
    6: 'neural_networks_sequences_deepar',
    7: 'neural_basis_expansion_nbeats_nhits_tide',
    8: 'attention_transformers_forecasting',
    9: 'linear_mixer_models_benchmark_debate',
    10: 'foundation_models_pretraining_zero_shot',
    11: 'foundation_models_2026_generation',
    12: 'large_language_models_time_series',
    13: 'evaluating_ai_forecasters',
    14: 'forecasting_in_practice',
}

# the pipeline smoke test (not a course chapter)
SMOKE = 0
SMOKE_TITLE = 'Pipeline smoke test'


def title(n):
    return SMOKE_TITLE if n == SMOKE else TITLES[n]


def paths(n):
    """Paths relative to the repository root (decks without extension)."""
    if n == SMOKE:
        return {'lecture': 'EN/Courses/_smoketest', 'seminar': 'EN/Seminars/_smoketest_seminar',
                'nb_lecture': 'notebooks/EN/chapter0_lecture_notebook.ipynb',
                'nb_seminar': 'notebooks/EN/chapter0_seminar_notebook.ipynb', 'quantlets': 'Quantlets/Ch_00'}
    s = SHORT[n]
    return {
        'lecture': f'EN/Courses/chapter{n}_{s}',
        'seminar': f'EN/Seminars/seminar{n}_{s}',
        'nb_lecture': f'notebooks/EN/chapter{n}_lecture_notebook.ipynb',
        'nb_seminar': f'notebooks/EN/chapter{n}_seminar_notebook.ipynb',
        'quantlets': f'Quantlets/Ch_{n:02d}',
    }


def deck(n, kind):
    """Relative path of a deck (.tex): kind in {'lecture', 'seminar'}."""
    return paths(n)[kind] + '.tex'


def is_new_pipeline(path):
    """True if the .tex file exists and uses the shared preamble latex/preamble.tex."""
    if not os.path.exists(path):
        return False
    with open(path, encoding='utf-8') as f:
        return PRESET_MARK in f.read(20000)


def pdf_url(n, kind):
    return SITE + deck(n, kind).replace('.tex', '.pdf')


def new_decks(kinds=('lecture', 'seminar'), chapters=None):
    """(absolute path, kind, N) of the existing pipeline decks (chapters 1-14 and the smoke test 0)."""
    out = []
    for n in [SMOKE] + sorted(TITLES):
        if chapters and str(n) not in chapters and n not in chapters:
            continue
        for kind in kinds:
            p = os.path.join(ROOT, deck(n, kind))
            if is_new_pipeline(p):
                out.append((p, kind, n))
    return out


def site_titles():
    """Titles in assets/course-data.js (for the check)."""
    p = os.path.join(ROOT, 'assets', 'course-data.js')
    if not os.path.exists(p):
        return {}
    s = open(p, encoding='utf-8').read()
    return {int(m.group(1)): m.group(2).replace("\\'", "'")
            for m in re.finditer(r"num:\s*(\d+),\s*\n\s*title:\s*\{\s*en:\s*'((?:[^'\\]|\\.)*)'", s)}


if __name__ == '__main__':
    st = site_titles()
    for n in sorted(TITLES):
        p = paths(n)
        flag = '' if st.get(n) == TITLES[n] else '   <-- title differs from assets/course-data.js: ' + str(st.get(n))
        built = [k for k in ('lecture', 'seminar') if is_new_pipeline(os.path.join(ROOT, p[k] + '.tex'))]
        print(f'{n:2d}  {IDS[n]:16s} {p["lecture"]}.pdf | {p["seminar"]}.pdf'
              + (f'   [built: {", ".join(built)}]' if built else '') + flag)
