r"""
ch9_common.py -- shared helpers of the Chapter 9 generators (lecture and seminar), AITS
=======================================================================================
Numbers from Quantlets/Ch_09/ch9_numbers.json (generate_all_charts.py); the clickable citations of Chapter 9 (DOIs
checked against Crossref on 12 December 2026: the title of each record matches; arXiv, PMLR, OpenReview, GitHub and
data pages answer HTTP 200 with the stated title).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aits_build import ROOT   # noqa: E402

QL = os.path.join(ROOT, 'Quantlets', 'Ch_09')
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def date(s):
    """'2026-11-12' -> 12 November 2026."""
    y, m, d = s[:10].split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'


def load(name='ch9_numbers.json'):
    with open(os.path.join(QL, name)) as f:
        return json.load(f)


D_ = 'https://doi.org/'
# key: (doi or url, label in the text, bibliography entry)
R = {
    'Challu': ('10.1609/aaai.v37i6.25854', 'Challu et al.\\ (2023)',
               r'Challu, C., Olivares, K. G., Oreshkin, B. N., Garza Ramirez, F., Mergenthaler Canseco, M., \& Dubrawski, A. (2023). NHITS: Neural hierarchical interpolation for time series forecasting. \textit{Proceedings of the AAAI Conference on Artificial Intelligence}, 37(6), 6989--6997.'),
    'Chen': ('https://arxiv.org/abs/2303.06053', 'Chen et al.\\ (2023)',
             r'Chen, S.-A., Li, C.-L., Yoder, N., Ar\i k, S. \"O., \& Pfister, T. (2023). TSMixer: An all-MLP architecture for time series forecasting. \textit{Transactions on Machine Learning Research}. arXiv:2303.06053.'),
    'Das': ('https://arxiv.org/abs/2304.08424', 'Das et al.\\ (2023)',
            r'Das, A., Kong, W., Leach, A., Mathur, S., Sen, R., \& Yu, R. (2023). Long-term forecasting with TiDE: Time-series dense encoder. \textit{Transactions on Machine Learning Research}. arXiv:2304.08424.'),
    'DMar': ('10.1080/07350015.1995.10524599', 'Diebold and Mariano (1995)',
             r'Diebold, F. X., \& Mariano, R. S. (1995). Comparing predictive accuracy. \textit{Journal of Business \& Economic Statistics}, 13(3), 253--263.'),
    'HLN': ('10.1016/S0169-2070(96)00719-4', 'Harvey, Leybourne and Newbold (1997)',
            r'Harvey, D., Leybourne, S., \& Newbold, P. (1997). Testing the equality of prediction mean squared errors. \textit{International Journal of Forecasting}, 13(2), 281--291.'),
    'Kim': ('https://openreview.net/forum?id=cGDAkQo1C0p', 'Kim et al.\\ (2022)',
            r'Kim, T., Kim, J., Tae, Y., Park, C., Choi, J.-H., \& Choo, J. (2022). Reversible instance normalization for accurate time-series forecasting against distribution shift. \textit{International Conference on Learning Representations}.'),
    'LiuNS': ('https://arxiv.org/abs/2205.14415', 'Liu et al.\\ (2022)',
              r'Liu, Y., Wu, H., Wang, J., \& Long, M. (2022). Non-stationary Transformers: Exploring the stationarity in time series forecasting. \textit{Advances in Neural Information Processing Systems}, 35. arXiv:2205.14415.'),
    'Liu': ('https://arxiv.org/abs/2310.06625', 'Liu et al.\\ (2024)',
            r'Liu, Y., Hu, T., Zhang, H., Wu, H., Wang, S., Ma, L., \& Long, M. (2024). iTransformer: Inverted Transformers are effective for time series forecasting. \textit{International Conference on Learning Representations}. arXiv:2310.06625.'),
    'MPI': ('https://www.bgc-jena.mpg.de/wetter/', 'Max Planck Institute for Biogeochemistry (2020)',
            r'Max Planck Institute for Biogeochemistry (2020). Weather station Beutenberg, Jena: 10-minute records of 2020 [Data set]. CC BY 4.0.'),
    'Nie': ('https://arxiv.org/abs/2211.14730', 'Nie et al.\\ (2023)',
            r'Nie, Y., Nguyen, N. H., Sinthong, P., \& Kalagnanam, J. (2023). A time series is worth 64 words: Long-term forecasting with Transformers. \textit{International Conference on Learning Representations}. arXiv:2211.14730.'),
    'Qiu': ('10.14778/3665844.3665863', 'Qiu et al.\\ (2024)',
            r'Qiu, X., Hu, J., Zhou, L., Wu, X., Du, J., Zhang, B., Guo, C., Zhou, A., Jensen, C. S., Sheng, Z., \& Yang, B. (2024). TFB: Towards comprehensive and fair benchmarking of time series forecasting methods. \textit{Proceedings of the VLDB Endowment}, 17(9), 2363--2377.'),
    'Szegedy': ('10.1109/CVPR.2015.7298594', 'Szegedy et al.\\ (2015)',
                r'Szegedy, C., Liu, W., Jia, Y., Sermanet, P., Reed, S., Anguelov, D., Erhan, D., Vanhoucke, V., \& Rabinovich, A. (2015). Going deeper with convolutions. \textit{IEEE Conference on Computer Vision and Pattern Recognition (CVPR)}, 1--9.'),
    'Tolstikhin': ('https://arxiv.org/abs/2105.01601', 'Tolstikhin et al.\\ (2021)',
                   r'Tolstikhin, I., Houlsby, N., Kolesnikov, A., Beyer, L., Zhai, X., Unterthiner, T., Yung, J., Steiner, A., Keysers, D., Uszkoreit, J., Lucic, M., \& Dosovitskiy, A. (2021). MLP-Mixer: An all-MLP architecture for vision. \textit{Advances in Neural Information Processing Systems}, 34. arXiv:2105.01601.'),
    'Toner': ('https://proceedings.mlr.press/v235/toner24a.html', 'Toner and Darlow (2024)',
              r'Toner, W., \& Darlow, L. (2024). An analysis of linear time series forecasting models. \textit{Proceedings of the 41st International Conference on Machine Learning}, PMLR 235. arXiv:2403.14587.'),
    'Wu': ('https://arxiv.org/abs/2106.13008', 'Wu et al.\\ (2021)',
           r'Wu, H., Xu, J., Wang, J., \& Long, M. (2021). Autoformer: Decomposition transformers with auto-correlation for long-term series forecasting. \textit{Advances in Neural Information Processing Systems}, 34. arXiv:2106.13008.'),
    'WuT': ('https://arxiv.org/abs/2210.02186', 'Wu et al.\\ (2023)',
            r'Wu, H., Hu, T., Liu, Y., Zhou, H., Wang, J., \& Long, M. (2023). TimesNet: Temporal 2D-variation modeling for general time series analysis. \textit{International Conference on Learning Representations}. arXiv:2210.02186.'),
    'Zeng': ('10.1609/aaai.v37i9.26317', 'Zeng et al.\\ (2023)',
             r'Zeng, A., Chen, M., Zhang, L., \& Xu, Q. (2023). Are Transformers effective for time series forecasting? \textit{Proceedings of the AAAI Conference on Artificial Intelligence}, 37(9), 11121--11128.'),
    'ZengCode': ('https://github.com/cure-lab/LTSF-Linear/commit/6fe4c28f', 'the LTSF-Linear repository (2023)',
                 r'Zeng, A., Chen, M., Zhang, L., \& Xu, Q. (2023). LTSF-Linear, commit 6fe4c28f of 15 March 2023: test loader with \texttt{drop\_last=False} [Software]. GitHub, cure-lab/LTSF-Linear.'),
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
