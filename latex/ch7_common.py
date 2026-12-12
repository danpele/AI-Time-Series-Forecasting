r"""
ch7_common.py -- shared helpers of the Chapter 7 generators (lecture and seminar), AITS
=======================================================================================
Numbers from Quantlets/Ch_07/ch7_numbers.json (generate_all_charts.py); the clickable citations of Chapter 7 (DOIs
checked against Crossref on 11 December 2026: the title of each record matches; arXiv and proceedings pages answer
HTTP 200 with the stated title).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aits_build import ROOT   # noqa: E402

QL = os.path.join(ROOT, 'Quantlets', 'Ch_07')
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def date(s):
    """'2026-11-12' -> 12 November 2026."""
    y, m, d = s[:10].split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'


def load(name='ch7_numbers.json'):
    with open(os.path.join(QL, name)) as f:
        return json.load(f)


D_ = 'https://doi.org/'
# key: (doi or url, label in the text, bibliography entry)
R = {
    'Ba': ('https://arxiv.org/abs/1607.06450', 'Ba, Kiros and Hinton (2016)',
           r'Ba, J. L., Kiros, J. R., \& Hinton, G. E. (2016). Layer normalization. arXiv:1607.06450.'),
    'Challu': ('10.1609/aaai.v37i6.25854', 'Challu et al.\\ (2023)',
               r'Challu, C., Olivares, K. G., Oreshkin, B. N., Garza Ramirez, F., Mergenthaler Canseco, M., \& Dubrawski, A. (2023). NHITS: Neural hierarchical interpolation for time series forecasting. \textit{Proceedings of the AAAI Conference on Artificial Intelligence}, 37(6), 6989--6997.'),
    'Das': ('https://arxiv.org/abs/2304.08424', 'Das et al.\\ (2023)',
            r'Das, A., Kong, W., Leach, A., Mathur, S., Sen, R., \& Yu, R. (2023). Long-term forecasting with TiDE: Time-series dense encoder. \textit{Transactions on Machine Learning Research}. arXiv:2304.08424.'),
    'DMar': ('10.1080/07350015.1995.10524599', 'Diebold and Mariano (1995)',
             r'Diebold, F. X., \& Mariano, R. S. (1995). Comparing predictive accuracy. \textit{Journal of Business \& Economic Statistics}, 13(3), 253--263.'),
    'HLN': ('10.1016/S0169-2070(96)00719-4', 'Harvey, Leybourne and Newbold (1997)',
            r'Harvey, D., Leybourne, S., \& Newbold, P. (1997). Testing the equality of prediction mean squared errors. \textit{International Journal of Forecasting}, 13(2), 281--291.'),
    'HK': ('10.1016/j.ijforecast.2006.03.001', 'Hyndman and Koehler (2006)',
           r'Hyndman, R. J., \& Koehler, A. B. (2006). Another look at measures of forecast accuracy. \textit{International Journal of Forecasting}, 22(4), 679--688.'),
    'KB': ('https://arxiv.org/abs/1412.6980', 'Kingma and Ba (2015)',
           r'Kingma, D. P., \& Ba, J. (2015). Adam: A method for stochastic optimization. \textit{International Conference on Learning Representations}. arXiv:1412.6980.'),
    'MSAc': ('10.1371/journal.pone.0194889', 'Makridakis, Spiliotis and Assimakopoulos (2018)',
             r'Makridakis, S., Spiliotis, E., \& Assimakopoulos, V. (2018). Statistical and machine learning forecasting methods: Concerns and ways forward. \textit{PLOS ONE}, 13(3), e0194889.'),
    'MSAf': ('10.1016/j.ijforecast.2019.04.014', 'Makridakis, Spiliotis and Assimakopoulos (2020)',
             r'Makridakis, S., Spiliotis, E., \& Assimakopoulos, V. (2020). The M4 Competition: 100,000 time series and 61 forecasting methods. \textit{International Journal of Forecasting}, 36(1), 54--74.'),
    'Nie': ('https://arxiv.org/abs/2211.14730', 'Nie et al.\\ (2023)',
            r'Nie, Y., Nguyen, N. H., Sinthong, P., \& Kalagnanam, J. (2023). A time series is worth 64 words: Long-term forecasting with Transformers. \textit{International Conference on Learning Representations}. arXiv:2211.14730.'),
    'Olivares': ('10.1016/j.ijforecast.2022.03.001', 'Olivares et al.\\ (2023)',
                 r'Olivares, K. G., Challu, C., Marcjasz, G., Weron, R., \& Dubrawski, A. (2023). Neural basis expansion analysis with exogenous variables: Forecasting electricity prices with NBEATSx. \textit{International Journal of Forecasting}, 39(2), 884--900.'),
    'OCCB': ('https://arxiv.org/abs/1905.10437', 'Oreshkin et al.\\ (2020)',
             r'Oreshkin, B. N., Carpov, D., Chapados, N., \& Bengio, Y. (2020). N-BEATS: Neural basis expansion analysis for interpretable time series forecasting. \textit{International Conference on Learning Representations}. arXiv:1905.10437.'),
    'Smyl': ('10.1016/j.ijforecast.2019.03.017', 'Smyl (2020)',
             r'Smyl, S. (2020). A hybrid method of exponential smoothing and recurrent neural networks for time series forecasting. \textit{International Journal of Forecasting}, 36(1), 75--85.'),
    'Wu': ('https://arxiv.org/abs/2106.13008', 'Wu et al.\\ (2021)',
           r'Wu, H., Xu, J., Wang, J., \& Long, M. (2021). Autoformer: Decomposition transformers with auto-correlation for long-term series forecasting. arXiv:2106.13008.'),
    'Zeng': ('10.1609/aaai.v37i9.26317', 'Zeng et al.\\ (2023)',
             r'Zeng, A., Chen, M., Zhang, L., \& Xu, Q. (2023). Are Transformers effective for time series forecasting? \textit{Proceedings of the AAAI Conference on Artificial Intelligence}, 37(9), 11121--11128.'),
    'Zhou': ('10.1609/aaai.v35i12.17325', 'Zhou et al.\\ (2021)',
             r'Zhou, H., Zhang, S., Peng, J., Zhang, S., Li, J., Xiong, H., \& Zhang, W. (2021). Informer: Beyond efficient Transformer for long sequence time-series forecasting. \textit{Proceedings of the AAAI Conference on Artificial Intelligence}, 35(12), 11106--11115.'),
}


def url(v):
    return v if v.startswith('http') else D_ + v


def refs():
    return ''.join(f'\\newcommand{{\\ref{k}}}{{\\href{{{url(v[0])}}}{{{v[1]}}}}}\n' for k, v in R.items())


def bib(keys=None):
    """Bibliography entries (clickable), alphabetical by entry text."""
    out = []
    for k, (u, _, e) in R.items():
        if keys is not None and k not in keys:
            continue
        out.append(e + f' \\href{{{url(u)}}}{{{"doi:" + u.replace("_", chr(92) + "_") if not u.startswith("http") else "link"}}}')
    return sorted(out, key=lambda s: s.replace('\\', '').lower())
