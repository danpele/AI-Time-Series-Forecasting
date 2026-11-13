"""
build_seminar0_smoketest.py -- seminar pipeline smoke test of AITS (not a course seminar)
=========================================================================================
Writes EN/Seminars/_smoketest_seminar.tex (student version) and _smoketest_seminar_solutions.tex (instructor
version, \\solutionstrue) with the opening route frames, one "Prerequisites for Today" frame, one [Solved] and
one [Proposed] exercise. Then:
    python3 latex/build_seminar0_smoketest.py && python3 latex/aits_build.py compile 0
The output is git-ignored. This file holds no real solutions, so it is tracked (see .gitignore).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aits_build import Deck, Values, items           # noqa: E402

V = Values()
V.put('mae', 1.25, 2)
V.put('mae_ref', 2.5, 2)
V.put('mase', 1.25 / 2.5, 2)

D = Deck(0, 'seminar')
D.route('Does the model beat the seasonal naive baseline?')
D.section('Prerequisites for Today')
D.frame('Prerequisites for Today: MASE', items(
    r'MASE $= \mathrm{MAE}/\mathrm{MAE}_{\text{ref}}$, with the in-sample seasonal naive MAE as the scale',
    'A value below 1 means the model beats the reference on average'))
D.section('Part A: calculations')
D.solved('A1: MASE by hand',
         items('A model has MAE @{mae}; the in-sample seasonal naive MAE is @{mae_ref}', 'Compute the MASE'),
         items(r'MASE $=$ @{mae} / @{mae_ref} $=$ @{mase}', 'The model halves the error of the reference'))
D.proposed('A2: MASE with a different scale',
           items('Model: A1', 'Repeat A1 with the naive (lag 1) MAE as the scale and compare the verdicts'),
           items('The verdict can change with the scale: always report which reference was used'))
D.frame('Closing', items('The seminar is an exercise and is not graded; the [Proposed] tasks are discussed in class'))
D.write(V)
