"""Streamlit app: Inverse-Volatility Multi-Asset Portfolio (2270 Financial Modeling).

Run locally:  streamlit run app.py
All calculations live in strategy.py and are copied from the group notebook.
"""

import itertools

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import strategy as s

st.set_page_config(page_title='Inverse-Volatility Portfolio', page_icon='📈', layout='wide')

# Colours (keep in line with .streamlit/config.toml)
MINT, VIOLET, GREY, MUTED = '#2FB594', '#7B6FE0', '#9A9AA6', '#6B6B78'
UP, DOWN, CARD, TILE = '#1E9E63', '#D9534F', '#F3F3F6', '#FFFFFF'
ETF_COLORS = {'SPY': MINT, 'EFA': VIOLET, 'IEF': '#5B9BE6', 'GLD': '#E0AE48', 'VNQ': '#E27FB8'}
LINES = [(MINT, 'solid'), (VIOLET, 'solid'), (GREY, 'dot')]   # strategy, benchmark, 100% SPY

st.markdown(f"""<style>
.block-container {{padding-top: 2.2rem; max-width: 1150px;}}
h1, h2, h3, h4 {{letter-spacing: -0.02em; font-weight: 500 !important;}}
[data-testid="stCaptionContainer"] p {{color: {MUTED};}}
/* Tabs: light grey track, selected tab is a black pill */
.stTabs [role="tablist"] {{gap: 0.25rem; background: {CARD}; padding: 0.3rem; border-radius: 999px; border: none;
    width: fit-content; max-width: 100%; overflow-x: auto; margin-bottom: 0.6rem; box-shadow: none;}}
.stTabs [role="tablist"]::after, .stTabs [role="tablist"]::before,
.stTabs [role="tablist"] > :not([role="tab"]) {{display: none;}}   /* the default underline */
[data-testid="stTab"] {{border-radius: 999px; padding: 0.5rem 1.2rem; height: auto; border: none !important;}}
[data-testid="stTab"]::after, [data-testid="stTab"]::before {{display: none !important;}}
[data-testid="stTab"] > div:last-child:empty {{display: none;}}
[data-testid="stTab"] p {{color: {MUTED};}}
[data-testid="stTab"][aria-selected="true"] {{background: #15151A;}}
[data-testid="stTab"][aria-selected="true"] p {{color: #FFFFFF; font-weight: 500;}}
/* Cards: filled light grey, no outline (containers made with card()) */
[class*="st-key-card-"] {{background: {CARD}; border: none !important; border-radius: 22px; padding: 1.3rem 1.4rem;}}
[data-testid="stMetric"] {{background: {CARD}; border-radius: 20px; padding: 1.1rem 1.3rem;}}
[data-testid="stMetricLabel"] p {{color: {MUTED};}}
/* Hero card with violet-to-mint gradient */
.st-key-hero {{background: linear-gradient(120deg, #6E62C9 0%, #8C86C8 35%, #8FC7BE 75%, #A6E3D3 100%);
    border-radius: 28px; padding: 1.7rem 2rem 1.2rem; margin: 0.4rem 0 1.2rem; gap: 0.2rem;}}
.st-key-hero .label {{color: rgba(255,255,255,0.85); font-size: 1.15rem; margin: 0;}}
.st-key-hero .big {{font-size: 3.2rem; font-weight: 600; margin: 0.1rem 0 0.3rem; color: #FFFFFF; letter-spacing: -0.03em;}}
.st-key-hero .chip {{display: inline-block; background: rgba(255,255,255,0.22); color: #FFFFFF; border-radius: 999px;
    padding: 0.2rem 0.8rem; font-size: 0.85rem; margin-right: 0.4rem;}}
.st-key-hero svg {{display: block; width: 100%; height: 70px; margin: 0 0 1rem;}}
.st-key-hero .sub {{color: rgba(255,255,255,0.8); font-size: 0.85rem; margin: 0.4rem 0 0;}}
/* The amount slider inside the hero card: white text and track */
.st-key-hero [data-testid="stSlider"] {{margin-top: 0.8rem;}}
.st-key-hero [data-testid="stSliderTickBar"] {{display: none;}}
.st-key-hero [data-testid="stSlider"] [role="group"] > div > div:first-child {{background: rgba(255,255,255,0.45) !important;}}
.st-key-hero [data-testid="stSlider"] p {{color: #FFFFFF !important;}}
.st-key-hero [data-testid="stSlider"] label p {{font-size: 0.85rem;}}
.st-key-hero [data-testid="stSlider"] div:has(> div > input[type="range"]) {{background-color: #FFFFFF;
    box-shadow: 0 0 0 4px rgba(255,255,255,0.35);}}
/* Lists, allocation bars and tiles (prefixed iv- so they don't clash with Streamlit's own classes) */
.iv-row {{display: flex; align-items: center; gap: 0.9rem; padding: 0.55rem 0;}}
.iv-icon {{width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
    font-size: 0.7rem; font-weight: 600; color: #FFFFFF; flex-shrink: 0;}}
.iv-name {{flex: 1; line-height: 1.25;}}
.iv-name small {{color: {MUTED};}}
.iv-up {{color: {UP};}} .iv-down {{color: {DOWN};}}
.iv-bars {{display: flex; align-items: flex-end; gap: 0.9rem; height: 240px; padding-top: 0.5rem;}}
.iv-bar {{flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; height: 100%;}}
.iv-fill {{width: 100%; border-radius: 14px; background: linear-gradient(180deg, {MINT} 0%, {VIOLET} 100%);}}
.iv-pct {{margin-bottom: 0.4rem;}} .iv-tick {{margin-top: 0.5rem; color: {MUTED};}}
.iv-tiles {{display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 0.8rem;}}
.iv-tile {{background: {TILE}; border-radius: 18px; padding: 1rem 1.2rem;}}
.iv-total {{font-size: 2.6rem; font-weight: 600; letter-spacing: -0.03em; margin: 0.2rem 0 0.6rem;}}
.iv-split {{display: flex; gap: 4px; height: 18px; margin-bottom: 1rem;}}
.iv-split div {{border-radius: 999px;}}
[data-testid="stNumberInput"] [data-baseweb="input"], [data-testid="stNumberInput"] input,
[data-testid="stNumberInput"] button {{background: {TILE};}}
.iv-dot {{display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 0.4rem;}}
.iv-tile small {{color: {MUTED};}} .iv-tile p {{font-size: 1.6rem; margin: 0.2rem 0 0;}}
/* Overview ETF rows */
.st-key-etf-rows, .st-key-etf-rows [data-testid="stVerticalBlock"] {{gap: 0 !important;}}
.st-key-etf-rows [data-testid="stHorizontalBlock"] {{border-bottom: 1px solid #E4E4EA; padding: 0.3rem 0;}}
.st-key-etf-rows [data-testid="stHorizontalBlock"] [data-testid="stElementContainer"] {{margin: 0;}}
.st-key-etf-rows .iv-row {{padding: 0;}}
.st-key-etf-rows .iv-icon {{width: 30px; height: 30px; font-size: 0.6rem;}}
.st-key-etf-rows .iv-name {{line-height: 1.15; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;}}
.st-key-etf-rows .iv-name small {{font-size: 0.75rem;}}
.st-key-etf-rows [data-testid="stHorizontalBlock"]:last-child {{border-bottom: none;}}
.iv-num {{font-size: 1rem;}}
.iv-off {{opacity: 0.4;}}
.iv-weight {{display: flex; align-items: center; gap: 0.6rem;}}
.iv-wbar {{flex: 1; height: 8px; border-radius: 999px; background: #E4E4EA; overflow: hidden;}}
.iv-wbar div {{height: 100%; border-radius: 999px;}}
.iv-weight span {{width: 2.6rem; text-align: right;}}
/* Who is it for: labels, lists and the fit check */
.iv-label {{font-size: 0.75rem; letter-spacing: 0.08em; text-transform: uppercase; color: {MUTED}; margin: 0;}}
.iv-head {{font-size: 1.35rem; font-weight: 500; margin: 0.15rem 0 0.4rem; line-height: 1.3;}}
.iv-list {{list-style: none; padding: 0; margin: 0.4rem 0 0;}}
.iv-list li {{position: relative; padding: 0.55rem 0 0.55rem 1.3rem; border-bottom: 1px solid #E4E4EA; margin: 0;}}
.iv-list li:last-child {{border-bottom: none;}}
.iv-list li::before {{content: ""; position: absolute; left: 0; top: 1.05rem; width: 8px; height: 8px; border-radius: 50%;}}
.iv-good li::before {{background: {UP};}} .iv-bad li::before {{background: {DOWN};}}
.iv-verdict {{border-radius: 20px; padding: 1.2rem 1.4rem; margin: 0.6rem 0 0.4rem;}}
.iv-summary {{margin: 0 0 0.6rem; color: {MUTED};}}
.iv-yes-bg {{background: rgba(30,158,99,0.10);}} .iv-caution-bg {{background: rgba(224,174,72,0.16);}}
.iv-no-bg {{background: rgba(217,83,79,0.10);}}
.iv-check {{display: flex; gap: 0.8rem; align-items: baseline; padding: 0.35rem 0;}}
.iv-tag {{flex-shrink: 0; width: 7.5rem; text-align: center; font-size: 0.75rem; font-weight: 500; border-radius: 999px;
    padding: 0.15rem 0.5rem; color: #FFFFFF;}}
.iv-yes {{background: {UP};}} .iv-caution {{background: #C98A12;}} .iv-no {{background: {DOWN};}}
</style>""", unsafe_allow_html=True)


def style(fig, height=380, **layout):
    """Same chart look everywhere: transparent background, faint grid, legend below."""
    fig.update_layout(template='plotly_white', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                      font=dict(color=MUTED, family='Outfit, sans-serif'), height=height,
                      margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation='h', y=-0.15),
                      hoverlabel=dict(bgcolor='#FFFFFF'), **layout)
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor='#E9E9EE', zeroline=False)
    return fig


_cards = itertools.count()


def card(parent=st, **kwargs):
    """A filled, rounded card (styled through its key in the CSS above)."""
    return parent.container(border=True, key=f'card-{next(_cards)}', **kwargs)


def html(markup):
    """Show custom HTML (cards, lists, bars) styled by the CSS above."""
    st.markdown(markup, unsafe_allow_html=True)


def sparkline(series, width=600, height=70):
    """Small white line of a series, drawn as SVG for the hero card."""
    v = series.to_numpy()
    lo, hi = v.min(), v.max()
    pts = ' '.join(f'{i / (len(v) - 1) * width:.1f},{height - 4 - (y - lo) / (hi - lo or 1) * (height - 8):.1f}'
                   for i, y in enumerate(v))
    return (f'<svg viewBox="0 0 {width} {height}" preserveAspectRatio="none"><polyline points="{pts}" '
            f'fill="none" stroke="white" stroke-opacity="0.9" stroke-width="2" vector-effect="non-scaling-stroke"/></svg>')


DEFAULTS = {**{f'include_{tk}': True for tk in s.TICKERS}, 'vol_months': s.VOL_MONTHS, 'cost_bp': int(s.COST * 10000),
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


# The amount invested can be typed in the header or in the Holdings tab; both boxes show the same value
AMOUNT_MIN, AMOUNT_MAX = 1, 10_000    # same range for both boxes, so they stay in sync
st.session_state.setdefault('amount_hero', 1)
st.session_state.setdefault('amount', st.session_state['amount_hero'])


def sync_amount(source, target):
    st.session_state[target] = st.session_state[source]


def keep_two(ticker):
    """Switching an ETF off is undone if fewer than two would be left."""
    if sum(st.session_state[f'include_{tk}'] for tk in s.TICKERS) < 2:
        st.session_state[f'include_{ticker}'] = True
        st.toast('Keep at least two ETFs in the portfolio.')


with st.sidebar:
    st.header('Assumptions')
    vol_months = st.slider('Volatility window (months)', 1, 12, key='vol_months',
                           help='Past daily returns used to measure each ETF\'s volatility '
                                '(12 months = 252 trading days).')
    cost_bp = st.slider('Transaction cost (% of each trade, in basis points)', 0, 100, step=5, key='cost_bp',
                        format='%d bp',
                        help='Charged on every dollar bought or sold when the portfolio is rebalanced. '
                             '1 basis point (bp) = 0.01%, so 10 bp = 0.10%: trading $1,000 costs $1. '
                             'The notebook uses 10 bp.')
    benchmark = st.selectbox('Benchmark', list(s.BENCHMARKS), key='benchmark',
                             help='Alpha, beta and the information ratio are measured against it. '
                                  'Benchmarks are also rebalanced monthly and pay the same cost.')
    years = st.slider('Backtest period', 2006, 2025, key='years')
    show_spy = st.checkbox('Show 100% SPY as a reference in the chart', key='show_spy')
    st.button('Reset to notebook settings', on_click=reset, width='stretch')

if years[1] - years[0] < 2:
    st.warning('Choose a backtest period of at least three calendar years.')
    st.stop()

start, end = f'{years[0]}-01', f'{years[1]}-12'
cost = cost_bp / 10000
tickers = [tk for tk in s.TICKERS if st.session_state[f'include_{tk}']]     # notebook's ticker order
res = s.run(prices, rf, tickers, vol_months, cost, start, end, benchmark)
strat, bench, held, table = res['strategy'], res['bench'], res['held'], res['table']


returns = pd.DataFrame({'Inverse-vol (net)': strat['net'], 'Benchmark (net)': bench['net']})
monthly_rets = s.make_returns(prices)[1]
if show_spy:
    w_spy = s.fixed_weights(monthly_rets.index, list(prices.columns), {'SPY': 1.0})
    returns['100% SPY'] = s.backtest(w_spy, monthly_rets, cost, start, end)['net']   # never rebalances: no costs
growth = s.growth_of_one(returns)


# ---- Target client (keep this text in line with Section 2 of the prospectus) ----------------
CLIENT = {
    'who': 'Private investors saving for long-term goals such as retirement.',
    'goal': 'Grow wealth faster than cash, investing for 10 years or more.',
    'risk': 'Accept falls in bad years, but not deep losses that would make them sell.',
    'fits': ['want a simple, low-cost, diversified portfolio',
             'value limiting losses more than maximising return',
             'can stay invested through bad years'],
    'not_for': ['seek maximum growth',
                'need the money soon',
                'want to beat the 60/40 portfolio'],
}
ETF_ROLES = {   # same wording as Table 2 of the prospectus
    'SPY': ('US large-cap stocks (S&P 500)', 'Long-term growth'),
    'EFA': ('Developed-market stocks outside the US', 'International diversification'),
    'IEF': ('US Treasury bonds, 7–10 years', 'Stability; tends to gain when stocks fall'),
    'GLD': ('Gold', 'Diversifier in crises and inflation'),
    'VNQ': ('US real estate (REITs)', 'Real assets and rental income'),
}

# The portfolio as designed (notebook settings), used to back up the client description
base = s.run(prices, rf)
base_t = base['table'].round(2)
base_year = (1 + base['strategy']['net']).groupby(base['strategy'].index.year).prod() - 1

table = table.round(2)       # same rounding as the notebook's table.round(2)
bname = benchmark.split(' (')[0]
t, b = table['Inverse-vol (net)'], table['Benchmark (net)']
x = growth.index.to_timestamp(how='end')
label = lambda col: col.replace('Benchmark', bname)


# ---- Header ---------------------------------------------------------------------------------
st.title('Inverse-Volatility Portfolio')
st.caption('A rules-based ETF portfolio for long-term investors with a moderate attitude to risk.')

value, gap = growth.iloc[-1, 0], growth.iloc[-1, 0] - growth.iloc[-1, 1]     # per $1, vs the selected benchmark
short = bname.lower().replace('spy', 'SPY')
with st.container(key='hero'):              # gradient card, styled through its key in the CSS above
    top = st.container()                    # filled after the slider, so it uses the chosen amount
    st.columns([1, 3])[0].slider('Amount invested', min_value=AMOUNT_MIN, max_value=AMOUNT_MAX, step=1, format='$%d',
                                 key='amount_hero', on_change=sync_amount, args=('amount_hero', 'amount'))
    amount = st.session_state['amount_hero']
    money = lambda v: f'${v:,.0f}' if amount >= 1_000 else f'${v:,.2f}'
    with top:
        html(f'''<p class="label">Value of ${amount:,.0f} invested in Jan {years[0]}</p>
<p class="big">{money(value * amount)}</p>
<span class="chip">{t["Avg. return (% p.a.)"]:+.2f}% a year</span><span class="chip">{"−" if gap < 0 else "+"}{money(abs(gap) * amount)} vs {short}</span>
{sparkline(growth.iloc[:, 0])}''')
    html(f'''<p class="sub">{f"Every $1 became ${value:.2f} · " if amount != 1 else ""}Net of costs, Jan {years[0]} – Dec {years[1]} · {len(tickers)} ETFs · {vol_months}-month volatility window · {cost_bp} bp costs</p>''')


tab_overview, tab_client, tab_holdings, tab_risk, tab_perf, tab_method = st.tabs(
    ['Overview', 'Who is it for', 'Holdings', 'Risk', 'Performance', 'Method'])


# ---- Overview: key numbers and growth of $1 -------------------------------------------------
with tab_overview:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric('Avg. return (% p.a.)', f'{t["Avg. return (% p.a.)"]:.2f}%',
              f'{t["Avg. return (% p.a.)"] - b["Avg. return (% p.a.)"]:+.2f} pp vs {bname}')
    c2.metric('Volatility (% p.a.)', f'{t["Volatility (% p.a.)"]:.2f}%',
              f'{t["Volatility (% p.a.)"] - b["Volatility (% p.a.)"]:+.2f} pp vs {bname}', delta_color='inverse')
    c3.metric('Sharpe ratio', f'{t["Sharpe ratio"]:.2f}',
              f'{t["Sharpe ratio"] - b["Sharpe ratio"]:+.2f} vs {bname}')
    c4.metric('Max drawdown', f'{t["Max drawdown (%)"]:.2f}%',
              f'{t["Max drawdown (%)"] - b["Max drawdown (%)"]:+.2f} pp vs {bname}', delta_color='inverse')

    with card():
        head_col, toggle_col = st.columns([4, 1])
        head_col.markdown(f'#### Growth of ${amount:,.0f} (net of transaction costs)')
        log_scale = toggle_col.toggle('Log scale', value=False)
        fig = go.Figure()
        for i, (col, (color, dash)) in enumerate(zip(growth.columns, LINES)):
            area = dict(fill='tozeroy', fillgradient=dict(
                type='vertical', colorscale=[[0, 'rgba(47,181,148,0)'], [1, 'rgba(123,111,224,0.25)']])) if i == 0 else {}
            fig.add_trace(go.Scatter(x=x, y=growth[col] * amount, name=label(col), line=dict(color=color, dash=dash, width=2.5),
                                     hovertemplate='%{x|%b %Y}: $%{y:,.2f}', **area))
        style(fig, 420, yaxis_title=f'Value of ${amount:,.0f}', yaxis_type='log' if log_scale else 'linear',
              hovermode='x unified')
        st.plotly_chart(fig, width='stretch')

    with card():
        st.markdown('#### ETFs in the portfolio')
        period = monthly_rets.loc[start:end, s.TICKERS]
        avg_ret = period.mean() * 12
        year_ret = (1 + period.loc[str(years[1])]).prod() - 1
        widths = [0.7, 3, 1.3, 1.3, 2.2]
        with st.container(key='etf-rows'):
            head = st.columns(widths, vertical_alignment='center')
            for col, name in zip(head, ['Include', 'ETF', 'Avg. return / year', f'Return {years[1]}',
                                        f'Weight in {held.index[-1].strftime("%b %Y")}']):
                col.html(f'<div class="iv-label">{name}</div>')
            for tk in s.TICKERS:
                on = tk in tickers
                dim = '' if on else ' iv-off'
                w = held.iloc[-1][tk] if on else 0
                row = st.columns(widths, vertical_alignment='center')
                row[0].toggle(f'Include {tk}', key=f'include_{tk}', on_change=keep_two, args=(tk,),
                              label_visibility='collapsed')
                row[1].html(f'<div class="iv-row{dim}"><div class="iv-icon" style="background:{ETF_COLORS[tk]}">{tk}</div>'
                            f'<div class="iv-name">{tk}<br><small>{ETF_ROLES[tk][0]}</small></div></div>')
                row[2].html(f'<div class="iv-num{dim}">{avg_ret[tk]:.2%}</div>')
                row[3].html(f'<div class="iv-num {"iv-up" if year_ret[tk] >= 0 else "iv-down"}{dim}">{year_ret[tk]:+.1%}</div>')
                row[4].html(f'<div class="iv-weight{dim}"><div class="iv-wbar"><div style="width:{w:.0%};'
                            f'background:{ETF_COLORS[tk]}"></div></div><span>{w:.0%}</span></div>' if on else
                            '<div class="iv-num iv-off">Not included</div>')


# ---- Who is it for (keep in line with Section 2 of the prospectus) --------------------------
def bt(row, col='Inverse-vol (net)'):
    """A number from the notebook-settings backtest (2006–2025, vs 60/40)."""
    return base_t.loc[row, col]


worst_year = base_year.idxmin()
FIT_TAGS = {'yes': ('Matches', 'iv-yes'), 'caution': ('Caution', 'iv-caution'), 'no': ('Does not match', 'iv-no')}
VERDICTS = {'yes': ('Good fit', 'The portfolio matches your answers.'),
            'caution': ('Possible fit, with caveats', 'Check the points marked "Caution" before investing.'),
            'no': ('Not a good fit', 'At least one of your answers does not match what the portfolio is designed for.')}

with tab_client:
    st.markdown('#### Who this portfolio is for')

    profile = [('Client', 'Private long-term savers', CLIENT['who']),
               ('Objective and horizon', 'Beat cash over 10+ years', CLIENT['goal']),
               ('Attitude to risk', 'Moderate', CLIENT['risk'])]
    for col, (heading, headline, text) in zip(st.columns(3), profile):
        with card(col, height='stretch'):
            html(f'<div class="iv-label">{heading}</div><div class="iv-head">{headline}</div>')
            st.markdown(text)

    fit_col, not_col = st.columns(2)
    with card(fit_col, height='stretch'):
        html('<div class="iv-label">Suitable for investors who</div>'
             '<ul class="iv-list iv-good">' + ''.join(f'<li>{x}</li>' for x in CLIENT['fits']) + '</ul>')
    with card(not_col, height='stretch'):
        html('<div class="iv-label">Not suitable for investors who</div>'
             '<ul class="iv-list iv-bad">' + ''.join(f'<li>{x}</li>' for x in CLIENT['not_for']) + '</ul>')

    # ---- Personal fit check: compares the user's answers with the client profile above ------
    with card():
        st.markdown('#### Is this portfolio a good fit for you?')
        st.caption('Answer four questions to compare your situation with the client profile above.')
        q1, q2 = st.columns(2)
        horizon = q1.segmented_control('When might you need this money?',
                                       ['Within 5 years', 'In 5–10 years', 'In 10+ years'], key='fit_horizon')
        goal = q2.segmented_control('What is your main goal?',
                                    ['Highest growth', 'Steady growth', 'Never lose money'],
                                    key='fit_goal')
        q3, q4 = st.columns(2)
        max_loss = q3.segmented_control('Largest fall in value you could live with',
                                        ['Up to 10%', 'Up to 20%', 'Up to 30%', 'More than 30%'], key='fit_loss')
        reaction = q4.segmented_control('If your investment fell 15% in a year, you would...',
                                        ['Sell', 'Wait', 'Buy more'], key='fit_reaction')

        max_dd = bt('Max drawdown (%)')
        checks = []
        if horizon:
            checks.append({'Within 5 years': ('no', f'The portfolio can lose money over short periods: it fell '
                                                    f'{-base_year[worst_year]:.1%} in {worst_year}. Money needed soon is '
                                                    'better kept in deposits or short-term bonds.'),
                           'In 5–10 years': ('caution', f'The portfolio is designed for 10+ years. A bad year such as '
                                                       f'{worst_year} ({base_year[worst_year]:+.1%}) may not be '
                                                       'recovered by the time you need the money.'),
                           'In 10+ years': ('yes', 'Your horizon matches the 10+ years the portfolio is designed for.')}[horizon])
        if goal:
            checks.append({'Highest growth': ('no', f'The portfolio gives up return for stability: {bt("Avg. return (% p.a.)"):.2f}% '
                                                    f'a year against {bt("Avg. return (% p.a.)", "Benchmark (net)"):.2f}% '
                                                    'for the 60/40. An all-stock portfolio suits this goal better.'),
                           'Steady growth': ('yes', 'Steady growth with smaller losses is exactly what the portfolio aims for.'),
                           'Never lose money': ('no', f'No investment portfolio can promise this: its largest fall was '
                                                      f'{max_dd:.2f}%. Deposits or government savings products suit this goal.')}[goal])
        if max_loss:
            limit = {'Up to 10%': 10, 'Up to 20%': 20, 'Up to 30%': 30, 'More than 30%': 100}[max_loss]
            if limit < max_dd:
                checks.append(('no', f'The portfolio\'s largest fall ({max_dd:.2f}%) is bigger than you could accept.'))
            elif limit - max_dd < 2:
                checks.append(('caution', f'The portfolio\'s largest fall ({max_dd:.2f}%) is close to your limit, and a '
                                          'future fall could be larger.'))
            else:
                checks.append(('yes', f'The portfolio\'s largest fall ({max_dd:.2f}%) is within what you could accept.'))
        if reaction:
            checks.append({'Sell': ('no', 'Selling after a fall locks in the loss. The strategy works only if you can '
                                          'stay invested through bad years.'),
                           'Wait': ('yes', 'Staying invested through a fall is what the strategy needs.'),
                           'Buy more': ('yes', 'You are comfortable with falls, so the portfolio\'s ups and downs '
                                               'should not worry you.')}[reaction])

        if len(checks) < 4:
            st.info(f'Answer all four questions to see your result ({len(checks)} of 4 answered).')
        else:
            levels = [level for level, _ in checks]
            verdict = 'no' if 'no' in levels else 'caution' if 'caution' in levels else 'yes'
            title, summary = VERDICTS[verdict]
            html(f'<div class="iv-verdict iv-{verdict}-bg"><div class="iv-head">{title}</div><div class="iv-summary">{summary}</div>' + ''.join(
                f'<div class="iv-check"><span class="iv-tag {FIT_TAGS[level][1]}">{FIT_TAGS[level][0]}</span>'
                f'<span>{reason}</span></div>' for level, reason in checks) + '</div>')
        st.caption('A simple self-check for educational purposes, based on the 2006–2025 backtest. '
                   'It is not investment advice.')


# ---- Holdings: what the portfolio holds and its weights -------------------------------------
with tab_holdings:
    latest = held.iloc[-1]
    left, right = st.columns([2, 3])
    with card(left, height='stretch'):
        st.markdown(f'#### Portfolio allocation · {held.index[-1].strftime("%b %Y")}')
        top = latest.max()
        html('<div class="iv-bars">' + ''.join(
            f'<div class="iv-bar"><div class="iv-pct">{w:.0%}</div>'
            f'<div class="iv-fill" style="height:{w / top * 80:.0f}%"></div><div class="iv-tick">{tk}</div></div>'
            for tk, w in latest.sort_values(ascending=False).items()) + '</div>')
    with card(right, height='stretch'):
        st.markdown('#### Weights over time')
        fig = go.Figure()
        for ticker in held.columns:
            fig.add_trace(go.Scatter(x=held.index.to_timestamp(), y=held[ticker] * 100, name=ticker,
                                     stackgroup='w', line=dict(width=0.5, color=ETF_COLORS[ticker]),
                                     hovertemplate='%{x|%b %Y}: %{y:.1f}%'))
        style(fig, 300, yaxis_title='Weight (%)', yaxis_range=[0, 100])
        st.plotly_chart(fig, width='stretch')

    with card():
        head_col, amount_col = st.columns([3, 2], vertical_alignment='bottom')
        head_col.markdown('#### Allocation breakdown')
        head_col.caption(f'How your money would be split with the portfolio\'s weights for '
                         f'{held.index[-1].strftime("%b %Y")}.')
        amount = amount_col.number_input('Amount to invest ($)', min_value=AMOUNT_MIN, max_value=AMOUNT_MAX,
                                         step=100, key='amount', on_change=sync_amount,
                                         args=('amount', 'amount_hero'))
        html(f'<div class="iv-total">{money(amount)}</div><div class="iv-split">' + ''.join(
            f'<div style="width:{w:.2%};background:{ETF_COLORS[tk]}" title="{tk}: {w:.1%}"></div>'
            for tk, w in latest.items()) + '</div><div class="iv-tiles">' + ''.join(
            f'<div class="iv-tile"><small><span class="iv-dot" style="background:{ETF_COLORS[tk]}"></span>'
            f'{tk}</small><p>{money(w * amount)}</p><small>{w:.1%} · {s.ASSET_NAMES[tk]}</small></div>'
            for tk, w in latest.items()) + '</div>')


    with card():
        st.markdown('#### Five ETFs, each with a role')
        avg_w = base['held'].mean() * 100
        st.dataframe(pd.DataFrame({'Asset class': {k: v[0] for k, v in ETF_ROLES.items()},
                                   'Role for the client': {k: v[1] for k, v in ETF_ROLES.items()},
                                   'Average weight 2006–2025': avg_w.map('{:.0f}%'.format)}), width='stretch')


# ---- Risk: drawdowns and calendar years -----------------------------------------------------
with tab_risk:
    with card():
        st.markdown('#### Loss from previous peak')
        dd = (growth / growth.cummax() - 1) * 100
        fig = go.Figure()
        for i, (col, (color, dash)) in enumerate(zip(dd.columns, LINES)):
            area = dict(fill='tozeroy', fillcolor='rgba(47,181,148,0.12)') if i == 0 else {}
            fig.add_trace(go.Scatter(x=x, y=dd[col], name=label(col), line=dict(color=color, dash=dash),
                                     hovertemplate='%{x|%b %Y}: %{y:.1f}%', **area))
        style(fig, 360, yaxis_title='Drawdown (%)', hovermode='x unified')
        st.plotly_chart(fig, width='stretch')

    with card():
        st.markdown('#### Calendar-year returns (%, net of costs)')
        yearly = (1 + returns).groupby(returns.index.year).prod() - 1
        fig = go.Figure()
        for col, (color, _) in zip(yearly.columns, LINES):
            fig.add_trace(go.Bar(x=yearly.index, y=yearly[col] * 100, name=label(col), marker_color=color,
                                 marker_cornerradius=4, hovertemplate='%{x}: %{y:.1f}%'))
        style(fig, 340, barmode='group', yaxis_title='Return (%)')
        st.plotly_chart(fig, width='stretch')
        with st.expander('Show as a table'):
            st.dataframe((yearly * 100).rename(columns=label).style.format('{:.1f}'), width='stretch')


# ---- Performance: full measures, turnover and costs -----------------------------------------
with tab_perf:
    with card():
        st.markdown('#### Performance measures')
        st.dataframe(table.astype(float).rename(columns={'Benchmark (net)': f'{bname} (net)'}).style.format('{:.2f}', na_rep='–'),
                     width='stretch')
        st.caption('Monthly simple returns; means ×12 and volatilities ×√12. Risk-free rate = last month\'s '
                   '3-month T-bill rate (FRED TB3MS). Alpha, beta and the information ratio are measured '
                   'against the selected benchmark (gross vs gross benchmark for the gross column). '
                   '**Beta is monthly and not annualised.**')

    with card():
        st.markdown('#### Turnover and costs')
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
with tab_method:
    with card():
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
