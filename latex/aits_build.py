r"""
aits_build.py -- common framework of the AITS deck generators (lecture + seminar, English only)
===============================================================================================
Copied from the ATS course (latex/ats_build.py, itself taken from TSA and MFM) and reduced to English. A chapter
generator looks like this:

    import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from aits_build import Deck, Values, n, items, cols, block, table, photo, fig

    V = Values(); V.put('mase', 0.8123, 3)                   # numbers computed in Quantlets/Ch_NN, never typed
    D = Deck(4, 'lecture', refs=r'\newcommand{\refGneitingRaftery}{\href{https://doi.org/10.1198/016214506000001437}{Gneiting and Raftery (2007)}}')
    D.section('Motivation')
    D.frame('Relative accuracy', items('MASE of the global model: @{mase}'))
    D.chart('Pinball loss by horizon', 'aits_ch4_pinball', 'AITS_ch4_pinball', ['...'])
    D.references([r"Gneiting, T. and Raftery, A. E. (2007). ...", ...])
    D.write(V)                       # EN/Courses/chapter4_probabilistic_forecasting_scoring_rules.tex
                                     # + acronym glossary (acronyms.py 4) + chapter links (appendix_links.py)

Conventions:
  * text is plain English; the bilingual marker ⟦english||other⟧ of the sister courses is still accepted (the
    English branch is kept), so text copied from ATS/TSA generators works unchanged;
  * @{key} is replaced by a number from Values (computed in Quantlets, never typed by hand);
  * seminars: the student version is the default; D.write also writes the *_solutions.tex wrapper
    (\solutionstrue), which is git-ignored.

Other commands:
  python3 latex/aits_build.py compile 3      -> pdflatex twice on every pipeline deck of chapter 3 (and the
                                                _solutions wrappers); reports errors and overfull vbox
  python3 latex/aits_build.py compile 0      -> the pipeline smoke test (EN/Courses/_smoketest.tex, ...)
"""

import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from aits_chapters import COURSE, title as chapter_title, deck, paths, new_decks, SMOKE   # noqa: E402

MARK = re.compile(r'⟦(.*?)\|\|(.*?)⟧', flags=re.S)        # tolerated: ⟦english||other⟧ -> english
TOKEN = re.compile(r'@\{([\w.-]+)\}')
QL_REPO = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets'

AUTHOR_LECTURE = r'\author[D.T. Pele]{Daniel Traian PELE}'
# the whole course is published under the lecturer's name; no seminar instructor is named
AUTHOR_SEMINAR = AUTHOR_LECTURE

INSTITUTE = r"""\institute{Bucharest University of Economic Studies\\
IDA Institute Digital Assets\\
Blockchain Research Center\\
AI4EFin Artificial Intelligence for Energy Finance\\
Romanian Academy, Institute for Economic Forecasting\\
MSCA Digital Finance}"""
# TODO(programme/ECTS): the study programme, semester and ECTS of AITS are not set yet; update when known
PROGRAMME = "Master's and doctoral level, Bucharest University of Economic Studies"


# =============================================================================
# TEXT AND NUMBERS
# =============================================================================
def fmt(x, d=3, sign=False, pct=False):
    """Number with d decimals."""
    if pct:
        x = 100 * x
    return f'{x:+.{d}f}' if sign else f'{x:.{d}f}'


def n(x, d=3, sign=False, pct=False):
    """A formatted number, to use directly in text or tables."""
    return '⁅' + fmt(float(x), d, sign, pct) + '⁆'


class Values(dict):
    """Dictionary of numbers for the @{key} placeholders."""

    def put(self, key, x, d=3, sign=False, pct=False):
        self[key] = n(x, d, sign, pct)

    def raw(self, key, s):
        self[key] = s

    def int(self, key, x):
        """Integer with a thin space for thousands (2\\,692)."""
        self[key] = f'{int(x):,}'.replace(',', '\\,')


def render(tex, values=None):
    values = values or {}

    def tok(m):
        key = m.group(1)
        if key not in values:
            raise KeyError(f'missing value @{{{key}}}')
        return str(values[key])
    tex = TOKEN.sub(tok, tex)
    # negative numbers from the formatter (n(), Values.put): a real minus sign, valid in text and in math mode
    tex = tex.replace('⁅-', '⁅\\ensuremath{-}')
    tex = MARK.sub(lambda m: m.group(1), tex)
    tex = re.sub(r'⁅([^⁆]*)⁆', r'\1', tex)
    leftover = re.search(r'⟦|⟧', tex)
    if leftover:
        raise ValueError(f'unbalanced ⟦..||..⟧ near: {tex[max(0, leftover.start() - 60):leftover.start() + 60]!r}')
    return tex


def en(s):
    """English branch of a possibly bilingual string."""
    return MARK.sub(lambda m: m.group(1), s)


# =============================================================================
# SLIDE BLOCKS (pure functions returning LaTeX)
# =============================================================================
def items(*xs):
    """Level-1 list; an element can be (text, [sub-elements])."""
    out = ['\\begin{itemize}']
    for x in xs:
        if isinstance(x, tuple):
            out.append(f'    \\item {x[0]}')
            out.append('    \\begin{itemize}')
            out += [f'        \\item {s}' for s in x[1]]
            out.append('    \\end{itemize}')
        else:
            out.append(f'    \\item {x}')
    out.append('\\end{itemize}')
    return '\n'.join(out)


def enum(*xs, start=None):
    s = '\\begin{enumerate}\n' + (f'\\setcounter{{enumi}}{{{start - 1}}}\n' if start else '')
    return s + '\n'.join(f'    \\item {x}' for x in xs) + '\n\\end{enumerate}'


def block(title, content, kind='block'):
    return f'\\begin{{{kind}}}{{{title}}}\n{content}\n\\end{{{kind}}}'


def cols(left, right, wl='0.48', wr='0.48'):
    return (f'\\begin{{columns}}[T]\n\\begin{{column}}{{{wl}\\textwidth}}\n{left}\n\\end{{column}}\n'
            f'\\begin{{column}}{{{wr}\\textwidth}}\n{right}\n\\end{{column}}\n\\end{{columns}}')


def table(spec, header, rows, size='scriptsize'):
    return (f'\\begin{{center}}\n\\{size}\n\\begin{{tabular}}{{{spec}}}\n\\toprule\n{header} \\\\\n\\midrule\n'
            + '\n'.join(r + ' \\\\' for r in rows) + '\n\\bottomrule\n\\end{tabular}\n\\end{center}\n')


def fig(name, h='0.46', w='0.96'):
    return (f'\\begin{{center}}\n\\includegraphics[width={w}\\textwidth,height={h}\\textheight,keepaspectratio]{{{name}.pdf}}\n'
            f'\\end{{center}}\n\\vspace{{-2mm}}\n')


def photo(file, cap, url, credit, h='0.52\\textheight'):
    """Photograph with caption and visible credit (source + verified licence)."""
    return (f'\\centering\n\\includegraphics[height={h}]{{{file}}}\\\\[1mm]\n\\imgcap{{{cap}}}\n'
            f'\\imgcredit{{{url}}}{{{credit}}}')


def ql(folder):
    """Quantlet link of a folder of the current chapter (\\qlurl is defined by Deck)."""
    return f'\\quantlet{{{folder.replace("_", chr(92) + "_")}}}{{\\qlurl{{{folder}}}}}'


# =============================================================================
# DECK
# =============================================================================
SOLVED = '[Solved]'
PROP = '[Proposed]'
TASK = 'Task'
SOL = 'Solution'
INTERP = 'Interpretation'

DOC_START = r"""
%=============================================================================
\begin{document}
%=============================================================================

{
\setbeamertemplate{headline}{}
\setbeamertemplate{footline}{}
\begin{frame}[noframenumbering]
    \titlepage
\end{frame}
}

"""


class Deck:
    """One deck (lecture or seminar) of chapter `chapter` (0 = pipeline smoke test)."""

    def __init__(self, chapter, kind='lecture', refs='', macros='', subtitle=None, generator=None):
        assert kind in ('lecture', 'seminar')
        self.n, self.kind = chapter, kind
        self.refs, self.macros = refs, macros
        word = 'Chapter' if kind == 'lecture' else 'Seminar'
        self.subtitle = subtitle or (f'{chapter_title(chapter)}' if chapter == SMOKE
                                     else f'{word} {chapter}: {chapter_title(chapter)}')
        self.generator = generator or os.path.basename(sys.argv[0]) or 'aits_build.py'
        self.FR = []

    # ---- elements
    def section(self, title, *_ignored):
        """\\section{title}; a second (other-language) argument from the sister courses is ignored."""
        self.FR.append('\n%' + '=' * 77 + f'\n\\section{{{title}}}\n%' + '=' * 77 + '\n')

    def frame(self, title, body, size='small', opts='', instructor_only=False):
        o = f'[{opts}]' if opts else ''
        sz = f'\\itemsize{{\\{size}}}\n' if size else ''
        t = f'\\begin{{frame}}{o}{{{title}}}\n{sz}{body.strip()}\n\\end{{frame}}\n'
        self.FR.append('\\ifsolutions\n' + t + '\\fi\n' if instructor_only else t)

    def raw(self, tex):
        self.FR.append(tex)

    def chart(self, title, figname, folder, bullets, width='0.84\\textwidth', height=None, size='footnotesize'):
        g = f'width=0.97\\textwidth,height={height},keepaspectratio' if height else f'width={width}'
        body = (f'\\begin{{center}}\n    \\includegraphics[{g}]{{{figname}.pdf}}\n\\end{{center}}\n\\vspace{{-0.25cm}}\n'
                + items(*bullets) + '\n' + ql(folder))
        self.frame(title, body, size)

    def recap(self, title, bullets):
        t = title[0] if isinstance(title, (tuple, list)) else title
        self.frame(f'Recap: {t}', items(*bullets))

    # ---- seminar: solved / proposed problems (the A/B/C format of MFM)
    def solved(self, title, task, solution, size='small'):
        body = ('\\begin{columns}[T]\n\\begin{column}{0.47\\textwidth}\n' + block(TASK, task) +
                '\n\\end{column}\n\\begin{column}{0.49\\textwidth}\n' + block(SOL, solution, 'exampleblock') +
                '\n\\end{column}\n\\end{columns}')
        self.frame(f'{title} {SOLVED}', body, size)

    def proposed(self, title, task, solution, size='small'):
        body = ('\\propsub\n' + (f'\\itemsize{{\\{size}}}\n' if size else '') +
                '\\begin{columns}[T]\n\\begin{column}{\\taskw}\n' + block(TASK, task) +
                '\n\\end{column}\n\\begin{column}{\\solw}\n\\solonly{%\n' + block(SOL, solution, 'exampleblock') +
                '\n}\n\\end{column}\n\\end{columns}')
        self.FR.append(f'\\begin{{frame}}{{{title} {PROP}}}\n' + body + '\n\\end{frame}\n')

    def task(self, title, question, inputs, tasks, report, size='small', nb=None):
        """Explicit task: question, inputs, numbered sub-tasks, what to report.
        Each label is a short level-1 bullet; its content goes in level-2 bullets.
        inputs and report: a string or a list of strings (one idea per element)."""
        def sub(xs):
            xs = [xs] if isinstance(xs, str) else list(xs)
            return ['    \\begin{itemize}'] + [f'        \\item {x}' for x in xs] + ['    \\end{itemize}']
        body = ['    \\item \\textbf{Question}'] + sub(question)
        if inputs:
            body += ['    \\item \\textbf{Inputs}'] + sub(inputs)
        body += ['    \\item \\textbf{Tasks}', '    \\begin{enumerate}'] + [f'        \\item {x}' for x in tasks] + ['    \\end{enumerate}']
        if report:
            body += ['    \\item \\textbf{Report}'] + sub(report)
        if nb:
            body.append(f'    \\item Notebook: section {nb}')
        self.frame(title, '\\begin{itemize}\n' + '\n'.join(body) + '\n\\end{itemize}', size)

    # ---- seminar: the opening frames "Today's question and seminar structure (i/n)" (model: MFM, Seminar 1)
    def route(self, question, before=None, primer_note=None, types=None, outputs=None, per=13):
        """Placeholder for the opening frames; filled in write(), once the whole deck is known.
        question: text of the seminar question (without the "Question:" label).
        before: header of the "before the lecture" bullet (default: the seminar comes before Lecture N).
        primer_note: second sub-bullet on the primer (default: the formulas and concepts used in the exercises).
        types: {'A': .., 'B': .., 'C': ..} replaces the default description of the exercise types.
        outputs: list of items replacing the default "Outputs to produce".
        per: lines (part headers + exercises) per list frame."""
        self._route = dict(question=question, before=before, primer_note=primer_note, types=types or {},
                           outputs=outputs, per=per)
        self.FR.append('@@ROUTE@@')

    def _route_frames(self):
        r = self._route
        primer, in_primer, sec = 0, False, None
        parts, seen = [], set()               # [(section, [code: title, ...])]
        for fr in self.FR:
            if not isinstance(fr, str) or fr == '@@ROUTE@@':
                continue
            m = re.search(r'\\section\{(.*?)\}\n', fr)
            if m and fr.lstrip('\n').startswith('%'):
                sec = en(m.group(1))
                in_primer = 'Prerequisites for Today' in sec
                continue
            if fr.startswith('\\ifsolutions'):
                continue                       # instructor-only frames are not part of the student route
            if in_primer:
                primer += fr.count('\\begin{frame}')
                continue
            m = re.match(r'\\begin\{frame\}(?:\[[^\]]*\])?\{(.*)\}\s*$', fr.split('\n', 1)[0])
            if not m:
                continue
            te = re.sub(r'\s*\[(Solved|Proposed)\]', '', en(m.group(1))).strip()
            me = re.match(r'([ABC]\d+): (.+)$', te)
            if not me or me.group(1) in seen:
                continue
            seen.add(me.group(1))
            if not parts or parts[-1][0] != sec:
                parts.append((sec, []))
            parts[-1][1].append(te)
        if not parts or not primer:
            raise ValueError('route(): no exercises or no "Prerequisites for Today" frames found')
        n = self.n
        ty = {'A': '\\textbf{A}: calculations and derivations on paper',
              'B': '\\textbf{B}: real data, solved in the notebook',
              'C': '\\textbf{C}: open questions, for example correcting an answer given by an AI tool'}
        ty.update(r['types'])
        before = r['before'] or f'The seminar takes place \\textbf{{before}} Lecture {n}'
        note = r['primer_note'] or 'they explain the formulas and concepts used in the exercises'
        # the exercise lists, split into frames of at most `per` lines (a part is never split if it fits on one frame)
        pages, cur, used = [], [], 0
        for s, ex in parts:
            chunks = [ex[i:i + r['per'] - 1] for i in range(0, len(ex), r['per'] - 1)]
            for k, ch in enumerate(chunks):
                if cur and used + 1 + len(ch) > r['per']:
                    pages.append(cur)
                    cur, used = [], 0
                head = s if k == 0 else s + ' (continued)'
                cur.append((head, ch))
                used += 1 + len(ch)
        pages.append(cur)
        total = len(pages) + 2
        ttl = lambda i: f"Today's question and seminar structure ({i}/{total})"   # noqa: E731
        out = [f'\\begin{{frame}}{{{ttl(1)}}}\n\\itemsize{{\\small}}\n' + items(
            ('The question of the seminar', [f'\\textbf{{{r["question"]}}}']),
            (before, [f'{primer} ``Prerequisites for Today\'\' slides: the definitions and formulas used in the exercises', note]),
            ('Types of exercises', [ty['A'], ty['B'], ty['C']]),
            ('Each exercise is marked',
             ['\\textbf{[Solved]}: worked out in the slides and the notebook, as a model',
              '\\textbf{[Proposed]}: you solve it, and we discuss it in class'])) + '\n\\end{frame}\n']
        for i, page in enumerate(pages):
            out.append(f'\\begin{{frame}}{{{ttl(i + 2)}}}\n\\itemsize{{\\small}}\n' + items(*page) + '\n\\end{frame}\n')
        outputs = r['outputs'] or [
            'the answers to the A exercises',
            'one figure and one table for each B exercise',
            'the analysis requested in C1',
            'the verdicts on the AI answer in C2, each with one line of justification',
            'one sentence of interpretation for each exercise']
        out.append(f'\\begin{{frame}}{{{ttl(total)}}}\n\\itemsize{{\\small}}\n' + items(
            ('Outputs to produce', outputs),
            ('Notebook for today',
             ['\\href{\\nb}{open the seminar notebook in Google Colab}',
              'each task names its notebook section']),
            ('Seminar', ['Prof.\\ Daniel Traian Pele, \\href{mailto:danpele@ase.ro}{danpele@ase.ro}'])) + '\n\\end{frame}\n')
        return '\n'.join(out)

    def references(self, refs, per=16):
        """Bibliography: complete entries with \\href (verified DOI or arXiv), in alphabetical order."""
        self.section('References')
        pages = max(1, -(-len(refs) // per))
        size = -(-len(refs) // pages)          # balanced pages: 17 entries -> 9 + 8, not 16 + 1
        chunks = [refs[i:i + size] for i in range(0, len(refs), size)]
        for i, ch in enumerate(chunks, 1):
            num = f' ({i}/{len(chunks)})' if len(chunks) > 1 else ''
            self.FR.append(f'\\begin{{frame}}{{References{num}}}\n\\itemsize{{\\tiny}}\n'
                           + items(*ch) + '\n\\end{frame}\n')

    # ---- header
    def head(self):
        what = (chapter_title(self.n) if self.n == SMOKE
                else f'{"Chapter" if self.kind == "lecture" else "Seminar"} {self.n}: {chapter_title(self.n)}')
        h = (f'% {what}\n% {COURSE} -- {PROGRAMME}\n'
             f'% GENERATED by latex/{self.generator} -- edit the generator, not this file.\n')
        if self.kind == 'seminar':
            h += '% Student version by default; the instructor version is the *_solutions.tex wrapper.\n'
            h += '\\makeatletter\\@ifundefined{ifsolutions}{\\expandafter\\newif\\csname ifsolutions\\endcsname}{}\\makeatother\n'
        h += f'\n\\newcommand{{\\coursename}}{{{COURSE}}}\n'
        return h + '\\input{../../latex/preamble}\n'

    def title_block(self):
        sub = self.subtitle
        if self.kind == 'seminar':
            sub += '\\ifsolutions\\ (instructor version)\\fi'
        auth = AUTHOR_SEMINAR if self.kind == 'seminar' else AUTHOR_LECTURE
        return f'\n\\title[{COURSE}]{{{COURSE}}}\n\\subtitle{{{sub}}}\n{auth}\n{INSTITUTE}\n\\date{{}}\n'

    def chapter_macros(self):
        m = f'\n\\newcommand{{\\qlurl}}[1]{{{QL_REPO}/Ch_{self.n:02d}/#1}}\n'
        if self.kind == 'seminar':
            p = paths(self.n)['nb_seminar']
            m += (f'\\renewcommand{{\\nb}}{{\\colaburl{{{p}}}}}\n'
                  f'\\renewcommand{{\\nbname}}{{{os.path.basename(p).replace("_", chr(92) + "_")}}}\n'
                  '% left column: full width in the student version, narrower next to the solution\n'
                  '\\newcommand{\\taskw}{\\ifsolutions 0.47\\textwidth\\else 0.96\\textwidth\\fi}\n'
                  '\\newcommand{\\solw}{\\ifsolutions 0.49\\textwidth\\else 0pt\\fi}\n')
        return m + self.macros + ('\n% Clickable citations (DOIs verified via Crossref, or arXiv)\n' + self.refs if self.refs else '')

    # ---- writing
    def write(self, values=None, glossary=True):
        if '@@ROUTE@@' in self.FR:
            self.FR[self.FR.index('@@ROUTE@@')] = self._route_frames()
        src = self.chapter_macros() + self.title_block() + DOC_START + '\n'.join(self.FR) + '\n\\end{document}\n'
        rel = deck(self.n, self.kind)
        tex = self.head() + render(src, values)
        # a citation macro followed by a space would swallow it (\refX text): add {} after it
        tex = re.sub(r'(\\ref[A-Z][A-Za-z]*)(?= [^\s])', r'\1{}', tex)
        path = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(tex)
        if self.kind == 'seminar':
            write_solutions_wrapper(path, self.n)
        print(rel, tex.count('\\begin{frame}'), 'frames')
        if glossary:
            run_acronyms(self.n)
        return path


def write_solutions_wrapper(path, n):
    name = os.path.basename(path)[:-4]
    with open(os.path.join(os.path.dirname(path), name + '_solutions.tex'), 'w', encoding='utf-8') as f:
        f.write(f'% Instructor version of Seminar {n} (with solutions) -- not published; see .gitignore\n'
                '\\newif\\ifsolutions\n\\solutionstrue\n\\input{' + name + '}\n')


def run_acronyms(*chapters):
    """Acronym glossary (after the title page) + chapter and appendix links (appendix_links.py)."""
    subprocess.run([sys.executable, os.path.join(HERE, 'acronyms.py')] + [str(c) for c in chapters], check=True)


# =============================================================================
# COMPILATION
# =============================================================================
def compile_tex(path, runs=2):
    """pdflatex `runs` times in the folder of the file; returns (errors, overfull vbox, pages)."""
    d, f = os.path.dirname(path), os.path.basename(path)
    for _ in range(runs):
        subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', f], cwd=d,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    log = open(os.path.join(d, f[:-4] + '.log'), encoding='latin-1').read()
    errors = len(re.findall(r'^! ', log, flags=re.M))
    vbox = len(re.findall(r'Overfull \\vbox', log))
    m = re.search(r'Output written on .*?\((\d+) pages?', log.replace('\n', ''), flags=re.S)
    return errors, vbox, int(m.group(1)) if m else 0


def compile_chapter(chapter):
    ok = True
    for p, kind, n in new_decks(chapters={str(chapter)}):
        targets = [p] + ([p[:-4] + '_solutions.tex'] if kind == 'seminar' else [])
        for t in targets:
            e, v, pages = compile_tex(t)
            ok &= e == 0 and pages > 0
            print(f'{os.path.relpath(t, ROOT)}: {pages} pages, {e} errors, {v} overfull vbox')
    return ok


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'compile':
        sys.exit(0 if all(compile_chapter(int(c)) for c in a[1:]) else 1)
    else:
        print(__doc__)
