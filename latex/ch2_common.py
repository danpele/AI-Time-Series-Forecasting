r"""
ch2_common.py -- shared helpers of the Chapter 2 generators (lecture and seminar), AITS
=======================================================================================
Numbers from Quantlets/Ch_02/ch2_numbers.json (generate_all_charts.py); the clickable citations of Chapter 2 (DOIs
checked against Crossref on 15 November 2026: the title of each record matches; arXiv, GitHub and book pages answer
HTTP 200).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aits_build import ROOT   # noqa: E402

QL = os.path.join(ROOT, 'Quantlets', 'Ch_02')
QLURL = 'https://github.com/danpele/AI-Time-Series-Forecasting/tree/main/Quantlets/Ch_02'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def date(s):
    """'2026-11-12' -> 12 November 2026."""
    y, m, d = s[:10].split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'


def load():
    with open(os.path.join(QL, 'ch2_numbers.json')) as f:
        return json.load(f)


D_ = 'https://doi.org/'
# key: (doi or url, label in the text, bibliography entry)
R = {
    'AIC': ('10.1109/TAC.1974.1100705', 'Akaike (1974)',
            r'Akaike, H. (1974). A new look at the statistical model identification. \textit{IEEE Transactions on Automatic Control}, 19(6), 716--723.'),
    'AN': ('10.1016/S0169-2070(00)00066-2', 'Assimakopoulos and Nikolopoulos (2000)',
           r'Assimakopoulos, V., \& Nikolopoulos, K. (2000). The theta model: A decomposition approach to forecasting. \textit{International Journal of Forecasting}, 16(4), 521--530.'),
    'AHSW': ('10.1016/j.ijforecast.2010.04.009', 'Athanasopoulos et al.\\ (2011)',
             r'Athanasopoulos, G., Hyndman, R. J., Song, H., \& Wu, D. C. (2011). The tourism forecasting competition. \textit{International Journal of Forecasting}, 27(3), 822--844.'),
    'BG': ('10.1057/jors.1969.103', 'Bates and Granger (1969)',
           r'Bates, J. M., \& Granger, C. W. J. (1969). The combination of forecasts. \textit{Operational Research Quarterly}, 20(4), 451--468.'),
    'BM': ('10.1016/j.ijforecast.2020.07.007', 'Bojer and Meldgaard (2021)',
           r'Bojer, C. S., \& Meldgaard, J. P. (2021). Kaggle forecasting competitions: An overlooked learning opportunity. \textit{International Journal of Forecasting}, 37(2), 587--603.'),
    'CMVW': ('10.1016/j.ijforecast.2015.12.005', 'Claeskens et al.\\ (2016)',
             r'Claeskens, G., Magnus, J. R., Vasnev, A. L., \& Wang, W. (2016). The forecast combination puzzle: A simple theoretical explanation. \textit{International Journal of Forecasting}, 32(3), 754--762.'),
    'Clem': ('10.1016/0169-2070(89)90012-5', 'Clemen (1989)',
             r'Clemen, R. T. (1989). Combining forecasts: A review and annotated bibliography. \textit{International Journal of Forecasting}, 5(4), 559--583.'),
    'CHN': ('10.1016/j.ijforecast.2011.04.001', 'Crone, Hibon and Nikolopoulos (2011)',
            r'Crone, S. F., Hibon, M., \& Nikolopoulos, K. (2011). Advances in forecasting with neural networks? Empirical evidence from the NN3 competition on time series prediction. \textit{International Journal of Forecasting}, 27(3), 635--660.'),
    'FPLPK': ('10.1016/j.ijforecast.2016.02.005', 'Fiorucci et al.\\ (2016)',
              r'Fiorucci, J. A., Pellegrini, T. R., Louzada, F., Petropoulos, F., \& Koehler, A. B. (2016). Models for optimising the theta method and their relationship to state space models. \textit{International Journal of Forecasting}, 32(4), 1151--1161.'),
    'GaA': ('10.1002/for.3980040103', 'Gardner (1985)',
            r'Gardner, E. S., Jr. (1985). Exponential smoothing: The state of the art. \textit{Journal of Forecasting}, 4(1), 1--28.'),
    'GaB': ('10.1016/j.ijforecast.2006.03.005', 'Gardner (2006)',
            r'Gardner, E. S., Jr. (2006). Exponential smoothing: The state of the art---Part II. \textit{International Journal of Forecasting}, 22(4), 637--666.'),
    'GM': ('10.1287/mnsc.31.10.1237', 'Gardner and McKenzie (1985)',
           r'Gardner, E. S., Jr., \& McKenzie, E. (1985). Forecasting trends in time series. \textit{Management Science}, 31(10), 1237--1246.'),
    'Gra': ('10.1002/for.3980080303', 'Granger (1989)',
            r'Granger, C. W. J. (1989). Invited review: Combining forecasts---twenty years later. \textit{Journal of Forecasting}, 8(3), 167--173.'),
    'GR': ('10.1002/for.3980030207', 'Granger and Ramanathan (1984)',
           r'Granger, C. W. J., \& Ramanathan, R. (1984). Improved methods of combining forecasts. \textit{Journal of Forecasting}, 3(2), 197--204.'),
    'HBB': ('10.1016/j.ijforecast.2020.06.008', 'Hewamalage, Bergmeir and Bandara (2021)',
            r'Hewamalage, H., Bergmeir, C., \& Bandara, K. (2021). Recurrent neural networks for time series forecasting: Current status and future directions. \textit{International Journal of Forecasting}, 37(1), 388--427.'),
    'Holt': ('10.1016/j.ijforecast.2003.09.015', 'Holt (1957, reprinted 2004)',
             r'Holt, C. C. (2004). Forecasting seasonals and trends by exponentially weighted moving averages. \textit{International Journal of Forecasting}, 20(1), 5--10 (reprint of ONR Memorandum 52, Carnegie Institute of Technology, 1957).'),
    'HT': ('10.1093/biomet/76.2.297', 'Hurvich and Tsai (1989)',
           r'Hurvich, C. M., \& Tsai, C.-L. (1989). Regression and time series model selection in small samples. \textit{Biometrika}, 76(2), 297--307.'),
    'Hyn': ('10.1016/j.ijforecast.2019.03.015', 'Hyndman (2020)',
            r'Hyndman, R. J. (2020). A brief history of forecasting competitions. \textit{International Journal of Forecasting}, 36(1), 7--14.'),
    'FPP': ('https://otexts.com/fpp3/', 'Hyndman and Athanasopoulos (2021)',
            r'Hyndman, R. J., \& Athanasopoulos, G. (2021). \textit{Forecasting: Principles and Practice} (3rd ed.). OTexts, Melbourne. Online at otexts.com/fpp3.'),
    'HB': ('10.1016/S0169-2070(01)00143-1', 'Hyndman and Billah (2003)',
           r'Hyndman, R. J., \& Billah, B. (2003). Unmasking the Theta method. \textit{International Journal of Forecasting}, 19(2), 287--290.'),
    'HK': ('10.18637/jss.v027.i03', 'Hyndman and Khandakar (2008)',
           r'Hyndman, R. J., \& Khandakar, Y. (2008). Automatic time series forecasting: The forecast package for R. \textit{Journal of Statistical Software}, 27(3), 1--22.'),
    'HKSG': ('10.1016/S0169-2070(01)00110-8', 'Hyndman et al.\\ (2002)',
             r'Hyndman, R. J., Koehler, A. B., Snyder, R. D., \& Grose, S. (2002). A state space framework for automatic forecasting using exponential smoothing methods. \textit{International Journal of Forecasting}, 18(3), 439--454.'),
    'HKOS': ('10.1007/978-3-540-71918-2', 'Hyndman et al.\\ (2008)',
             r'Hyndman, R. J., Koehler, A. B., Ord, J. K., \& Snyder, R. D. (2008). \textit{Forecasting with Exponential Smoothing: The State Space Approach}. Springer, Berlin.'),
    'Jan': ('10.1016/j.ijforecast.2019.05.008', 'Januschowski et al.\\ (2020)',
            r'Januschowski, T., Gasthaus, J., Wang, Y., Salinas, D., Flunkert, V., Bohlke-Schneider, M., \& Callot, L. (2020). Criteria for classifying forecasting methods. \textit{International Journal of Forecasting}, 36(1), 167--177.'),
    'KPSS': ('10.1016/0304-4076(92)90104-Y', 'Kwiatkowski et al.\\ (1992)',
             r'Kwiatkowski, D., Phillips, P. C. B., Schmidt, P., \& Shin, Y. (1992). Testing the null hypothesis of stationarity against the alternative of a unit root. \textit{Journal of Econometrics}, 54(1--3), 159--178.'),
    'CH': ('10.1080/07350015.1995.10524598', 'Canova and Hansen (1995)',
           r'Canova, F., \& Hansen, B. E. (1995). Are seasonal patterns constant over time? A test for seasonal stability. \textit{Journal of Business \& Economic Statistics}, 13(3), 237--252.'),
    'MH': ('10.2307/2345077', 'Makridakis and Hibon (1979)',
           r'Makridakis, S., \& Hibon, M. (1979). Accuracy of forecasting: An empirical investigation (with discussion). \textit{Journal of the Royal Statistical Society, Series A}, 142(2), 97--145.'),
    'MOne': ('10.1002/for.3980010202', 'Makridakis et al.\\ (1982)',
             r'Makridakis, S., Andersen, A., Carbone, R., Fildes, R., Hibon, M., Lewandowski, R., Newton, J., Parzen, E., \& Winkler, R. (1982). The accuracy of extrapolation (time series) methods: Results of a forecasting competition. \textit{Journal of Forecasting}, 1(2), 111--153.'),
    'MTwo': ('10.1016/0169-2070(93)90044-N', 'Makridakis et al.\\ (1993)',
             r'Makridakis, S., Chatfield, C., Hibon, M., Lawrence, M., Mills, T., Ord, K., \& Simmons, L. F. (1993). The M2-competition: A real-time judgmentally based forecasting study. \textit{International Journal of Forecasting}, 9(1), 5--22.'),
    'MThree': ('10.1016/S0169-2070(00)00057-1', 'Makridakis and Hibon (2000)',
               r'Makridakis, S., \& Hibon, M. (2000). The M3-competition: Results, conclusions and implications. \textit{International Journal of Forecasting}, 16(4), 451--476.'),
    'MSAa': ('10.1371/journal.pone.0194889', 'Makridakis, Spiliotis and Assimakopoulos (2018a)',
             r'Makridakis, S., Spiliotis, E., \& Assimakopoulos, V. (2018a). Statistical and machine learning forecasting methods: Concerns and ways forward. \textit{PLOS ONE}, 13(3), e0194889.'),
    'MFourA': ('10.1016/j.ijforecast.2018.06.001', 'Makridakis, Spiliotis and Assimakopoulos (2018b)',
               r'Makridakis, S., Spiliotis, E., \& Assimakopoulos, V. (2018b). The M4 Competition: Results, findings, conclusion and way forward. \textit{International Journal of Forecasting}, 34(4), 802--808.'),
    'MFour': ('10.1016/j.ijforecast.2019.04.014', 'Makridakis, Spiliotis and Assimakopoulos (2020)',
              r'Makridakis, S., Spiliotis, E., \& Assimakopoulos, V. (2020). The M4 Competition: 100,000 time series and 61 forecasting methods. \textit{International Journal of Forecasting}, 36(1), 54--74.'),
    'MFive': ('10.1016/j.ijforecast.2021.11.013', 'Makridakis, Spiliotis and Assimakopoulos (2022)',
              r'Makridakis, S., Spiliotis, E., \& Assimakopoulos, V. (2022). M5 accuracy competition: Results, findings, and conclusions. \textit{International Journal of Forecasting}, 38(4), 1346--1364.'),
    'MFiveI': ('10.1016/j.ijforecast.2022.04.005', 'Makridakis, Petropoulos and Spiliotis (2022)',
               r'Makridakis, S., Petropoulos, F., \& Spiliotis, E. (2022). Introduction to the M5 forecasting competition special issue. \textit{International Journal of Forecasting}, 38(4), 1279--1282.'),
    'MSix': ('10.1016/j.ijforecast.2024.11.002', 'Makridakis et al.\\ (2025)',
             r'Makridakis, S., Spiliotis, E., Hollyman, R., Petropoulos, F., Swanson, N., \& Gaba, A. (2025). The M6 forecasting competition: Bridging the gap between forecasting and investment decisions. \textit{International Journal of Forecasting}, 41(4), 1315--1354.'),
    'MMAT': ('10.1016/j.ijforecast.2019.02.011', 'Montero-Manso et al.\\ (2020)',
             r'Montero-Manso, P., Athanasopoulos, G., Hyndman, R. J., \& Talagala, T. S. (2020). FFORMA: Feature-based forecast model averaging. \textit{International Journal of Forecasting}, 36(1), 86--92.'),
    'MMH': ('10.1016/j.ijforecast.2021.03.004', 'Montero-Manso and Hyndman (2021)',
            r'Montero-Manso, P., \& Hyndman, R. J. (2021). Principles and algorithms for forecasting groups of time series: Locality and globality. \textit{International Journal of Forecasting}, 37(4), 1632--1653.'),
    'Muth': ('10.1080/01621459.1960.10482064', 'Muth (1960)',
             r'Muth, J. F. (1960). Optimal properties of exponentially weighted forecasts. \textit{Journal of the American Statistical Association}, 55(290), 299--306.'),
    'NG': ('10.2307/2344546', 'Newbold and Granger (1974)',
           r'Newbold, P., \& Granger, C. W. J. (1974). Experience with forecasting univariate time series and the combination of forecasts. \textit{Journal of the Royal Statistical Society, Series A}, 137(2), 131--165.'),
    'NBEATS': ('https://arxiv.org/abs/1905.10437', 'Oreshkin et al.\\ (2020)',
               r'Oreshkin, B. N., Carpov, D., Chapados, N., \& Bengio, Y. (2020). N-BEATS: Neural basis expansion analysis for interpretable time series forecasting. \textit{International Conference on Learning Representations}. arXiv:1905.10437.'),
    'OKS': ('10.1080/01621459.1997.10473684', 'Ord, Koehler and Snyder (1997)',
            r'Ord, J. K., Koehler, A. B., \& Snyder, R. D. (1997). Estimation and prediction for a class of dynamic nonlinear statistical models. \textit{Journal of the American Statistical Association}, 92(440), 1621--1629.'),
    'OCSB': ('10.1111/j.1468-0084.1988.mp50004002.x', 'Osborn et al.\\ (1988)',
             r'Osborn, D. R., Chui, A. P. L., Smith, J. P., \& Birchenhall, C. R. (1988). Seasonality and the order of integration for consumption. \textit{Oxford Bulletin of Economics and Statistics}, 50(4), 361--377.'),
    'PS': ('10.1016/j.ijforecast.2019.01.006', 'Petropoulos and Svetunkov (2020)',
           r'Petropoulos, F., \& Svetunkov, I. (2020). A simple combination of univariate models. \textit{International Journal of Forecasting}, 36(1), 110--115.'),
    'SSMA': ('10.1016/j.ijforecast.2020.11.009', 'Semenoglou et al.\\ (2021)',
             r'Semenoglou, A.-A., Spiliotis, E., Makridakis, S., \& Assimakopoulos, V. (2021). Investigating the accuracy of cross-learning time series forecasting methods. \textit{International Journal of Forecasting}, 37(3), 1072--1084.'),
    'SWa': ('10.1111/j.1468-0084.2008.00541.x', 'Smith and Wallis (2009)',
            r'Smith, J., \& Wallis, K. F. (2009). A simple explanation of the forecast combination puzzle. \textit{Oxford Bulletin of Economics and Statistics}, 71(3), 331--355.'),
    'Smyl': ('10.1016/j.ijforecast.2019.03.017', 'Smyl (2020)',
             r'Smyl, S. (2020). A hybrid method of exponential smoothing and recurrent neural networks for time series forecasting. \textit{International Journal of Forecasting}, 36(1), 75--85.'),
    'SWb': ('10.1002/for.928', 'Stock and Watson (2004)',
            r'Stock, J. H., \& Watson, M. W. (2004). Combination forecasts of output growth in a seven-country data set. \textit{Journal of Forecasting}, 23(6), 405--430.'),
    'WHLK': ('10.1016/j.ijforecast.2022.11.005', 'Wang et al.\\ (2023)',
             r'Wang, X., Hyndman, R. J., Li, F., \& Kang, Y. (2023). Forecast combinations: An over 50-year review. \textit{International Journal of Forecasting}, 39(4), 1518--1547.'),
    'Win': ('10.1287/mnsc.6.3.324', 'Winters (1960)',
            r'Winters, P. R. (1960). Forecasting sales by exponentially weighted moving averages. \textit{Management Science}, 6(3), 324--342.'),
    'MFR': ('https://github.com/Mcompetitions/M4-methods', 'M4 repository',
            r"M4 Competition organisers (2018). M4-methods: data, benchmark code (``Benchmarks and Evaluation.R'', ``ML\_benchmarks.py''), forecasts and ``Evaluation and Ranks.xlsx''. GitHub repository Mcompetitions/M4-methods."),
    'MGuide': ('https://web.archive.org/web/20240414064731/https://www.unic.ac.cy/test/wp-content/uploads/sites/2/2018/09/M4-Competitors-Guide.pdf', 'M4 Competitor\\textquoteright s Guide (2018)',
               r'M4 Competition organisers (2018). \textit{M4 Competitor\textquoteright s Guide}. University of Nicosia (archived copy, Internet Archive).'),
    'HKsix': ('10.1016/j.ijforecast.2006.03.001', 'Hyndman and Koehler (2006)',
             r'Hyndman, R. J., \& Koehler, A. B. (2006). Another look at measures of forecast accuracy. \textit{International Journal of Forecasting}, 22(4), 679--688.'),
    'Chen': ('10.1145/2939672.2939785', 'Chen and Guestrin (2016)',
             r'Chen, T., \& Guestrin, C. (2016). XGBoost: A scalable tree boosting system. \textit{Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining}, 785--794.'),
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
