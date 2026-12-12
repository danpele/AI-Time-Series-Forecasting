r"""
ch11_common.py -- shared helpers of the Chapter 11 generators (lecture and seminar), AITS
========================================================================================
Numbers from Quantlets/Ch_11/ch11_numbers.json (generate_all_charts.py) and sem11_results.json (seminar11.py); the
clickable citations of Chapter 11 (DOIs checked against Crossref on 12 December 2026: the title of each record matches;
arXiv, PMLR, Hugging Face, Google Research, Amazon Science, Mistral AI, H2O.ai and Open-Meteo pages answer HTTP 200
with the stated title).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aits_build import ROOT   # noqa: E402

QL = os.path.join(ROOT, 'Quantlets', 'Ch_11')
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def date(s):
    """'2026-11-12' -> 12 November 2026."""
    y, m, d = s[:10].split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'


def load(name='ch11_numbers.json'):
    with open(os.path.join(QL, name)) as f:
        return json.load(f)


D_ = 'https://doi.org/'
HF = 'https://huggingface.co/'
# key: (doi or url, label in the text, bibliography entry)
R = {
    'Aksu': ('https://arxiv.org/abs/2410.10393', 'Aksu et al.\\ (2024)',
             r'Aksu, T., Woo, G., Liu, J., Liu, X., Liu, C., Savarese, S., Xiong, C., \& Sahoo, D. (2024). GIFT-Eval: A benchmark for general time series forecasting model evaluation. arXiv:2410.10393.'),
    'AmazonBlog': ('https://www.amazon.science/blog/introducing-chronos-3-steering-forecasts-with-natural-language',
                   'Amazon Science (2026)',
                   r'Amazon Science (2026, 4 December). Introducing Chronos-3: Steering forecasts with natural language [Blog post]. The Chronos team, Amazon.'),
    'AmazonCard': (HF + 'amazon/chronos-3-base', 'the Chronos-3 model card (2026)',
                   r'Amazon Web Services (2026). Chronos-3 (tiny, mini, small, base, large): model cards and weights [Software]. Hugging Face, amazon/chronos-3-base. Apache 2.0.'),
    'AnsariB': ('https://arxiv.org/abs/2510.15821', 'Ansari et al.\\ (2025)',
                r'Ansari, A. F., Shchur, O., K\"uken, J., Auer, A., Han, B., Mercado, P., Rangapuram, S. S., Shen, H., Stella, L., Zhang, X., et al.\ (2025). Chronos-2: From univariate to universal forecasting. arXiv:2510.15821.'),
    'Auer': ('https://arxiv.org/abs/2505.23719', 'Auer et al.\\ (2025)',
             r'Auer, A., Podest, P., Klotz, D., B\"ock, S., Klambauer, G., \& Hochreiter, S. (2025). TiRex: Zero-shot forecasting across long and short horizons with enhanced in-context learning. arXiv:2505.23719.'),
    'Beck': ('https://arxiv.org/abs/2405.04517', 'Beck et al.\\ (2024)',
             r'Beck, M., P\"oppel, K., Spanring, M., Auer, A., Prudnikova, O., Kopp, M., Klambauer, G., Brandstetter, J., \& Hochreiter, S. (2024). xLSTM: Extended long short-term memory. arXiv:2405.04517.'),
    'Blake': ('https://arxiv.org/abs/2407.17465', 'Blake et al.\\ (2024)',
              r'Blake, C., Eichenberg, C., Dean, J., Balles, L., Prince, L. Y., Deiseroth, B., Cruz-Salinas, A. F., Luschi, C., Weinbach, S., \& Orr, D. (2024). u-$\mu$P: The unit-scaled maximal update parametrization. arXiv:2407.17465.'),
    'Cohen': ('https://arxiv.org/abs/2505.14766', 'Cohen et al.\\ (2025)',
              r'Cohen, B., Khwaja, E., Doubli, Y., Lemaachi, S., Lettieri, C., Masson, C., Miccinilli, H., Ram\'e, E., Ren, Q., Rostamizadeh, A., et al.\ (2025). This time is different: An observability perspective on time series foundation models. arXiv:2505.14766.'),
    'DasB': ('https://arxiv.org/abs/2410.24087', 'Das et al.\\ (2024)',
             r'Das, A., Faw, M., Sen, R., \& Zhou, Y. (2024). In-context fine-tuning for time-series foundation models. arXiv:2410.24087.'),
    'DMar': ('10.1080/07350015.1995.10524599', 'Diebold and Mariano (1995)',
             r'Diebold, F. X., \& Mariano, R. S. (1995). Comparing predictive accuracy. \textit{Journal of Business \& Economic Statistics}, 13(3), 253--263.'),
    'Edwards': ('https://arxiv.org/abs/2405.13867', 'Edwards et al.\\ (2024)',
                r'Edwards, T. D. P., Alvey, J., Alsing, J., Nguyen, N. H., \& Wandelt, B. D. (2024). Scaling-laws for large time-series models. arXiv:2405.13867.'),
    'Fedus': ('https://arxiv.org/abs/2101.03961', 'Fedus et al.\\ (2021)',
              r'Fedus, W., Zoph, B., \& Shazeer, N. (2021). Switch transformers: Scaling to trillion parameter models with simple and efficient sparsity. arXiv:2101.03961.'),
    'GW': ('10.1111/j.1468-0262.2006.00718.x', 'Giacomini and White (2006)',
           r'Giacomini, R., \& White, H. (2006). Tests of conditional predictive ability. \textit{Econometrica}, 74(6), 1545--1578.'),
    'Gneiting': ('10.1198/016214506000001437', 'Gneiting and Raftery (2007)',
                 r'Gneiting, T., \& Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. \textit{Journal of the American Statistical Association}, 102(477), 359--378.'),
    'GoogleBlog': ('https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/',
                   'Google Research (2026)',
                   r'Google Research (2026, 31 August). TimesFM-3: A zero-shot foundation model for multivariate forecasting [Blog post]. Google.'),
    'GoogleCard': (HF + 'google/timesfm-3.0-pytorch', 'the TimesFM 3.0 model card (2026)',
                   r'Google Research (2026). TimesFM 3.0, PyTorch: model card and weights [Software]. Hugging Face, google/timesfm-3.0-pytorch. TimesFM Non-Commercial License v1.0.'),
    'Hersbach': ('10.1002/qj.3803', 'Hersbach et al.\\ (2020)',
                 r'Hersbach, H., Bell, B., Berrisford, P., Hirahara, S., Hor\'anyi, A., Mu\~noz-Sabater, J., et al.\ (2020). The ERA5 global reanalysis. \textit{Quarterly Journal of the Royal Meteorological Society}, 146(730), 1999--2049.'),
    'HLN': ('10.1016/S0169-2070(96)00719-4', 'Harvey, Leybourne and Newbold (1997)',
            r'Harvey, D., Leybourne, S., \& Newbold, P. (1997). Testing the equality of prediction mean squared errors. \textit{International Journal of Forecasting}, 13(2), 281--291.'),
    'HKoehler': ('10.1016/j.ijforecast.2006.03.001', 'Hyndman and Koehler (2006)',
                 r'Hyndman, R. J., \& Koehler, A. B. (2006). Another look at measures of forecast accuracy. \textit{International Journal of Forecasting}, 22(4), 679--688.'),
    'Hoffmann': ('https://arxiv.org/abs/2203.15556', 'Hoffmann et al.\\ (2022)',
                 r'Hoffmann, J., Borgeaud, S., Mensch, A., Buchatskaya, E., Cai, T., Rutherford, E., de Las Casas, D., Hendricks, L. A., Welbl, J., Clark, A., et al.\ (2022). Training compute-optimal large language models. arXiv:2203.15556.'),
    'Hollmann': ('10.1038/s41586-024-08328-6', 'Hollmann et al.\\ (2025)',
                 r'Hollmann, N., M\"uller, S., Purucker, L., Krishnakumar, A., K\"orfer, M., Hoo, S. B., Schirrmeister, R. T., \& Hutter, F. (2025). Accurate predictions on small data with a tabular foundation model. \textit{Nature}, 637, 319--326.'),
    'Hoo': ('https://arxiv.org/abs/2501.02945', 'Hoo et al.\\ (2025)',
            r'Hoo, S. B., M\"uller, S., Salinas, D., \& Hutter, F. (2025). From tables to time: Extending TabPFN-v2 to time series forecasting. arXiv:2501.02945.'),
    'Htwo': (HF + 'h2oai/timeh2o-v1', 'the TimeH2O model cards (2026)',
             r'H2O.ai (2026). TimeH2O-v1 and TimeH2O-v1-tiny: model cards and weights [Software]. Hugging Face, h2oai/timeh2o-v1. H2O Model Non-Commercial Licence v1.0.'),
    'Hu': ('https://arxiv.org/abs/2106.09685', 'Hu et al.\\ (2022)',
           r'Hu, E. J., Shen, Y., Wallis, P., Allen-Zhu, Z., Li, Y., Wang, S., Wang, L., \& Chen, W. (2022). LoRA: Low-rank adaptation of large language models. \textit{International Conference on Learning Representations}. arXiv:2106.09685.'),
    'Kaplan': ('https://arxiv.org/abs/2001.08361', 'Kaplan et al.\\ (2020)',
               r'Kaplan, J., McCandlish, S., Henighan, T., Brown, T. B., Chess, B., Child, R., Gray, S., Radford, A., Wu, J., \& Amodei, D. (2020). Scaling laws for neural language models. arXiv:2001.08361.'),
    'Khwaja': ('https://arxiv.org/abs/2605.20119', 'Khwaja et al.\\ (2026)',
               r'Khwaja, E., Lettieri, C., Woo, G., Belouadah, E., Cenac, M., Jarry, G., Paquin, E., Zhao, X., Zhukov, V., Abou-Amal, O., Liu, C., Talwalkar, A., \& Asker, D. (2026). Toto 2.0: Time series forecasting enters the scaling era. arXiv:2605.20119.'),
    'Lago': ('10.1016/j.apenergy.2021.116983', 'Lago et al.\\ (2021)',
             r'Lago, J., Marcjasz, G., De Schutter, B., \& Weron, R. (2021). Forecasting day-ahead electricity prices: A review of state-of-the-art algorithms, best practices and an open-access benchmark. \textit{Applied Energy}, 293, 116983.'),
    'Lipman': ('https://arxiv.org/abs/2210.02747', 'Lipman et al.\\ (2023)',
               r'Lipman, Y., Chen, R. T. Q., Ben-Hamu, H., Nickel, M., \& Le, M. (2023). Flow matching for generative modeling. \textit{International Conference on Learning Representations}. arXiv:2210.02747.'),
    'LiuM': ('https://arxiv.org/abs/2511.11698', 'Liu et al.\\ (2025b)',
             r'Liu, C., Aksu, T., Liu, J., Liu, X., Yan, H., Pham, Q., Savarese, S., Sahoo, D., Xiong, C., \& Li, J. (2025b). Moirai 2.0: When less is more for time series forecasting. arXiv:2511.11698.'),
    'LiuS': ('https://arxiv.org/abs/2502.00816', 'Liu et al.\\ (2025a)',
             r'Liu, Y., Qin, G., Shi, Z., Chen, Z., Yang, C., Huang, X., Wang, J., \& Long, M. (2025a). Sundial: A family of highly capable time series foundation models. arXiv:2502.00816.'),
    'LiuT': ('https://arxiv.org/abs/2603.04791', 'Liu et al.\\ (2026)',
             r'Liu, Y., Su, X., Wang, S., Zhang, H., Liu, H., Wang, Y., Ye, Z., Xiang, Y., Wang, J., \& Long, M. (2026). Timer-S1: A billion-scale time series foundation model with serial scaling. arXiv:2603.04791.'),
    'Meyer': ('https://arxiv.org/abs/2609.24559', 'Meyer et al.\\ (2026)',
              r'Meyer, L., Sole, C., Xiang, H., Li, N., Franceschino, L., Quera-Bofarull, A., Scholl, M. P., Fainberg, J., \& N\'egiar, G. (2026). $t_0$: A time-series foundation model for forecasting with context. arXiv:2609.24559.'),
    'Mistral': (HF + 'mistralai/Timestral-209M', 'the Timestral model cards (2026)',
                r'Mistral AI (2026). Timestral (5M, 28M, 123M, 209M): model cards and weights [Software]. Hugging Face, mistralai/Timestral-209M. Modified MIT License.'),
    'Mueller': ('https://arxiv.org/abs/2112.10510', 'M\\"uller et al.\\ (2022)',
                r'M\"uller, S., Hollmann, N., Pineda Arango, S., Grabocka, J., \& Hutter, F. (2022). Transformers can do Bayesian inference. \textit{International Conference on Learning Representations}. arXiv:2112.10510.'),
    'OpenMeteo': ('https://open-meteo.com/en/docs/historical-weather-api', 'Open-Meteo (2026)',
                  r'Open-Meteo (2026). Historical weather API: ERA5 reanalysis, hourly 2-metre temperature [Data service]. CC BY 4.0.'),
    'Podest': ('https://arxiv.org/abs/2607.01204', 'Podest et al.\\ (2026)',
               r'Podest, P., Pichler, M., B\"urger, E., Z\'olyomi, L., Voggenberger, B., Berghammer, W., Klotz, D., B\"ock, S., Klambauer, G., \& Hochreiter, S. (2026). TiRex-2: Generalizing TiRex to multivariate data and streaming. arXiv:2607.01204.'),
    'Qiao': ('https://arxiv.org/abs/2602.12147', 'Qiao et al.\\ (2026)',
             r'Qiao, Z., Pan, S., Wang, A., Zhukova, V., Liu, Y., Jiang, X., Wen, Q., Long, M., Jin, M., \& Liu, C. (2026). It\'s TIME: Towards the next generation of time series forecasting benchmarks. arXiv:2602.12147.'),
    'Qu': ('https://proceedings.mlr.press/v306/qu26a.html', 'Qu et al.\\ (2026)',
           r'Qu, J., Holzm\"uller, D., Varoquaux, G., \& Le Morvan, M. (2026). TabICLv2: A better, faster, scalable, and open tabular foundation model. \textit{Proceedings of the 43rd International Conference on Machine Learning}, PMLR 306. arXiv:2602.11139.'),
    'Shazeer': ('https://arxiv.org/abs/1701.06538', 'Shazeer et al.\\ (2017)',
                r'Shazeer, N., Mirhoseini, A., Maziarz, K., Davis, A., Le, Q., Hinton, G., \& Dean, J. (2017). Outrageously large neural networks: The sparsely-gated mixture-of-experts layer. \textit{International Conference on Learning Representations}. arXiv:1701.06538.'),
    'Shchur': ('https://arxiv.org/abs/2509.26468', 'Shchur et al.\\ (2025)',
               r'Shchur, O., Ansari, A. F., Turkmen, C., Stella, L., Erickson, N., Guerron, P., Bohlke-Schneider, M., \& Wang, Y. (2025). fev-bench: A realistic benchmark for time series forecasting. arXiv:2509.26468.'),
    'Shi': ('https://arxiv.org/abs/2409.16040', 'Shi et al.\\ (2025)',
            r'Shi, X., Wang, S., Nie, Y., Li, D., Ye, Z., Wen, Q., \& Jin, M. (2025). Time-MoE: Billion-scale time series foundation models with mixture of experts. \textit{International Conference on Learning Representations}. arXiv:2409.16040.'),
    'TFC': (HF + 'theforecastingcompany/t0-gamma', 'the t0-gamma model card (2026)',
            r'The Forecasting Company (2026). t0-gamma: model card and weights [Software]. Hugging Face, theforecastingcompany/t0-gamma. Apache 2.0.'),
    'Tibshirani': ('10.1111/j.2517-6161.1996.tb02080.x', 'Tibshirani (1996)',
                   r'Tibshirani, R. (1996). Regression shrinkage and selection via the lasso. \textit{Journal of the Royal Statistical Society: Series B}, 58(1), 267--288.'),
    'TSFMai': ('https://tsfm.ai/models', 'the TSFM.ai catalogue (2026)',
               r'TSFM.ai (2026). Time series foundation models: catalogue of models, licences and benchmarks [Website].'),
    'Uniejewski': ('10.3390/en9080621', 'Uniejewski et al.\\ (2016)',
                   r'Uniejewski, B., Nowotarski, J., \& Weron, R. (2016). Automated variable selection and shrinkage for day-ahead electricity price forecasting. \textit{Energies}, 9(8), 621.'),
    'Vaswani': ('https://proceedings.neurips.cc/paper/2017/hash/3f5ee243547dee91fbd053c1c4a845aa-Abstract.html',
                'Vaswani et al.\\ (2017)',
                r'Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, {\L}., \& Polosukhin, I. (2017). Attention is all you need. \textit{Advances in Neural Information Processing Systems}, 30.'),
    'Weron': ('10.1016/j.ijforecast.2014.08.008', 'Weron (2014)',
              r'Weron, R. (2014). Electricity price forecasting: A review of the state-of-the-art with a look into the future. \textit{International Journal of Forecasting}, 30(4), 1030--1081.'),
    'Yao': ('https://arxiv.org/abs/2410.12360', 'Yao et al.\\ (2024)',
            r'Yao, Q., Yang, C.-H. H., Jiang, R., Liang, Y., Jin, M., \& Pan, S. (2024). Towards neural scaling laws for time series foundation models. arXiv:2410.12360.'),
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
