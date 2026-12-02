# Inverse-Volatility Multi-Asset Portfolio: Streamlit app

 Application for the **2270 Financial Modeling** group assignment (Moodle group: []).

- **Live app:** [STREAMLIT APP URL]
- **Notebook:** InverseVol_Notebook.ipynb (submitted on Moodle with the prospectus)

## What the app does

The app opens with **who the portfolio is for**: cautious retail investors (and their wealth managers) with a horizon of 5+ years and low-to-moderate risk tolerance, what the portfolio holds, and who it does not suit. The text is in the `CLIENT` block at the top of `app.py`, so it is easy to keep in line with Section 2 of the prospectus.


The portfolio holds five ETFs (SPY, EFA, IEF, GLD, VNQ). At the end of each month every ETF gets a weight
proportional to 1 / volatility, where volatility is measured on its past daily returns. The weights are
held during the next month, so only information available at the time is used. Rebalancing is monthly
and costs are charged per unit of turnover.

You can change these assumptions in the sidebar:

| Assumption | Notebook value | Range in the app |
|---|---|---|
| ETFs in the portfolio | all five | any two or more |
| Volatility window | 12 months (252 trading days) | 1–12 months |
| Transaction cost | 10 bp per unit of turnover | 0–100 bp |
| Benchmark | 60/40 (60% SPY, 40% IEF) | 60/40, equal weight, 100% SPY |
| Backtest period | Jan 2006 – Dec 2025 | any sub-period of 3+ years |

For each choice the app shows the growth of $1 against the benchmark (both starting at 1). It also shows
annualised average return, CAGR, volatility, Sharpe ratio, maximum drawdown, alpha, beta (monthly, not
annualised) and information ratio, plus the weights, drawdowns, calendar-year returns and turnover and costs.

## Consistent with the notebook

`strategy.py` contains the notebook's functions (`backtest`, `performance`, the inverse-volatility rule
and the data download) copied without changes. The only difference is that the backtest dates are
arguments. With the default settings the app reproduces the notebook's results:

| Inverse-volatility portfolio (net of costs), Jan 2006 – Dec 2025 | Notebook and app |
|---|---|
| Average return (% p.a.) | 6.90 |
| Volatility (% p.a.) | 8.35 |
| Sharpe ratio | 0.63 |
| Maximum drawdown (%) | 19.85 |
| Alpha vs 60/40 (% p.a.) | 0.11 |
| Beta vs 60/40 (monthly) | 0.77 |
| Information ratio vs 60/40 | -0.29 |
| Value of $1 at the end | 3.69 (60/40 benchmark: 4.81) |


To check this yourself, run `python check_against_notebook.py`. It also checks the notebook's
robustness rows (3-month window, without gold, 50 bp costs).

*Note:* Yahoo Finance revises adjusted prices over time, so the last decimal of a few numbers can differ
between downloads. For example, the 60/40 volatility is 9.2249997…, which rounds to 9.22 or 9.23.

## Data

- ETF prices: Yahoo Finance via `yfinance`, daily, `auto_adjust=True` (dividends and splits included), 1 Dec 2004 – 31 Dec 2025.
- Risk-free rate: 3-month Treasury bill, FRED series TB3MS (last month's rate, converted to a monthly rate).

The data are downloaded once when the app starts and then cached.

## Run it locally

The easiest way to see the app is the live link above. To run it on your own computer
(Python 3.11 or newer; we tested with 3.12):

```bash
git clone [GITHUB REPOSITORY URL]
cd inverse-vol-portfolio
python3 -m venv .venv              # create a separate environment for this project
source .venv/bin/activate          # switch to it (Windows: .venv\Scripts\activate)
pip install -r requirements.txt    # install the packages the app needs
streamlit run app.py               # start the app
```

The app opens in your browser at http://localhost:8501.

## Files

| File | Content |
|---|---|
| `app.py` | Streamlit interface (sidebar assumptions, charts, tables) |
| `strategy.py` | All calculations, copied from the notebook |
| `check_against_notebook.py` | Checks that the app reproduces the notebook's numbers |
| `requirements.txt` | Python packages, with the versions we tested |

## Use of generative AI

The app was written with the help of Claude Code and it was used to turn the notebook's code
into a Streamlit app. We checked the output by confirming that the default settings reproduce the
notebook's results and by testing every control in the app.

