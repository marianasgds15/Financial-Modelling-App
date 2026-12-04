"""Checks that the app's calculations reproduce the notebook's saved results (run: python check_against_notebook.py).

Uses the saved data in data/, the same data the app reads.
"""
import pandas as pd
import strategy as s

prices, rf = s.load_prices(), s.load_risk_free()

base = s.run(prices, rf)
print(base['table'].round(2), '\n')
growth = s.growth_of_one(pd.DataFrame({'strat': base['strategy']['net'], 'bench': base['bench']['net']}))
print('Value of $1:', growth.iloc[-1].round(2).to_dict())

eq = s.run(prices, rf, benchmark='Equal weight (selected ETFs)')
print('vs equal weight:', eq['table'].loc[['Alpha (% p.a.)', 'Beta (monthly)', 'Information ratio'], 'Inverse-vol (net)'].round(2).to_dict())
print('3-month window avg/Sharpe:', s.run(prices, rf, vol_months=3)['table'].loc[['Avg. return (% p.a.)', 'Sharpe ratio'], 'Inverse-vol (net)'].round(2).to_dict())
print('No GLD avg/Sharpe:', s.run(prices, rf, tickers=['SPY', 'EFA', 'IEF', 'VNQ'])['table'].loc[['Avg. return (% p.a.)', 'Sharpe ratio'], 'Inverse-vol (net)'].round(2).to_dict())
print('Costs 50bp avg:', round(s.run(prices, rf, cost=0.005)['table'].loc['Avg. return (% p.a.)', 'Inverse-vol (net)'], 2))

# Saved notebook outputs (InverseVol_Notebook.ipynb, sections 6, 7 and 11)
expected = {'Avg. return (% p.a.)': 6.90, 'Volatility (% p.a.)': 8.35, 'Sharpe ratio': 0.63,
            'Max drawdown (%)': 19.85, 'Alpha (% p.a.)': 0.11, 'Beta (monthly)': 0.77, 'Information ratio': -0.29}
got = base['table']['Inverse-vol (net)']
for k, v in expected.items():
    assert abs(got[k] - v) < 0.015, f'{k}: app {got[k]:.3f} vs notebook {v}'
assert round(base['table'].loc['Volatility (% p.a.)', 'Benchmark (net)'], 2) == 9.23   # 60/40, Table 1 of the prospectus
assert abs(growth['strat'].iloc[-1] - 3.69) < 0.015 and abs(growth['bench'].iloc[-1] - 4.81) < 0.015
print('\nAll checks passed: the app reproduces the notebook.')
