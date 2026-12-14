r"""
ch14_common.py -- shared helpers of the Chapter 14 generators (lecture and seminar), AITS
========================================================================================
Numbers from Quantlets/Ch_14/ch14_numbers.json (generate_all_charts.py) and sem14_results.json (seminar14.py); the
clickable citations of Chapter 14 (DOIs checked against Crossref on 13 December 2026: the title of each record
matches; arXiv abstract pages, model cards and the other official pages answer HTTP 200 with the stated title).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aits_build import ROOT   # noqa: E402

QL = os.path.join(ROOT, 'Quantlets', 'Ch_14')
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
    'AnsariB': (AX + '2510.15821', 'Ansari et al.\\ (2025)',
                r'Ansari, A. F., Shchur, O., K\"uken, J., Auer, A., Han, B., Mercado, P., Rangapuram, S. S., Shen, H., Stella, L., Zhang, X., et al.\ (2025). Chronos-2: From univariate to universal forecasting. arXiv:2510.15821.'),
    'AmazonCard': (HF + 'amazon/chronos-3-base', 'the Chronos-3 model card (2026)',
                   r'Amazon Web Services (2026). Chronos-3 (tiny, mini, small, base, large): model cards and weights [Software]. Hugging Face, amazon/chronos-3-base. Apache 2.0.'),
    'Arrow': ('10.2307/1906813', 'Arrow, Harris and Marschak (1951)',
              r'Arrow, K. J., Harris, T., \& Marschak, J. (1951). Optimal inventory policy. \textit{Econometrica}, 19(3), 250--272.'),
    'AthA': ('10.1016/j.ijforecast.2008.07.004', 'Athanasopoulos, Ahmed and Hyndman (2009)',
             r'Athanasopoulos, G., Ahmed, R. A., \& Hyndman, R. J. (2009). Hierarchical forecasts for Australian domestic tourism. \textit{International Journal of Forecasting}, 25(1), 146--166.'),
    'AthB': ('10.1016/j.ijforecast.2023.10.010', 'Athanasopoulos et al.\\ (2024)',
             r'Athanasopoulos, G., Hyndman, R. J., Kourentzes, N., \& Panagiotelis, A. (2024). Forecast reconciliation: A review. \textit{International Journal of Forecasting}, 40(2), 430--456.'),
    'Ember': ('https://ourworldindata.org/grapher/carbon-intensity-electricity', 'Ember (2026)',
              r'Ember (2026). Yearly electricity data Europe: lifecycle carbon intensity of electricity generation, Romania, 2025 [Data set, CC BY 4.0]. Published through Our World in Data.'),
    'ECh': ('https://energy-charts.info/', 'Energy-Charts',
            r'Fraunhofer ISE (2026). \textit{Energy-Charts}: Romanian day-ahead electricity prices (ENTSO-E transparency data). Online at energy-charts.info.'),
    'EUAIA': ('https://eur-lex.europa.eu/eli/reg/2024/1689/oj', 'Regulation (EU) 2024/1689',
              r'European Parliament and Council of the European Union (2024). Regulation (EU) 2024/1689 laying down harmonised rules on artificial intelligence (Artificial Intelligence Act). \textit{Official Journal of the European Union}, L series, 12 July 2024.'),
    'Gama': ('10.1145/2523813', 'Gama et al.\\ (2014)',
             r'Gama, J., \v{Z}liobait\.{e}, I., Bifet, A., Pechenizkiy, M., \& Bouchachia, A. (2014). A survey on concept drift adaptation. \textit{ACM Computing Surveys}, 46(4), 1--37.'),
    'Gebru': ('10.1145/3458723', 'Gebru et al.\\ (2021)',
              r'Gebru, T., Morgenstern, J., Vecchione, B., Vaughan, J. W., Wallach, H., Daum\'e III, H., \& Crawford, K. (2021). Datasheets for datasets. \textit{Communications of the ACM}, 64(12), 86--92.'),
    'GneitingQ': ('10.1016/j.ijforecast.2009.12.015', 'Gneiting (2011)',
                  r'Gneiting, T. (2011). Quantiles as optimal point forecasts. \textit{International Journal of Forecasting}, 27(2), 197--207.'),
    'GoogleCard': (HF + 'google/timesfm-3.0-pytorch', 'the TimesFM 3.0 model card (2026)',
                   r'Google Research (2026). TimesFM 3.0, PyTorch: model card and weights [Software]. Hugging Face, google/timesfm-3.0-pytorch. TimesFM Non-Commercial License v1.0.'),
    'Granger': ('10.2307/3008559', 'Granger (1969)',
                r'Granger, C. W. J. (1969). Prediction with a generalized cost of error function. \textit{Operational Research Quarterly}, 20(2), 199--207.'),
    'GrossSohl': ('10.1002/for.3980090304', 'Gross and Sohl (1990)',
                  r'Gross, C. W., \& Sohl, J. E. (1990). Disaggregation methods to expedite product line forecasting. \textit{Journal of Forecasting}, 9(3), 233--254.'),
    'HKS': ('10.1016/S0169-2070(01)00110-8', 'Hyndman et al.\\ (2002)',
            r'Hyndman, R. J., Koehler, A. B., Snyder, R. D., \& Grose, S. (2002). A state space framework for automatic forecasting using exponential smoothing methods. \textit{International Journal of Forecasting}, 18(3), 439--454.'),
    'HyndAhmed': ('10.1016/j.csda.2011.03.006', 'Hyndman et al.\\ (2011)',
                  r'Hyndman, R. J., Ahmed, R. A., Athanasopoulos, G., \& Shang, H. L. (2011). Optimal combination forecasts for hierarchical time series. \textit{Computational Statistics \& Data Analysis}, 55(9), 2579--2589.'),
    'HyndKhan': ('10.18637/jss.v027.i03', 'Hyndman and Khandakar (2008)',
                 r'Hyndman, R. J., \& Khandakar, Y. (2008). Automatic time series forecasting: The forecast package for R. \textit{Journal of Statistical Software}, 27(3), 1--22.'),
    'KathZiel': ('10.1016/j.eneco.2018.10.005', 'Kath and Ziel (2018)',
                 r'Kath, C., \& Ziel, F. (2018). The value of forecasts: Quantifying the economic gains of accurate quarter-hourly electricity price forecasts. \textit{Energy Economics}, 76, 411--423.'),
    'Kolassa': ('10.1016/j.ijforecast.2015.12.004', 'Kolassa (2016)',
                r'Kolassa, S. (2016). Evaluating predictive count data distributions in retail sales forecasting. \textit{International Journal of Forecasting}, 32(3), 788--803.'),
    'Kourentzes': ('10.1016/j.ijpe.2014.06.007', 'Kourentzes (2014)',
                   r'Kourentzes, N. (2014). On intermittent demand model optimisation and selection. \textit{International Journal of Production Economics}, 156, 180--190.'),
    'Croston': ('10.1057/jors.1972.50', 'Croston (1972)',
                r'Croston, J. D. (1972). Forecasting and stock control for intermittent demands. \textit{Operational Research Quarterly}, 23(3), 289--303.'),
    'Lacoste': (AX + '1910.09700', 'Lacoste et al.\\ (2019)',
                r'Lacoste, A., Luccioni, A., Schmidt, V., \& Dandres, T. (2019). Quantifying the carbon emissions of machine learning. arXiv:1910.09700.'),
    'Lago': ('10.1016/j.apenergy.2021.116983', 'Lago et al.\\ (2021)',
             r'Lago, J., Marcjasz, G., De Schutter, B., \& Weron, R. (2021). Forecasting day-ahead electricity prices: A review of state-of-the-art algorithms, best practices and an open-access benchmark. \textit{Applied Energy}, 293, 116983.'),
    'Lambert': ('10.2307/1269547', 'Lambert (1992)',
                r'Lambert, D. (1992). Zero-inflated Poisson regression, with an application to defects in manufacturing. \textit{Technometrics}, 34(1), 1--14.'),
    'Luccioni': ('https://jmlr.org/papers/v24/23-0069.html', 'Luccioni et al.\\ (2023)',
                 r'Luccioni, A. S., Viguier, S., \& Ligozat, A.-L. (2023). Estimating the carbon footprint of BLOOM, a 176B parameter language model. \textit{Journal of Machine Learning Research}, 24(253), 1--15.'),
    'MSA': ('10.1016/j.ijforecast.2021.11.013', 'Makridakis et al.\\ (2022)',
            r'Makridakis, S., Spiliotis, E., \& Assimakopoulos, V. (2022). M5 accuracy competition: Results, findings, and conclusions. \textit{International Journal of Forecasting}, 38(4), 1346--1364.'),
    'Mitchell': ('10.1145/3287560.3287596', 'Mitchell et al.\\ (2019)',
                 r'Mitchell, M., Wu, S., Zaldivar, A., Barnes, P., Vasserman, L., Hutchinson, B., Spitzer, E., Raji, I. D., \& Gebru, T. (2019). Model cards for model reporting. \textit{Proceedings of the Conference on Fairness, Accountability, and Transparency}, 220--229.'),
    'Olivares': (AX + '2207.03517', 'Olivares et al.\\ (2022)',
                 r'Olivares, K. G., Garza, A., Luo, D., Chall\'u, C., Mergenthaler, M., \& Ben Taieb, S. (2022). HierarchicalForecast: A reference framework for hierarchical forecasting in Python. arXiv:2207.03517.'),
    'Page': ('10.1093/biomet/41.1-2.100', 'Page (1954)',
             r'Page, E. S. (1954). Continuous inspection schemes. \textit{Biometrika}, 41(1--2), 100--115.'),
    'Panag': ('10.1016/j.ijforecast.2020.06.004', 'Panagiotelis et al.\\ (2021)',
              r'Panagiotelis, A., Athanasopoulos, G., Gamakumara, P., \& Hyndman, R. J. (2021). Forecast reconciliation: A geometric view with new insights on bias correction. \textit{International Journal of Forecasting}, 37(1), 343--359.'),
    'Patterson': (AX + '2104.10350', 'Patterson et al.\\ (2021)',
                  r'Patterson, D., Gonzalez, J., Le, Q., Liang, C., Munguia, L.-M., Rothchild, D., So, D., Texier, M., \& Dean, J. (2021). Carbon emissions and large neural network training. arXiv:2104.10350.'),
    'Petropoulos': ('10.1016/j.ijforecast.2021.11.001', 'Petropoulos et al.\\ (2022)',
                    r'Petropoulos, F., Apiletti, D., Assimakopoulos, V., Babai, M. Z., Barrow, D. K., Ben Taieb, S., Bergmeir, C., Bessa, R. J., Bijak, J., Boylan, J. E., et al.\ (2022). Forecasting: theory and practice. \textit{International Journal of Forecasting}, 38(3), 705--871.'),
    'Podest': (AX + '2607.01204', 'Podest et al.\\ (2026)',
               r'Podest, P., Pichler, M., B\"urger, E., Z\'olyomi, L., Voggenberger, B., Berghammer, W., Klotz, D., B\"ock, S., Klambauer, G., \& Hochreiter, S. (2026). TiRex-2: Generalizing TiRex to multivariate data and streaming. arXiv:2607.01204.'),
    'Salinas': ('10.1016/j.ijforecast.2019.07.001', 'Salinas et al.\\ (2020)',
                r'Salinas, D., Flunkert, V., Gasthaus, J., \& Januschowski, T. (2020). DeepAR: Probabilistic forecasting with autoregressive recurrent networks. \textit{International Journal of Forecasting}, 36(3), 1181--1191.'),
    'SchStr': ('10.2202/1544-6115.1175', 'Sch\\"afer and Strimmer (2005)',
               r'Sch\"afer, J., \& Strimmer, K. (2005). A shrinkage approach to large-scale covariance matrix estimation and implications for functional genomics. \textit{Statistical Applications in Genetics and Molecular Biology}, 4(1), Article 32.'),
    'Sioshansi': ('10.1016/j.eneco.2008.10.005', 'Sioshansi et al.\\ (2009)',
                  r'Sioshansi, R., Denholm, P., Jenkin, T., \& Weiss, J. (2009). Estimating the value of electricity storage in PJM: Arbitrage and some welfare effects. \textit{Energy Economics}, 31(2), 269--277.'),
    'Strubell': ('10.18653/v1/P19-1355', 'Strubell et al.\\ (2019)',
                 r'Strubell, E., Ganesh, A., \& McCallum, A. (2019). Energy and policy considerations for deep learning in NLP. \textit{Proceedings of the 57th Annual Meeting of the Association for Computational Linguistics}, 3645--3650.'),
    'SBa': ('10.1016/S0925-5273(00)00143-2', 'Syntetos and Boylan (2001)',
            r'Syntetos, A. A., \& Boylan, J. E. (2001). On the bias of intermittent demand estimates. \textit{International Journal of Production Economics}, 71(1--3), 457--466.'),
    'SBb': ('10.1016/j.ijforecast.2004.10.001', 'Syntetos and Boylan (2005)',
            r'Syntetos, A. A., \& Boylan, J. E. (2005). The accuracy of intermittent demand estimates. \textit{International Journal of Forecasting}, 21(2), 303--314.'),
    'SBC': ('10.1057/palgrave.jors.2601841', 'Syntetos, Boylan and Croston (2005)',
            r'Syntetos, A. A., Boylan, J. E., \& Croston, J. D. (2005). On the categorization of demand patterns. \textit{Journal of the Operational Research Society}, 56(5), 495--503.'),
    'TSB': ('10.1016/j.ejor.2011.05.018', 'Teunter, Syntetos and Babai (2011)',
            r'Teunter, R. H., Syntetos, A. A., \& Babai, M. Z. (2011). Intermittent demand: Linking forecasting to inventory obsolescence. \textit{European Journal of Operational Research}, 214(3), 606--615.'),
    'TRA': ('https://robjhyndman.com/publications/mint/', 'Tourism Research Australia',
            r'Tourism Research Australia (2017). National Visitor Survey: visitor nights by region and purpose of travel, monthly, 1998--2016. Data file TourismData\_v3.csv distributed with Wickramasuriya, Athanasopoulos and Hyndman (2019).'),
    'Trigg': ('10.1057/jors.1964.48', 'Trigg (1964)',
              r'Trigg, D. W. (1964). Monitoring a forecasting system. \textit{Operational Research Quarterly}, 15(3), 271--274.'),
    'Wick': ('10.1080/01621459.2018.1448825', 'Wickramasuriya, Athanasopoulos and Hyndman (2019)',
             r'Wickramasuriya, S. L., Athanasopoulos, G., \& Hyndman, R. J. (2019). Optimal forecast reconciliation for hierarchical and grouped time series through trace minimization. \textit{Journal of the American Statistical Association}, 114(526), 804--819.'),
    'ZielWeron': ('10.1016/j.eneco.2017.12.016', 'Ziel and Weron (2018)',
                  r'Ziel, F., \& Weron, R. (2018). Day-ahead electricity price forecasting with high-dimensional structures: Univariate vs.\ multivariate modeling frameworks. \textit{Energy Economics}, 70, 396--420.'),
}

C = 'https://commons.wikimedia.org/wiki/File:'
PH = {   # file, Commons page, credit (licences checked with the Wikimedia Commons API; photos/CREDITS.md)
    'sydney': ('ch14_sydney.jpg', C + 'Sydney_Opera_House_-_Dec_2008.jpg',
               'Photo: Diliff (2008); CC BY-SA 3.0; Wikimedia Commons'),
    'monash': ('ch2_monash.jpg', C + 'Clayton_-_Monash_University.jpg',
               'Photo: Donaldytong (2008); public domain; Wikimedia Commons'),
    'walmart': ('ch2_walmart.jpg', C + 'Walmart_Supercenter,_Yucca_Valley.jpg',
                'Photo: YosemiteYamper (2023); CC BY-SA 4.0; Wikimedia Commons'),
    'arrow': ('ch14_arrow.jpg', C + 'Kenneth_Arrow,_Stanford_University.jpg',
              'Photo: Linda A.\\ Cicero, Stanford News Service (1996); CC BY 3.0; Wikimedia Commons'),
    'battery': ('ch14_battery.jpg', C + 'Tesvolt_battery_energy_storage_system_Rheineck.jpg',
                'Photo: Kecko (2024); CC BY 2.0; Wikimedia Commons'),
    'datacentre': ('ch10_datacentre.jpg', C + 'BalticServers_data_center.jpg',
                   'Photo: BalticServers.com (2013); CC BY-SA 3.0; Wikimedia Commons'),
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
