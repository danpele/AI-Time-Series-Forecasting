r"""
ch10_common.py -- shared helpers of the Chapter 10 generators (lecture and seminar), AITS
========================================================================================
Numbers from Quantlets/Ch_10/ch10_numbers.json (generate_all_charts.py) and sem10_results.json (seminar10.py); the
clickable citations of Chapter 10 (DOIs checked against Crossref on 12 December 2026: the title of each record matches;
arXiv, OpenReview, PMLR, NeurIPS, JMLR and Hugging Face pages answer HTTP 200 with the stated title).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aits_build import ROOT   # noqa: E402

QL = os.path.join(ROOT, 'Quantlets', 'Ch_10')
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def date(s):
    """'2026-11-12' -> 12 November 2026."""
    y, m, d = s[:10].split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'


def load(name='ch10_numbers.json'):
    with open(os.path.join(QL, name)) as f:
        return json.load(f)


D_ = 'https://doi.org/'
# key: (doi or url, label in the text, bibliography entry)
R = {
    'Aksu': ('https://arxiv.org/abs/2410.10393', 'Aksu et al.\\ (2024)',
             r'Aksu, T., Woo, G., Liu, J., Liu, X., Liu, C., Savarese, S., Xiong, C., \& Sahoo, D. (2024). GIFT-Eval: A benchmark for general time series forecasting model evaluation. arXiv:2410.10393.'),
    'Ansari': ('https://openreview.net/forum?id=gerNCVqqtR', 'Ansari et al.\\ (2024)',
               r'Ansari, A. F., Stella, L., Turkmen, C., Zhang, X., Mercado, P., Shen, H., Shchur, O., Rangapuram, S. S., Pineda Arango, S., Kapoor, S., Zschiegner, J., Maddix, D. C., Wang, H., Mahoney, M. W., Torkkola, K., Wilson, A. G., Bohlke-Schneider, M., \& Wang, Y. (2024). Chronos: Learning the language of time series. \textit{Transactions on Machine Learning Research}. arXiv:2403.07815.'),
    'AnsariB': ('https://arxiv.org/abs/2510.15821', 'Ansari et al.\\ (2025)',
                r'Ansari, A. F., Shchur, O., K\"uken, J., Auer, A., Han, B., Mercado, P., Rangapuram, S. S., Shen, H., Stella, L., Zhang, X., et al.\ (2025). Chronos-2: From univariate to universal forecasting. arXiv:2510.15821.'),
    'Amazon': ('https://huggingface.co/amazon/chronos-bolt-base', 'the Chronos-Bolt model card (2024)',
               r'Amazon Web Services (2024). Chronos-Bolt (tiny, mini, small, base): model cards and weights [Software]. Hugging Face, amazon/chronos-bolt-base. Apache 2.0.'),
    'Assim': ('10.1016/S0169-2070(00)00066-2', 'Assimakopoulos and Nikolopoulos (2000)',
              r'Assimakopoulos, V., \& Nikolopoulos, K. (2000). The theta model: A decomposition approach to forecasting. \textit{International Journal of Forecasting}, 16(4), 521--530.'),
    'Brown': ('https://proceedings.neurips.cc/paper/2020/hash/1457c0d6bfcb4967418bfb8ac142f64a-Abstract.html',
              'Brown et al.\\ (2020)',
              r'Brown, T. B., Mann, B., Ryder, N., Subbiah, M., Kaplan, J., Dhariwal, P., et al.\ (2020). Language models are few-shot learners. \textit{Advances in Neural Information Processing Systems}, 33, 1877--1901.'),
    'Das': ('https://proceedings.mlr.press/v235/das24c.html', 'Das et al.\\ (2024)',
            r'Das, A., Kong, W., Sen, R., \& Zhou, Y. (2024). A decoder-only foundation model for time-series forecasting. \textit{Proceedings of the 41st International Conference on Machine Learning}, PMLR 235, 10148--10167. arXiv:2310.10688.'),
    'DMar': ('10.1080/07350015.1995.10524599', 'Diebold and Mariano (1995)',
             r'Diebold, F. X., \& Mariano, R. S. (1995). Comparing predictive accuracy. \textit{Journal of Business \& Economic Statistics}, 13(3), 253--263.'),
    'Ekambaram': ('10.52202/079017-2359', 'Ekambaram et al.\\ (2024)',
                  r'Ekambaram, V., Jati, A., Dayama, P., Mukherjee, S., Nguyen, N. H., Gifford, W. M., Reddy, C., \& Kalagnanam, J. (2024). Tiny Time Mixers (TTMs): Fast pre-trained models for enhanced zero/few-shot forecasting of multivariate time series. \textit{Advances in Neural Information Processing Systems}, 37, 74147--74181.'),
    'Fiorucci': ('10.1016/j.ijforecast.2016.02.005', 'Fiorucci et al.\\ (2016)',
                 r'Fiorucci, J. A., Pellegrini, T. R., Louzada, F., Petropoulos, F., \& Koehler, A. B. (2016). Models for optimising the theta method and their relationship to state space models. \textit{International Journal of Forecasting}, 32(4), 1151--1161.'),
    'Garza': ('https://arxiv.org/abs/2310.03589', 'Garza et al.\\ (2023)',
              r'Garza, A., Challu, C., \& Mergenthaler-Canseco, M. (2023). TimeGPT-1. arXiv:2310.03589.'),
    'Gneiting': ('10.1198/016214506000001437', 'Gneiting and Raftery (2007)',
                 r'Gneiting, T., \& Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. \textit{Journal of the American Statistical Association}, 102(477), 359--378.'),
    'Godahewa': ('https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/eddea82ad2755b24c4e168c5fc2ebd40-Abstract-round2.html',
                 'Godahewa et al.\\ (2021)',
                 r'Godahewa, R., Bergmeir, C., Webb, G. I., Hyndman, R. J., \& Montero-Manso, P. (2021). Monash time series forecasting archive. \textit{Proceedings of the Neural Information Processing Systems Track on Datasets and Benchmarks}, 1. arXiv:2105.06643.'),
    'Google': ('https://huggingface.co/google/timesfm-2.5-200m-pytorch', 'the TimesFM 2.5 model card (2025)',
               r'Google Research (2025). TimesFM 2.5, 200M parameters, PyTorch: model card and weights [Software]. Hugging Face, google/timesfm-2.5-200m-pytorch. Apache 2.0.'),
    'Goswami': ('https://proceedings.mlr.press/v235/goswami24a.html', 'Goswami et al.\\ (2024)',
                r'Goswami, M., Szafer, K., Choudhry, A., Cai, Y., Li, S., \& Dubrawski, A. (2024). MOMENT: A family of open time-series foundation models. \textit{Proceedings of the 41st International Conference on Machine Learning}, PMLR 235, 16115--16152. arXiv:2402.03885.'),
    'HLN': ('10.1016/S0169-2070(96)00719-4', 'Harvey, Leybourne and Newbold (1997)',
            r'Harvey, D., Leybourne, S., \& Newbold, P. (1997). Testing the equality of prediction mean squared errors. \textit{International Journal of Forecasting}, 13(2), 281--291.'),
    'HKhand': ('10.18637/jss.v027.i03', 'Hyndman and Khandakar (2008)',
               r'Hyndman, R. J., \& Khandakar, Y. (2008). Automatic time series forecasting: The forecast package for R. \textit{Journal of Statistical Software}, 27(3), 1--22.'),
    'HKoehler': ('10.1016/j.ijforecast.2006.03.001', 'Hyndman and Koehler (2006)',
                 r'Hyndman, R. J., \& Koehler, A. B. (2006). Another look at measures of forecast accuracy. \textit{International Journal of Forecasting}, 22(4), 679--688.'),
    'HyndmanETS': ('10.1016/S0169-2070(01)00110-8', 'Hyndman et al.\\ (2002)',
                   r'Hyndman, R. J., Koehler, A. B., Snyder, R. D., \& Grose, S. (2002). A state space framework for automatic forecasting using exponential smoothing methods. \textit{International Journal of Forecasting}, 18(3), 439--454.'),
    'Kaplan': ('https://arxiv.org/abs/2001.08361', 'Kaplan et al.\\ (2020)',
               r'Kaplan, J., McCandlish, S., Henighan, T., Brown, T. B., Chess, B., Child, R., Gray, S., Radford, A., Wu, J., \& Amodei, D. (2020). Scaling laws for neural language models. arXiv:2001.08361.'),
    'LiuM': ('https://arxiv.org/abs/2511.11698', 'Liu et al.\\ (2025)',
             r'Liu, C., Aksu, T., Liu, J., Liu, X., Yan, H., Pham, Q., Savarese, S., Sahoo, D., Xiong, C., \& Li, J. (2025). Moirai 2.0: When less is more for time series forecasting. arXiv:2511.11698.'),
    'Makridakis': ('10.1016/j.ijforecast.2019.04.014', 'Makridakis et al.\\ (2020)',
                   r'Makridakis, S., Spiliotis, E., \& Assimakopoulos, V. (2020). The M4 Competition: 100,000 time series and 61 forecasting methods. \textit{International Journal of Forecasting}, 36(1), 54--74.'),
    'MPI': ('https://www.bgc-jena.mpg.de/wetter/', 'Max Planck Institute for Biogeochemistry (2020)',
            r'Max Planck Institute for Biogeochemistry (2020). Weather station Beutenberg, Jena: 10-minute records of 2020 [Data set]. CC BY 4.0.'),
    'Nie': ('https://arxiv.org/abs/2211.14730', 'Nie et al.\\ (2023)',
            r'Nie, Y., Nguyen, N. H., Sinthong, P., \& Kalagnanam, J. (2023). A time series is worth 64 words: Long-term forecasting with Transformers. \textit{International Conference on Learning Representations}. arXiv:2211.14730.'),
    'Raffel': ('https://jmlr.org/papers/v21/20-074.html', 'Raffel et al.\\ (2020)',
               r'Raffel, C., Shazeer, N., Roberts, A., Lee, K., Narang, S., Matena, M., Zhou, Y., Li, W., \& Liu, P. J. (2020). Exploring the limits of transfer learning with a unified text-to-text transformer. \textit{Journal of Machine Learning Research}, 21(140), 1--67.'),
    'Rasul': ('https://arxiv.org/abs/2310.08278', 'Rasul et al.\\ (2023)',
              r'Rasul, K., Ashok, A., Williams, A. R., Ghonia, H., Bhagwatkar, R., Khorasani, A., Darvishi Bayazi, M. J., Adamopoulos, G., Riachi, R., Hassen, N., et al.\ (2023). Lag-Llama: Towards foundation models for probabilistic time series forecasting. arXiv:2310.08278.'),
    'Shannon': ('10.1002/j.1538-7305.1948.tb01338.x', 'Shannon (1948)',
                r'Shannon, C. E. (1948). A mathematical theory of communication. \textit{Bell System Technical Journal}, 27(3), 379--423.'),
    'Shchur': ('https://arxiv.org/abs/2509.26468', 'Shchur et al.\\ (2025)',
               r'Shchur, O., Ansari, A. F., Turkmen, C., Stella, L., Erickson, N., Guerron, P., Bohlke-Schneider, M., \& Wang, Y. (2025). fev-bench: A realistic benchmark for time series forecasting. arXiv:2509.26468.'),
    'Su': ('10.1016/j.neucom.2023.127063', 'Su et al.\\ (2024)',
           r'Su, J., Ahmed, M., Lu, Y., Pan, S., Bo, W., \& Liu, Y. (2024). RoFormer: Enhanced transformer with rotary position embedding. \textit{Neurocomputing}, 568, 127063.'),
    'Touvron': ('https://arxiv.org/abs/2302.13971', 'Touvron et al.\\ (2023)',
                r'Touvron, H., Lavril, T., Izacard, G., Martinet, X., Lachaux, M.-A., Lacroix, T., Rozi\`ere, B., Goyal, N., Hambro, E., Azhar, F., Rodriguez, A., Joulin, A., Grave, E., \& Lample, G. (2023). LLaMA: Open and efficient foundation language models. arXiv:2302.13971.'),
    'Trindade': ('10.24432/C58C86', 'Trindade (2015)',
                 r'Trindade, A. (2015). ElectricityLoadDiagrams20112014 [Data set]. UCI Machine Learning Repository. CC BY 4.0.'),
    'Vaswani': ('https://proceedings.neurips.cc/paper/2017/hash/3f5ee243547dee91fbd053c1c4a845aa-Abstract.html',
                'Vaswani et al.\\ (2017)',
                r'Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, {\L}., \& Polosukhin, I. (2017). Attention is all you need. \textit{Advances in Neural Information Processing Systems}, 30.'),
    'Woo': ('https://proceedings.mlr.press/v235/woo24a.html', 'Woo et al.\\ (2024)',
            r'Woo, G., Liu, C., Kumar, A., Xiong, C., Savarese, S., \& Sahoo, D. (2024). Unified training of universal time series forecasting transformers. \textit{Proceedings of the 41st International Conference on Machine Learning}, PMLR 235, 53140--53164. arXiv:2402.02592.'),
    'Zhang': ('https://arxiv.org/abs/1710.09412', 'Zhang et al.\\ (2018)',
              r'Zhang, H., Cisse, M., Dauphin, Y. N., \& Lopez-Paz, D. (2018). mixup: Beyond empirical risk minimization. \textit{International Conference on Learning Representations}. arXiv:1710.09412.'),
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
