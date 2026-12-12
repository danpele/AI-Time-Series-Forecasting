r"""
ch8_common.py -- shared helpers of the Chapter 8 generators (lecture and seminar), AITS
=======================================================================================
Numbers from Quantlets/Ch_08/ch8_numbers.json (generate_all_charts.py); the clickable citations of Chapter 8 (DOIs
checked against Crossref on 11 December 2026: the title of each record matches; arXiv, OpenReview and UCI pages
answer HTTP 200 with the stated title).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aits_build import ROOT   # noqa: E402

QL = os.path.join(ROOT, 'Quantlets', 'Ch_08')
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def date(s):
    """'2026-11-12' -> 12 November 2026."""
    y, m, d = s[:10].split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'


def load(name='ch8_numbers.json'):
    with open(os.path.join(QL, name)) as f:
        return json.load(f)


D_ = 'https://doi.org/'
# key: (doi or url, label in the text, bibliography entry)
R = {
    'Ba': ('https://arxiv.org/abs/1607.06450', 'Ba, Kiros and Hinton (2016)',
           r'Ba, J. L., Kiros, J. R., \& Hinton, G. E. (2016). Layer normalization. arXiv:1607.06450.'),
    'Bahdanau': ('https://arxiv.org/abs/1409.0473', 'Bahdanau, Cho and Bengio (2015)',
                 r'Bahdanau, D., Cho, K., \& Bengio, Y. (2015). Neural machine translation by jointly learning to align and translate. \textit{International Conference on Learning Representations}. arXiv:1409.0473.'),
    'Challu': ('10.1609/aaai.v37i6.25854', 'Challu et al.\\ (2023)',
               r'Challu, C., Olivares, K. G., Oreshkin, B. N., Garza Ramirez, F., Mergenthaler Canseco, M., \& Dubrawski, A. (2023). NHITS: Neural hierarchical interpolation for time series forecasting. \textit{Proceedings of the AAAI Conference on Artificial Intelligence}, 37(6), 6989--6997.'),
    'Das': ('https://arxiv.org/abs/2304.08424', 'Das et al.\\ (2023)',
            r'Das, A., Kong, W., Leach, A., Mathur, S., Sen, R., \& Yu, R. (2023). Long-term forecasting with TiDE: Time-series dense encoder. \textit{Transactions on Machine Learning Research}. arXiv:2304.08424.'),
    'Dauphin': ('https://arxiv.org/abs/1612.08083', 'Dauphin et al.\\ (2017)',
                r'Dauphin, Y. N., Fan, A., Auli, M., \& Grangier, D. (2017). Language modeling with gated convolutional networks. \textit{International Conference on Machine Learning}. arXiv:1612.08083.'),
    'DMar': ('10.1080/07350015.1995.10524599', 'Diebold and Mariano (1995)',
             r'Diebold, F. X., \& Mariano, R. S. (1995). Comparing predictive accuracy. \textit{Journal of Business \& Economic Statistics}, 13(3), 253--263.'),
    'Dosovitskiy': ('https://arxiv.org/abs/2010.11929', 'Dosovitskiy et al.\\ (2021)',
                    r'Dosovitskiy, A., Beyer, L., Kolesnikov, A., Weissenborn, D., Zhai, X., Unterthiner, T., Dehghani, M., Minderer, M., Heigold, G., Gelly, S., Uszkoreit, J., \& Houlsby, N. (2021). An image is worth 16x16 words: Transformers for image recognition at scale. \textit{International Conference on Learning Representations}. arXiv:2010.11929.'),
    'GR': ('10.1198/016214506000001437', 'Gneiting and Raftery (2007)',
           r'Gneiting, T., \& Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. \textit{Journal of the American Statistical Association}, 102(477), 359--378.'),
    'HLN': ('10.1016/S0169-2070(96)00719-4', 'Harvey, Leybourne and Newbold (1997)',
            r'Harvey, D., Leybourne, S., \& Newbold, P. (1997). Testing the equality of prediction mean squared errors. \textit{International Journal of Forecasting}, 13(2), 281--291.'),
    'Ioffe': ('https://arxiv.org/abs/1502.03167', 'Ioffe and Szegedy (2015)',
              r'Ioffe, S., \& Szegedy, C. (2015). Batch normalization: Accelerating deep network training by reducing internal covariate shift. \textit{International Conference on Machine Learning}. arXiv:1502.03167.'),
    'Kim': ('https://openreview.net/forum?id=cGDAkQo1C0p', 'Kim et al.\\ (2022)',
            r'Kim, T., Kim, J., Tae, Y., Park, C., Choi, J.-H., \& Choo, J. (2022). Reversible instance normalization for accurate time-series forecasting against distribution shift. \textit{International Conference on Learning Representations}.'),
    'Lago': ('10.1016/j.apenergy.2021.116983', 'Lago et al.\\ (2021)',
             r'Lago, J., Marcjasz, G., De Schutter, B., \& Weron, R. (2021). Forecasting day-ahead electricity prices: A review of state-of-the-art algorithms, best practices and an open-access benchmark. \textit{Applied Energy}, 293, 116983.'),
    'Li': ('https://arxiv.org/abs/1907.00235', 'Li et al.\\ (2019)',
           r'Li, S., Jin, X., Xuan, Y., Zhou, X., Chen, W., Wang, Y.-X., \& Yan, X. (2019). Enhancing the locality and breaking the memory bottleneck of Transformer on time series forecasting. \textit{Advances in Neural Information Processing Systems}, 32. arXiv:1907.00235.'),
    'Lim': ('10.1016/j.ijforecast.2021.03.012', 'Lim et al.\\ (2021)',
            r'Lim, B., Ar\i k, S. \"O., Loeff, N., \& Pfister, T. (2021). Temporal Fusion Transformers for interpretable multi-horizon time series forecasting. \textit{International Journal of Forecasting}, 37(4), 1748--1764.'),
    'Liu': ('https://arxiv.org/abs/2310.06625', 'Liu et al.\\ (2024)',
            r'Liu, Y., Hu, T., Zhang, H., Wu, H., Wang, S., Ma, L., \& Long, M. (2024). iTransformer: Inverted Transformers are effective for time series forecasting. \textit{International Conference on Learning Representations}. arXiv:2310.06625.'),
    'Nie': ('https://arxiv.org/abs/2211.14730', 'Nie et al.\\ (2023)',
            r'Nie, Y., Nguyen, N. H., Sinthong, P., \& Kalagnanam, J. (2023). A time series is worth 64 words: Long-term forecasting with Transformers. \textit{International Conference on Learning Representations}. arXiv:2211.14730.'),
    'Salinas': ('10.1016/j.ijforecast.2019.07.001', 'Salinas et al.\\ (2020)',
                r'Salinas, D., Flunkert, V., Gasthaus, J., \& Januschowski, T. (2020). DeepAR: Probabilistic forecasting with autoregressive recurrent networks. \textit{International Journal of Forecasting}, 36(3), 1181--1191.'),
    'Trindade': ('10.24432/C58C86', 'Trindade (2015)',
                 r'Trindade, A. (2015). ElectricityLoadDiagrams20112014 [Data set]. UCI Machine Learning Repository.'),
    'Vaswani': ('https://arxiv.org/abs/1706.03762', 'Vaswani et al.\\ (2017)',
                r'Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, \L., \& Polosukhin, I. (2017). Attention is all you need. \textit{Advances in Neural Information Processing Systems}, 30. arXiv:1706.03762.'),
    'Wen': ('https://arxiv.org/abs/1711.11053', 'Wen et al.\\ (2017)',
            r'Wen, R., Torkkola, K., Narayanaswamy, B., \& Madeka, D. (2017). A multi-horizon quantile recurrent forecaster. arXiv:1711.11053.'),
    'Wu': ('https://arxiv.org/abs/2106.13008', 'Wu et al.\\ (2021)',
           r'Wu, H., Xu, J., Wang, J., \& Long, M. (2021). Autoformer: Decomposition transformers with auto-correlation for long-term series forecasting. \textit{Advances in Neural Information Processing Systems}, 34. arXiv:2106.13008.'),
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
