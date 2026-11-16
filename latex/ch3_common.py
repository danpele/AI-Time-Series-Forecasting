r"""
ch3_common.py -- shared helpers of the Chapter 3 generators (lecture and seminar), AITS
=======================================================================================
Numbers from Quantlets/Ch_03/ch3_numbers.json (generate_all_charts.py); the clickable citations of Chapter 3 (DOIs
checked against Crossref on 16 November 2026: the title of each record matches; arXiv, NeurIPS, GitHub and book pages
answer HTTP 200).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aits_build import ROOT   # noqa: E402

QL = os.path.join(ROOT, 'Quantlets', 'Ch_03')
QLURL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_03'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def date(s):
    """'2026-11-12' -> 12 November 2026."""
    y, m, d = s[:10].split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'


def load():
    with open(os.path.join(QL, 'ch3_numbers.json')) as f:
        return json.load(f)


D_ = 'https://doi.org/'
# key: (doi or url, label in the text, bibliography entry)
R = {
    'BTBAS': ('10.1016/j.eswa.2012.01.039', 'Ben Taieb et al.\\ (2012)',
              r'Ben Taieb, S., Bontempi, G., Atiya, A. F., \& Sorjamaa, A. (2012). A review and comparison of strategies for multi-step ahead time series forecasting based on the NN5 forecasting competition. \textit{Expert Systems with Applications}, 39(8), 7067--7083.'),
    'BTH': ('10.1016/j.ijforecast.2013.07.005', 'Ben Taieb and Hyndman (2014)',
            r'Ben Taieb, S., \& Hyndman, R. J. (2014). A gradient boosting approach to the Kaggle load forecasting competition. \textit{International Journal of Forecasting}, 30(2), 382--394.'),
    'BBS': ('10.1016/j.eswa.2019.112896', 'Bandara, Bergmeir and Smyl (2020)',
            r'Bandara, K., Bergmeir, C., \& Smyl, S. (2020). Forecasting across time series databases using recurrent neural networks on groups of similar series: A clustering approach. \textit{Expert Systems with Applications}, 140, 112896.'),
    'BHK': ('10.1016/j.csda.2017.11.003', 'Bergmeir, Hyndman and Koo (2018)',
            r'Bergmeir, C., Hyndman, R. J., \& Koo, B. (2018). A note on the validity of cross-validation for evaluating autoregressive time series prediction. \textit{Computational Statistics \& Data Analysis}, 120, 70--83.'),
    'BM': ('10.1016/j.ijforecast.2020.07.007', 'Bojer and Meldgaard (2021)',
           r'Bojer, C. S., \& Meldgaard, J. P. (2021). Kaggle forecasting competitions: An overlooked learning opportunity. \textit{International Journal of Forecasting}, 37(2), 587--603.'),
    'BoxCox': ('10.1111/j.2517-6161.1964.tb00553.x', 'Box and Cox (1964)',
               r'Box, G. E. P., \& Cox, D. R. (1964). An analysis of transformations. \textit{Journal of the Royal Statistical Society, Series B}, 26(2), 211--243.'),
    'Brei': ('10.1023/A:1010933404324', 'Breiman (2001)',
             r'Breiman, L. (2001). Random forests. \textit{Machine Learning}, 45(1), 5--32.'),
    'Chen': ('10.1145/2939672.2939785', 'Chen and Guestrin (2016)',
             r'Chen, T., \& Guestrin, C. (2016). XGBoost: A scalable tree boosting system. \textit{Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining}, 785--794.'),
    'ESL': ('https://hastie.su.domains/ElemStatLearn/', 'Hastie, Tibshirani and Friedman (2009)',
            r'Hastie, T., Tibshirani, R., \& Friedman, J. (2009). \textit{The Elements of Statistical Learning: Data Mining, Inference, and Prediction} (2nd ed.). Springer, New York. Online at hastie.su.domains/ElemStatLearn.'),
    'EHKR': ('https://arxiv.org/abs/2101.02118', 'Elsayed et al.\\ (2021)',
             r'Elsayed, S., Thyssens, D., Rashed, A., Jomaa, H. S., \& Schmidt-Thieme, L. (2021). Do we really need deep learning models for time series forecasting? arXiv:2101.02118.'),
    'Fri': ('10.1214/aos/1013203451', 'Friedman (2001)',
            r'Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. \textit{The Annals of Statistics}, 29(5), 1189--1232.'),
    'GOV': ('https://arxiv.org/abs/2207.08815', 'Grinsztajn, Oyallon and Varoquaux (2022)',
            r'Grinsztajn, L., Oyallon, E., \& Varoquaux, G. (2022). Why do tree-based models still outperform deep learning on tabular data? arXiv:2207.08815.'),
    'HABa': ('10.1007/s10618-022-00894-5', 'Hewamalage, Ackermann and Bergmeir (2023)',
             r'Hewamalage, H., Ackermann, K., \& Bergmeir, C. (2023). Forecast evaluation for data scientists: Common pitfalls and best practices. \textit{Data Mining and Knowledge Discovery}, 37(2), 788--832.'),
    'HBBg': ('10.1016/j.patcog.2021.108441', 'Hewamalage, Bergmeir and Bandara (2022)',
             r'Hewamalage, H., Bergmeir, C., \& Bandara, K. (2022). Global models for time series forecasting: A simulation study. \textit{Pattern Recognition}, 124, 108441.'),
    'HPF': ('10.1016/j.ijforecast.2013.07.001', 'Hong, Pinson and Fan (2014)',
            r'Hong, T., Pinson, P., \& Fan, S. (2014). Global Energy Forecasting Competition 2012. \textit{International Journal of Forecasting}, 30(2), 357--363.'),
    'FPP': ('https://otexts.com/fpp3/', 'Hyndman and Athanasopoulos (2021)',
            r'Hyndman, R. J., \& Athanasopoulos, G. (2021). \textit{Forecasting: Principles and Practice} (3rd ed.). OTexts, Melbourne. Online at otexts.com/fpp3.'),
    'FPPpy': ('https://otexts.com/fpppy/', 'Hyndman et al.\\ (2025)',
              r'Hyndman, R. J., Athanasopoulos, G., Garza, A., Challu, C., Mergenthaler, M., \& Olivares, K. G. (2025). \textit{Forecasting: Principles and Practice, the Pythonic Way}. OTexts, Melbourne. Online at otexts.com/fpppy.'),
    'Jan': ('10.1016/j.ijforecast.2021.10.004', 'Januschowski et al.\\ (2022)',
            r'Januschowski, T., Wang, Y., Torkkola, K., Erkkil\"a, T., Hasson, H., \& Gasthaus, J. (2022). Forecasting with trees. \textit{International Journal of Forecasting}, 38(4), 1473--1481.'),
    'Jor': ('10.1111/j.2517-6161.1987.tb01685.x', 'J{\\o}rgensen (1987)',
            r'J{\o}rgensen, B. (1987). Exponential dispersion models. \textit{Journal of the Royal Statistical Society, Series B}, 49(2), 127--145.'),
    'LGBM': ('https://proceedings.neurips.cc/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html', 'Ke et al.\\ (2017)',
             r'Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., \& Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. \textit{Advances in Neural Information Processing Systems 30}.'),
    'LL': ('https://arxiv.org/abs/1705.07874', 'Lundberg and Lee (2017)',
           r'Lundberg, S. M., \& Lee, S.-I. (2017). A unified approach to interpreting model predictions. \textit{Advances in Neural Information Processing Systems 30}. arXiv:1705.07874.'),
    'LEC': ('10.1038/s42256-019-0138-9', 'Lundberg et al.\\ (2020)',
            r'Lundberg, S. M., Erion, G., Chen, H., DeGrave, A., Prutkin, J. M., Nair, B., Katz, R., Himmelfarb, J., Bansal, N., \& Lee, S.-I. (2020). From local explanations to global understanding with explainable AI for trees. \textit{Nature Machine Intelligence}, 2(1), 56--67.'),
    'MFive': ('10.1016/j.ijforecast.2021.11.013', 'Makridakis, Spiliotis and Assimakopoulos (2022)',
              r'Makridakis, S., Spiliotis, E., \& Assimakopoulos, V. (2022). M5 accuracy competition: Results, findings, and conclusions. \textit{International Journal of Forecasting}, 38(4), 1346--1364.'),
    'MFiveI': ('10.1016/j.ijforecast.2022.04.005', 'Makridakis, Petropoulos and Spiliotis (2022)',
               r'Makridakis, S., Petropoulos, F., \& Spiliotis, E. (2022). Introduction to the M5 forecasting competition special issue. \textit{International Journal of Forecasting}, 38(4), 1279--1282.'),
    'MMH': ('10.1016/j.ijforecast.2021.03.004', 'Montero-Manso and Hyndman (2021)',
            r'Montero-Manso, P., \& Hyndman, R. J. (2021). Principles and algorithms for forecasting groups of time series: Locality and globality. \textit{International Journal of Forecasting}, 37(4), 1632--1653.'),
    'NK': ('10.3389/fnbot.2013.00021', 'Natekin and Knoll (2013)',
           r'Natekin, A., \& Knoll, A. (2013). Gradient boosting machines, a tutorial. \textit{Frontiers in Neurorobotics}, 7, 21.'),
    'MLF': ('https://github.com/Nixtla/mlforecast', 'Nixtla mlforecast',
            r'Nixtla (2026). \textit{mlforecast: Scalable machine learning for time series forecasting}. GitHub repository Nixtla/mlforecast.'),
    'LGBdoc': ('https://lightgbm.readthedocs.io/', 'LightGBM documentation',
               r'Microsoft (2026). \textit{LightGBM documentation}, release 4.7.0. Online at lightgbm.readthedocs.io.'),
    'SFGJ': ('10.1016/j.ijforecast.2019.07.001', 'Salinas et al.\\ (2020)',
             r'Salinas, D., Flunkert, V., Gasthaus, J., \& Januschowski, T. (2020). DeepAR: Probabilistic forecasting with autoregressive recurrent networks. \textit{International Journal of Forecasting}, 36(3), 1181--1191.'),
    'Shap': ('10.1515/9781400881970-018', 'Shapley (1953)',
             r'Shapley, L. S. (1953). A value for $n$-person games. In H. W. Kuhn \& A. W. Tucker (Eds.), \textit{Contributions to the Theory of Games II} (Annals of Mathematics Studies 28), 307--318. Princeton University Press.'),
    'Smyl': ('10.1016/j.ijforecast.2019.03.017', 'Smyl (2020)',
             r'Smyl, S. (2020). A hybrid method of exponential smoothing and recurrent neural networks for time series forecasting. \textit{International Journal of Forecasting}, 36(1), 75--85.'),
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
