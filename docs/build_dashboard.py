"""Build docs/index.html from the CSV, using the SQL file for the tables."""
import base64
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import analysis_extras as x  # noqa: E402

df = pd.read_csv(ROOT / 'aapl_stock_data.csv')
c = df['Close']
ret = c.pct_change()
delta = c.diff()
gain = delta.clip(lower=0).rolling(14).mean()
loss = (-delta.clip(upper=0)).rolling(14).mean()
ma = {n: c.rolling(n).mean() for n in (20, 50, 200)}
std20 = c.rolling(20).std()
cols = pd.DataFrame({
    'date': df['Date'], 'close': c, 'ma20': ma[20], 'ma50': ma[50], 'ma200': ma[200],
    'bbu': ma[20] + 2 * std20, 'bbl': ma[20] - 2 * std20,
    'dd': (c / c.cummax() - 1) * 100, 'vol30': ret.rolling(30).std() * np.sqrt(252) * 100, 'rsi': 100 - 100 / (1 + gain / loss),
    'ret': ret * 100, 'vol': df['Volume'] / 1e6,
}).round(4)
days = json.loads(cols.to_json(orient='records'))

db = sqlite3.connect(':memory:')
df.rename(columns=lambda x: x.lower().replace(' ', '_')).to_sql('stock_prices', db, index=False)
db.executescript((ROOT / 'sql_analysis_tables.sql').read_text())

years = [['Year', 'Start close', 'End close', 'Return', 'Avg volume (M)', 'Max drawdown', 'Days']]
for y, s, e, r, v, m, n in db.execute('SELECT * FROM yearly_performance ORDER BY year'):
    years.append([y, f'{s:.2f}', f'{e:.2f}', f'{r:+.1%}', f'{v:.1f}', f'{m:.1%}', n])
signals = [['Date', 'Type', 'Close']] + [
    [d, t, f'{p:.2f}'] for d, t, p in db.execute(
        'SELECT signal_date, signal_type, close_price FROM technical_signals ORDER BY 1')]

total = c.iloc[-1] / c.iloc[0] - 1
annual = (c.iloc[-1] / c.iloc[0]) ** (252 / len(c)) - 1
vol = ret.std() * np.sqrt(252)
last = cols.iloc[-1]
months = cols.groupby(cols['date'].str[:7]).tail(1)

data = {
    'days': days, 'years': years, 'signals': signals,
    'monthly': x.monthly_table(x.load()), 'drawdowns': x.drawdown_table(x.load()),
    'risk': x.risk_table(x.load()), 'methods': x.METHODS, 'pipeline': x.PIPELINE,
    'caution': x.CAUTION, 'intro': x.INTRO, 'short': x.SHORT_VERSION, 'story': x.STORY, 'charts': x.CHARTS, 'monthNote': x.MONTH_NOTE, 'ddNote': x.DD_NOTE,
    'stats': [['Total return', f'{total:+.1%}'], ['Per year', f'{annual:+.1%}'],
              ['Volatility', f'{vol:.1%}'], ['Sharpe ratio (rf 2%)', f'{(annual - .02) / vol:.2f}'],
              ['Max drawdown', f"{cols['dd'].min():.1f}%"], ['Avg daily volume', f"{cols['vol'].mean():.1f}M"]],
    'position': [['At the last close', 'Value', 'Price vs. value'],
                 ['Close', f'${last.close:.2f}', ''],
                 *[[f'{n}-day average', f'${ma[n].iloc[-1] + 1e-9:.2f}', f'{last.close / ma[n].iloc[-1] - 1:+.1%}'] for n in (20, 50, 200)],
                 ['Upper Bollinger band', f'${last.bbu:.2f}', f'{last.close / last.bbu - 1:+.1%}'],
                 ['RSI (14)', f'{last.rsi:.1f}', 'neutral']],
    'months': [['Date', 'Close', 'Drawdown', 'RSI']] + [
        [r.date, f'{r.close:.2f}', f'{r.dd:.1f}%', '' if pd.isna(r.rsi) else f'{r.rsi:.1f}']
        for r in months.itertuples()],
}
faces = ''.join(
    f"@font-face{{font-family:Lato;font-weight:{weight};font-display:swap;src:url(data:font/woff2;base64,"
    f"{base64.b64encode((ROOT / 'fonts' / f'Lato-{name}.woff2').read_bytes()).decode()}) format('woff2')}}"
    for name, weight in (('Regular', 400), ('Bold', 700)))
html = (ROOT / 'docs' / 'template.html').read_text().replace('__FONTS__', faces).replace('__DATA__', json.dumps(data, separators=(',', ':')))
(ROOT / 'docs' / 'index.html').write_text(html)
print('Wrote docs/index.html')
