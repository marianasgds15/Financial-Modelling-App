# Inverse-Volatility Multi-Asset Portfolio: Streamlit app

Application for the **2270 Financial Modeling** group assignment (Group P).

- **Live app:** https://inverse-vol-portfolio.streamlit.app
- **GitHub repository:** https://github.com/marianasgds15/Financial-Modelling-App
- **Notebook:** InverseVol_Notebook.ipynb 

## What the app does

The portfolio holds five ETFs (SPY, EFA, IEF, GLD, VNQ). At the end of each month every ETF gets a weight
proportional to 1 / volatility, where volatility is measured on its past daily returns. The weights are
held during the next month, so only information available at the time is used. Rebalancing is monthly
and costs are charged per unit of turnover.

You choose the ETFs with the switches at the top of the Overview tab and change the other
assumptions in the sidebar. Every tab updates:

| Assumption | Notebook value | Range in the app |
|---|---|---|
| ETFs in the portfolio | all five | any two or more |
| Volatility window | 12 months (252 trading days) | 1–12 months |
| Transaction cost | 10 bp (0.10%) of every amount traded | 0–100 bp |
| Benchmark | 60/40 (60% SPY, 40% IEF) | 60/40, equal weight, 100% SPY |
| Backtest period | Jan 2006 – Dec 2025 | any sub-period of 3+ years |

At the top, a summary card shows what the amount you invest (default $1, also editable in the
Holdings tab) grew to, the average yearly return (as in Table 1 of the prospectus) and the difference from the benchmark. The four headline measures
in Overview have a ⓘ tooltip that explains them. The results are split into tabs:

| Tab | What it shows |
|---|---|
| Overview | The ETF list (asset class, average return, last year's return and current weight, with a switch to include each ETF); average return, volatility, Sharpe ratio and maximum drawdown against the benchmark; growth of the amount invested for the strategy and the benchmark (both starting at the same amount) |
| Who is it for | The target client (private investors saving for long-term goals such as retirement, 10+ year horizon, moderate attitude to risk), what the backtest means for them, and who the portfolio suits and does not suit, a fit check, and short answers to frequently asked questions |
| Holdings | The latest allocation, weights over time, and how an amount you choose would be split across the ETFs; the role of each ETF |
| Risk | Drawdowns (loss from the previous peak) and calendar-year returns |
| Performance | All measures, net of costs, for the strategy and the benchmark: annualised average return, CAGR, volatility, Sharpe ratio, maximum drawdown, worst month, alpha, beta (monthly, not annualised) and information ratio, each with an ⓘ that explains it; turnover and transaction costs |
| Method | Data sources, the allocation rule, rebalancing and limitations |

The client text is in the `CLIENT` block at the top of `app.py`, so it is easy to keep in line with
Section 2 of the prospectus.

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

## Data

- ETF prices: Yahoo Finance via `yfinance`, daily, `auto_adjust=True` (dividends and splits included), 1 Dec 2004 – 31 Dec 2025.
- Risk-free rate: 3-month Treasury bill, FRED series TB3MS (last month's rate, converted to a monthly rate).

The app does not download the data: it reads a saved copy in the `data/` folder (`prices.csv` and
`tbill.csv`), the same data as in the prospectus. This keeps every number exactly as in the prospectus and
lets the app run even when Yahoo Finance is unavailable. Yahoo Finance revises adjusted prices slightly
over time, so a new download can change the last decimal of a few figures (for example, the 60/40
volatility is 9.225…, which can round to 9.22 or 9.23). `python save_data.py` downloads the data again
and replaces the saved copy.

## Run it locally

The easiest way to see the app is the live link above. To run it on your own computer:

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
| `app.py` | Streamlit interface (sidebar assumptions, charts, tables) |
| `strategy.py` | All calculations, copied from the notebook |
| `data/prices.csv`, `data/tbill.csv` | Saved copy of the data (ETF prices, T-bill rate) |
| `save_data.py` | Downloads the data again and replaces the saved copy |
| `check_against_notebook.py` | Checks that the app reproduces the notebook's numbers |
| `requirements.txt` | Python packages, with the versions we tested |
| `style.css` | The app's custom look (summary card, tabs, cards); no calculations |
| `.streamlit/config.toml` | The basic theme: main colours and font |

## Use of generative AI

The app was written with the help of Claude Code and it was used to turn the notebook's code
into a Streamlit app. We checked the output by confirming that the default settings reproduce the
notebook's results and by testing every control in the app.

