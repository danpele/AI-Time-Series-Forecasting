r"""
ch13_common.py -- shared helpers of the Chapter 13 generators (lecture and seminar), AITS
========================================================================================
Numbers from Quantlets/Ch_13/leaderboards_numbers.json (leaderboards.py), ch13_numbers.json (ch13_compare.py),
reproduce_numbers.json (reproduce.py) and sem13_results.json (seminar13.py); the clickable citations of Chapter 13
(DOIs checked against Crossref on 12 December 2026: the title of each record matches; arXiv abstract pages, vendor
blogs, model cards and the other official pages answer HTTP 200 with the stated title and date).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aits_build import ROOT   # noqa: E402

QL = os.path.join(ROOT, 'Quantlets', 'Ch_13')
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def date(s):
    y, m, d = s[:10].split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'


def load(name):
    p = os.path.join(QL, name)
    if not os.path.exists(p):
        return {}
    with open(p) as f:
        return json.load(f)


def load_other(ch, name):
    p = os.path.join(ROOT, 'Quantlets', f'Ch_{ch:02d}', name)
    if not os.path.exists(p):
        return {}
    with open(p) as f:
        return json.load(f)


D_ = 'https://doi.org/'
HF = 'https://huggingface.co/'
AX = 'https://arxiv.org/abs/'
# key: (doi or url, label in the text, bibliography entry)
R = {
    'Adler': (AX + '2510.16060', 'Adler et al.\\ (2025)',
              r'Adler, C., Chang, Y., Draxler, F., Abdi, S., \& Smyth, P. (2025). Beyond accuracy: Are time series foundation models well-calibrated? \textit{International Conference on Learning Representations} 2026. arXiv:2510.16060.'),
    'Aksu': (AX + '2410.10393', 'Aksu et al.\\ (2024)',
             r'Aksu, T., Woo, G., Liu, J., Liu, X., Liu, C., Savarese, S., Xiong, C., \& Sahoo, D. (2024). GIFT-Eval: A benchmark for general time series forecasting model evaluation. arXiv:2410.10393.'),
    'AmazonBlog': ('https://www.amazon.science/blog/introducing-chronos-3-steering-forecasts-with-natural-language',
                   'Amazon Science (2026)',
                   r'Amazon Science (2026, 4 December). Introducing Chronos-3: Steering forecasts with natural language [Blog post]. The Chronos team, Amazon.'),
    'AmazonCard': (HF + 'amazon/chronos-3-base', 'the Chronos-3 model card (2026)',
                   r'Amazon Web Services (2026). Chronos-3 (tiny, mini, small, base, large): model cards and weights [Software]. Hugging Face, amazon/chronos-3-base. Apache 2.0.'),
    'AnsariB': (AX + '2510.15821', 'Ansari et al.\\ (2025)',
                r'Ansari, A. F., Shchur, O., K\"uken, J., Auer, A., Han, B., Mercado, P., Rangapuram, S. S., Shen, H., Stella, L., Zhang, X., et al.\ (2025). Chronos-2: From univariate to universal forecasting. arXiv:2510.15821.'),
    'BH': ('10.1111/j.2517-6161.1995.tb02031.x', 'Benjamini and Hochberg (1995)',
           r'Benjamini, Y., \& Hochberg, Y. (1995). Controlling the false discovery rate: A practical and powerful approach to multiple testing. \textit{Journal of the Royal Statistical Society: Series B}, 57(1), 289--300.'),
    'Bergmeir': ('https://cbergmeir.com/papers/Bergmeir2024LLMs.pdf', 'Bergmeir (2024)',
                 r'Bergmeir, C. (2024). LLMs and foundational models: Not (yet) as good as hoped. \textit{Foresight: The International Journal of Applied Forecasting}, 73, 33--38.'),
    'Brigato': (AX + '2502.14045', 'Brigato et al.\\ (2025)',
                r'Brigato, L., Morand, R., Str\o mmen, K., Panagiotou, M., Schmidt, M., \& Mougiakakou, S. (2025). There are no champions in supervised long-term time series forecasting. \textit{Transactions on Machine Learning Research}. arXiv:2502.14045.'),
    'Cohen': (AX + '2505.14766', 'Cohen et al.\\ (2025)',
              r'Cohen, B., Khwaja, E., Doubli, Y., Lemaachi, S., Lettieri, C., Masson, C., Miccinilli, H., Ram\'e, E., Ren, Q., Rostamizadeh, A., et al.\ (2025). This time is different: An observability perspective on time series foundation models. arXiv:2505.14766.'),
    'Decker': (AX + '2611.03592', 'Decker and Tresp (2026)',
               r'Decker, T., \& Tresp, V. (2026). Evaluating uncertainty calibration in probabilistic time series foundation models. arXiv:2611.03592.'),
    'Dawid': ('10.2307/2981683', 'Dawid (1984)',
              r'Dawid, A. P. (1984). Present position and potential developments: Some personal views. Statistical theory: The prequential approach. \textit{Journal of the Royal Statistical Society: Series A}, 147(2), 278--292.'),
    'Demsar': ('https://jmlr.org/papers/v7/demsar06a.html', 'Dem\\v{s}ar (2006)',
               r'Dem\v{s}ar, J. (2006). Statistical comparisons of classifiers over multiple data sets. \textit{Journal of Machine Learning Research}, 7, 1--30.'),
    'DMar': ('10.1080/07350015.1995.10524599', 'Diebold and Mariano (1995)',
             r'Diebold, F. X., \& Mariano, R. S. (1995). Comparing predictive accuracy. \textit{Journal of Business \& Economic Statistics}, 13(3), 253--263.'),
    'Diebold': ('10.1080/07350015.2014.983236', 'Diebold (2015)',
                r'Diebold, F. X. (2015). Comparing predictive accuracy, twenty years later: A personal perspective on the use and abuse of Diebold--Mariano tests. \textit{Journal of Business \& Economic Statistics}, 33(1), 1--9.'),
    'Efron': ('10.1214/aos/1176344552', 'Efron (1979)',
              r'Efron, B. (1979). Bootstrap methods: Another look at the jackknife. \textit{The Annals of Statistics}, 7(1), 1--26.'),
    'Fleming': ('10.1145/5666.5673', 'Fleming and Wallace (1986)',
                r'Fleming, P. J., \& Wallace, J. J. (1986). How not to lie with statistics: The correct way to summarize benchmark results. \textit{Communications of the ACM}, 29(3), 218--221.'),
    'Garza': (AX + '2603.08707', 'Garza et al.\\ (2026)',
              r'Garza, A., Rosillo, R., Mendoza-Smith, R., Salinas, D., Williams, A. R., Ashok, A., Goswami, M., \& Ju\'arez, J. M. (2026). Impermanent: A live benchmark for temporal generalization in time series forecasting. arXiv:2603.08707.'),
    'GBR': ('10.1111/j.1467-9868.2007.00587.x', 'Gneiting et al.\\ (2007)',
            r'Gneiting, T., Balabdaoui, F., \& Raftery, A. E. (2007). Probabilistic forecasts, calibration and sharpness. \textit{Journal of the Royal Statistical Society: Series B}, 69(2), 243--268.'),
    'Gneiting': ('10.1198/016214506000001437', 'Gneiting and Raftery (2007)',
                 r'Gneiting, T., \& Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. \textit{Journal of the American Statistical Association}, 102(477), 359--378.'),
    'Godahewa': ('https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/eddea82ad2755b24c4e168c5fc2ebd40-Abstract-round2.html',
                 'Godahewa et al.\\ (2021)',
                 r'Godahewa, R. W., Bergmeir, C., Webb, G. I., Hyndman, R. J., \& Montero-Manso, P. (2021). Monash time series forecasting archive. \textit{Proceedings of the Neural Information Processing Systems Track on Datasets and Benchmarks}, 1.'),
    'GoogleBlog': ('https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/',
                   'Google Research (2026)',
                   r'Google Research (2026, 31 August). TimesFM-3: A zero-shot foundation model for multivariate forecasting [Blog post]. A.\ Jain and R.\ Sen, Google.'),
    'GoogleCard': (HF + 'google/timesfm-3.0-pytorch', 'the TimesFM 3.0 model card (2026)',
                   r'Google Research (2026). TimesFM 3.0: model card and weights [Software]. Hugging Face, google/timesfm-3.0-pytorch.'),
    'Hansen': ('10.1198/073500105000000063', 'Hansen (2005)',
               r'Hansen, P. R. (2005). A test for superior predictive ability. \textit{Journal of Business \& Economic Statistics}, 23(4), 365--380.'),
    'HLN': ('10.1016/S0169-2070(96)00719-4', 'Harvey, Leybourne and Newbold (1997)',
            r'Harvey, D., Leybourne, S., \& Newbold, P. (1997). Testing the equality of prediction mean squared errors. \textit{International Journal of Forecasting}, 13(2), 281--291.'),
    'HLNas': ('10.3982/ECTA5771', 'Hansen, Lunde and Nason (2011)',
              r'Hansen, P. R., Lunde, A., \& Nason, J. M. (2011). The model confidence set. \textit{Econometrica}, 79(2), 453--497.'),
    'Hewamalage': ('10.1007/s10618-022-00894-5', 'Hewamalage et al.\\ (2023)',
                   r'Hewamalage, H., Ackermann, K., \& Bergmeir, C. (2023). Forecast evaluation for data scientists: Common pitfalls and best practices. \textit{Data Mining and Knowledge Discovery}, 37(2), 788--832.'),
    'HKoehler': ('10.1016/j.ijforecast.2006.03.001', 'Hyndman and Koehler (2006)',
                 r'Hyndman, R. J., \& Koehler, A. B. (2006). Another look at measures of forecast accuracy. \textit{International Journal of Forecasting}, 22(4), 679--688.'),
    'Holm': ('https://www.jstor.org/stable/4615733', 'Holm (1979)',
             r'Holm, S. (1979). A simple sequentially rejective multiple test procedure. \textit{Scandinavian Journal of Statistics}, 6(2), 65--70.'),
    'Hyndman': ('https://robjhyndman.com/hyndsight/foundation_models.html', 'Hyndman (2026)',
                r'Hyndman, R. J. (2026, 25 August). Evaluating time series foundation model claims [Blog post]. Hyndsight.'),
    'KN': ('10.1016/j.patter.2023.100804', 'Kapoor and Narayanan (2023)',
           r'Kapoor, S., \& Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. \textit{Patterns}, 4(9), 100804.'),
    'Kendall': ('10.1093/biomet/30.1-2.81', 'Kendall (1938)',
                r'Kendall, M. G. (1938). A new measure of rank correlation. \textit{Biometrika}, 30(1--2), 81--93.'),
    'KendallB': ('10.1093/biomet/33.3.239', 'Kendall (1945)',
                 r'Kendall, M. G. (1945). The treatment of ties in ranking problems. \textit{Biometrika}, 33(3), 239--251.'),
    'LiAudit': (AX + '2605.26161', 'Li et al.\\ (2026)',
                r'Li, Y., Xie, Z., Shen, Y., Li, X., Chen, Y., Zhang, Z., Fu, Y., Sun, L., Ren, K., \& Liu, Y. (2026). TSFMAudit: Data contamination auditing in forecasting time series foundation models. arXiv:2605.26161.'),
    'MeyerL': (AX + '2609.24559', 'Meyer, L.\\ et al.\\ (2026)',
               r'Meyer, L., Sole, C., Xiang, H., Li, N., Franceschino, L., Quera-Bofarull, A., Scholl, M. P., Fainberg, J., \& N\'egiar, G. (2026). $t_0$: A time-series foundation model for forecasting with context. arXiv:2609.24559.'),
    'MeyerM': (AX + '2510.13654', 'Meyer et al.\\ (2025)',
               r'Meyer, M., Kaltenpoth, S., Zalipski, K., \& M\"uller, O. (2025). Rethinking evaluation in the era of time series foundation models: (Un)known information leakage challenges. arXiv:2510.13654.'),
    'Mistral': ('https://mistral.ai/news/timestral/', 'Mistral AI (2026)',
                r'Mistral AI (2026, 15 October). Introducing Timestral [Announcement]. Mistral AI.'),
    'MistralCard': (HF + 'mistralai/Timestral-209M', 'the Timestral model card (2026)',
                    r'Mistral AI (2026). Timestral (5M, 28M, 123M, 209M): model cards and weights [Software]. Hugging Face, mistralai/Timestral-209M.'),
    'Qiao': (AX + '2602.12147', 'Qiao et al.\\ (2026)',
             r'Qiao, Z., Pan, S., Wang, A., Zhukova, V., Liu, Y., Jiang, X., Wen, Q., Long, M., Jin, M., \& Liu, C. (2026). It\'s TIME: Towards the next generation of time series forecasting benchmarks. \textit{International Conference on Machine Learning} 2026. arXiv:2602.12147.'),
    'Qwen': (AX + '2505.09388', 'Yang et al.\\ (2025)',
             r'Yang, A., Li, A., Yang, B., Zhang, B., Hui, B., Zheng, B., Yu, B., Gao, C., Huang, C., Lv, C., et al.\ (2025). Qwen3 technical report. arXiv:2505.09388.'),
    'Roque': (AX + '2412.14435', 'Roque et al.\\ (2025)',
              r'Roque, L., Soares, C., Cerqueira, V., \& Torgo, L. (2025). Cherry-picking in time series forecasting: How to select datasets to make your model shine. \textit{Proceedings of the AAAI Conference on Artificial Intelligence}, 39. arXiv:2412.14435.'),
    'Shchur': (AX + '2509.26468', 'Shchur et al.\\ (2025)',
               r'Shchur, O., Ansari, A. F., Turkmen, C., Stella, L., Erickson, N., Guerron, P., Bohlke-Schneider, M., \& Wang, Y. (2025). fev-bench: A realistic benchmark for time series forecasting. arXiv:2509.26468.'),
    'TFC': ('https://www.theforecastingcompany.com/blog/t0-gamma/', 'The Forecasting Company (2026)',
            r'The Forecasting Company (2026, 13 October). Introducing t0-gamma [Blog post]. The Forecasting Company.'),
    'TFCCard': (HF + 'theforecastingcompany/t0-gamma', 'the t0-gamma model card (2026)',
                r'The Forecasting Company (2026). t0-gamma: model card and weights [Software]. Hugging Face, theforecastingcompany/t0-gamma. Apache 2.0.'),
    'Wen': (AX + '2608.17299', 'Wen et al.\\ (2026)',
            r'Wen, H., Zhou, Z., Liu, Q., Zhong, S., \& Liang, Y. (2026). LiveHouse-TS: An open-world living benchmark for time series foundation models. arXiv:2608.17299.'),
    'White': ('10.1111/1468-0262.00152', 'White (2000)',
              r'White, H. (2000). A reality check for data snooping. \textit{Econometrica}, 68(5), 1097--1126.'),
    'Williams': ('https://proceedings.mlr.press/v267/williams25a.html', 'Williams et al.\\ (2025)',
                 r'Williams, A. R., Ashok, A., Marcotte, \'E., Zantedeschi, V., Subramanian, J., Riachi, R., Requeima, J., Lacoste, A., Rish, I., Chapados, N., \& Drouin, A. (2025). Context is key: A benchmark for forecasting with essential textual information. \textit{Proceedings of the 42nd International Conference on Machine Learning}, PMLR 267, 66887--66944.'),
    'XieARF': (AX + '2604.21199', 'Xie et al.\\ (2026)',
               r'Xie, S., Cohen, B., Goswami, M., Shen, J., Khwaja, E., Liu, C., Asker, D., Abou-Amal, O., \& Talwalkar, A. (2026). ARFBench: Benchmarking time series question answering ability for software incident response. arXiv:2604.21199.'),
    'XueQ': (AX + '2603.26017', 'Xue et al.\\ (2026)',
             r'Xue, S., Zhu, Z., Zhang, W., Cai, R., Wang, R., Mu, Y., Zhou, F., Li, J., Di, P., \& Yu, H. (2026). QuitoBench: A high-quality open time series forecasting benchmark. arXiv:2603.26017.'),
}

C = 'https://commons.wikimedia.org/wiki/File:'
PH = {   # file, Commons page, credit (licences checked with the Wikimedia Commons API; photos/CREDITS.md)
    'efron': ('ch13_efron.jpg', C + 'Bradley_Efron_National_Medal_of_Science_2007_(cropped).jpg',
              'Photo: Ryan K.\\ Morris, NSTMF (2007); public domain; Wikimedia Commons'),
    'google': ('ch13_google.jpg', C + 'Google_Campus,_Mountain_View,_CA.jpg',
               'Photo: Bearontheroof (2013); CC BY 3.0; Wikimedia Commons'),
    'monash': ('ch2_monash.jpg', C + 'Clayton_-_Monash_University.jpg',
               'Photo: Donaldytong (2008); public domain; Wikimedia Commons'),
    'amazon': ('ch10_amazon.jpg', C + 'Amazon_Spheres_from_6th_Avenue,_April_2020.jpg',
               'Photo: SounderBruce (2020); CC BY-SA 4.0; Wikimedia Commons'),
    'salesforce': ('ch10_salesforce.jpg', C + 'View_of_Salesforce_Tower_(San_Francisco)_July_2022.jpg',
                   'Photo: Beno\\^it Prieur (2022); CC0; Wikimedia Commons'),
}


def url(v):
    return v if v.startswith('http') else D_ + v


def refs():
    return ''.join(f'\\newcommand{{\\ref{k}}}{{\\href{{{url(v[0])}}}{{{v[1]}}}}}\n' for k, v in R.items())


def bib(keys=None):
    out = []
    for k, (u, _, e) in R.items():
        if keys is not None and k not in keys:
            continue
        out.append(e + f' \\href{{{url(u)}}}{{{"doi:" + u.replace("_", chr(92) + "_") if not u.startswith("http") else "link"}}}')
    return sorted(out, key=lambda s: s.replace('\\', '').lower())
