"""Streamlit app: Inverse-Volatility Multi-Asset Portfolio (2270 Financial Modeling).

Run locally:  streamlit run app.py
All calculations live in strategy.py and are copied from the group notebook.
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import strategy as s

st.set_page_config(page_title='Inverse-Volatility Portfolio', page_icon='📈', layout='wide')

BLUE, ORANGE, GREY = '#1f77b4', '#ff7f0e', '#7f7f7f'
DEFAULTS = {'tickers': s.TICKERS, 'vol_months': s.VOL_MONTHS, 'cost_bp': int(s.COST * 10000),
            'benchmark': '60/40 (60% SPY, 40% IEF)', 'years': (2006, 2025), 'show_spy': True}


# ---- Data (downloaded once, then cached) ----------------------------------------------------
@st.cache_data(show_spinner='Downloading prices from Yahoo Finance and the T-bill rate from FRED...')
def get_data():
    return s.load_prices(), s.load_risk_free()


try:
    prices, rf = get_data()
except Exception as e:   # Yahoo Finance sometimes rate-limits cloud servers
    st.error(f'Could not download the data ({e}). Please wait a minute and reload the page.')
    st.stop()


# ---- Sidebar: the assumptions the user can change -------------------------------------------
for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)


def reset():
    for key, value in DEFAULTS.items():
        st.session_state[key] = value


with st.sidebar:
    st.header('Assumptions')
    tickers = st.multiselect('ETFs in the portfolio', s.TICKERS, key='tickers',
                             format_func=lambda t: f'{t} – {s.ASSET_NAMES[t]}',
                             help='The inverse-volatility rule is applied to the ETFs you keep.')
    vol_months = st.slider('Volatility window (months)', 1, 12, key='vol_months',
                           help='Past daily returns used to measure each ETF\'s volatility '
                                '(12 months = 252 trading days).')
    cost_bp = st.slider('Transaction cost (basis points per unit of turnover)', 0, 100, step=5,
                        key='cost_bp')
    benchmark = st.selectbox('Benchmark', list(s.BENCHMARKS), key='benchmark',
                             help='Alpha, beta and the information ratio are measured against it. '
                                  'Benchmarks are also rebalanced monthly and pay the same cost.')
    years = st.slider('Backtest period', 2006, 2025, key='years')
    show_spy = st.checkbox('Show 100% SPY as a reference in the chart', key='show_spy')
    st.button('Reset to notebook settings', on_click=reset, width='stretch')

if len(tickers) < 2:
    st.warning('Select at least two ETFs.')
    st.stop()
if years[1] - years[0] < 2:
    st.warning('Choose a backtest period of at least three calendar years.')
    st.stop()

start, end = f'{years[0]}-01', f'{years[1]}-12'
cost = cost_bp / 10000
tickers = [t for t in s.TICKERS if t in tickers]     # keep the notebook's ticker order
res = s.run(prices, rf, tickers, vol_months, cost, start, end, benchmark)
strat, bench, held, table = res['strategy'], res['bench'], res['held'], res['table']

is_default = (tickers == s.TICKERS and vol_months == s.VOL_MONTHS and cost_bp == DEFAULTS['cost_bp']
              and benchmark == DEFAULTS['benchmark'] and tuple(years) == DEFAULTS['years'])

returns = pd.DataFrame({'Inverse-vol (net)': strat['net'], 'Benchmark (net)': bench['net']})
if show_spy:
    monthly_rets = s.make_returns(prices)[1]
    w_spy = s.fixed_weights(monthly_rets.index, list(prices.columns), {'SPY': 1.0})
    returns['100% SPY'] = s.backtest(w_spy, monthly_rets, cost, start, end)['net']   # never rebalances: no costs
growth = s.growth_of_one(returns)


# ---- Target client (keep this text in line with Section 2 of the prospectus) ----------------
CLIENT = {
    'who': 'Cautious **retail investors**, and the **wealth managers** who advise them. For example, '
           'someone in their 40s or 50s building savings for retirement, or a family investing for a '
           'goal some years away.',
    'goal': 'Grow their savings **faster than a bank deposit** while **avoiding the deep losses** of '
            'an all-equity portfolio. They invest for **5 years or more** and do not need the money '
            'back at short notice.',
    'risk': '**Low to moderate.** A loss of 30–50% (like stocks in 2008) would push them to sell at the '
            'worst moment. They are willing to give up some return in strong stock markets for a '
            'smoother ride.',
    'fits': ['want one diversified portfolio of cheap, liquid ETFs, with no stock picking',
             'care more about limiting losses than about beating the stock market',
             'can stay invested through a bad year or two'],
    'not_for': ['investors who want the highest possible long-term growth (an all-stock portfolio suits them better)',
                'money needed within 1–2 years (the portfolio can still lose 10–20%)',
                'investors who expect it to beat a 60/40 portfolio every year (it did not in 2006–2025)'],
}
ETF_ROLES = {
    'SPY': ('US stocks (S&P 500)', 'Long-term growth'),
    'EFA': ('Developed-market stocks outside the US', 'International diversification'),
    'IEF': ('US Treasury bonds, 7–10 years', 'Stability; tends to gain when stocks fall'),
    'GLD': ('Gold', 'Protection in crises and against inflation'),
    'VNQ': ('US real estate (REITs)', 'Real assets and rental income'),
}

# The portfolio as designed (notebook settings), used to back up the client description
base = s.run(prices, rf)
base_t = base['table'].round(2)
base_year = (1 + base['strategy']['net']).groupby(base['strategy'].index.year).prod() - 1
bench_year = (1 + base['bench']['net']).groupby(base['bench'].index.year).prod() - 1


# ---- Header ---------------------------------------------------------------------------------
st.title('Inverse-Volatility Multi-Asset Portfolio')
st.markdown('##### A diversified ETF portfolio for cautious, long-term investors who want steady growth '
            'with smaller losses in market crashes.')

st.subheader('Who is this portfolio for?')
col1, col2, col3 = st.columns(3)
with col1.container(border=True):
    st.markdown('**👤 Our client**')
    st.markdown(CLIENT['who'])
with col2.container(border=True):
    st.markdown('**🎯 Objective and horizon**')
    st.markdown(CLIENT['goal'])
with col3.container(border=True):
    st.markdown('**🛡️ Attitude to risk**')
    st.markdown(CLIENT['risk'])

st.markdown(
    f'**What the backtest shows for this client (2006–2025, net of costs).** The portfolio was less '
    f'volatile than the classic 60/40 portfolio ({base_t.loc["Volatility (% p.a.)", "Inverse-vol (net)"]:.2f}% '
    f'vs {base_t.loc["Volatility (% p.a.)", "Benchmark (net)"]:.2f}% a year), and its worst fall from a peak '
    f'was {base_t.loc["Max drawdown (%)", "Inverse-vol (net)"]:.2f}% instead of '
    f'{base_t.loc["Max drawdown (%)", "Benchmark (net)"]:.2f}%. In 2008 it lost {-base_year[2008] * 100:.1f}%, '
    f'against {-bench_year[2008] * 100:.1f}% for the 60/40. The price of that protection was a lower '
    f'average return: {base_t.loc["Avg. return (% p.a.)", "Inverse-vol (net)"]:.2f}% a year vs '
    f'{base_t.loc["Avg. return (% p.a.)", "Benchmark (net)"]:.2f}%.')

with st.expander('What the portfolio holds and how it is managed', expanded=True):
    st.markdown('**Five ETFs, each with a role**')
    avg_w = base['held'].mean() * 100
    st.table(pd.DataFrame({'Asset class': {k: v[0] for k, v in ETF_ROLES.items()},
                           'Role for the client': {k: v[1] for k, v in ETF_ROLES.items()},
                           'Average weight 2006–2025': avg_w.map('{:.0f}%'.format)}))
    st.markdown('**How the money is split**')
    st.markdown(
        'At the end of each month every ETF gets a weight **in proportion to 1 / volatility**, '
        'so calmer assets (bonds, gold) get more money and the riskier ones less. Volatility is '
        'measured on the last 12 months of daily prices, so each decision only uses information '
        'available at the time. The portfolio is **rebalanced every month**, is long-only and '
        'uses no borrowing.')

fit_col, not_col = st.columns(2)
with fit_col:
    st.markdown('**✅ Suitable if you...**')
    st.markdown('\n'.join(f'- {x}' for x in CLIENT['fits']))
with not_col:
    st.markdown('**❌ Not suitable for...**')
    st.markdown('\n'.join(f'- {x}' for x in CLIENT['not_for']))

st.divider()
st.subheader('Explore the backtest')
st.markdown('Change the assumptions in the sidebar to see how the performance and the benchmark '
            'comparison change.')
if is_default:
    st.success('Notebook settings: these numbers are the same as in the notebook and the prospectus.', icon='✅')
else:
    st.info('You changed the notebook settings. Press "Reset to notebook settings" to go back.', icon='ℹ️')

table = table.round(2)       # same rounding as the notebook's table.round(2)
bname = benchmark.split(' (')[0]
t, b = table['Inverse-vol (net)'], table['Benchmark (net)']
c1, c2, c3, c4 = st.columns(4)
c1.metric('Value of $1 (net)', f'${growth.iloc[-1, 0]:.2f}',
          f'{growth.iloc[-1, 0] - growth.iloc[-1, 1]:+.2f} vs {bname}')
c2.metric('Avg. return (% p.a.)', f'{t["Avg. return (% p.a.)"]:.2f}%',
          f'{t["Avg. return (% p.a.)"] - b["Avg. return (% p.a.)"]:+.2f} pp vs {bname}')
c3.metric('Volatility (% p.a.)', f'{t["Volatility (% p.a.)"]:.2f}%',
          f'{t["Volatility (% p.a.)"] - b["Volatility (% p.a.)"]:+.2f} pp vs {bname}', delta_color='inverse')
c4.metric('Sharpe ratio', f'{t["Sharpe ratio"]:.2f}',
          f'{t["Sharpe ratio"] - b["Sharpe ratio"]:+.2f} vs {bname}')


# ---- Cumulative performance -----------------------------------------------------------------
st.subheader('Growth of $1 (net of transaction costs)')
log_scale = st.toggle('Log scale', value=False)
fig = go.Figure()
x = growth.index.to_timestamp(how='end')
for col, color, dash in zip(growth.columns, [BLUE, ORANGE, GREY], ['solid', 'solid', 'dash']):
    name = col.replace('Benchmark', benchmark.split(' (')[0])
    fig.add_trace(go.Scatter(x=x, y=growth[col], name=name, line=dict(color=color, dash=dash),
                             hovertemplate='%{x|%b %Y}: $%{y:.2f}'))
fig.update_layout(height=420, margin=dict(l=10, r=10, t=10, b=10), yaxis_title='Value of $1',
                  yaxis_type='log' if log_scale else 'linear', hovermode='x unified',
                  legend=dict(orientation='h', y=-0.12))
st.plotly_chart(fig, width='stretch')


# ---- Performance table ----------------------------------------------------------------------
st.subheader('Performance measures')
shown = table.rename(columns={'Benchmark (net)': f'{benchmark.split(" (")[0]} (net)'})
st.dataframe(shown.style.format('{:.2f}', na_rep='–'), width='stretch')
st.caption('Monthly simple returns; means ×12 and volatilities ×√12. Risk-free rate = last month\'s '
           '3-month T-bill rate (FRED TB3MS). Alpha, beta and the information ratio are measured '
           'against the selected benchmark (gross vs gross benchmark for the gross column). '
           '**Beta is monthly and not annualised.**')

ir, alpha, beta = t['Information ratio'], t['Alpha (% p.a.)'], t['Beta (monthly)']
st.markdown(
    f'**Reading the results.** Over {years[0]}–{years[1]} the strategy earned '
    f'{t["Avg. return (% p.a.)"]:.2f}% a year with {t["Volatility (% p.a.)"]:.2f}% volatility, against '
    f'{b["Avg. return (% p.a.)"]:.2f}% and {b["Volatility (% p.a.)"]:.2f}% for the benchmark. '
    f'A beta of {beta:.2f} means it moved about {beta:.0%} as much as the benchmark each month; '
    f'the alpha of {alpha:+.2f}% a year is the return left after adjusting for that exposure. '
    f'The information ratio of {ir:+.2f} shows whether it beat the benchmark consistently '
    f'({"it did, on average" if ir > 0 else "it did not, on average"}). Its worst fall from a peak was '
    f'{t["Max drawdown (%)"]:.2f}% versus {b["Max drawdown (%)"]:.2f}% for the benchmark.')


# ---- Weights, drawdowns, calendar years, costs ----------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(['Weights', 'Drawdowns', 'Calendar years', 'Turnover and costs'])

with tab1:
    fig = go.Figure()
    for ticker in held.columns:
        fig.add_trace(go.Scatter(x=held.index.to_timestamp(), y=held[ticker] * 100, name=ticker,
                                 stackgroup='w', hovertemplate='%{x|%b %Y}: %{y:.1f}%'))
    fig.update_layout(height=360, margin=dict(l=10, r=10, t=10, b=10), yaxis_title='Weight (%)',
                      yaxis_range=[0, 100], legend=dict(orientation='h', y=-0.12))
    st.plotly_chart(fig, width='stretch')
    st.dataframe(pd.DataFrame({'Average (%)': held.mean() * 100, 'Min (%)': held.min() * 100,
                               'Max (%)': held.max() * 100}).style.format('{:.1f}'),
                 width='stretch')

with tab2:
    dd = (growth / growth.cummax() - 1) * 100
    fig = go.Figure()
    for col, color, dash in zip(dd.columns, [BLUE, ORANGE, GREY], ['solid', 'solid', 'dash']):
        fig.add_trace(go.Scatter(x=x, y=dd[col], name=col.replace('Benchmark', benchmark.split(' (')[0]),
                                 line=dict(color=color, dash=dash), hovertemplate='%{x|%b %Y}: %{y:.1f}%'))
    fig.update_layout(height=360, margin=dict(l=10, r=10, t=10, b=10), yaxis_title='Loss from previous peak (%)',
                      hovermode='x unified', legend=dict(orientation='h', y=-0.12))
    st.plotly_chart(fig, width='stretch')

with tab3:
    yearly = (1 + returns).groupby(returns.index.year).prod() - 1
    st.dataframe((yearly * 100).rename(columns={'Benchmark (net)': f'{bname} (net)'}).style.format('{:.1f}'), width='stretch')
    st.caption('Calendar-year returns (%), net of costs.')

with tab4:
    rows = {}
    for name, r in [('Inverse-vol', strat), (bname, bench)]:
        rows[name] = {'Turnover (% p.a.)': 12 * r['turnover'].mean() * 100,
                      'Avg. gross return (% p.a.)': 12 * r['gross'].mean() * 100,
                      'Avg. net return (% p.a.)': 12 * r['net'].mean() * 100}
    costs = pd.DataFrame(rows)
    costs.loc['Cost drag (% p.a.)'] = costs.loc['Avg. gross return (% p.a.)'] - costs.loc['Avg. net return (% p.a.)']
    st.dataframe(costs.style.format('{:.2f}'), width='stretch')
    st.caption('Turnover = share of the portfolio bought plus sold in a year. Net return = gross return '
               '− cost × turnover. The first purchase is not charged.')


# ---- Method -------------------------------------------------------------------------------
with st.expander('Data and method'):
    st.markdown(f'''
- **Data:** daily prices from Yahoo Finance (`yfinance`, `auto_adjust=True`, so returns include dividends),
  {s.DATA_START} to 31 Dec 2025; 3-month T-bill rate from FRED (TB3MS).
- **Rule:** at the end of each month, each ETF's volatility is the standard deviation of its daily returns
  over the last `window` = months × 21 trading days; weights ∝ 1 / volatility, summing to 100%. The weights
  are held during the next month (no look-ahead). Long-only, no leverage.
- **Rebalancing:** monthly, back to the target weights; cost = {cost_bp} bp × turnover.
- **Same code as the notebook:** the functions in `strategy.py` are copied from the notebook, and
  `check_against_notebook.py` confirms that the default settings reproduce its results.
- **Limitations:** a backtest is not a forecast; Yahoo Finance revises adjusted prices, so the last decimal
  can change; the ETFs were chosen with hindsight (survivorship bias); inverse volatility ignores correlations.
''')
st.caption('2270 Financial Modeling · Group assignment · For educational purposes only, not investment advice.')
