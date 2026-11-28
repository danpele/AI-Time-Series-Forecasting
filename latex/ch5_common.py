r"""
ch5_common.py -- shared helpers of the Chapter 5 generators (lecture and seminar), AITS
=======================================================================================
Numbers from Quantlets/Ch_05/ch5_numbers.json (generate_all_charts.py); the clickable citations of Chapter 5 (DOIs
checked against Crossref on 28 November 2026: the title of each record matches; arXiv, proceedings and data pages
answer HTTP 200).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aits_build import ROOT   # noqa: E402

QL = os.path.join(ROOT, 'Quantlets', 'Ch_05')
QLURL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_05'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def date(s):
    """'2026-11-12' -> 12 November 2026."""
    y, m, d = s[:10].split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'


def month(s):
    """'2021-09' -> September 2021."""
    y, m = s[:7].split('-')
    return f'{MONTHS[int(m) - 1]} {y}'


def load():
    with open(os.path.join(QL, 'ch5_numbers.json')) as f:
        return json.load(f)


D_ = 'https://doi.org/'
# key: (doi or url, label in the text, bibliography entry)
R = {
    'AB': ('10.1561/2200000101', 'Angelopoulos and Bates (2023)',
           r'Angelopoulos, A. N., \& Bates, S. (2023). Conformal prediction: A gentle introduction. \textit{Foundations and Trends in Machine Learning}, 16(4), 494--591.'),
    'ACT': ('https://arxiv.org/abs/2307.16895', 'Angelopoulos, Cand\\`es and Tibshirani (2023)',
            r'Angelopoulos, A. N., Cand\`es, E. J., \& Tibshirani, R. J. (2023). Conformal PID control for time series prediction. \textit{Advances in Neural Information Processing Systems}, 36. arXiv:2307.16895.'),
    'AST': ('https://arxiv.org/abs/2403.07815', 'Ansari et al.\\ (2024)',
            r'Ansari, A. F., Stella, L., Turkmen, C., Zhang, X., Mercado, P., Shen, H., Shchur, O., Rangapuram, S. S., et al. (2024). Chronos: Learning the language of time series. \textit{Transactions on Machine Learning Research}. arXiv:2403.07815.'),
    'ChrTwo': ('https://arxiv.org/abs/2510.15821', 'Ansari et al.\\ (2025)',
               r'Ansari, A. F., Shchur, O., K\"uken, J., Auer, A., Han, B., Mercado, P., Rangapuram, S. S., Shen, H., et al. (2025). Chronos-2: From univariate to universal forecasting. arXiv:2510.15821.'),
    'ADS': ('https://arxiv.org/abs/2510.16060', 'Adler et al.\\ (2025)',
            r'Adler, C., Chang, Y., Draxler, F., Abdi, S., \& Smyth, P. (2025). Beyond accuracy: Are time series foundation models well-calibrated? arXiv:2510.16060.'),
    'APK': ('https://arxiv.org/abs/2505.23719', 'Auer et al.\\ (2025)',
            r'Auer, A., Podest, P., Klotz, D., B\"ock, S., Klambauer, G., \& Hochreiter, S. (2025). TiRex: Zero-shot forecasting across long and short horizons with enhanced in-context learning. arXiv:2505.23719.'),
    'BCRTa': ('10.1093/imaiai/iaaa017', 'Barber et al.\\ (2021)',
              r'Barber, R. F., Cand\`es, E. J., Ramdas, A., \& Tibshirani, R. J. (2021). The limits of distribution-free conditional predictive inference. \textit{Information and Inference}, 10(2), 455--482.'),
    'BCRT': ('10.1214/23-AOS2276', 'Barber et al.\\ (2023)',
             r'Barber, R. F., Cand\`es, E. J., Ramdas, A., \& Tibshirani, R. J. (2023). Conformal prediction beyond exchangeability. \textit{The Annals of Statistics}, 51(2), 816--845.'),
    'Bol': ('10.1016/0304-4076(86)90063-1', 'Bollerslev (1986)',
            r'Bollerslev, T. (1986). Generalized autoregressive conditional heteroskedasticity. \textit{Journal of Econometrics}, 31(3), 307--327.'),
    'CWZ': ('https://proceedings.mlr.press/v75/chernozhukov18a.html', 'Chernozhukov, W\\"uthrich and Zhu (2018)',
            r'Chernozhukov, V., W\"uthrich, K., \& Zhu, Y. (2018). Exact and robust conformal inference methods for predictive machine learning with dependent data. \textit{Proceedings of the 31st Conference on Learning Theory}, PMLR 75, 732--749.'),
    'Chr': ('10.2307/2527341', 'Christoffersen (1998)',
            r'Christoffersen, P. F. (1998). Evaluating interval forecasts. \textit{International Economic Review}, 39(4), 841--862.'),
    'DKS': ('https://arxiv.org/abs/2310.10688', 'Das et al.\\ (2024)',
            r'Das, A., Kong, W., Sen, R., \& Zhou, Y. (2024). A decoder-only foundation model for time-series forecasting. \textit{Proceedings of the 41st International Conference on Machine Learning}. arXiv:2310.10688.'),
    'GC': ('https://arxiv.org/abs/2106.00170', 'Gibbs and Cand\\`es (2021)',
           r'Gibbs, I., \& Cand\`es, E. J. (2021). Adaptive conformal inference under distribution shift. \textit{Advances in Neural Information Processing Systems}, 34. arXiv:2106.00170.'),
    'GCb': ('https://www.jmlr.org/papers/v25/22-1218.html', 'Gibbs and Cand\\`es (2024)',
            r'Gibbs, I., \& Cand\`es, E. J. (2024). Conformal inference for online prediction with arbitrary distribution shifts. \textit{Journal of Machine Learning Research}, 25(162), 1--36.'),
    'GR': ('10.1198/016214506000001437', 'Gneiting and Raftery (2007)',
           r'Gneiting, T., \& Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. \textit{Journal of the American Statistical Association}, 102(477), 359--378.'),
    'KZ': ('10.1016/j.ijforecast.2020.09.006', 'Kath and Ziel (2021)',
           r'Kath, C., \& Ziel, F. (2021). Conformal prediction interval estimation and applications to day-ahead and intraday power markets. \textit{International Journal of Forecasting}, 37(2), 777--799.'),
    'Kup': ('10.3905/jod.1995.407942', 'Kupiec (1995)',
            r'Kupiec, P. H. (1995). Techniques for verifying the accuracy of risk measurement models. \textit{The Journal of Derivatives}, 3(2), 73--84.'),
    'LMSW': ('10.1016/j.apenergy.2021.116983', 'Lago et al.\\ (2021)',
             r'Lago, J., Marcjasz, G., De Schutter, B., \& Weron, R. (2021). Forecasting day-ahead electricity prices: A review of state-of-the-art algorithms, best practices and an open-access benchmark. \textit{Applied Energy}, 293, 116983.'),
    'LGR': ('10.1080/01621459.2017.1307116', 'Lei et al.\\ (2018)',
            r"Lei, J., G'Sell, M., Rinaldo, A., Tibshirani, R. J., \& Wasserman, L. (2018). Distribution-free predictive inference for regression. \textit{Journal of the American Statistical Association}, 113(523), 1094--1111."),
    'PPVG': ('10.1007/3-540-36755-1_29', 'Papadopoulos et al.\\ (2002)',
             r'Papadopoulos, H., Proedrou, K., Vovk, V., \& Gammerman, A. (2002). Inductive confidence machines for regression. \textit{Machine Learning: ECML 2002}, Lecture Notes in Computer Science 2430, 345--356.'),
    'RPC': ('https://arxiv.org/abs/1905.03222', 'Romano, Patterson and Cand\\`es (2019)',
            r'Romano, Y., Patterson, E., \& Cand\`es, E. J. (2019). Conformalized quantile regression. \textit{Advances in Neural Information Processing Systems}, 32. arXiv:1905.03222.'),
    'SV': ('https://www.jmlr.org/papers/v9/shafer08a.html', 'Shafer and Vovk (2008)',
           r'Shafer, G., \& Vovk, V. (2008). A tutorial on conformal prediction. \textit{Journal of Machine Learning Research}, 9, 371--421.'),
    'TBCR': ('https://arxiv.org/abs/1904.06019', 'Tibshirani et al.\\ (2019)',
             r'Tibshirani, R. J., Barber, R. F., Cand\`es, E. J., \& Ramdas, A. (2019). Conformal prediction under covariate shift. \textit{Advances in Neural Information Processing Systems}, 32. arXiv:1904.06019.'),
    'Vovk': ('https://proceedings.mlr.press/v25/vovk12.html', 'Vovk (2012)',
             r'Vovk, V. (2012). Conditional validity of inductive conformal predictors. \textit{Proceedings of the Asian Conference on Machine Learning}, PMLR 25, 475--490.'),
    'VGS': ('10.1007/b106715', 'Vovk, Gammerman and Shafer (2005)',
            r'Vovk, V., Gammerman, A., \& Shafer, G. (2005). \textit{Algorithmic learning in a random world}. Springer.'),
    'Win': ('10.1080/01621459.1972.10481224', 'Winkler (1972)',
            r'Winkler, R. L. (1972). A decision-theoretic approach to interval estimation. \textit{Journal of the American Statistical Association}, 67(337), 187--191.'),
    'XX': ('https://proceedings.mlr.press/v139/xu21h.html', 'Xu and Xie (2021)',
           r'Xu, C., \& Xie, Y. (2021). Conformal prediction interval for dynamic time-series. \textit{Proceedings of the 38th International Conference on Machine Learning}, PMLR 139, 11559--11569.'),
    'XXb': ('10.1109/TPAMI.2023.3272339', 'Xu and Xie (2023)',
            r'Xu, C., \& Xie, Y. (2023). Conformal prediction for time series. \textit{IEEE Transactions on Pattern Analysis and Machine Intelligence}, 45(10), 11575--11587.'),
    'ZDF': ('https://proceedings.mlr.press/v162/zaffran22a.html', 'Zaffran et al.\\ (2022)',
            r'Zaffran, M., Dieuleveut, A., F\'eron, O., Goude, Y., \& Josse, J. (2022). Adaptive conformal predictions for time series. \textit{Proceedings of the 39th International Conference on Machine Learning}, PMLR 162, 25834--25866.'),
    'ZW': ('10.1016/j.eneco.2017.12.016', 'Ziel and Weron (2018)',
           r'Ziel, F., \& Weron, R. (2018). Day-ahead electricity price forecasting with high-dimensional structures: Univariate vs. multivariate modeling frameworks. \textit{Energy Economics}, 70, 396--420.'),
    'ECh': ('https://energy-charts.info/', 'Energy-Charts',
            r'Fraunhofer ISE (2026). \textit{Energy-Charts}: Romanian day-ahead electricity prices and load (ENTSO-E transparency data), day-ahead prices of the bidding zone Germany--Luxembourg (Bundesnetzagentur, SMARD.de, CC BY 4.0). Online at energy-charts.info.'),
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
        out.append(e + f' \\href{{{url(u)}}}{{{("doi:" + u).replace("_", chr(92) + "_") if not u.startswith("http") else "link"}}}')
    return sorted(out, key=lambda s: s.replace('\\', '').lower())
