"""Downloads the data again and saves them in data/ (run: python save_data.py).

The app reads data/prices.csv and data/tbill.csv instead of downloading them. Only run this to
replace the saved copy: Yahoo Finance revises adjusted prices slightly, so a new download can
change the last decimal of a few figures. Afterwards, run python check_against_notebook.py.
"""
import strategy as s

s.DATA_DIR.mkdir(exist_ok=True)
s.load_prices(download=True).to_csv(s.PRICES_FILE)
s.download_tbill().to_csv(s.TBILL_FILE)
print(f'Saved {s.PRICES_FILE} and {s.TBILL_FILE}.')
