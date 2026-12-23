"""Extra breakdowns shared by the PDF and web page builders."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RF = 0.02
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()


def load():
    return pd.read_csv(ROOT / 'aapl_stock_data.csv', parse_dates=['Date']).set_index('Date')


def monthly_table(df):
    c = df['Close']
    end = c.resample('ME').last()
    ret = end.pct_change()
    ret.iloc[0] = end.iloc[0] / c.iloc[0] - 1
    rows = [['Year'] + MONTHS]
    for year, g in ret.groupby(ret.index.year):
        by_month = {d.month: f'{v * 100:+.1f}' for d, v in g.items()}
        rows.append([str(year)] + [by_month.get(m, '') for m in range(1, 13)])
    return rows


def drawdown_table(df, count=4):
    c = df['Close']
    dd = c / c.cummax() - 1
    episodes, peak, under = [], c.index[0], False
    for day, value in dd.items():
        if value < 0:
            under = True
            continue
        if under:
            episodes.append((peak, dd[peak:day].idxmin(), day))
        peak, under = day, False
    if under:
        episodes.append((peak, dd[peak:].idxmin(), None))
    episodes.sort(key=lambda e: dd[e[1]])
    rows = [['Peak', 'Low', 'Depth', 'Days down', 'Recovered']]
    for peak, low, back in episodes[:count]:
        rows.append([f'{peak:%d %b %Y}', f'{low:%d %b %Y}', f'{dd[low]:.1%}',
                     str(len(c[peak:low]) - 1), 'Not yet' if back is None else f'{back:%d %b %Y}'])
    return rows


def risk_table(df):
    c = df['Close']
    r = c.pct_change().dropna()
    annual = (c.iloc[-1] / c.iloc[0]) ** (252 / len(c)) - 1
    downside = np.sqrt((np.minimum(r - RF / 252, 0) ** 2).mean()) * np.sqrt(252)
    worst_dd = (c / c.cummax() - 1).min()
    vol = r.rolling(30).std().dropna() * np.sqrt(252)
    return [
        ['Measure', 'Value', 'What it says'],
        ['Sortino ratio', f'{(annual - RF) / downside:.2f}', 'Like Sharpe, but only bad days count against it'],
        ['Calmar ratio', f'{annual / -worst_dd:.2f}', 'Yearly return compared with the worst fall'],
        ['1-day 95% value at risk', f'{-r.quantile(.05):.1%}', 'About 1 day in 20 was worse than this'],
        ['Best day', f'{r.max():+.1%}', f'{r.idxmax():%d %b %Y}'],
        ['Worst day', f'{r.min():+.1%}', f'{r.idxmin():%d %b %Y}'],
        ['Up days / down days', f'{(r > 0).sum()} / {(r < 0).sum()}', 'Only a few more good days than bad'],
        ['30-day volatility range', f'{vol.min():.1%} to {vol.max():.1%}', 'Annualized'],
    ]


INTRO = [
    'I built this project to take one stock all the way through a data workflow: get daily prices, store them, calculate the usual indicators in Python, repeat the core ones in SQL, and explain what comes out.',
    'One thing before any numbers: I made these prices up. I had no internet access in the environment I used, so I simulated 605 days that behave a bit like Apple (AAPL). Please read every figure as practice material. None of it is what Apple\'s stock did.',
]

SHORT_VERSION = 'If you only have a minute: $10,000 put in at the start would have been worth about $14,577 at the end. Getting there was bumpy. At the August 2024 high the same money was worth about $18,029, and a good part of that was gone again by April 2025.'

STORY = [
    ('A rough start (January to March 2023)', 'The first three months all ended lower: -2.7%, -7.4% and -4.0%. By 15 March the price was $109.56, down 21.2% from its January high. $10,000 put in at the start would have shrunk to $8,482.'),
    ('The climb back (April to December 2023)', 'It took until 11 September to get back to that January high. October then added 15.4%, and the year closed at $162.46, up 25.8% from where it began.'),
    ('The best stretch (January to August 2024)', 'There were two smaller dips of about 10% and 9%, both recovered within a few months. March (+13.3%), June (+9.6%) and August (+16.1%) did most of the lifting. The price peaked at $232.88 on 22 August.'),
    ('The long slide (September 2024 to February 2025)', 'September lost 9.3% and the rest of the autumn went nowhere much. January 2025 was the worst month of the whole period at -12.8%. On 17 January the 50-day average dropped below the 200-day average, and on 3 February the price hit $168.01, 27.9% under the peak.'),
    ('Where it leaves off (February to April 2025)', 'February bounced 8.3%, March was flat and April added 2.9% up to the 25th. The last price is $188.29. That is above the recent averages and still below the 200-day one, so the recovery is real but unfinished.'),
]

# file name: (heading, what you are looking at, what I take from it)
CHARTS = {
    '01_price_trend_ma.png': ('Price and moving averages',
        'The dark line is the closing price. The coloured lines are averages of the last 20, 50 and 200 days. The longer the window, the calmer the line and the slower it reacts.',
        'For most of 2024 the price sat above a rising 200-day average. That changed in early 2025. The 200-day line only starts in October 2023 because it needs 200 days of history first.'),
    '02_returns_distribution.png': ('Daily returns',
        'Each bar counts the days that had a daily move of about that size. The solid line is the average day and the dotted lines mark one standard deviation either side.',
        'Most days are small and the average is only +0.08%, yet it adds up over 605 days. The shape is close to a bell curve (excess kurtosis 0.25) because my model draws from one. Real stocks usually have more extreme days than this.'),
    '03_cumulative_returns.png': ('Cumulative return',
        'This is the total gain or loss compared with the first day. Zero means you are back where you started.',
        'You would have been under water for much of 2023, ahead by about 80% at the best moment and ahead by 45.8% at the end. Which of those you remember depends a lot on when you look.'),
    '04_bollinger_bands.png': ('Bollinger Bands',
        'The shaded band sits two standard deviations above and below the 20-day average. It widens when prices jump around and narrows when they settle.',
        'The band was wide in August 2024 and January 2025, the two most dramatic moments. The last close is just above the top of the band, which some traders read as stretched.'),
    '05_price_rsi.png': ('Price and RSI',
        'RSI is a score from 0 to 100 comparing recent gains with recent losses over 14 days. Above 70 is usually called overbought and below 30 oversold.',
        'It was above 70 on 13% of days and below 30 on 8%. The final reading of 64.9 is on the warm side of normal.'),
    '06_drawdown.png': ('Drawdown',
        'This shows how far the price is below its highest point so far. It is zero at each new high.',
        'I find this the most honest chart of the six, because it shows what holding on felt like. The deepest point is -27.9%, and on the last day the gap is still 19.1%.'),
}

METHODS = [
    ['Measure', 'How I calculate it', 'In plain words'],
    ['Daily return', 'Today\'s close / yesterday\'s close - 1', 'How much it moved today'],
    ['Annualized return', '(last close / first close) ^ (252 / days) - 1', 'The steady yearly rate that ends in the same place'],
    ['Volatility', 'Std dev of daily returns × √252', 'How bumpy the ride was'],
    ['Sharpe ratio', '(annualized return - 2%) / volatility', 'What you got for putting up with the bumps'],
    ['Moving average', 'Mean of the last 20, 50 or 200 closes', 'The direction once the daily noise is smoothed out'],
    ['RSI (14)', '100 - 100 / (1 + average gain / average loss)', 'Whether recent days leaned up or down'],
    ['Bollinger Bands', '20-day average ± 2 standard deviations', 'The range that has been normal lately'],
    ['Drawdown', 'Close / highest close so far - 1', 'How far you are below your best moment'],
]

PIPELINE = [
    ('Make the data', 'generate_mock_yfinance_data() picks one random return for each weekday, using a fixed seed so you get the same result I did. It then builds open, high, low and volume around each close. I did not remove market holidays.'),
    ('Save it', 'The raw table goes to aapl_stock_data.csv, so you can open it in a spreadsheet.'),
    ('Do the maths', 'calculate_technical_indicators() adds returns, averages, volatility, RSI, bands and drawdown using pandas rolling windows.'),
    ('Store it', 'create_sql_database() puts raw prices and calculated values in two separate SQLite tables, so a mistake in a calculation never touches the source. Days without enough history are left empty.'),
    ('Draw it', 'generate_visualizations() saves the six charts.'),
    ('Check it in SQL', 'sql_analysis_tables.sql rebuilds the core numbers from the raw prices. Its moving averages and drawdown match the pandas ones, which is a useful sign that neither side is wrong.'),
]

CAUTION = [
    'My model treats every day as a fresh coin toss that ignores what came before. So the crossover, the RSI readings and the bands cannot predict anything here. They are in the project to show how to build them.',
    'The model uses one fixed daily volatility (1.65%, about 26% a year). The calm and stormy patches you see are luck.',
    'I ran one random seed. Another seed would tell a different story, with a different return and a different worst fall.',
    'To find out whether a signal really works, I would need real adjusted prices, a period held back for testing, trading costs and a comparison with simply buying and holding.',
    'This is a learning project and not financial advice. Past results, simulated or real, do not promise future ones.',
]

MONTH_NOTE = 'Each box is the change from one month-end to the next. The first month starts at the first close and April 2025 stops on the 25th. Exactly half of the 28 months rose (14), so the gain comes from the good months being bigger, such as August 2024 (+16.1%) and October 2023 (+15.4%).'
DD_NOTE = 'A drawdown is a fall from a high. Days down counts trading days from the high to the bottom. The 2023 fall needed another 128 trading days to recover, about three times as long as it took to happen. The 2024 one had not recovered when the data ends.'
