r"""
ch4_common.py -- shared helpers of the Chapter 4 generators (lecture and seminar), AITS
=======================================================================================
Numbers from Quantlets/Ch_04/ch4_numbers.json (generate_all_charts.py); the clickable citations of Chapter 4 (DOIs
checked against Crossref on 18 November 2026: the title of each record matches; arXiv and documentation pages answer
HTTP 200).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aits_build import ROOT   # noqa: E402

QL = os.path.join(ROOT, 'Quantlets', 'Ch_04')
QLURL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_04'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def date(s):
    """'2026-11-12' -> 12 November 2026."""
    y, m, d = s[:10].split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'


def load():
    with open(os.path.join(QL, 'ch4_numbers.json')) as f:
        return json.load(f)


D_ = 'https://doi.org/'
# key: (doi or url, label in the text, bibliography entry)
R = {
    'AST': ('https://arxiv.org/abs/2403.07815', 'Ansari et al.\\ (2024)',
            r'Ansari, A. F., Stella, L., Turkmen, C., Zhang, X., Mercado, P., Shen, H., Shchur, O., Rangapuram, S. S., Pineda Arango, S., Kapoor, S., Zschiegner, J., Maddix, D. C., Wang, H., Mahoney, M. W., Torkkola, K., Wilson, A. G., Bohlke-Schneider, M., \& Wang, Y. (2024). Chronos: Learning the language of time series. \textit{Transactions on Machine Learning Research}. arXiv:2403.07815.'),
    'BRGR': ('10.1371/journal.pcbi.1008618', 'Bracher et al.\\ (2021)',
             r'Bracher, J., Ray, E. L., Gneiting, T., \& Reich, N. G. (2021). Evaluating epidemic forecasts in an interval format. \textit{PLOS Computational Biology}, 17(2), e1008618.'),
    'CFG': ('10.3982/ECTA7880', 'Chernozhukov, Fern\\\'andez-Val and Galichon (2010)',
            r'Chernozhukov, V., Fern\'andez-Val, I., \& Galichon, A. (2010). Quantile and probability curves without crossing. \textit{Econometrica}, 78(3), 1093--1125.'),
    'CGH': ('10.1111/j.1541-0420.2009.01191.x', 'Czado, Gneiting and Held (2009)',
            r'Czado, C., Gneiting, T., \& Held, L. (2009). Predictive model assessment for count data. \textit{Biometrics}, 65(4), 1254--1261.'),
    'Daw': ('10.2307/2981683', 'Dawid (1984)',
            r'Dawid, A. P. (1984). Present position and potential developments: Some personal views. Statistical theory: The prequential approach. \textit{Journal of the Royal Statistical Society, Series A}, 147(2), 278--292.'),
    'DGT': ('10.2307/2527342', 'Diebold, Gunther and Tay (1998)',
            r'Diebold, F. X., Gunther, T. A., \& Tay, A. S. (1998). Evaluating density forecasts with applications to financial risk management. \textit{International Economic Review}, 39(4), 863--883.'),
    'GBR': ('10.1111/j.1467-9868.2007.00587.x', 'Gneiting, Balabdaoui and Raftery (2007)',
            r'Gneiting, T., Balabdaoui, F., \& Raftery, A. E. (2007). Probabilistic forecasts, calibration and sharpness. \textit{Journal of the Royal Statistical Society, Series B}, 69(2), 243--268.'),
    'GK': ('10.1146/annurev-statistics-062713-085831', 'Gneiting and Katzfuss (2014)',
           r'Gneiting, T., \& Katzfuss, M. (2014). Probabilistic forecasting. \textit{Annual Review of Statistics and Its Application}, 1, 125--151.'),
    'GR': ('10.1198/016214506000001437', 'Gneiting and Raftery (2007)',
           r'Gneiting, T., \& Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. \textit{Journal of the American Statistical Association}, 102(477), 359--378.'),
    'GRan': ('10.1198/jbes.2010.08110', 'Gneiting and Ranjan (2011)',
             r'Gneiting, T., \& Ranjan, R. (2011). Comparing density forecasts using threshold- and quantile-weighted scoring rules. \textit{Journal of Business \& Economic Statistics}, 29(3), 411--422.'),
    'HPFZ': ('10.1016/j.ijforecast.2016.02.001', 'Hong et al.\\ (2016)',
             r'Hong, T., Pinson, P., Fan, S., Zareipour, H., Troccoli, A., \& Hyndman, R. J. (2016). Probabilistic energy forecasting: Global Energy Forecasting Competition 2014 and beyond. \textit{International Journal of Forecasting}, 32(3), 896--913.'),
    'KB': ('10.2307/1913643', 'Koenker and Bassett (1978)',
           r'Koenker, R., \& Bassett, G. (1978). Regression quantiles. \textit{Econometrica}, 46(1), 33--50.'),
    'LT': ('10.5194/hess-11-1267-2007', 'Laio and Tamea (2007)',
           r'Laio, F., \& Tamea, S. (2007). Verification tools for probabilistic forecasts of continuous hydrological variables. \textit{Hydrology and Earth System Sciences}, 11(4), 1267--1277.'),
    'MFiveU': ('10.1016/j.ijforecast.2021.10.009', 'Makridakis et al.\\ (2022)',
               r'Makridakis, S., Spiliotis, E., Assimakopoulos, V., Chen, Z., Gaba, A., Tsetlin, I., \& Winkler, R. L. (2022). The M5 uncertainty competition: Results, findings and conclusions. \textit{International Journal of Forecasting}, 38(4), 1365--1385.'),
    'MW': ('10.1287/mnsc.22.10.1087', 'Matheson and Winkler (1976)',
           r'Matheson, J. E., \& Winkler, R. L. (1976). Scoring rules for continuous probability distributions. \textit{Management Science}, 22(10), 1087--1096.'),
    'SFGJ': ('10.1016/j.ijforecast.2019.07.001', 'Salinas et al.\\ (2020)',
             r'Salinas, D., Flunkert, V., Gasthaus, J., \& Januschowski, T. (2020). DeepAR: Probabilistic forecasting with autoregressive recurrent networks. \textit{International Journal of Forecasting}, 36(3), 1181--1191.'),
    'SH': ('10.1175/MWR-D-14-00269.1', 'Scheuerer and Hamill (2015)',
           r'Scheuerer, M., \& Hamill, T. M. (2015). Variogram-based proper scoring rules for probabilistic forecasts of multivariate quantities. \textit{Monthly Weather Review}, 143(4), 1321--1334.'),
    'Win': ('10.1080/01621459.1972.10481224', 'Winkler (1972)',
            r'Winkler, R. L. (1972). A decision-theoretic approach to interval estimation. \textit{Journal of the American Statistical Association}, 67(337), 187--191.'),
    'LGBdoc': ('https://lightgbm.readthedocs.io/', 'LightGBM documentation',
               r'Microsoft (2026). \textit{LightGBM documentation}, release 4.7.0. Online at lightgbm.readthedocs.io.'),
}


def url(v):
    return v if v.startswith('http') else D_ + v


REFS = ''.join(f'\\newcommand{{\\ref{k}}}{{\\href{{{url(v[0])}}}{{{v[1]}}}}}\n' for k, v in R.items())


def bib(keys=None):
    """Bibliography entries (clickable), alphabetical by entry text."""
    out = []
    for k, (u, _, e) in R.items():
        if keys is not None and k not in keys:
            continue
        out.append(e + f' \\href{{{url(u)}}}{{{"doi:" + u if not u.startswith("http") else "link"}}}')
    return sorted(out, key=lambda s: s.replace('\\', '').lower())
