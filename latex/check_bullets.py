"""Bullet-length check for AITS decks (house rule: short level-1 bullets, one idea per level-2 bullet).

Usage: python3 check_bullets.py EN/Courses/<deck>.tex
Flags level-1 bullets longer than 48 visible characters and level-2 bullets longer than 85
characters or joining two ideas with '; '. Math counts as two characters; acronym-glossary lines, verbatim quotations and \\aiprompt items are skipped.
Exit code 1 if anything is flagged.
"""
import re
import sys

L1_MAX, L2_MAX = 48, 85


def plain(s):
    s = re.sub(r'\$[^$]*\$', 'XX', s)
    s = re.sub(r'\\(href|aitschlink)\{[^{}]*\}', '', s)
    s = re.sub(r'\\(ref|cite)[A-Za-z]*', 'Author (2000)', s)
    s = re.sub(r'\\[a-zA-Z]+\*?', '', s)
    return re.sub(r'[{}]', '', s).strip()


def main(path):
    t = open(path).read().split('\\section{References}')[0]
    bad = 0
    for m in re.finditer(r'^( {4}| {8})\\item (.*)$', t, re.M):
        lvl = 1 if len(m.group(1)) == 4 else 2
        p = plain(m.group(2))
        if '``' in p or m.group(2).startswith('\\aiprompt'):   # verbatim quotations and AI prompts/answers are not split
            continue
        if re.match(r'^[A-Z][A-Za-z0-9-]*[A-Z0-9][A-Za-z0-9-]*: ', p) and lvl == 1:
            continue
        if (lvl == 1 and len(p) > L1_MAX) or (lvl == 2 and (len(p) > L2_MAX or '; ' in p)):
            print(f'L{lvl} {len(p):3d} {p}')
            bad += 1
    print(f'{bad} bullets to split or shorten')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
