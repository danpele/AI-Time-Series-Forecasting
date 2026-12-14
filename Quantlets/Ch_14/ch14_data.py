"""
ch14_data.py -- data of Chapter 14 (AITS)
=========================================
  * tourism()   Australian domestic tourism, visitor nights (thousands), monthly, January 1998 - December 2016, 304
                bottom-level series (76 regions x 4 purposes of travel): Tourism Research Australia, National Visitor
                Survey, file TourismData_v3.csv of Wickramasuriya, Athanasopoulos and Hyndman (2019), saved in
                data/tourism (read from the raw GitHub URL of the course repository if missing).
  * smat()      the summing matrix S (555 x 304) of the grouped structure: geography (Australia, 7 states, 27 zones,
                76 regions) crossed with purpose of travel (holiday, visiting friends and relatives, business, other).
  * m5_sales()  M5 (Makridakis, Spiliotis and Assimakopoulos 2022): unit sales of the 823 products of department
                FOODS_3 in Walmart store CA_1, 1,969 days (29 January 2011 - 19 June 2016), saved in data/m5.
  * ro_price()  Romanian day-ahead price (EUR/MWh), local time, days x 24 (Energy-Charts of Fraunhofer ISE, ENTSO-E
                transparency data), hourly means of the quarter-hourly prices from 1 October 2025; kept in a local
                cache only (data/energy/_parts), downloaded on the first call.
AI for Time Series Forecasting - Daniel Traian PELE
"""

import io
import json
import os
import time
import urllib.request

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
DATA = os.path.join(ROOT, 'data')
RAW = 'https://raw.githubusercontent.com/danpele/AI-Time-Series-Forecasting/main/data/'

TOUR_WIN = 96          # training window (months) of Wickramasuriya et al. (2019)
TOUR_H = 12            # horizons 1-12
LEVELS = ['Australia', 'States', 'Zones', 'Regions', 'Purpose', 'States x purpose', 'Zones x purpose',
          'Regions x purpose']
PURPOSES = {'Hol': 'Holiday', 'Vis': 'Visiting', 'Bus': 'Business', 'Oth': 'Other'}

M5_END = 1941          # last day of history d_1941; evaluation days d_1942 ... d_1969 (the M5 evaluation period)
M5_H = 28

RO_TEST = '2025-12-01'           # first test day of the Romanian prices
RO_CTX = 2048                    # context of the foundation models (hours)
RO_START = '2018-10-01'
RO_FILE = os.path.join(DATA, 'energy', '_parts', 'ro_price_hourly_ch14.csv')
RO_END = '2026-12-12'                       # last day of the saved forecasts (download of 12 December 2026)
RO_API = 'https://api.energy-charts.info/price?bzn=RO&start={a}&end={b}'


def _read(rel, **kw):
    p = os.path.join(DATA, rel)
    if os.path.exists(p):
        return pd.read_csv(p, **kw)
    return pd.read_csv(io.BytesIO(urllib.request.urlopen(RAW + rel, timeout=120).read()), **kw)


def tourism():
    """Bottom-level visitor nights: dates (228 months), B (228 x 304), codes ('AAAHol': state A, zone AA, region AAA,
    purpose Hol)."""
    d = _read('tourism/TourismData_v3.csv')
    codes = list(d.columns[2:])
    dates = pd.date_range('1998-01-01', periods=len(d), freq='MS')
    return dates, d[codes].values.astype(float), codes


def smat(codes=None):
    """Summing matrix S (555 x 304) and the level of each row, in the order of LEVELS."""
    if codes is None:
        codes = tourism()[2]
    geo = [c[:3] for c in codes]
    pur = [c[3:] for c in codes]
    rows, lev, names = [], [], []

    def add(level, keyf):
        keys = sorted(set(keyf(i) for i in range(len(codes))), key=lambda k: str(k))
        for k in keys:
            rows.append(np.array([keyf(i) == k for i in range(len(codes))], float))
            lev.append(level)
            names.append(str(k))
    add(0, lambda i: 'Total')
    add(1, lambda i: geo[i][:1])
    add(2, lambda i: geo[i][:2])
    add(3, lambda i: geo[i])
    add(4, lambda i: pur[i])
    add(5, lambda i: geo[i][:1] + pur[i])
    add(6, lambda i: geo[i][:2] + pur[i])
    add(7, lambda i: geo[i] + pur[i])
    S = np.vstack(rows)
    return S, np.array(lev)


def n_windows():
    """Number of rolling windows: the last training window ends in November 2016 (132 windows)."""
    return len(tourism()[0]) - TOUR_WIN - 1 + 1


def m5_sales():
    """Unit sales, 823 products x 1,969 days."""
    s = _read('m5/m5_ca1_foods3_sales.csv')
    return s[[c for c in s.columns if c.startswith('d_')]].values.astype(float)


def m5_frame():
    s = _read('m5/m5_ca1_foods3_sales.csv')
    cal = _read('m5/m5_calendar.csv')
    pr = _read('m5/m5_ca1_foods3_prices.csv')
    return s, cal, pr


def m5_prices():
    """Sell price (USD) of every product on every day (weekly prices of the M5 file mapped to days; days before the
    first price of a product take its first price)."""
    s, cal, pr = m5_frame()
    wk = cal['wm_yr_wk'].values[:s.shape[1] - 5]
    P = pr.pivot_table(index='item_id', columns='wm_yr_wk', values='sell_price').reindex(s['item_id'])
    P = P.reindex(columns=sorted(set(wk))).ffill(axis=1).bfill(axis=1)
    return P[wk].values


def _get(url, tries=6):
    for k in range(tries):
        try:
            return urllib.request.urlopen(url, timeout=180).read()
        except Exception:                                       # pragma: no cover
            if k == tries - 1:
                raise
            time.sleep(5 * (k + 1))


def download_ro_price(start=RO_START, end=None, path=RO_FILE):
    """Romanian day-ahead prices from Energy-Charts (EUR/MWh; UTC; no key), converted to local time and averaged
    within each hour; one row of 24 values per local day (the spring DST hour interpolated, the autumn repeated hour
    averaged). end: the last complete day (default: yesterday)."""
    end = end or str((pd.Timestamp.today().normalize() - pd.Timedelta(days=1)).date())
    parts = []
    for y in range(int(start[:4]), int(end[:4]) + 1):
        a = f'{y - 1}-12-31' if y > int(start[:4]) else str((pd.Timestamp(start) - pd.Timedelta(days=1)).date())
        b = min(str((pd.Timestamp(end) + pd.Timedelta(days=1)).date()), f'{y + 1}-01-01')
        d = json.loads(_get(RO_API.format(a=a, b=b)))
        parts.append(pd.Series(d['price'], index=pd.to_datetime(d['unix_seconds'], unit='s', utc=True), dtype=float))
    s = pd.concat(parts).sort_index()
    s = s[~s.index.duplicated()].dropna().tz_convert('Europe/Bucharest')
    df = pd.DataFrame({'y': s.values, 'day': s.index.tz_localize(None).normalize(), 'hour': s.index.hour})
    tab = df.groupby(['day', 'hour'])['y'].mean().unstack('hour').loc[start:end]
    tab = tab.interpolate(axis=1, limit_direction='both')
    tab = tab[tab.notna().all(axis=1)]
    tab.index.name = 'date'
    tab.columns = [f'h{h:02d}' for h in tab.columns]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tab.round(2).to_csv(path)
    return tab


def ro_price():
    """Romanian day-ahead price, days x 24 (columns 0..23), from the local cache."""
    tab = pd.read_csv(RO_FILE, index_col='date', parse_dates=True) if os.path.exists(RO_FILE) else download_ro_price()
    tab.columns = range(24)
    return tab.loc[:RO_END]                     # the forecasts of Chapter 14 end on this day
