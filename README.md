# Inverse-Volatility Multi-Asset Portfolio: Streamlit app

Optional application for the **2270 Financial Modeling** group assignment, **Group P**.

- **Live app:** https://inverse-vol-portfolio.streamlit.app
- **GitHub repository:** https://github.com/marianasgds15/Financial-Modelling-App
- **Notebook and prospectus:** submitted on Moodle. The app uses the same strategy, data and
  calculations as the notebook.

## How the app meets the assignment

| Requirement for the optional app | Where |
|---|---|
| A simple app around the same strategy | The inverse-volatility portfolio of the prospectus, with the same five ETFs, rule and benchmarks |
| The user can change a meaningful assumption and see the performance and the benchmark comparison | The ETFs, the volatility window, the transaction cost, the benchmark and the backtest period (below); every tab updates |
| Calculations consistent with the notebook | `strategy.py` uses the notebook's code; the default settings give the notebook's results (see "Consistent with the notebook") |
| Deployed on Streamlit and source code on GitHub | Links above |
| Source code, dependencies and run instructions in the repository | `app.py` and `strategy.py`, `requirements.txt`, "Run it locally" |

## The strategy

The portfolio holds five ETFs: SPY (US stocks), EFA (developed-market stocks outside the US), IEF
(US Treasury bonds, 7–10 years), GLD (gold) and VNQ (US real estate). At the end of each month every
ETF gets a weight proportional to 1 / volatility, where volatility is the standard deviation of its
daily returns over the previous 12 months (252 trading days). The weights are held during the next
month, so only information available at the time is used. The portfolio is rebalanced monthly, and
each dollar traded costs 0.10% (10 bp). The main benchmark is the 60/40 portfolio (60% SPY, 40% IEF).

## What you can change

The ETFs are chosen with the switches in the Overview tab; the other assumptions are in the sidebar.

| Assumption | Notebook value | Range in the app |
|---|---|---|
| ETFs in the portfolio | all five | any two or more |
| Volatility window | 12 months (252 trading days) | 1–12 months |
| Transaction cost | 10 bp (0.10%) per dollar traded | 0–100 bp |
| Benchmark | 60/40 (60% SPY, 40% IEF) | 60/40, equal weight (the selected ETFs), 100% SPY |
| Backtest period | Jan 2006 – Dec 2025 | any period of 3 or more calendar years within it |

"Reset to notebook settings" in the sidebar restores the notebook values.

## What each tab shows

A summary card at the top shows what an amount invested in January 2006 (default $1) grew to, the
average return per year and the difference from the benchmark.

| Tab | Content | In the prospectus |
|---|---|---|
| Overview | Average return, volatility, Sharpe ratio and maximum drawdown against the benchmark; growth of the amount invested, net of costs, for the strategy and the benchmark, both starting at the same value; the five ETFs with their average return, last year's return and latest weight | Table 1, Figure 2 |
| Who is it for | The target client (private investors saving for long-term goals such as retirement, 10+ year horizon, moderate attitude to risk), who the portfolio suits and does not suit, a short fit check and answers to frequently asked questions | Section 2 |
| Holdings | The latest weights, the weights held each month, how an amount would be split across the ETFs, and the role and average weight of each ETF | Table 2, Figure 1 |
| Risk | Drawdowns (loss from the previous peak) and calendar-year returns | Figure 3, Table 5 |
| Performance | Average return, CAGR, volatility, Sharpe ratio, maximum drawdown, worst month, alpha, beta (monthly, not annualised) and information ratio, net of costs, each with a short explanation; turnover and transaction costs | Table 3, Section 6 |
| Method | Data sources, the allocation rule and rebalancing | Sections 3 and 4 |

## Consistent with the notebook

`strategy.py` contains the notebook's code for the data download, the inverse-volatility weights,
the backtest with transaction costs and the performance measures, with the same formulas. Only two
technical details differ: the backtest dates are arguments, so that the user can change them, and
the FRED file is downloaded with explicit security certificates, so that it also works outside
Google Colab (the data are the same).

With the default settings the app gives the notebook's results (notebook §6 and §7, prospectus
Tables 1 and 3):

| Jan 2006 – Dec 2025, net of costs | Inverse-volatility | 60/40 |
|---|---|---|
| Average return (% p.a.) | 6.90 | 8.30 |
| Volatility (% p.a.) | 8.35 | 9.23 |
| Sharpe ratio | 0.63 | 0.72 |
| Maximum drawdown (%) | 19.85 | 29.50 |
| Alpha vs 60/40 (% p.a.) | 0.11 | – |
| Beta vs 60/40 (monthly) | 0.77 | – |
| Information ratio vs 60/40 | -0.29 | – |
| Value of $1 invested at the end of 2005 | 3.69 | 4.81 |

## Data

- **ETF prices:** Yahoo Finance via `yfinance`, daily, `auto_adjust=True` (adjusted for dividends and
  splits, so returns are total returns), 1 Dec 2004 – 31 Dec 2025.
- **Risk-free rate:** 3-month Treasury bill, FRED series TB3MS, divided by 12 and lagged one month.

As in the notebook, the data are downloaded through these APIs, with no data files: once when the app
starts, then kept in memory. Yahoo Finance revises adjusted prices slightly over time, so the last
decimal of a few figures can differ between downloads, in the app as in the notebook.

## Run it locally

The easiest way to see the app is the live link above. To run it on your own computer, with
Python 3.12 or newer:

```bash
git clone https://github.com/marianasgds15/Financial-Modelling-App.git
cd Financial-Modelling-App
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

These commands download the project, create a separate Python environment for it (`.venv`), switch to
that environment, install the packages the app needs and start the app. On Windows, use
`.venv\Scripts\activate` instead of `source .venv/bin/activate`. The app opens in your browser at
http://localhost:8501.

## Files

| File | Content |
|---|---|
| `app.py` | The interface: sidebar, summary card, tabs, charts and tables |
| `strategy.py` | All calculations, from the notebook |
| `requirements.txt` | Python packages, with the versions we tested |
| `style.css` | The app's look (summary card, tabs, cards); no calculations |
| `.streamlit/config.toml` | The basic theme: main colours and font |

## Use of generative AI

We used Claude Code to turn the notebook's code into this Streamlit app. We checked its output by
confirming that the default settings reproduce the notebook's results and by testing every control
in the app.
