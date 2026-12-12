"""
appendix_links.py -- clickable links between the lecture text and the Appendix, with back buttons (AITS, from ATS/MFM)
=====================================================================================================================
Pipeline decks only (latex/aits_chapters.py), English only.
  * "Chapter N" / "Chapters N and M" become links to the PDF of AITS chapter N on
    https://danpele.github.io/AI-Time-Series-Forecasting/ (EN/Courses/chapterN_<slug>.pdf), only for chapters already built;
  * in every lecture deck, each mention of the Appendix in the main part ("Appendix") becomes a button to the matching
    appendix slide (chosen by the words it shares with the slide title and content); general mentions ("the Appendix
    at the end") go to the first appendix slide; each appendix slide gets a "Back" button in the bottom right corner.
    Appendices of cited papers ("Appendix A of the paper", "Online Appendix") are not linked.
    Optional explicit hint: a LaTeX comment on the same line,  ... Appendix  % applink: <words of the appendix slide title>
  * references to the sister courses become links to their PDFs (EXTERNAL):
      TSA (the prerequisite, https://danpele.github.io/Time-Series-Analysis/):  "TSA, Chapter 7", "Chapter 7 of TSA";
      ATS (the master's sister course, https://danpele.github.io/Advanced-Time-Series/):  "ATS, Chapter 13", "Chapter 13 of ATS";
      MFM (https://danpele.github.io/MFM/):  "MFM, Chapter 9", "Chapter 9 of MFM".
    Update EXTERNAL if one of these courses renames its chapters.
Run (after any build; acronyms.py calls it automatically):
    python3 latex/appendix_links.py            -> all decks
    python3 latex/appendix_links.py 0 4        -> chapters 0 (smoke test) and 4 only
Idempotent: old links are removed and rebuilt at every run.
"""
import glob
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

MACROS = (r'\providecommand{\aitsapplink}[3]{\hypertarget{#2}{}\hyperlink{#1}{\beamergotobutton{#3}}}  % APPLINKS-MACROS' '\n'
          r'\providecommand{\aitsappback}[2]{\begin{tikzpicture}[remember picture,overlay]'
          r'\node[anchor=south east] at ([xshift=-3mm,yshift=7mm]current page.south east)'
          r'{\hyperlink{#1}{\beamerreturnbutton{#2}}};\end{tikzpicture}}' '  % APPLINKS-MACROS\n'
          r'\providecommand{\aitschlink}[2]{\href{#1}{#2}}  % APPLINKS-MACROS' '\n'
          r'\providecommand{\aitschlinkt}[2]{\href{#1}{\usebeamercolor[fg]{frametitle}#2}}  % APPLINKS-MACROS' '\n')

APP_SEC = re.compile(r'\\section\*?\{(Anex[ăae]|Anexe|Appendix|Appendices)[^}]*\}')
END_SEC = re.compile(r'\\section\*?\{(Bibliografie|Referințe|References|Bibliography)\}|\\end\{document\}')
FRAME = re.compile(r'\\begin\{frame\}(\[[^\]]*\])?(\{((?:[^{}]|\{[^{}]*\})*)\})?')
MENTION = re.compile(r'(?<![\\\w])(Anex[ăae]|anex[ăae]|Appendix|appendix|Appendices|appendices)(?![\w])')
PAPER_AFTER = re.compile(r'^\s*([A-Z]\b)?[\s,]*(a lucrării|al lucrării|lucrării|din lucrare|of the paper|of the article|online|Online|din articol|a articolului)')
PAPER_BEFORE = re.compile(r'(Online|online|Internet|paper\'s|Supplementary|supplementary|lucrării,?)\s*$')
GENERIC = re.compile(r'de la final|at the end|at the back', re.I)
HINT = re.compile(r'(?<!\\)%\s*applink:\s*(.+?)\s*$')
PART = re.compile(r'^(.*?)\s*\((\d+)/(\d+)\)\s*$')


def comment_start(line):
    """Pozitia primului % neprotejat dintr-un rand (inceputul comentariului) sau len(line)."""
    m = re.search(r'(?<!\\)%', line)
    return m.start() if m else len(line)


def plain(t):
    t = re.sub(r'\\[a-zA-Z]+\*?', ' ', t)
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9/()]+', ' ', t).strip()


def hint_target(hint, frames):
    """Indexul slide-ului de anexa indicat de un comentariu '% applink: ...' (None daca nu se potriveste)."""
    h = plain(hint)
    exact = [k for k, f in enumerate(frames) if h and h in plain(f['title'])]
    if exact:
        return exact[0]
    hw = norm(hint)
    sc = [len(hw & norm(f['title'])) for f in frames]
    best = max(range(len(frames)), key=lambda k: (sc[k], -k)) if frames else None
    return best if best is not None and sc[best] > 0 else None

STOP = set('''acest aceasta aceste pentru dintre despre sînt este care prin într între fără după pînă cînd unde
cele care toate toți mult mare mari doar sau și din ale lui unui unei with from that this these those into than then
their there where which while about between under over each more most very only also used uses using appendix anexa
anexă anexe slide slides frame title capitol chapter''' .split())


def norm(s):
    s = re.sub(r'\\[a-zA-Z]+\*?(\[[^\]]*\])?', ' ', s)
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return {w[:5] for w in re.findall(r'[a-z]{4,}', s) if w not in STOP}


def strip_old(s):
    s = re.sub(r'.*% APPLINKS-MACROS\n', '', s)
    s = re.sub(r'\\providecommand\{\\aitsapplink\}.*\n', '', s)
    s = re.sub(r'\\aitschlinkt?\{[^{}]*\}\{([^{}]*)\}', r'\1', s)
    s = re.sub(r'\\aitsapplink\{[^{}]*\}\{[^{}]*\}\{([^{}]*)\}', r'\1', s)
    s = re.sub(r'\n\\hypertarget\{aitsapp\d+\}\{\}\\aitsappback\{[^{}]*\}\{[^{}]*\}', '', s)
    return s


def protected_spans(s):
    spans = []
    for m in re.finditer(r'\\begin\{(lstlisting|verbatim|minted)\}.*?\\end\{\1\}', s, re.S):
        spans.append(m.span())
    for m in re.finditer(r'\\(texttt|url|href|quantlet|frametitle|section|subsection)\*?\{', s):
        depth, i = 1, m.end()
        while i < len(s) and depth:
            depth += {'{': 1, '}': -1}.get(s[i], 0)
            i += 1
        spans.append((m.start(), i))
    for m in FRAME.finditer(s):          # titlurile slide-urilor nu primesc butoane
        spans.append(m.span())
    return spans


from aits_chapters import SITE, new_decks, deck as _deck, is_new_pipeline, TITLES  # noqa: E402

# Sister courses: TSA (prerequisite), ATS (master's sister course), MFM; N -> PDF name of the EN lecture
EXTERNAL = {
    'TSA': ('https://danpele.github.io/Time-Series-Analysis/', {
        0: 'chapter0_introduction',
        1: 'chapter1_stochastic_processes_stationarity',
        2: 'chapter2_arma_models',
        3: 'chapter3_unit_roots_arima_models',
        4: 'chapter4_seasonality_forecasting',
        5: 'chapter5_conditional_volatility_garch',
        6: 'chapter6_var_models_granger_causality',
        7: 'chapter7_cointegration_vecm',
        8: 'chapter8_long_memory_arfima',
        9: 'chapter9_machine_learning_time_series',
        10: 'chapter10_state_space_kalman_markov_switching',
        11: 'chapter11_foundation_models_time_series',
        12: 'chapter12_spectral_analysis',
        13: 'chapter13_bubbles_lppl',
        14: 'chapter14_multivariate_garch_models',
        15: 'chapter15_review',
    }),
    'ATS': ('https://danpele.github.io/Advanced-Time-Series/', {
        0: 'chapter0_refresher_inference',
        1: 'chapter1_forecast_evaluation',
        2: 'chapter2_structural_breaks_nonlinear_models',
        3: 'chapter3_structural_var_local_projections',
        4: 'chapter4_cointegration_vecm_ardl_panel',
        5: 'chapter5_bvar_factor_models_nowcasting',
        6: 'chapter6_state_space_models_bayesian_filtering',
        7: 'chapter7_regime_switching_models',
        8: 'chapter8_advanced_volatility',
        9: 'chapter9_var_es_backtesting',
        10: 'chapter10_long_memory_rough_volatility',
        11: 'chapter11_spectral_wavelet_analysis',
        12: 'chapter12_machine_learning_deep_learning',
        13: 'chapter13_foundation_models_conformal',
        14: 'chapter14_causal_inference_time_series',
        15: 'chapter15_review_project_defence',
        16: 'chapter16_explosive_roots_bubbles',
    }),
    'MFM': ('https://danpele.github.io/MFM/', {
        0: 'chapter0_financial_markets',
        1: 'chapter1_stylised_facts',
        2: 'chapter2_market_efficiency',
        3: 'chapter3_factor_models',
        4: 'chapter4_portfolio_optimization',
        5: 'chapter5_garch_models',
        6: 'chapter6_multivariate_dependence',
        7: 'chapter7_var_expected_shortfall',
        8: 'chapter8_backtesting_risk',
        9: 'chapter9_realized_volatility',
        10: 'chapter10_market_microstructure',
        11: 'chapter11_continuous_time',
        12: 'chapter12_options_volatility_surface',
        13: 'chapter13_machine_learning',
        14: 'chapter14_deep_learning_foundation_models',
        15: 'chapter15_llm_sentiment',
        16: 'chapter16_digital_assets_defi',
        17: 'chapter17_bubbles_crashes',
        18: 'chapter18_systemic_risk_networks',
        19: 'chapter19_review_projects',
        20: 'chapter20_signatures_realized_volatility',
    }),
}
EXT_BEFORE = re.compile(r'(?<![\\\w])(TSA|ATS|MFM)(,?)(~|\s)+(Chapter|Capitolul)(~|\s)+(\d{1,2})(?!\d)')
EXT_AFTER = re.compile(r'(?<![\\\w])(Chapter|Capitolul)(~|\s)+(\d{1,2})(~|\s)+(of|din)(~|\s)+(TSA|ATS|MFM)(?![\w])')


def external_url(course, n, lang='en'):
    base, chs = EXTERNAL[course]
    return base + 'EN/Courses/' + chs[n] + '.pdf' if n in chs else None


def external_links(s, lang):
    """'TSA, Capitolul 7' / 'Chapter 9 of MFM' -> link catre PDF-ul capitolului din cursul sora (inainte de bibliografie)."""
    b = max(s.find('\\begin{document}'), 0)
    bm = re.search(r'\\section\*?\{(Bibliografie|Referințe|References|Bibliography)\}', s)
    cut = bm.start() if bm else len(s)
    spans = protected_spans(s)
    edits = []
    for rx, ci, ni in ((EXT_BEFORE, 1, 6), (EXT_AFTER, 7, 3)):
        for m in rx.finditer(s, b, cut):
            if any(x <= m.start() < y for x, y in spans):
                continue
            ls = s.rfind('\n', 0, m.start()) + 1
            if m.start() - ls >= comment_start(s[ls:s.find('\n', m.start())]):
                continue
            url = external_url(m.group(ci), int(m.group(ni)), lang)
            if url:
                edits.append((m.start(), m.end(), r'\aitschlink{%s}{%s}' % (url, m.group(0))))
    for i, j, rep in sorted(edits, reverse=True):
        s = s[:i] + rep + s[j:]
    return s


CH_WORD = re.compile(r'(?<![\w\\])(Capitolul|Capitolului|Capitolele|Capitolelor|capitolul|capitolului|capitolele|capitolelor|Chapters|Chapter|chapters|chapter)(~|\s)+(\d{1,2})((?:\s*(?:,|și|and|--|–)\s*\d{1,2})*)')
NUM = re.compile(r'\d{1,2}')


def chapter_urls(lang):
    """N -> URL-ul PDF-ului de curs pe site, doar pentru capitolele reconstruite in noul flux."""
    out = {}
    for n in TITLES:
        rel = _deck(n, 'lecture')
        if is_new_pipeline(os.path.join(ROOT, rel)):
            out[n] = SITE + rel.replace('.tex', '.pdf')
    return out


def chapter_links(s, lang):
    """Trimiterile la capitolele cursului ("Capitolul 14", "Capitolele 14 și 15", "Chapters 5--9") devin linkuri
    catre PDF-ul capitolului de pe site-ul cursului."""
    urls = chapter_urls(lang)
    b = s.find('\\begin{document}')
    spans = protected_spans(s)
    bm = re.search(r'\\section\*?\{(Bibliografie|Referințe|References|Bibliography)\}', s)
    bib_start = bm.start() if bm else len(s)
    edits = []
    for m in CH_WORD.finditer(s, max(b, 0)):
        if any(x <= m.start() < y for x, y in spans):
            continue
        if m.start() >= bib_start:          # bibliografia: capitolele cartilor citate nu sint capitolele cursului
            continue
        after = s[m.end():m.end() + 30]
        if re.match(r'\s*(al lucrării|al cărții|din carte|din cartea|of the book|of the paper|of \\ref|din \\ref|(of|din)(~|\s)+(TSA|ATS|MFM)\b)', after):
            continue
        if re.search(r'(TSA|ATS|MFM),?(~|\s)+$', s[max(0, m.start() - 6):m.start()]):
            continue
        # chapters of a cited book ("\refFPP, Chapters 8 and 9", "(\refLdP, Chapter 7)") are not chapters of the course
        if re.search(r'\\ref[A-Za-z]+\}?,?(~|\s)+$', s[max(0, m.start() - 40):m.start()]):
            continue
        ls = s.rfind('\n', 0, m.start()) + 1
        if s[ls:m.start()].lstrip().startswith('%') or m.start() - ls >= comment_start(s[ls:s.find('\n', m.start())]):
            continue
        first = int(m.group(3))
        if first not in urls:
            continue
        rep = r'\aitschlink{%s}{%s%s%s}' % (urls[first], m.group(1), m.group(2), m.group(3))
        rest = m.group(4)
        rest = NUM.sub(lambda n: (r'\aitschlink{%s}{%s}' % (urls[int(n.group(0))], n.group(0))) if int(n.group(0)) in urls else n.group(0), rest)
        edits.append((m.start(), m.end(), rep + rest))
    for i, j, rep in reversed(edits):
        s = s[:i] + rep + s[j:]
    # titlurile slide-urilor: aceleasi linkuri, in culoarea titlului
    def title_fix(fm):
        t = fm.group(3)
        if not t or 'aitschlink' in t:
            return fm.group(0)
        def one(m):
            first = int(m.group(3))
            if first not in urls:
                return m.group(0)
            rest = NUM.sub(lambda n: (r'\aitschlinkt{%s}{%s}' % (urls[int(n.group(0))], n.group(0))) if int(n.group(0)) in urls else n.group(0), m.group(4))
            return r'\aitschlinkt{%s}{%s%s%s}' % (urls[first], m.group(1), m.group(2), m.group(3)) + rest
        t2 = CH_WORD.sub(one, t)
        return fm.group(0).replace('{' + t + '}', '{' + t2 + '}', 1) if t2 != t else fm.group(0)
    bm2 = re.search(r'\\section\*?\{(Bibliografie|Referințe|References|Bibliography)\}', s)
    cut = bm2.start() if bm2 else len(s)
    s = FRAME.sub(title_fix, s[:cut]) + s[cut:]
    return s, len(edits)



def analyze(path):
    s = strip_old(open(path, encoding='utf-8').read())
    an = {'path': path, 's': s, 'frames': [], 'mentions': []}
    a = APP_SEC.search(s)
    if not a:
        return an
    e = END_SEC.search(s, a.end())
    app_end = e.start() if e else len(s)
    for m in FRAME.finditer(s, a.end(), app_end):
        body_end = s.find(r'\end{frame}', m.end())
        an['frames'].append({'hdr_end': m.end(), 'title': m.group(3) or '',
                             'words': norm((m.group(3) or '') * 2 + ' ' + s[m.end():min(body_end, m.end() + 600)])})
    df = {}
    for f in an['frames']:
        for w in f['words']:
            df[w] = df.get(w, 0) + 1
    idf = {w: 1.0 / d for w, d in df.items()}
    spans = protected_spans(s[:a.start()])
    main_frames = [(m.start(), m.group(3) or '') for m in FRAME.finditer(s, 0, a.start())]
    for m in MENTION.finditer(s, 0, a.start()):
        i = m.start()
        if any(x <= i < y for x, y in spans):
            continue
        if PAPER_AFTER.match(s[m.end():m.end() + 40]) or PAPER_BEFORE.search(s[max(0, i - 25):i]):
            continue
        ls = s.rfind('\n', 0, i) + 1
        line = s[ls:s.find('\n', i)]
        if line.lstrip().startswith('%') or i - ls >= comment_start(line):
            continue
        hm = HINT.search(line)
        hint = hint_target(hm.group(1), an['frames']) if hm else None
        fst, ftitle = next(((st, t) for st, t in reversed(main_frames) if st < i), (0, ''))
        ctx_line = norm(line + ' ' + ftitle)
        ctx_frame = norm(s[fst:s.find('\n', i)])
        scores = [2 * sum(idf[w] for w in ctx_line & f['words']) + 0.5 * sum(idf[w] for w in (ctx_frame - ctx_line) & f['words'])
                  for f in an['frames']]
        generic = bool(GENERIC.search(line[:i - ls + len(m.group(0)) + 20]))
        an['mentions'].append({'i': i, 'j': m.end(), 'text': m.group(0), 'scores': scores, 'generic': generic,
                               'hint': hint})
    return an


def choose(an, other=None):
    """Slide-ul de anexa pentru fiecare mentiune; cu deck-ul paralel (EN/RO), scorurile se aduna."""
    paired = (other is not None and len(other['mentions']) == len(an['mentions'])
              and len(other['frames']) == len(an['frames']))
    out = []
    for n, m in enumerate(an['mentions']):
        sc = list(m['scores'])
        generic = m['generic']
        if paired:
            sc = [x + y for x, y in zip(sc, other['mentions'][n]['scores'])]
            generic = generic or other['mentions'][n]['generic']
        hint = m['hint'] if m['hint'] is not None else (other['mentions'][n]['hint'] if paired else None)
        if hint is not None:
            out.append(hint)
            continue
        thr = 2.0 if paired else 1.2
        best = max(range(len(sc)), key=lambda k: (sc[k], -k)) if sc else 0
        out.append(best if sc and sc[best] >= thr and not generic else 0)
    return out


def apply(an, choice, lang):
    s, frames = an['s'], an['frames']
    if not frames:
        s, _ = chapter_links(s, lang)
        s = external_links(s, lang)
        d = s.find('\\begin{document}')
        s = s[:d] + MACROS + s[d:]
        open(an['path'], 'w', encoding='utf-8').write(s)
        return 0, 0
    back = [None] * len(frames)
    edits, generic_src = [], None
    for n, (m, k) in enumerate(zip(an['mentions'], choice), 1):
        src = f'aitssrc{n}'
        is_generic = k == 0 and m['generic'] and m['hint'] is None
        if back[k] is None and not is_generic:
            back[k] = src
        if k == 0 and generic_src is None:
            generic_src = src
        edits.append((m['i'], m['j'], r'\aitsapplink{aitsapp%d}{%s}{%s}' % (k + 1, src, m['text'])))
    for k in range(1, len(frames)):       # "(2/2)" fara trimitere proprie: intoarcerea slide-ului (1/2)
        a, b = PART.match(frames[k - 1]['title']), PART.match(frames[k]['title'])
        if back[k] is None and a and b and a.group(1) == b.group(1):
            back[k] = back[k - 1]
    label = 'Back'
    for k, f in enumerate(frames):
        target = back[k] or generic_src or ('aitssrc1' if an['mentions'] else None)
        if target:
            edits.append((f['hdr_end'], f['hdr_end'], '\n\\hypertarget{aitsapp%d}{}\\aitsappback{%s}{%s}' % (k + 1, target, label)))
    for i, j, rep in sorted(edits, key=lambda t: t[0], reverse=True):
        s = s[:i] + rep + s[j:]
    s, _ = chapter_links(s, lang)
    s = external_links(s, lang)
    d = s.find('\\begin{document}')
    s = s[:d] + MACROS + s[d:]
    open(an['path'], 'w', encoding='utf-8').write(s)
    return len(an['mentions']), len(frames)


def decks(chapters=None):
    return [(p, 'en', n) for p, kind, n in new_decks(kinds=('lecture',), chapters=chapters)]


def seminar_decks(chapters=None):
    return [(p, 'en') for p, kind, n in new_decks(kinds=('seminar',), chapters=chapters)]


if __name__ == '__main__':
    for f, lang in seminar_decks(set(sys.argv[1:]) or None):
        t = strip_old(open(f, encoding='utf-8').read())
        t, k = chapter_links(t, lang)
        t = external_links(t, lang)
        d = t.find('\\begin{document}')
        t = t[:d] + MACROS + t[d:]
        open(f, 'w', encoding='utf-8').write(t)
    for f, lang, n in decks(set(sys.argv[1:]) or None):
        an = analyze(f)
        cnt, k = apply(an, choose(an), lang)
        print(f'{os.path.relpath(an["path"], ROOT)}: {cnt} links to {k} appendix slides')
