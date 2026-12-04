"""Calculations of the inverse-volatility strategy.

Every function here is copied from the group notebook (InverseVol_Notebook.ipynb) so that the
app and the notebook give the same numbers. Two changes: the backtest start and end are passed as
arguments instead of being global variables, so the user can change them in the app, and the data
are read from the saved copy in data/ (see save_data.py) instead of being downloaded every time.
"""

import io
import ssl
import urllib.request
from pathlib import Path

import certifi
import numpy as np
import pandas as pd
import yfinance as yf

# ---- Notebook defaults (notebook section 1) -------------------------------------------------
TICKERS = ['SPY', 'EFA', 'IEF', 'GLD', 'VNQ']
ASSET_NAMES = {
    'SPY': 'US stocks (S&P 500)',
    'EFA': 'Developed-market stocks ex-US',
    'IEF': 'US Treasuries 7-10y',
    'GLD': 'Gold',
    'VNQ': 'US real estate (REITs)',
}
DATA_START = '2004-12-01'    # first daily price (GLD started trading on 18 Nov 2004)
DATA_END = '2026-01-01'      # yfinance excludes the end date, so the last price is 31 Dec 2025
BACKTEST_START = '2006-01'
BACKTEST_END = '2025-12'
VOL_MONTHS = 12
DAYS_PER_MONTH = 21
COST = 0.0010                # 10 basis points per unit of turnover


# ---- Data (notebook section 2) --------------------------------------------------------------
# Saved copy of the data used in the prospectus. Yahoo Finance revises adjusted prices slightly
# over time, so a new download can change the last decimal of a few figures; the saved copy keeps
# the app's numbers exactly as in the prospectus and lets it run without Yahoo Finance.
DATA_DIR = Path(__file__).parent / 'data'
PRICES_FILE = DATA_DIR / 'prices.csv'     # daily adjusted closing prices, 1 Dec 2004 – 31 Dec 2025
TBILL_FILE = DATA_DIR / 'tbill.csv'       # FRED TB3MS, monthly, % per year


def load_prices(tickers=TICKERS, start=DATA_START, end=DATA_END, download=False):
    """Daily adjusted closing prices from Yahoo Finance (total returns, as in the notebook).

    Read from data/prices.csv unless download=True (or the file is missing).
    """
    if not download and PRICES_FILE.exists():
        return pd.read_csv(PRICES_FILE, index_col=0, parse_dates=True)[list(tickers)]
    data = yf.download(tickers, start=start, end=end, interval='1d',
                       auto_adjust=True, progress=False)
    prices = data['Close'][list(tickers)]
    if prices.empty or prices.isna().all().any():
        raise RuntimeError('Yahoo Finance returned no data for some tickers.')
    return prices


def download_tbill():
    """The TB3MS series as FRED publishes it (monthly, % per year)."""
    url = ('https://fred.stlouisfed.org/graph/fredgraph.csv?id=TB3MS'
           '&cosd=2004-12-01&coed=2025-12-01')
    # Use certifi's certificates so the HTTPS download works on any computer (the python.org
    # installer on macOS ships without certificates, which makes pd.read_csv(url) fail).
    context = ssl.create_default_context(cafile=certifi.where())
    with urllib.request.urlopen(url, context=context, timeout=30) as response:
        return pd.read_csv(io.BytesIO(response.read()), index_col=0, parse_dates=True)


def load_risk_free(download=False):
    """3-month T-bill rate (FRED TB3MS), monthly decimal, using last month's rate.

    Read from data/tbill.csv unless download=True (or the file is missing).
    """
    if not download and TBILL_FILE.exists():
        tbill = pd.read_csv(TBILL_FILE, index_col=0, parse_dates=True)
    else:
        tbill = download_tbill()
    tbill.index = tbill.index.to_period('M')
    rf = tbill['TB3MS'] / 100 / 12
    return rf.shift(1)


# ---- Returns (notebook section 3) -----------------------------------------------------------
def make_returns(prices):
    daily_rets = prices.pct_change().dropna()
    monthly_prices = prices.resample('ME').last()
    monthly_prices.index = monthly_prices.index.to_period('M')
    monthly_rets = monthly_prices.pct_change()
    return daily_rets, monthly_rets


# ---- Allocation rule (notebook section 4) ---------------------------------------------------
def inverse_vol_weights(daily_rets, vol_months=VOL_MONTHS):
    """Weights decided at the end of each month, proportional to 1 / volatility."""
    window = vol_months * DAYS_PER_MONTH
    vol = daily_rets.rolling(window).std()
    vol = vol.resample('ME').last()
    vol.index = vol.index.to_period('M')
    inv_vol = 1 / vol
    weights = inv_vol.div(inv_vol.sum(axis=1), axis=0)
    return weights.dropna()


def fixed_weights(index, columns, allocation):
    """Constant target weights, e.g. {'SPY': 0.6, 'IEF': 0.4} (notebook section 5)."""
    w = pd.DataFrame(0.0, index=index, columns=columns)
    for ticker, share in allocation.items():
        w[ticker] = share
    return w


# ---- Backtest (notebook section 5) ----------------------------------------------------------
def backtest(target_weights, rets, cost, start=BACKTEST_START, end=BACKTEST_END):
    w_held = target_weights.shift(1)                          # weights held in month t (decided at the end of t-1)
    gross = (w_held * rets).sum(axis=1)                       # portfolio return in month t
    w_drift = w_held * (1 + rets)                             # weights move with prices during the month...
    w_drift = w_drift.div(w_drift.sum(axis=1), axis=0)        # ...and are rescaled to sum to 1
    turnover = (target_weights - w_drift).abs().sum(axis=1)   # trading needed to go back to the target weights
    net = gross - cost * turnover
    result = pd.DataFrame({'gross': gross, 'turnover': turnover, 'net': net})
    return result.loc[start:end]


# ---- Performance measures (notebook section 7) ----------------------------------------------
def performance(r, rf, bench=None):
    rf = rf.loc[r.index]
    ex = r - rf
    wealth = (1 + r).cumprod()
    peak = np.maximum(wealth.cummax(), 1)

    alpha = beta = ir = np.nan
    if bench is not None:
        ex_b = bench - rf
        beta = ex.cov(ex_b) / ex_b.var()          # monthly beta (not annualised)
        alpha = 12 * (ex.mean() - beta * ex_b.mean())
        active = r - bench
        ir = 12 * active.mean() / (np.sqrt(12) * active.std())

    return pd.Series({
        'Avg. return (% p.a.)': 12 * r.mean() * 100,
        'CAGR (% p.a.)': (wealth.iloc[-1] ** (12 / len(r)) - 1) * 100,
        'Volatility (% p.a.)': np.sqrt(12) * r.std() * 100,
        'Sharpe ratio': 12 * ex.mean() / (np.sqrt(12) * ex.std()),
        'Max drawdown (%)': (1 - wealth / peak).max() * 100,
        'Worst month (%)': r.min() * 100,
        'Alpha (% p.a.)': alpha * 100,
        'Beta (monthly)': beta,
        'Information ratio': ir,
    })


def growth_of_one(returns):
    """Value of $1 invested, with an added starting value of 1 one month before the first return."""
    growth = (1 + returns).cumprod()
    start = pd.DataFrame(1.0, index=[growth.index[0] - 1], columns=growth.columns)
    return pd.concat([start, growth])


# ---- Everything the app needs, for one set of assumptions -----------------------------------
BENCHMARKS = {
    '60/40 (60% SPY, 40% IEF)': {'SPY': 0.6, 'IEF': 0.4},
    'Equal weight (selected ETFs)': None,      # filled in with the selected ETFs
    '100% SPY': {'SPY': 1.0},
}


def run(prices, rf, tickers=TICKERS, vol_months=VOL_MONTHS, cost=COST,
        start=BACKTEST_START, end=BACKTEST_END, benchmark='60/40 (60% SPY, 40% IEF)'):
    daily_rets, monthly_rets = make_returns(prices)           # all five ETFs (benchmarks may need them)
    weights = inverse_vol_weights(daily_rets[tickers], vol_months)
    strategy = backtest(weights, monthly_rets[tickers], cost, start, end)

    alloc = BENCHMARKS[benchmark] or {t: 1 / len(tickers) for t in tickers}
    w_bench = fixed_weights(weights.index, list(prices.columns), alloc)
    bench = backtest(w_bench, monthly_rets, cost, start, end)

    held = weights.shift(1).loc[start:end]
    return {
        'strategy': strategy,
        'bench': bench,
        'held': held,
        'table': pd.DataFrame({
            'Inverse-vol (net)': performance(strategy['net'], rf, bench['net']),
            'Inverse-vol (gross)': performance(strategy['gross'], rf, bench['gross']),
            'Benchmark (net)': performance(bench['net'], rf),
        }),
    }
