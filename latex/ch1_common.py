r"""
ch1_common.py -- shared helpers of the Chapter 1 generators (lecture now, seminar later), AITS
===============================================================================================
Numbers from Quantlets/Ch_01/ch1_numbers.json (generate_all_charts.py); the clickable citations of Chapter 1 (DOIs
checked against Crossref on 14 November 2026: the title of each record matches; book and data pages answer HTTP 200).
"""
import re

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aits_build import ROOT   # noqa: E402

QL = os.path.join(ROOT, 'Quantlets', 'Ch_01')
QLURL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_01'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def date(s):
    """'2026-11-12' -> 12 November 2026."""
    y, m, d = s[:10].split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'


def month(s):
    """'2026-09' -> September 2026."""
    return f'{MONTHS[int(s[5:7]) - 1]} {s[:4]}'


def load():
    with open(os.path.join(QL, 'ch1_numbers.json')) as f:
        return json.load(f)


D_ = 'https://doi.org/'
# key: (doi or url, label in the text, bibliography entry)
R = {
    'BoxA': ('10.1016/B978-0-12-438150-6.50018-2', 'Box (1979)',
             r'Box, G. E. P. (1979). Robustness in the strategy of scientific model building. In R. L. Launer \& G. N. Wilkinson (Eds.), \textit{Robustness in Statistics} (pp. 201--236). Academic Press.'),
    'BoxB': ('10.1080/01621459.1976.10480949', 'Box (1976)',
             r'Box, G. E. P. (1976). Science and statistics. \textit{Journal of the American Statistical Association}, 71(356), 791--799.'),
    'CFN': ('10.3402/tellusa.v2i4.8607', 'Charney, Fjørtoft and von Neumann (1950)',
            r'Charney, J. G., Fjørtoft, R., \& von Neumann, J. (1950). Numerical integration of the barotropic vorticity equation. \textit{Tellus}, 2(4), 237--254.'),
    'Rich': ('10.1017/CBO9780511618291', 'Richardson (1922)',
             r'Richardson, L. F. (1922). \textit{Weather Prediction by Numerical Process}. Cambridge University Press.'),
    'BTBAS': ('10.1016/j.eswa.2012.01.039', 'Ben Taieb et al.\\ (2012)',
              r'Ben Taieb, S., Bontempi, G., Atiya, A. F., \& Sorjamaa, A. (2012). A review and comparison of strategies for multi-step ahead time series forecasting based on the NN5 forecasting competition. \textit{Expert Systems with Applications}, 39(8), 7067--7083.'),
    'BB': ('10.1016/j.ins.2011.12.028', 'Bergmeir and Benítez (2012)',
           r'Bergmeir, C., \& Benítez, J. M. (2012). On the use of cross-validation for time series predictor evaluation. \textit{Information Sciences}, 191, 192--213.'),
    'BCB': ('10.1016/j.csda.2014.02.001', 'Bergmeir et al.\\ (2014)',
            r'Bergmeir, C., Costantini, M., \& Benítez, J. M. (2014). On the usefulness of cross-validation for directional forecast evaluation. \textit{Computational Statistics \& Data Analysis}, 76, 132--143.'),
    'BHK': ('10.1016/j.csda.2017.11.003', 'Bergmeir, Hyndman and Koo (2018)',
            r'Bergmeir, C., Hyndman, R. J., \& Koo, B. (2018). A note on the validity of cross-validation for evaluating autoregressive time series prediction. \textit{Computational Statistics \& Data Analysis}, 120, 70--83.'),
    'BCN': ('10.1093/biomet/81.2.351', 'Burman et al.\\ (1994)',
            r'Burman, P., Chow, E., \& Nolan, D. (1994). A cross-validatory method for dependent data. \textit{Biometrika}, 81(2), 351--358.'),
    'CTM': ('10.1007/s10994-020-05910-7', 'Cerqueira et al.\\ (2020)',
            r'Cerqueira, V., Torgo, L., \& Mozetič, I. (2020). Evaluating time series forecasting models: An empirical study on performance estimation methods. \textit{Machine Learning}, 109(11), 1997--2028.'),
    'Chev': ('10.1111/j.1467-6419.2007.00518.x', 'Chevillon (2007)',
             r'Chevillon, G. (2007). Direct multi-step estimation and forecasting. \textit{Journal of Economic Surveys}, 21(4), 746--785.'),
    'CS': ('10.1016/S0304-4076(01)00072-0', 'Croushore and Stark (2001)',
           r'Croushore, D., \& Stark, T. (2001). A real-time data set for macroeconomists. \textit{Journal of Econometrics}, 105(1), 111--130.'),
    'DF': ('10.1016/j.ijforecast.2012.09.002', 'Davydenko and Fildes (2013)',
           r'Davydenko, A., \& Fildes, R. (2013). Measuring forecasting accuracy: The case of judgmental adjustments to SKU-level demand forecasts. \textit{International Journal of Forecasting}, 29(3), 510--522.'),
    'Gn': ('10.1198/jasa.2011.r10138', 'Gneiting (2011)',
           r'Gneiting, T. (2011). Making and evaluating point forecasts. \textit{Journal of the American Statistical Association}, 106(494), 746--762.'),
    'GL': ('10.1016/S0169-2070(99)00007-2', 'Goodwin and Lawton (1999)',
           r'Goodwin, P., \& Lawton, R. (1999). On the asymmetry of the symmetric MAPE. \textit{International Journal of Forecasting}, 15(4), 405--408.'),
    'Ham': ('https://github.com/KlitiHamataj/tsfm-belgian-load-forecast', 'Hamataj (2026)',
            r'Hamataj, K. (2026). \textit{TSFM Belgian load benchmark}. Code and results, github.com/KlitiHamataj/tsfm-belgian-load-forecast.'),
    'HAB': ('10.1007/s10618-022-00894-5', 'Hewamalage, Ackermann and Bergmeir (2023)',
            r'Hewamalage, H., Ackermann, K., \& Bergmeir, C. (2023). Forecast evaluation for data scientists: Common pitfalls and best practices. \textit{Data Mining and Knowledge Discovery}, 37(2), 788--832.'),
    'FPP': ('https://otexts.com/fpp3/', 'Hyndman and Athanasopoulos (2021)',
            r'Hyndman, R. J., \& Athanasopoulos, G. (2021). \textit{Forecasting: Principles and Practice} (3rd ed.). OTexts, Melbourne. Online at otexts.com/fpp3.'),
    'HK': ('10.1016/j.ijforecast.2006.03.001', 'Hyndman and Koehler (2006)',
           r'Hyndman, R. J., \& Koehler, A. B. (2006). Another look at measures of forecast accuracy. \textit{International Journal of Forecasting}, 22(4), 679--688.'),
    'KN': ('10.1016/j.patter.2023.100804', 'Kapoor and Narayanan (2023)',
           r'Kapoor, S., \& Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. \textit{Patterns}, 4(9), 100804.'),
    'KRPS': ('10.1145/2382577.2382579', 'Kaufman et al.\\ (2012)',
             r'Kaufman, S., Rosset, S., Perlich, C., \& Stitelman, O. (2012). Leakage in data mining: Formulation, detection, and avoidance. \textit{ACM Transactions on Knowledge Discovery from Data}, 6(4), 1--21.'),
    'LdP': ('https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086', 'López de Prado (2018)',
            r'López de Prado, M. (2018). \textit{Advances in Financial Machine Learning}. Wiley, Hoboken (Chapter 7: cross-validation in finance).'),
    'MSAa': ('10.1371/journal.pone.0194889', 'Makridakis, Spiliotis and Assimakopoulos (2018)',
             r'Makridakis, S., Spiliotis, E., \& Assimakopoulos, V. (2018). Statistical and machine learning forecasting methods: Concerns and ways forward. \textit{PLOS ONE}, 13(3), e0194889.'),
    'MH': ('10.1016/S0169-2070(00)00057-1', 'Makridakis and Hibon (2000)',
           r'Makridakis, S., \& Hibon, M. (2000). The M3-Competition: results, conclusions and implications. \textit{International Journal of Forecasting}, 16(4), 451--476.'),
    'MSAb': ('10.1016/j.ijforecast.2019.04.014', 'Makridakis et al.\\ (2020)',
             r'Makridakis, S., Spiliotis, E., \& Assimakopoulos, V. (2020). The M4 Competition: 100,000 time series and 61 forecasting methods. \textit{International Journal of Forecasting}, 36(1), 54--74.'),
    'MSAc': ('10.1016/j.ijforecast.2021.11.013', 'Makridakis et al.\\ (2022)',
             r'Makridakis, S., Spiliotis, E., \& Assimakopoulos, V. (2022). M5 accuracy competition: Results, findings, and conclusions. \textit{International Journal of Forecasting}, 38(4), 1346--1364.'),
    'MSW': ('10.1016/j.jeconom.2005.07.020', 'Marcellino, Stock and Watson (2006)',
            r'Marcellino, M., Stock, J. H., \& Watson, M. W. (2006). A comparison of direct and iterated multistep AR methods for forecasting macroeconomic time series. \textit{Journal of Econometrics}, 135(1--2), 499--526.'),
    'MN': ('10.1080/07350015.2015.1086655', 'McCracken and Ng (2016)',
           r'McCracken, M. W., \& Ng, S. (2016). FRED-MD: A monthly database for macroeconomic research. \textit{Journal of Business \& Economic Statistics}, 34(4), 574--589.'),
    'MMH': ('10.1016/j.ijforecast.2021.03.004', 'Montero-Manso and Hyndman (2021)',
            r'Montero-Manso, P., \& Hyndman, R. J. (2021). Principles and algorithms for forecasting groups of time series: Locality and globality. \textit{International Journal of Forecasting}, 37(4), 1632--1653.'),
    'Petro': ('10.1016/j.ijforecast.2021.11.001', 'Petropoulos et al.\\ (2022)',
              r'Petropoulos, F., Apiletti, D., Assimakopoulos, V., et al.\ (2022). Forecasting: Theory and practice. \textit{International Journal of Forecasting}, 38(3), 705--871.'),
    'Rac': ('10.1016/S0304-4076(00)00030-0', 'Racine (2000)',
            r'Racine, J. (2000). Consistent cross-validatory model-selection for dependent data: hv-block cross-validation. \textit{Journal of Econometrics}, 99(1), 39--61.'),
    'SW': ('10.1198/073500102317351921', 'Stock and Watson (2002)',
           r'Stock, J. H., \& Watson, M. W. (2002). Macroeconomic forecasting using diffusion indexes. \textit{Journal of Business \& Economic Statistics}, 20(2), 147--162.'),
    'Tash': ('10.1016/S0169-2070(00)00065-0', 'Tashman (2000)',
             r'Tashman, L. J. (2000). Out-of-sample tests of forecasting accuracy: An analysis and review. \textit{International Journal of Forecasting}, 16(4), 437--450.'),
    'ChrTwo': ('https://arxiv.org/abs/2510.15821', 'Ansari et al.\\ (2025)',
               r'Ansari, A. F., Shchur, O., K\"uken, J., Auer, A., Han, B., Mercado, P., Rangapuram, S. S., Shen, H., et al. (2025). Chronos-2: From univariate to universal forecasting. arXiv:2510.15821.'),
    'ChrSrc': ('https://github.com/amazon-science/chronos-forecasting', 'Amazon (2026)',
               r'Amazon Science (2026). chronos-forecasting: Chronos-2 and Chronos-3 pipelines (source code, Apache-2.0). GitHub repository.'),
    'LMDW': ('10.1016/j.apenergy.2021.116983', 'Lago et al.\\ (2021)',
             r'Lago, J., Marcjasz, G., De Schutter, B., \& Weron, R. (2021). Forecasting day-ahead electricity prices: A review of state-of-the-art algorithms, best practices and an open-access benchmark. \textit{Applied Energy}, 293, 116983.'),
    'GIFT': ('https://arxiv.org/abs/2410.10393', 'Aksu et al.\\ (2024)',
             r'Aksu, T., Woo, G., Liu, J., Liu, X., Liu, C., Savarese, S., Xiong, C., \& Sahoo, D. (2024). GIFT-Eval: A benchmark for general time series forecasting model evaluation. arXiv:2410.10393.'),
}


def url(v):
    return v if v.startswith('http') else D_ + v


REFS = ''.join(f'\\newcommand{{\\ref{k}}}{{\\href{{{url(v[0])}}}{{{v[1]}}}}}\n' for k, v in R.items())


def bib(source=None):
    """Bibliography entries (clickable), alphabetical by entry text; with `source` (the generator's text) only the
    entries cited there as \\ref<key>."""
    out = []
    for k, (u, _, e) in R.items():
        if source is not None and not re.search(r'\\+ref' + k + r'(?![A-Za-z])', source):
            continue
        out.append(e + f' \\href{{{url(u)}}}{{{"doi:" + u if not u.startswith("http") else "link"}}}')
    return sorted(out, key=lambda s: s.replace('\\', '').lower())
