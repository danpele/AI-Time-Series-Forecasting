r"""
ch6_common.py -- shared helpers of the Chapter 6 generators (lecture and seminar), AITS
=======================================================================================
Numbers from Quantlets/Ch_06/ch6_numbers.json (generate_all_charts.py); the clickable citations of Chapter 6 (DOIs
checked against Crossref on 28 November 2026: the title of each record matches; arXiv, proceedings and documentation
pages answer HTTP 200 with the stated title).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aits_build import ROOT   # noqa: E402

QL = os.path.join(ROOT, 'Quantlets', 'Ch_06')
QLURL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_06'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def date(s):
    """'2026-11-12' -> 12 November 2026."""
    y, m, d = s[:10].split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'


def load(name='ch6_numbers.json'):
    with open(os.path.join(QL, name)) as f:
        return json.load(f)


D_ = 'https://doi.org/'
# key: (doi or url, label in the text, bibliography entry)
R = {
    'AGL': ('https://jmlr.org/papers/v21/19-820.html', 'Alexandrov et al.\\ (2020)',
            r'Alexandrov, A., Benidis, K., Bohlke-Schneider, M., Flunkert, V., Gasthaus, J., Januschowski, T., Maddix, D. C., Rangapuram, S., Salinas, D., Schulz, J., Stella, L., T\"urkmen, A. C., \& Wang, Y. (2020). GluonTS: Probabilistic and neural time series modeling in Python. \textit{Journal of Machine Learning Research}, 21(116), 1--6.'),
    'BKK': ('https://arxiv.org/abs/1803.01271', 'Bai, Kolter and Koltun (2018)',
            r'Bai, S., Kolter, J. Z., \& Koltun, V. (2018). An empirical evaluation of generic convolutional and recurrent networks for sequence modeling. arXiv:1803.01271.'),
    'BVJS': ('https://arxiv.org/abs/1506.03099', 'Bengio et al.\\ (2015)',
             r'Bengio, S., Vinyals, O., Jaitly, N., \& Shazeer, N. (2015). Scheduled sampling for sequence prediction with recurrent neural networks. \textit{Advances in Neural Information Processing Systems}, 28. arXiv:1506.03099.'),
    'BSF': ('10.1109/72.279181', 'Bengio, Simard and Frasconi (1994)',
            r'Bengio, Y., Simard, P., \& Frasconi, P. (1994). Learning long-term dependencies with gradient descent is difficult. \textit{IEEE Transactions on Neural Networks}, 5(2), 157--166.'),
    'Ben': ('10.1145/3533382', 'Benidis et al.\\ (2022)',
            r'Benidis, K., Rangapuram, S. S., Flunkert, V., Wang, Y., Maddix, D., Turkmen, C., Gasthaus, J., Bohlke-Schneider, M., Salinas, D., Stella, L., Aubet, F.-X., Callot, L., \& Januschowski, T. (2022). Deep learning for time series forecasting: Tutorial and literature survey. \textit{ACM Computing Surveys}, 55(6), 1--36.'),
    'Cho': ('10.3115/v1/D14-1179', 'Cho et al.\\ (2014)',
            r'Cho, K., van Merri\"enboer, B., Gulcehre, C., Bahdanau, D., Bougares, F., Schwenk, H., \& Bengio, Y. (2014). Learning phrase representations using RNN encoder--decoder for statistical machine translation. \textit{Proceedings of EMNLP 2014}, 1724--1734.'),
    'DMar': ('10.1080/07350015.1995.10524599', 'Diebold and Mariano (1995)',
             r'Diebold, F. X., \& Mariano, R. S. (1995). Comparing predictive accuracy. \textit{Journal of Business \& Economic Statistics}, 13(3), 253--263.'),
    'Elm': ('10.1207/s15516709cog1402_1', 'Elman (1990)',
            r'Elman, J. L. (1990). Finding structure in time. \textit{Cognitive Science}, 14(2), 179--211.'),
    'GSC': ('10.1162/089976600300015015', 'Gers, Schmidhuber and Cummins (2000)',
            r'Gers, F. A., Schmidhuber, J., \& Cummins, F. (2000). Learning to forget: Continual prediction with LSTM. \textit{Neural Computation}, 12(10), 2451--2471.'),
    'GR': ('10.1198/016214506000001437', 'Gneiting and Raftery (2007)',
           r'Gneiting, T., \& Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. \textit{Journal of the American Statistical Association}, 102(477), 359--378.'),
    'GBC': ('https://www.deeplearningbook.org/', 'Goodfellow, Bengio and Courville (2016)',
            r'Goodfellow, I., Bengio, Y., \& Courville, A. (2016). \textit{Deep Learning}. MIT Press. Online at deeplearningbook.org.'),
    'Greff': ('10.1109/TNNLS.2016.2582924', 'Greff et al.\\ (2017)',
              r'Greff, K., Srivastava, R. K., Koutn\'ik, J., Steunebrink, B. R., \& Schmidhuber, J. (2017). LSTM: A search space odyssey. \textit{IEEE Transactions on Neural Networks and Learning Systems}, 28(10), 2222--2232.'),
    'HLN': ('10.1016/S0169-2070(96)00719-4', 'Harvey, Leybourne and Newbold (1997)',
            r'Harvey, D., Leybourne, S., \& Newbold, P. (1997). Testing the equality of prediction mean squared errors. \textit{International Journal of Forecasting}, 13(2), 281--291.'),
    'HBB': ('10.1016/j.ijforecast.2020.06.008', 'Hewamalage, Bergmeir and Bandara (2021)',
            r'Hewamalage, H., Bergmeir, C., \& Bandara, K. (2021). Recurrent neural networks for time series forecasting: Current status and future directions. \textit{International Journal of Forecasting}, 37(1), 388--427.'),
    'HS': ('10.1162/neco.1997.9.8.1735', 'Hochreiter and Schmidhuber (1997)',
           r'Hochreiter, S., \& Schmidhuber, J. (1997). Long short-term memory. \textit{Neural Computation}, 9(8), 1735--1780.'),
    'KB': ('https://arxiv.org/abs/1412.6980', 'Kingma and Ba (2015)',
           r'Kingma, D. P., \& Ba, J. (2015). Adam: A method for stochastic optimization. \textit{International Conference on Learning Representations}. arXiv:1412.6980.'),
    'MSAc': ('10.1371/journal.pone.0194889', 'Makridakis, Spiliotis and Assimakopoulos (2018)',
             r'Makridakis, S., Spiliotis, E., \& Assimakopoulos, V. (2018). Statistical and machine learning forecasting methods: Concerns and ways forward. \textit{PLOS ONE}, 13(3), e0194889.'),
    'MFive': ('10.1016/j.ijforecast.2021.11.013', 'Makridakis, Spiliotis and Assimakopoulos (2022)',
              r'Makridakis, S., Spiliotis, E., \& Assimakopoulos, V. (2022). M5 accuracy competition: Results, findings, and conclusions. \textit{International Journal of Forecasting}, 38(4), 1346--1364.'),
    'MFiveU': ('10.1016/j.ijforecast.2021.10.009', 'Makridakis et al.\\ (2022)',
               r'Makridakis, S., Spiliotis, E., Assimakopoulos, V., Chen, Z., Gaba, A., Tsetlin, I., \& Winkler, R. L. (2022). The M5 uncertainty competition: Results, findings and conclusions. \textit{International Journal of Forecasting}, 38(4), 1365--1385.'),
    'MMH': ('10.1016/j.ijforecast.2021.03.004', 'Montero-Manso and Hyndman (2021)',
            r'Montero-Manso, P., \& Hyndman, R. J. (2021). Principles and algorithms for forecasting groups of time series: Locality and globality. \textit{International Journal of Forecasting}, 37(4), 1632--1653.'),
    'NF': ('https://nixtlaverse.nixtla.io/neuralforecast/', 'neuralforecast documentation',
           r'Nixtla (2026). \textit{NeuralForecast documentation}, release 3.4. Online at nixtlaverse.nixtla.io/neuralforecast.'),
    'Oord': ('https://arxiv.org/abs/1609.03499', 'van den Oord et al.\\ (2016)',
             r'van den Oord, A., Dieleman, S., Zen, H., Simonyan, K., Vinyals, O., Graves, A., Kalchbrenner, N., Senior, A., \& Kavukcuoglu, K. (2016). WaveNet: A generative model for raw audio. arXiv:1609.03499.'),
    'PMB': ('https://arxiv.org/abs/1211.5063', 'Pascanu, Mikolov and Bengio (2013)',
            r'Pascanu, R., Mikolov, T., \& Bengio, Y. (2013). On the difficulty of training recurrent neural networks. \textit{Proceedings of the 30th International Conference on Machine Learning}, PMLR 28(3), 1310--1318. arXiv:1211.5063.'),
    'RHW': ('10.1038/323533a0', 'Rumelhart, Hinton and Williams (1986)',
            r'Rumelhart, D. E., Hinton, G. E., \& Williams, R. J. (1986). Learning representations by back-propagating errors. \textit{Nature}, 323(6088), 533--536.'),
    'SK': ('https://arxiv.org/abs/1602.07868', 'Salimans and Kingma (2016)',
           r'Salimans, T., \& Kingma, D. P. (2016). Weight normalization: A simple reparameterization to accelerate training of deep neural networks. \textit{Advances in Neural Information Processing Systems}, 29. arXiv:1602.07868.'),
    'SFGJ': ('10.1016/j.ijforecast.2019.07.001', 'Salinas et al.\\ (2020)',
             r'Salinas, D., Flunkert, V., Gasthaus, J., \& Januschowski, T. (2020). DeepAR: Probabilistic forecasting with autoregressive recurrent networks. \textit{International Journal of Forecasting}, 36(3), 1181--1191.'),
    'Smyl': ('10.1016/j.ijforecast.2019.03.017', 'Smyl (2020)',
             r'Smyl, S. (2020). A hybrid method of exponential smoothing and recurrent neural networks for time series forecasting. \textit{International Journal of Forecasting}, 36(1), 75--85.'),
    'SVL': ('https://arxiv.org/abs/1409.3215', 'Sutskever, Vinyals and Le (2014)',
            r'Sutskever, I., Vinyals, O., \& Le, Q. V. (2014). Sequence to sequence learning with neural networks. \textit{Advances in Neural Information Processing Systems}, 27. arXiv:1409.3215.'),
    'Tri': ('10.24432/C58C86', 'Trindade (2015)',
            r'Trindade, A. (2015). \textit{ElectricityLoadDiagrams20112014} [data set]. UCI Machine Learning Repository.'),
    'Wer': ('10.1109/5.58337', 'Werbos (1990)',
            r'Werbos, P. J. (1990). Backpropagation through time: What it does and how to do it. \textit{Proceedings of the IEEE}, 78(10), 1550--1560.'),
    'YRD': ('https://proceedings.neurips.cc/paper/2016/hash/85422afb467e9456013a2a51d4dff702-Abstract.html',
            'Yu, Rao and Dhillon (2016)',
            r'Yu, H.-F., Rao, N., \& Dhillon, I. S. (2016). Temporal regularized matrix factorization for high-dimensional time series prediction. \textit{Advances in Neural Information Processing Systems}, 29.'),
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
        out.append(e + f' \\href{{{url(u)}}}{{{"doi:" + u.replace("_", chr(92) + "_") if not u.startswith("http") else "link"}}}')
    return sorted(out, key=lambda s: s.replace('\\', '').lower())
