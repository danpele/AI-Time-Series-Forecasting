"""
aits_data.py -- the course data of AI for Time Series Forecasting (AITS)
=====================================================================================
One access point for every chapter, Quantlet and notebook:

  * read_market(symbol)   -- daily table data/market/<SYMBOL>.csv (date, open, high, low, close, adjusted_close,
                             volume), read locally, otherwise from the raw GitHub URL of the AITS repository
                             (data/market is empty until the series are saved there; see README_BUILD.md);
  * load_close(name)      -- the closing price of a named series (SERIES), cleaned with the course conventions;
  * log_returns(name)     -- daily log returns (in %, or as decimals with pct=False);
  * simple_returns(name)  -- daily simple returns;
  * load_panel(names)     -- several series aligned on date (NaN where a market is closed);
  * periods_per_year(r)   -- actual observation frequency, for annualisation;
  * read_reference_rate() -- the official BNR reference rate (public yearly XML archives, online);
  * read_fred(ids)        -- macro series from FRED (St. Louis Fed), public CSV, online, no key;
  * read_eurostat(...)    -- Eurostat series (e.g. Romanian GDP, HICP, unemployment), public SDMX-CSV, online, no key;
  * read_ecb(flow, key)   -- ECB Data Portal series (exchange rates, interest rates, euro-area HICP), CSV, online, no key;
  * load_statsmodels(name)-- classic textbook data sets shipped with statsmodels (sunspots, co2, macrodata, ...);
  * ro_load_hourly()      -- Romanian hourly electricity load (GW), local time, days x 24 table, from 1 January 2023
                             (Energy-Charts API of Fraunhofer ISE, ENTSO-E transparency data); downloaded once and
                             saved in data/energy/ro_load_hourly.csv, then read locally (or from the raw GitHub URL);
  * ro_load_series()      -- the same load as one hourly series (24 values per local calendar day);
  * ro_holidays(years)    -- Romanian public holidays (fixed dates, Orthodox Good Friday, Easter, Pentecost);
  * fredmd()              -- FRED-MD monthly panel (McCracken and Ng 2016) with its transformation codes, saved once
                             in data/fredmd/; fredmd_transform() applies the codes;
  * read_alfred(id, date) -- one real-time vintage of a FRED series (ALFRED, St. Louis Fed), online, no key.

Sources: daily market data from EODHD (EOD Historical Data), saved once in data/market (list in data/manifest.csv;
the 91 series of the ATS course, ending 18.09.2026, are to be copied there when a chapter needs them). Public macro
data (FRED, Eurostat, ECB, BNR) and the statsmodels data sets are read online in code. No API key is needed anywhere.
Copied from the ATS course (Quantlets/common/ats_data.py, 13 November 2026); the Oxford-Man realized library reader
of ATS is not included.

Conventions (the same as in the MFM and SFM courses):
  * equity indices, ETFs, stocks, FX and gold: weekdays only; days whose close equals the previous close
    (holidays filled with the last price) are dropped;
  * crypto assets trade 7 days a week (no filter);
  * ETFs and stocks use adjusted_close (dividends, splits); indices, FX, crypto and yields use close;
  * EUR/RON: the official BNR reference rate ('EUR/RON'); the EUR/RON series from EODHD ('EUR/RON EODHD')
    has erroneous quotes and is kept only for comparison;
  * each series is analysed on its own calendar.

AI for Time Series Forecasting - Daniel Traian PELE
"""

import io
import os
import re
import urllib.request

import numpy as np
import pandas as pd

REPO_RAW = 'https://raw.githubusercontent.com/danpele/AI-Time-Series-Forecasting/main/data/market/'
_HERE = os.path.dirname(os.path.abspath(__file__))
# local copy of the course data (repository layout: Quantlets/common -> ../../data/market); in Colab, the raw URL
MARKET_DIR = next((p for p in [os.path.join(_HERE, '..', '..', 'data', 'market')]
                   + [os.path.join(d, 'data', 'market') for d in ('.', '..', '../..', '../../..')]
                   if os.path.isdir(p)), '')
END = '2026-09-18'          # last day of the saved data

# name -> (symbol, label, group, field, default start)
SERIES = {
    # equity indices
    'sp500':    ('GSPC.INDX',     'S&P 500',               'Equity', 'close', '2000-01-01'),
    'ndx':      ('NDX.INDX',      'Nasdaq 100',            'Equity', 'close', '2000-01-01'),
    'dax':      ('GDAXI.INDX',    'DAX',                   'Equity', 'close', '2000-01-01'),
    'stoxx50':  ('STOXX50E.INDX', 'Euro Stoxx 50',         'Equity', 'close', '2000-01-01'),
    'nikkei':   ('N225.INDX',     'Nikkei 225',            'Equity', 'close', '2000-01-01'),
    'bet':      ('BET',           'BET',                   'Equity', 'close', '2000-01-01'),
    'bettr':    ('BETTR.INDX',    'BET-TR',                'Equity', 'close', '2014-09-23'),
    'betxt':    ('BETXT.INDX',    'BET-XT',                'Equity', 'close', '2011-08-12'),
    'betfi':    ('BETFI.INDX',    'BET-FI',                'Equity', 'close', '2012-01-25'),
    'wig20':    ('WIG20.INDX',    'WIG20',                 'Equity', 'close', '2000-01-01'),
    'bux':      ('BUX.INDX',      'BUX',                   'Equity', 'close', '2000-01-01'),
    'px':       ('PX.INDX',       'PX',                    'Equity', 'close', '2000-01-01'),
    'vix':      ('VIX.INDX',      'VIX',                   'Volatility', 'close', '2000-01-01'),
    # ETFs (adjusted close)
    'spy':      ('SPY.US',        'SPY',                   'ETF', 'adjusted_close', '2000-01-01'),
    'tlt':      ('TLT.US',        'TLT (US Treasuries 20y+)', 'ETF', 'adjusted_close', '2002-07-30'),
    'gld':      ('GLD.US',        'GLD (gold ETF)',        'ETF', 'adjusted_close', '2004-11-18'),
    'tvbetetf': ('TVBETETF.RO',   'TVBETETF',              'ETF', 'adjusted_close', '2015-06-12'),
    # Bucharest Stock Exchange (adjusted close)
    'tlv':      ('TLV.RO',        'Banca Transilvania',    'Stock', 'adjusted_close', '2000-01-01'),
    'snp':      ('SNP.RO',        'OMV Petrom',            'Stock', 'adjusted_close', '2001-09-04'),
    'brd':      ('BRD.RO',        'BRD',                   'Stock', 'adjusted_close', '2001-01-16'),
    'tgn':      ('TGN.RO',        'Transgaz',              'Stock', 'adjusted_close', '2008-01-25'),
    'sng':      ('SNG.RO',        'Romgaz',                'Stock', 'adjusted_close', '2013-11-12'),
    'snn':      ('SNN.RO',        'Nuclearelectrica',      'Stock', 'adjusted_close', '2013-11-04'),
    'h2o':      ('H2O.RO',        'Hidroelectrica',        'Stock', 'adjusted_close', '2023-07-12'),
    # US stocks (adjusted close)
    'aapl':     ('AAPL.US',       'Apple',                 'Stock', 'adjusted_close', '2000-01-01'),
    'msft':     ('MSFT.US',       'Microsoft',             'Stock', 'adjusted_close', '2000-01-01'),
    'nvda':     ('NVDA.US',       'NVIDIA',                'Stock', 'adjusted_close', '2000-01-01'),
    'jpm':      ('JPM.US',        'JPMorgan Chase',        'Stock', 'adjusted_close', '2000-01-01'),
    # crypto (close, 7 days a week)
    'btc':      ('BTC-USD.CC',    'Bitcoin',               'Crypto', 'close', '2014-09-17'),
    'eth':      ('ETH-USD.CC',    'Ethereum',              'Crypto', 'close', '2015-08-07'),
    'sol':      ('SOL-USD.CC',    'Solana',                'Crypto', 'close', '2020-04-11'),
    'usdt':     ('USDT-USD.CC',   'Tether (USDT)',         'Crypto', 'close', '2015-02-26'),
    # FX and commodities
    'eurron':   ('REF:EUR',       'EUR/RON (BNR reference)', 'FX', 'close', '2005-07-01'),
    'usdron':   ('REF:USD',       'USD/RON (BNR reference)', 'FX', 'close', '2005-07-01'),
    'eurron_eodhd': ('EURRON.FOREX', 'EUR/RON (EODHD)',    'FX', 'close', '2005-07-01'),
    'eurusd':   ('EURUSD.FOREX',  'EUR/USD',               'FX', 'close', '2002-05-06'),
    'gold':     ('XAUUSD.FOREX',  'Gold (XAU/USD)',        'Commodity', 'close', '2000-01-01'),
    # government bond yields (close, % p.a.)
    'us10y':    ('US10Y.GBOND',   'US 10Y yield',          'Yield', 'close', '2000-01-01'),
    'de10y':    ('DE10Y.GBOND',   'Germany 10Y yield',     'Yield', 'close', '2007-03-28'),
    'ro10y':    ('RO10Y.GBOND',   'Romania 10Y yield',     'Yield', 'close', '2007-08-17'),
}
LABELS = {k: v[1] for k, v in SERIES.items()}
_CACHE = {}


def read_market(symbol):
    """Daily table of one symbol: local copy of the course data, otherwise the AITS repository on GitHub."""
    fname = f'{symbol}.csv'
    path = os.path.join(MARKET_DIR, fname) if MARKET_DIR else ''
    src = path if path and os.path.exists(path) else REPO_RAW + fname
    return pd.read_csv(src, index_col='date', parse_dates=True).sort_index()


def read_reference_rate(currency='EUR', start='2005-07-01', end=END):
    """Official BNR reference rate (RON per unit of currency), from the public yearly XML archives."""
    key = (currency, start, end)
    if key in _CACHE:
        return _CACHE[key]
    rows = []
    for y in range(max(int(start[:4]), 2005), int(end[:4]) + 1):
        url = f'https://curs.bnr.ro/files/xml/years/nbrfxrates{y}.xml'
        xml = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla'}),
                                     timeout=60).read().decode()
        for d, body in re.findall(r'<Cube date="([\d-]+)">(.*?)</Cube>', xml, re.S):
            m = re.search(rf'<Rate currency="{currency}"(?: multiplier="\d+")?>([\d.]+)</Rate>', body)
            if m:
                rows.append((d, float(m.group(1))))
    s = pd.DataFrame(rows, columns=['date', 'close']).drop_duplicates('date').set_index('date')['close']
    s.index = pd.to_datetime(s.index)
    _CACHE[key] = s.sort_index().loc[start:end]
    return _CACHE[key]


def load_close(name, start=None, end=END, field=None):
    """Daily closing price of a named series, cleaned with the course conventions."""
    symbol, label, group, field0, start0 = SERIES[name]
    start, field = start or start0, field or field0
    if symbol.startswith('REF:'):
        return read_reference_rate(symbol.split(':')[1], start=start, end=end).rename(name)
    t = read_market(symbol)
    s = (t[field] if field in t.columns else t['close']).loc[start:end]
    s = pd.to_numeric(s, errors='coerce').dropna()
    if group != 'Yield':
        s = s[s > 0]
    if group != 'Crypto':
        s = s[s.index.dayofweek < 5]          # no weekend quotes
        s = s[s.diff() != 0]                  # no holidays filled with the previous price
    s.index.name = 'date'
    return s.rename(name)


def load_ohlc(name, start=None, end=END):
    """Open, high, low, close (and volume) of a series with OHLC data (range-based volatility estimators)."""
    symbol, _, group, _, start0 = SERIES[name]
    t = read_market(symbol).loc[start or start0:end]
    cols = [c for c in ('open', 'high', 'low', 'close', 'volume') if c in t.columns]
    t = t[cols].dropna()
    if group != 'Crypto':
        t = t[t.index.dayofweek < 5]
    return t[(t[['open', 'high', 'low', 'close']] > 0).all(axis=1)] if 'open' in cols else t


def log_returns(name, start=None, end=END, pct=True):
    """Daily log returns r_t = ln P_t - ln P_{t-1} (in % by default), on the series' own calendar."""
    r = np.log(load_close(name, start, end)).diff().dropna()
    return (100 * r if pct else r).rename(name)


def simple_returns(name, start=None, end=END, pct=True):
    """Daily simple returns R_t = P_t / P_{t-1} - 1 (in % by default)."""
    r = load_close(name, start, end).pct_change().dropna()
    return (100 * r if pct else r).rename(name)


def load_panel(names, start=None, end=END, kind='close'):
    """Several series aligned on date: kind = 'close' or 'returns' (NaN where a market does not trade)."""
    f = load_close if kind == 'close' else log_returns
    return pd.concat([f(n, start, end) for n in names], axis=1)


def periods_per_year(r):
    """Average number of observations per calendar year (the actual frequency of the series)."""
    years = (r.index[-1] - r.index[0]).days / 365.25
    return len(r) / years


def manifest():
    """The list of saved series (data/manifest.csv): symbol, name, number of observations, first and last day."""
    p = os.path.join(MARKET_DIR, '..', 'manifest.csv') if MARKET_DIR else ''
    src = p if p and os.path.exists(p) else REPO_RAW.replace('data/market/', 'data/manifest.csv')
    return pd.read_csv(src)


# =============================================================================
# PUBLIC MACRO DATA (online, no key): FRED, Eurostat, statsmodels data sets
# =============================================================================
def read_fred(ids, start=None, end=None):
    """FRED series (St. Louis Fed) from the public fredgraph CSV, e.g. read_fred('UNRATE') or
    read_fred(['GDPC1', 'CPIAUCSL']). Returns a Series (one id) or a DataFrame (several ids)."""
    one = isinstance(ids, str)
    ids = [ids] if one else list(ids)
    out = []
    for sid in ids:
        key = ('fred', sid)
        if key not in _CACHE:
            url = f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}'
            t = pd.read_csv(url, index_col=0, parse_dates=True, na_values='.')
            _CACHE[key] = pd.to_numeric(t.iloc[:, 0], errors='coerce').rename(sid)
        out.append(_CACHE[key])
    df = pd.concat(out, axis=1).loc[start:end]
    df.index.name = 'date'
    return df.iloc[:, 0].dropna() if one else df


def _eurostat_period(p):
    p = str(p)
    if '-Q' in p:
        y, q = p.split('-Q')
        return pd.Timestamp(int(y), 3 * int(q) - 2, 1)
    if '-' in p and len(p) == 7:
        return pd.Timestamp(p + '-01')
    if len(p) == 4:
        return pd.Timestamp(int(p), 1, 1)
    return pd.Timestamp(p)


def read_eurostat(dataset, key, start=None):
    """One Eurostat series from the public SDMX 2.1 API (SDMX-CSV), e.g. Romanian quarterly real GDP,
    seasonally and calendar adjusted, chain-linked volumes (2010) in million EUR:
        read_eurostat('namq_10_gdp', 'Q.CLV10_MEUR.SCA.B1GQ.RO')
    `key` is the dot-separated series key of the dataset (dimensions in the order of the dataset)."""
    url = (f'https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/{dataset}/{key}?format=SDMX-CSV'
           + (f'&startPeriod={start}' if start else ''))
    ck = ('eurostat', url)
    if ck not in _CACHE:
        t = pd.read_csv(url)
        s = pd.Series(pd.to_numeric(t['OBS_VALUE'], errors='coerce').values,
                      index=[_eurostat_period(p) for p in t['TIME_PERIOD']], name=f'{dataset}:{key}')
        s.index.name = 'date'
        _CACHE[ck] = s.sort_index().dropna()
    return _CACHE[ck]


def read_ecb(flow, key, start=None):
    """One series from the ECB Data Portal (public SDMX REST API, CSV), e.g. the monthly USD/EUR reference rate:
        read_ecb('EXR', 'M.USD.EUR.SP00.A')
    or the euro-area HICP annual rate of change: read_ecb('ICP', 'M.U2.N.000000.4.ANR')."""
    url = (f'https://data-api.ecb.europa.eu/service/data/{flow}/{key}?format=csvdata'
           + (f'&startPeriod={start}' if start else ''))
    ck = ('ecb', url)
    if ck not in _CACHE:
        t = pd.read_csv(url)
        s = pd.Series(pd.to_numeric(t['OBS_VALUE'], errors='coerce').values,
                      index=[_eurostat_period(p) for p in t['TIME_PERIOD']], name=f'{flow}:{key}')
        s.index.name = 'date'
        _CACHE[ck] = s.sort_index().dropna()
    return _CACHE[ck]


def load_statsmodels(name):
    """Classic data sets shipped with statsmodels (offline): 'sunspots' (yearly, 1700-2008), 'co2' (weekly,
    Mauna Loa, 1958-2001), 'macrodata' (US quarterly macro, 1959-2009), 'nile' (yearly Nile flow, 1871-1970)."""
    import statsmodels.api as sm
    if name == 'sunspots':
        d = sm.datasets.sunspots.load_pandas().data
        s = d.set_index(pd.to_datetime(d['YEAR'].astype(int).astype(str)))['SUNACTIVITY']
        s.index.name = 'date'
        return s.rename('sunspots')
    if name == 'co2':
        return sm.datasets.co2.load_pandas().data['co2'].rename('co2')
    if name == 'macrodata':
        d = sm.datasets.macrodata.load_pandas().data
        d.index = pd.period_range('1959Q1', periods=len(d), freq='Q').to_timestamp()
        d.index.name = 'date'
        return d
    if name == 'nile':
        d = sm.datasets.nile.load_pandas().data
        s = d.set_index(pd.to_datetime(d['year'].astype(int).astype(str)))['volume']
        s.index.name = 'date'
        return s.rename('nile')
    raise KeyError(f'unknown statsmodels data set: {name}')



# =============================================================================
# ROMANIAN ELECTRICITY LOAD (Energy-Charts, ENTSO-E transparency data): downloaded once, saved in data/energy
# =============================================================================
LOAD_API = 'https://api.energy-charts.info/public_power?country=ro&start={a}&end={b}'
LOAD_START = '2023-01-01'
DATA_RAW = 'https://raw.githubusercontent.com/danpele/AI-Time-Series-Forecasting/main/data/'
DATA_DIR = os.path.normpath(os.path.join(_HERE, '..', '..', 'data'))
UA = {'User-Agent': 'Mozilla/5.0 (compatible; course-data-download)'}


def _get(url, tries=6, timeout=180, headers=None):
    """A public file (no key); retries when the server limits the request rate (HTTP 429)."""
    import time
    import urllib.error
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA if headers is None else headers),
                                          timeout=timeout).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == tries - 1:
                raise
            time.sleep(15 * (k + 1))
        except (TimeoutError, urllib.error.URLError):
            if k == tries - 1:
                raise
            time.sleep(10 * (k + 1))


def download_ro_load(start=LOAD_START, end=None, path=None):
    """Download the Romanian load from Energy-Charts (15-minute values, UTC) up to the last complete day `end`
    (default: yesterday), convert to local time (Europe/Bucharest) and average within each hour. Each local day
    becomes one row of 24 values: on the spring DST day the missing hour is interpolated from its neighbours, on the
    autumn DST day the repeated hour is the mean of its two occurrences. Saves the days x 24 table (MW) as CSV."""
    import json
    end = end or str((pd.Timestamp.now(tz='Europe/Bucharest').normalize() - pd.Timedelta(days=1)).date())
    parts = []
    for m in pd.date_range(pd.Timestamp(start).replace(day=1), end, freq='MS'):      # one request per month
        a = max(start, str(m.date()))
        b = min(end, str((m + pd.offsets.MonthEnd(0)).date()))
        # request one extra day on each side: the API works in UTC, the table in local time
        a0 = str((pd.Timestamp(a) - pd.Timedelta(days=1)).date())
        b0 = str((pd.Timestamp(b) + pd.Timedelta(days=1)).date())
        cache = os.path.join(DATA_DIR, 'energy', '_parts', f'ro_load_{a0}_{b0}.json')   # resumable download
        if os.path.exists(cache):
            raw = open(cache, 'rb').read()
        else:
            raw = _get(LOAD_API.format(a=a0, b=b0))
            os.makedirs(os.path.dirname(cache), exist_ok=True)
            open(cache, 'wb').write(raw)
        d = json.loads(raw)
        load = [x for x in d['production_types'] if x['name'] == 'Load'][0]['data']
        parts.append(pd.Series(load, index=pd.to_datetime(d['unix_seconds'], unit='s', utc=True), dtype=float))
    s = pd.concat(parts).sort_index()
    s = s[~s.index.duplicated()].tz_convert('Europe/Bucharest')
    df = pd.DataFrame({'y': s.values, 'day': s.index.tz_localize(None).normalize(), 'hour': s.index.hour})
    tab = df.groupby(['day', 'hour'])['y'].mean().unstack('hour').loc[start:end]
    tab = tab.interpolate(axis=1, limit_direction='both')
    tab.index.name = 'date'
    tab.columns = [f'h{h:02d}' for h in tab.columns]
    path = path or os.path.join(DATA_DIR, 'energy', 'ro_load_hourly.csv')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tab.round(2).to_csv(path)
    return tab


def ro_load_hourly(unit='GW'):
    """Romanian hourly electricity load, local time: a days x 24 table (columns 0..23), from data/energy (downloaded
    once with download_ro_load if missing), otherwise from the raw GitHub URL of the AITS repository."""
    key = ('ro_load', unit)
    if key in _CACHE:
        return _CACHE[key]
    path = os.path.join(DATA_DIR, 'energy', 'ro_load_hourly.csv')
    if os.path.exists(path):
        tab = pd.read_csv(path, index_col='date', parse_dates=True)
    else:
        try:
            tab = pd.read_csv(DATA_RAW + 'energy/ro_load_hourly.csv', index_col='date', parse_dates=True)
        except Exception:                                   # noqa: BLE001
            tab = download_ro_load(path=path)
    tab.columns = range(24)
    if tab.isna().any().any():                             # a gap inside a day: interpolate along the day, then days
        tab = tab.interpolate(axis=1, limit_direction='both').interpolate(axis=0, limit_direction='both')
    _CACHE[key] = tab / (1000.0 if unit == 'GW' else 1.0)
    return _CACHE[key]


def ro_load_series(unit='GW'):
    """The load as one hourly series (index: local day + hour; 24 values per day, DST days included)."""
    tab = ro_load_hourly(unit)
    s = tab.stack()
    s.index = [d + pd.Timedelta(hours=int(h)) for d, h in s.index]
    return pd.Series(s.values, index=pd.DatetimeIndex(s.index, name='time'), name='load')


FORECAST_API = ('https://api.energy-charts.info/public_power_forecast?country=ro&production_type=load'
                '&forecast_type=day-ahead&start={a}&end={b}')
FORECAST_START = '2025-01-01'


def download_ro_load_forecast(start=FORECAST_START, end=None, path=None):
    """Download the day-ahead load forecast for Romania published by the transmission system operator (Energy-Charts,
    ENTSO-E transparency data; 15-minute values, UTC) and build the same days x 24 table (local time, MW) as
    download_ro_load. `end` defaults to the last day of the saved load. Saves data/energy/ro_load_forecast_hourly.csv."""
    import json
    end = end or str(ro_load_hourly('MW').index[-1].date())
    parts = []
    for m in pd.date_range(pd.Timestamp(start).replace(day=1), end, freq='MS'):      # one request per month
        a = max(start, str(m.date()))
        b = min(end, str((m + pd.offsets.MonthEnd(0)).date()))
        a0 = str((pd.Timestamp(a) - pd.Timedelta(days=1)).date())
        b0 = str((pd.Timestamp(b) + pd.Timedelta(days=1)).date())
        cache = os.path.join(DATA_DIR, 'energy', '_parts', f'ro_load_forecast_{a0}_{b0}.json')   # resumable download
        if os.path.exists(cache):
            raw = open(cache, 'rb').read()
        else:
            raw = _get(FORECAST_API.format(a=a0, b=b0))
            os.makedirs(os.path.dirname(cache), exist_ok=True)
            open(cache, 'wb').write(raw)
        d = json.loads(raw)
        parts.append(pd.Series(d['forecast_values'], index=pd.to_datetime(d['unix_seconds'], unit='s', utc=True), dtype=float))
    s = pd.concat(parts).sort_index()
    s = s[~s.index.duplicated()].tz_convert('Europe/Bucharest')
    df = pd.DataFrame({'y': s.values, 'day': s.index.tz_localize(None).normalize(), 'hour': s.index.hour})
    tab = df.groupby(['day', 'hour'])['y'].mean().unstack('hour').loc[start:end]
    tab = tab.interpolate(axis=1, limit=1, limit_direction='both')   # the missing hour of the spring DST day
    tab.index.name = 'date'
    tab.columns = [f'h{h:02d}' for h in tab.columns]
    path = path or os.path.join(DATA_DIR, 'energy', 'ro_load_forecast_hourly.csv')
    tab.round(2).to_csv(path)
    return tab


def ro_load_forecast_hourly(unit='GW'):
    """Day-ahead load forecast of the Romanian transmission system operator, local time: a days x 24 table (columns
    0..23) from data/energy (or the raw GitHub URL of the AITS repository). Missing values are kept as NaN: a day
    without a complete published forecast is not scored."""
    key = ('ro_load_forecast', unit)
    if key in _CACHE:
        return _CACHE[key]
    path = os.path.join(DATA_DIR, 'energy', 'ro_load_forecast_hourly.csv')
    if os.path.exists(path):
        tab = pd.read_csv(path, index_col='date', parse_dates=True)
    else:
        try:
            tab = pd.read_csv(DATA_RAW + 'energy/ro_load_forecast_hourly.csv', index_col='date', parse_dates=True)
        except Exception:                                   # noqa: BLE001
            tab = download_ro_load_forecast(path=path)
    tab.columns = range(24)
    _CACHE[key] = tab / (1000.0 if unit == 'GW' else 1.0)
    return _CACHE[key]


def orthodox_easter(y):
    """Orthodox Easter (Gregorian date): Meeus' Julian algorithm plus 13 days (valid 1900-2099)."""
    a, b, c = y % 4, y % 7, y % 19
    d = (19 * c + 15) % 30
    e = (2 * a + 4 * b - d + 34) % 7
    mo, da = divmod(d + e + 114, 31)
    return pd.Timestamp(y, mo, da + 1) + pd.Timedelta(days=13)


def ro_holidays(years):
    """Romanian public holidays: fixed dates, Orthodox Good Friday, Easter and Pentecost (Sunday and Monday)."""
    out = []
    for y in years:
        fixed = ['01-01', '01-02', '01-24', '05-01', '06-01', '08-15', '11-30', '12-01', '12-25', '12-26']
        fixed += ['01-06', '01-07'] if y >= 2024 else []
        out += [pd.Timestamp(f'{y}-{m}') for m in fixed]
        e = orthodox_easter(y)
        out += [e + pd.Timedelta(days=k) for k in (-2, 0, 1, 49, 50)]
    return pd.DatetimeIndex(sorted(set(out)))


# =============================================================================
# FRED-MD (McCracken and Ng 2016) and ALFRED real-time vintages
# =============================================================================
FREDMD_PAGE = 'https://www.stlouisfed.org/research/economists/mccracken/fred-databases'
FREDMD_URL = 'https://www.stlouisfed.org/-/media/project/frbstl/stlouisfed/research/fred-md/monthly/{v}-md.csv'
# FRED-MD series that are published on FRED under the same mnemonic, with the transformation code of McCracken and
# Ng (2016, Appendix): 1 level, 2 first difference, 4 log, 5 first difference of the log, 6 second difference of the
# log, 7 first difference of the growth rate. Used only when the official file of the vintage is not in data/fredmd.
FREDMD_ON_FRED = {
    # output and income
    'RPI': 5, 'W875RX1': 5, 'INDPRO': 5, 'IPFPNSS': 5, 'IPFINAL': 5, 'IPCONGD': 5, 'IPDCONGD': 5, 'IPNCONGD': 5,
    'IPBUSEQ': 5, 'IPMAT': 5, 'IPDMAT': 5, 'IPNMAT': 5, 'IPMANSICS': 5, 'IPB51222S': 5, 'IPFUELS': 5, 'CUMFNS': 2,
    # labour market
    'CLF16OV': 5, 'CE16OV': 5, 'UNRATE': 2, 'UEMPMEAN': 2, 'UEMPLT5': 5, 'UEMP5TO14': 5, 'UEMP15OV': 5,
    'UEMP15T26': 5, 'UEMP27OV': 5, 'PAYEMS': 5, 'USGOOD': 5, 'CES1021000001': 5, 'USCONS': 5, 'MANEMP': 5,
    'DMANEMP': 5, 'NDMANEMP': 5, 'SRVPRD': 5, 'USTPU': 5, 'USWTRADE': 5, 'USTRADE': 5, 'USFIRE': 5, 'USGOVT': 5,
    'CES0600000007': 1, 'AWOTMAN': 2, 'AWHMAN': 1, 'CES0600000008': 6, 'CES2000000008': 6, 'CES3000000008': 6,
    # housing
    'HOUST': 4, 'HOUSTNE': 4, 'HOUSTMW': 4, 'HOUSTS': 4, 'HOUSTW': 4, 'PERMIT': 4, 'PERMITNE': 4, 'PERMITMW': 4,
    'PERMITS': 4, 'PERMITW': 4,
    # consumption, orders, inventories
    'DPCERA3M086SBEA': 5, 'UMCSENT': 2,
    # money and credit
    'M1SL': 6, 'M2SL': 6, 'M2REAL': 5, 'BOGMBASE': 6, 'TOTRESNS': 6, 'BUSLOANS': 6, 'REALLN': 6, 'NONREVSL': 6,
    'DTCOLNVHFNM': 6, 'DTCTHFNM': 6, 'INVEST': 6,
    # interest rates and spreads (spreads built below)
    'FEDFUNDS': 2, 'TB3MS': 2, 'TB6MS': 2, 'GS1': 2, 'GS5': 2, 'GS10': 2, 'AAA': 2, 'BAA': 2,
    # exchange rates
    'EXSZUS': 5, 'EXJPUS': 5, 'EXUSUK': 5, 'EXCAUS': 5,
    # prices
    'WPSFD49207': 6, 'WPSFD49502': 6, 'WPSID61': 6, 'WPSID62': 6, 'PPICMM': 6, 'CPIAUCSL': 6, 'CPIAPPSL': 6,
    'CPITRNSL': 6, 'CPIMEDSL': 6, 'CUSR0000SAC': 6, 'CUSR0000SAD': 6, 'CUSR0000SAS': 6, 'CPIULFSL': 6,
    'CUSR0000SA0L2': 6, 'CUSR0000SA0L5': 6, 'PCEPI': 6, 'DDURRG3M086SBEA': 6, 'DNDGRG3M086SBEA': 6,
    'DSERRG3M086SBEA': 6,
}
FREDMD_SPREADS = {'TB3SMFFM': ('TB3MS', 'FEDFUNDS'), 'TB6SMFFM': ('TB6MS', 'FEDFUNDS'), 'T1YFFM': ('GS1', 'FEDFUNDS'),
                  'T5YFFM': ('GS5', 'FEDFUNDS'), 'T10YFFM': ('GS10', 'FEDFUNDS'), 'AAAFFM': ('AAA', 'FEDFUNDS'),
                  'BAAFFM': ('BAA', 'FEDFUNDS')}                 # spreads: code 1


def _read_fredmd_csv(path):
    """The official FRED-MD layout: first column sasdate, second row 'Transform:' with the codes."""
    raw = pd.read_csv(path)
    codes = raw.iloc[0, 1:].astype(float).astype(int)
    df = raw.iloc[1:].copy()
    df = df[df['sasdate'].notna()]
    df.index = pd.to_datetime(df.pop('sasdate'), format='%m/%d/%Y')
    df.index.name = 'date'
    return df.apply(pd.to_numeric, errors='coerce').dropna(how='all'), codes


def fredmd(vintage=None):
    """FRED-MD monthly panel and its transformation codes: (levels DataFrame, codes Series).
    Looks for data/fredmd/<vintage>-md.csv (the official file of the St. Louis Fed, FREDMD_PAGE); without a vintage, the
    newest file there. If none is saved it downloads the vintage (copy in this repository, else the official URL,
    saved once); if both downloads fail, it assembles the
    FRED-MD series published on FRED under the same mnemonic (FREDMD_ON_FRED, with the McCracken-Ng codes) and saves
    them in the same layout as data/fredmd/fred-md-from-fred.csv."""
    import glob
    key = ('fredmd', vintage)
    if key in _CACHE:
        return _CACHE[key]
    d = os.path.join(DATA_DIR, 'fredmd')
    os.makedirs(d, exist_ok=True)
    files = sorted(glob.glob(os.path.join(d, f'{vintage}-md.csv' if vintage else '*-md.csv')))
    if not files and vintage:                         # the saved copy of this repository, then the official file
        for u in (DATA_RAW + f'fredmd/{vintage}-md.csv', FREDMD_URL.format(v=vintage)):
            try:
                open(os.path.join(d, f'{vintage}-md.csv'), 'wb').write(_get(u, tries=1, timeout=90, headers={}))
                files = [os.path.join(d, f'{vintage}-md.csv')]
                break
            except Exception:                               # noqa: BLE001
                files = []
    if not files:
        path = os.path.join(d, 'fred-md-from-fred.csv')
        if not os.path.exists(path):
            _fredmd_from_fred(path)
        files = [path]
    _CACHE[key] = _read_fredmd_csv(files[-1])
    return _CACHE[key]


def _fredmd_from_fred(path, start='1959-01-01'):
    cols, missing = [], []
    for sid in FREDMD_ON_FRED:
        part = os.path.join(os.path.dirname(path), '_parts', f'{sid}.csv')     # resumable download
        if not os.path.exists(part):
            try:
                t = pd.read_csv(io.BytesIO(_get(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}',
                                                tries=4, timeout=60, headers={})))
            except Exception as e:                             # noqa: BLE001
                missing.append(f'{sid} ({e})')
                continue
            os.makedirs(os.path.dirname(part), exist_ok=True)
            t.to_csv(part, index=False)
        t = pd.read_csv(part, index_col=0, parse_dates=True, na_values='.')
        cols.append(pd.to_numeric(t.iloc[:, 0], errors='coerce').rename(sid))
    if missing:
        raise RuntimeError('FRED-MD series not downloaded (run again): ' + ', '.join(missing))
    X = pd.concat(cols, axis=1)
    X.index = pd.DatetimeIndex(X.index)
    X = X.resample('MS').mean().loc[start:]               # weekly or daily FRED series -> monthly means
    for k, (a, b) in FREDMD_SPREADS.items():
        if a in X.columns and b in X.columns:
            X[k] = X[a] - X[b]
    codes = {**{k: v for k, v in FREDMD_ON_FRED.items() if k in X.columns}, **{k: 1 for k in FREDMD_SPREADS}}
    out = X.copy()
    out.index = out.index.strftime('%-m/%-d/%Y')
    out.index.name = 'sasdate'
    codes = {k: v for k, v in codes.items() if k in out.columns}
    head = pd.DataFrame([codes], index=['Transform:'])[out.columns]
    pd.concat([head, out]).to_csv(path, index_label='sasdate')


def fredmd_transform(X, codes):
    """Stationarity transformations of McCracken and Ng (2016): 1 x, 2 dx, 3 d2x, 4 log x, 5 dlog x, 6 d2log x,
    7 d(x_t / x_{t-1} - 1)."""
    out = {}
    for c in X.columns:
        x, k = X[c].astype(float), int(codes[c])
        if k in (4, 5, 6):
            x = np.log(x.where(x > 0))
        out[c] = {1: x, 2: x.diff(), 3: x.diff().diff(), 4: x, 5: x.diff(), 6: x.diff().diff(),
                  7: (x / x.shift(1) - 1).diff()}[k]
    return pd.DataFrame(out, index=X.index)


def read_alfred(sid, vintage_date):
    """One real-time vintage of a FRED series: the values as published on `vintage_date` (ALFRED, St. Louis Fed)."""
    key = ('alfred', sid, vintage_date)
    if key not in _CACHE:
        url = f'https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={sid}&vintage_date={vintage_date}'
        t = pd.read_csv(io.BytesIO(_get(url, tries=4, timeout=60, headers={})), index_col=0, parse_dates=True,
                        na_values='.')
        _CACHE[key] = pd.to_numeric(t.iloc[:, 0], errors='coerce').dropna().rename(sid)
    return _CACHE[key]
