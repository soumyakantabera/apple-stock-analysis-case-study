# Up 45.8%, and still 19.1% below the peak

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/) [![SQLite](https://img.shields.io/badge/SQLite-Window_functions-003B57?style=flat-square&logo=sqlite&logoColor=white)](https://www.sqlite.org/) [![pandas](https://img.shields.io/badge/pandas-data-150458?style=flat-square&logo=pandas&logoColor=white)](https://pandas.pydata.org/) [![NumPy](https://img.shields.io/badge/NumPy-maths-013243?style=flat-square&logo=numpy&logoColor=white)](https://numpy.org/) [![Matplotlib](https://img.shields.io/badge/Matplotlib-charts-11557C?style=flat-square)](https://matplotlib.org/) [![ReportLab](https://img.shields.io/badge/ReportLab-PDF-B31B1B?style=flat-square)](https://www.reportlab.com/) [![MIT license](https://img.shields.io/badge/License-MIT-2EA44F?style=flat-square)](LICENSE)

My walk through 28 months of an Apple (AAPL) stock project, built in Python and SQL.

I built this project to take one stock all the way through a data workflow: get daily prices, store them, calculate the usual indicators in Python, repeat the core ones in SQL, and explain what comes out.

One thing before any numbers: I made these prices up. I had no internet access in the environment I used, so I simulated 605 days that behave a bit like Apple (AAPL). Please read every figure as practice material. None of it is what Apple's stock did.

## <img src="assets/icon-download.svg" width="22" alt=""> Downloads

[![Download the one-page summary](https://img.shields.io/badge/Download-One--page_summary-0F7A5F?style=for-the-badge&logo=data:image/svg%2bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgd2lkdGg9IjI0IiBoZWlnaHQ9IjI0IiByb2xlPSJpbWciIGFyaWEtbGFiZWw9InN0b3J5Ij48ZyBmaWxsPSJub25lIiBzdHJva2U9IiMyYTc4ZDYiIHN0cm9rZS13aWR0aD0iMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTIgNmMtMi0yLTUtMi04LTF2MTRjMy0xIDYtMSA4IDEgMi0yIDUtMiA4LTFWNWMtMy0xLTYtMS04IDF6bTAgMHYxNCIvPjwvZz48L3N2Zz4K)](https://github.com/soumyakantabera/apple-stock-analysis-case-study/raw/main/AAPL_One_Pager.pdf)
[![Download the PDF report](https://img.shields.io/badge/Download-PDF_report-D03B3B?style=for-the-badge&logo=data:image/svg%2bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgd2lkdGg9IjI0IiBoZWlnaHQ9IjI0IiByb2xlPSJpbWciIGFyaWEtbGFiZWw9InJlcG9ydCI%2BPGcgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmZmZmIiBzdHJva2Utd2lkdGg9IjIiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCI%2BPHBhdGggZD0iTTYgM2g4bDQgNHYxNEg2ek0xNCAzdjRoNE05IDEyaDZNOSAxNmg2Ii8%2BPC9nPjwvc3ZnPgo%3D)](https://github.com/soumyakantabera/apple-stock-analysis-case-study/raw/main/AAPL_Stock_Case_Study_Report.pdf)
[![Download the Python code](https://img.shields.io/badge/Download-Python_code-3776AB?style=for-the-badge&logo=data:image/svg%2bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgd2lkdGg9IjI0IiBoZWlnaHQ9IjI0IiByb2xlPSJpbWciIGFyaWEtbGFiZWw9ImNvZGUiPjxnIGZpbGw9Im5vbmUiIHN0cm9rZT0iI2ZmZmZmZiIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiPjxwYXRoIGQ9Im04IDctNSA1IDUgNW04LTEwIDUgNS01IDVNMTQgNGwtNCAxNiIvPjwvZz48L3N2Zz4K)](https://github.com/soumyakantabera/apple-stock-analysis-case-study/raw/main/downloads/aapl-python-code.zip)
[![Download the SQL file](https://img.shields.io/badge/Download-SQL_file-003B57?style=for-the-badge&logo=data:image/svg%2bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgd2lkdGg9IjI0IiBoZWlnaHQ9IjI0IiByb2xlPSJpbWciIGFyaWEtbGFiZWw9ImRhdGFiYXNlIj48ZyBmaWxsPSJub25lIiBzdHJva2U9IiNmZmZmZmYiIHN0cm9rZS13aWR0aD0iMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48ZWxsaXBzZSBjeD0iMTIiIGN5PSI1LjUiIHJ4PSI4IiByeT0iMi44Ii8%2BPHBhdGggZD0iTTQgNS41djEzYzAgMS41IDMuNiAyLjggOCAyLjhzOC0xLjMgOC0yLjh2LTEzTTQgMTJjMCAxLjUgMy42IDIuOCA4IDIuOHM4LTEuMyA4LTIuOCIvPjwvZz48L3N2Zz4K)](https://github.com/soumyakantabera/apple-stock-analysis-case-study/raw/main/downloads/aapl-sql.zip)

The Python and SQL buttons give you a zip. To read the code here instead, open [aapl_case_study.py](aapl_case_study.py), [analysis_extras.py](analysis_extras.py), [build_report.py](build_report.py), [build_dashboard.py](docs/build_dashboard.py) or [sql_analysis_tables.sql](sql_analysis_tables.sql).

![AAPL price with moving averages](plots/01_price_trend_ma.png)

If you only have a minute: $10,000 put in at the start would have been worth about $14,577 at the end. Getting there was bumpy. At the August 2024 high the same money was worth about $18,029, and a good part of that was gone again by April 2025.

If you would rather click around, open the [interactive page](docs/index.html) (download it first, or publish `docs/` with GitHub Pages). There is also a [PDF version](AAPL_Stock_Case_Study_Report.pdf) and a [one-page summary](AAPL_One_Pager.pdf).

## <img src="assets/icon-chart.svg" width="22" alt=""> The numbers at a glance

| Metric | Value | What I make of it |
|---|---|---|
| Total return | +45.8% | A strong result over 605 trading days |
| Per year | +17.0% | Above the long-run stock average of about 10% |
| Volatility | 25.5% | Bumpy, as growth tech tends to be |
| Sharpe ratio (rf = 2%) | 0.59 | Decent, not outstanding |
| Worst fall | -27.9% | August 2024 to February 2025, not recovered |
| Average daily volume | 77.6M shares | Easy to buy and sell |
| RSI (14) at the end | 64.9 | Warm, but below 70 |

## <img src="assets/icon-story.svg" width="22" alt=""> The 28 months, told simply

### A rough start (January to March 2023)

The first three months all ended lower: -2.7%, -7.4% and -4.0%. By 15 March the price was $109.56, down 21.2% from its January high. $10,000 put in at the start would have shrunk to $8,482.

### The climb back (April to December 2023)

It took until 11 September to get back to that January high. October then added 15.4%, and the year closed at $162.46, up 25.8% from where it began.

### The best stretch (January to August 2024)

There were two smaller dips of about 10% and 9%, both recovered within a few months. March (+13.3%), June (+9.6%) and August (+16.1%) did most of the lifting. The price peaked at $232.88 on 22 August.

### The long slide (September 2024 to February 2025)

September lost 9.3% and the rest of the autumn went nowhere much. January 2025 was the worst month of the whole period at -12.8%. On 17 January the 50-day average dropped below the 200-day average, and on 3 February the price hit $168.01, 27.9% under the peak.

### Where it leaves off (February to April 2025)

February bounced 8.3%, March was flat and April added 2.9% up to the 25th. The last price is $188.29. That is above the recent averages and still below the 200-day one, so the recovery is real but unfinished.

## <img src="assets/icon-chart.svg" width="22" alt=""> The charts, one at a time

### Price and moving averages

The dark line is the closing price. The coloured lines are averages of the last 20, 50 and 200 days. The longer the window, the calmer the line and the slower it reacts.

![Price and moving averages](plots/01_price_trend_ma.png)

For most of 2024 the price sat above a rising 200-day average. That changed in early 2025. The 200-day line only starts in October 2023 because it needs 200 days of history first.

### Daily returns

Each bar counts the days that had a daily move of about that size. The solid line is the average day and the dotted lines mark one standard deviation either side.

![Daily returns](plots/02_returns_distribution.png)

Most days are small and the average is only +0.08%, yet it adds up over 605 days. The shape is close to a bell curve (excess kurtosis 0.25) because my model draws from one. Real stocks usually have more extreme days than this.

### Cumulative return

This is the total gain or loss compared with the first day. Zero means you are back where you started.

![Cumulative return](plots/03_cumulative_returns.png)

You would have been under water for much of 2023, ahead by about 80% at the best moment and ahead by 45.8% at the end. Which of those you remember depends a lot on when you look.

### Bollinger Bands

The shaded band sits two standard deviations above and below the 20-day average. It widens when prices jump around and narrows when they settle.

![Bollinger Bands](plots/04_bollinger_bands.png)

The band was wide in August 2024 and January 2025, the two most dramatic moments. The last close is just above the top of the band, which some traders read as stretched.

### Price and RSI

RSI is a score from 0 to 100 comparing recent gains with recent losses over 14 days. Above 70 is usually called overbought and below 30 oversold.

![Price and RSI](plots/05_price_rsi.png)

It was above 70 on 13% of days and below 30 on 8%. The final reading of 64.9 is on the warm side of normal.

### Drawdown

This shows how far the price is below its highest point so far. It is zero at each new high.

![Drawdown](plots/06_drawdown.png)

I find this the most honest chart of the six, because it shows what holding on felt like. The deepest point is -27.9%, and on the last day the gap is still 19.1%.

## Digging a bit deeper

### Month by month (%)

| Year | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2023 | -2.7 | -7.4 | -4.0 | +4.6 | -0.4 | +5.6 | -3.7 | +7.2 | +5.6 | +15.4 | -2.3 | +7.5 |
| 2024 | -5.6 | +3.2 | +13.3 | -2.3 | +2.8 | +9.6 | -3.0 | +16.1 | -9.3 | +3.7 | -4.0 | -2.9 |
| 2025 | -12.8 | +8.3 | -0.6 | +2.9 |  |  |  |  |  |  |  |  |

Each box is the change from one month-end to the next. The first month starts at the first close and April 2025 stops on the 25th. Exactly half of the 28 months rose (14), so the gain comes from the good months being bigger, such as August 2024 (+16.1%) and October 2023 (+15.4%).

### The four biggest falls

| Peak | Low | Depth | Days down | Recovered |
|---|---|---|---|---|
| 22 Aug 2024 | 03 Feb 2025 | -27.9% | 117 | Not yet |
| 13 Jan 2023 | 15 Mar 2023 | -21.2% | 43 | 11 Sep 2023 |
| 29 Dec 2023 | 11 Jan 2024 | -10.4% | 9 | 12 Mar 2024 |
| 08 Apr 2024 | 03 May 2024 | -9.2% | 19 | 05 Jun 2024 |

A drawdown is a fall from a high. Days down counts trading days from the high to the bottom. The 2023 fall needed another 128 trading days to recover, about three times as long as it took to happen. The 2024 one had not recovered when the data ends.

### Risk from other angles

| Measure | Value | What it says |
|---|---|---|
| Sortino ratio | 0.88 | Like Sharpe, but only bad days count against it |
| Calmar ratio | 0.61 | Yearly return compared with the worst fall |
| 1-day 95% value at risk | 2.5% | About 1 day in 20 was worse than this |
| Best day | +6.4% | 20 Oct 2023 |
| Worst day | -5.3% | 03 Jan 2024 |
| Up days / down days | 316 / 287 | Only a few more good days than bad |
| 30-day volatility range | 15.9% to 32.6% | Annualized |

### What each measure means

| Measure | How I calculate it | In plain words |
|---|---|---|
| Daily return | Today's close / yesterday's close - 1 | How much it moved today |
| Annualized return | (last close / first close) ^ (252 / days) - 1 | The steady yearly rate that ends in the same place |
| Volatility | Std dev of daily returns × √252 | How bumpy the ride was |
| Sharpe ratio | (annualized return - 2%) / volatility | What you got for putting up with the bumps |
| Moving average | Mean of the last 20, 50 or 200 closes | The direction once the daily noise is smoothed out |
| RSI (14) | 100 - 100 / (1 + average gain / average loss) | Whether recent days leaned up or down |
| Bollinger Bands | 20-day average ± 2 standard deviations | The range that has been normal lately |
| Drawdown | Close / highest close so far - 1 | How far you are below your best moment |

## <img src="assets/icon-code.svg" width="22" alt=""> How it works under the hood

1. **Make the data.** generate_mock_yfinance_data() picks one random return for each weekday, using a fixed seed so you get the same result I did. It then builds open, high, low and volume around each close. I did not remove market holidays.
2. **Save it.** The raw table goes to aapl_stock_data.csv, so you can open it in a spreadsheet.
3. **Do the maths.** calculate_technical_indicators() adds returns, averages, volatility, RSI, bands and drawdown using pandas rolling windows.
4. **Store it.** create_sql_database() puts raw prices and calculated values in two separate SQLite tables, so a mistake in a calculation never touches the source. Days without enough history are left empty.
5. **Draw it.** generate_visualizations() saves the six charts.
6. **Check it in SQL.** sql_analysis_tables.sql rebuilds the core numbers from the raw prices. Its moving averages and drawdown match the pandas ones, which is a useful sign that neither side is wrong.

## <img src="assets/icon-database.svg" width="22" alt=""> The data

With a live connection I would have run:

```python
import yfinance as yf
df = yf.download('AAPL', start='2023-01-01', end='2025-04-25', auto_adjust=True)
```

I had no internet access, so the prices come from a Geometric Brownian Motion model with a daily drift of 0.092% and daily volatility of 1.65%, chosen to resemble AAPL. The path has rallies, flat stretches and drawdowns, but none of it is historical data.

### Where it is stored

The raw data is in `aapl_stock_data.csv`. The database `finance_case_study.db` has two tables:

- `stock_prices` (605 rows): id, date, open, high, low, close, adj_close, volume
- `technical_indicators` (605 rows): id, date, daily_return, log_return, ma_20/50/200, volatility_30d (annualized), rsi_14, bb_upper/middle/lower, drawdown

Keeping them apart means the indicators can be recalculated or extended without touching the raw prices.

First five rows of `stock_prices`:

| Date       | Open   | High   | Low    | Close  | Volume (M) |
|------------|--------|--------|--------|--------|------------|
| 2023-01-02 | 128.91 | 129.88 | 127.57 | 129.17 | 59.22      |
| 2023-01-03 | 128.83 | 131.75 | 126.33 | 128.99 | 58.62      |
| 2023-01-04 | 130.16 | 132.00 | 129.15 | 130.49 | 82.00      |
| 2023-01-05 | 134.32 | 135.33 | 132.61 | 133.89 | 100.20     |
| 2023-01-06 | 133.58 | 134.17 | 132.98 | 133.49 | 95.64      |

## <img src="assets/icon-database.svg" width="22" alt=""> The SQL side

`sql_analysis_tables.sql` is written for SQLite and builds these tables:

- `daily_returns`: previous close (LAG), simple and log returns
- `moving_averages`: 20, 50 and 200-day averages and the Bollinger middle band
- `drawdown_analysis`: running maximum and drawdown from it
- `yearly_performance`: start and end close, total return, average volume, max drawdown and trading days per year
- `technical_signals`: Golden Cross and Death Cross dates
- `rsi_base`: price change, gain and loss, as inputs for RSI

The window functions carry over to BigQuery, Snowflake and PostgreSQL. Column types and functions such as `strftime` and the two-argument `MAX` need adjusting.

Latest moving averages:

```sql
SELECT date, close, ma_20, ma_50, ma_200 
FROM moving_averages 
ORDER BY date DESC LIMIT 5;
```

| Date       | Close  | MA20   | MA50   | MA200  |
|------------|--------|--------|--------|--------|
| 2025-04-25 | 188.29 | 181.79 | 177.45 | 193.46 |
| 2025-04-24 | 186.84 | 181.47 | 177.17 | 193.50 |
| 2025-04-23 | 182.59 | 181.20 | 176.90 | 193.55 |
| 2025-04-22 | 179.85 | 180.80 | 176.70 | 193.63 |
| 2025-04-21 | 182.45 | 180.44 | 176.49 | 193.71 |

Yearly performance:

| Year       | Start close | End close | Return | Avg volume (M) | Max drawdown | Days |
|------------|-------------|-----------|--------|----------------|--------------|------|
| 2023       | 129.17      | 162.46    | +25.8% | 76.7           | -21.2%       | 260  |
| 2024       | 160.13      | 195.13    | +21.9% | 78.9           | -19.9%       | 262  |
| 2025 (YTD) | 193.17      | 188.29    | -2.5%  | 76.7           | -13.9%       | 83   |

Drawdowns in this table restart each January, so they are smaller than the -27.9% that spans 2024 and 2025.

Crossovers (only days with a full 200-day history count):

| Signal date | Type        | Close  | Description                      |
|-------------|-------------|--------|----------------------------------|
| 2025-01-17  | Death Cross | 173.23 | 50-day MA crossed below 200-day  |

## What I would not claim

- My model treats every day as a fresh coin toss that ignores what came before. So the crossover, the RSI readings and the bands cannot predict anything here. They are in the project to show how to build them.
- The model uses one fixed daily volatility (1.65%, about 26% a year). The calm and stormy patches you see are luck.
- I ran one random seed. Another seed would tell a different story, with a different return and a different worst fall.
- To find out whether a signal really works, I would need real adjusted prices, a period held back for testing, trading costs and a comparison with simply buying and holding.
- This is a learning project and not financial advice. Past results, simulated or real, do not promise future ones.

## Where I could take it next

Real price data, several stocks in one portfolio, company earnings alongside prices, or a model that tries to spot calm and turbulent periods.

## Project structure

```
apple-stock-analysis-case-study/
├── aapl_case_study.py          # Main pipeline (data, indicators, database, plots)
├── aapl_stock_data.csv         # Simulated OHLCV
├── finance_case_study.db       # SQLite (stock_prices + technical_indicators)
├── sql_analysis_tables.sql     # SQL tables and signal detection
├── analysis_extras.py          # Extra tables shared by the PDF and web page
├── assets/                     # Icons
├── build_report.py             # Builds the PDF
├── build_onepager.py           # Builds the one-page summary
├── downloads/                  # Zipped Python and SQL for the download buttons
├── docs/
│   ├── index.html              # Interactive report (self-contained)
│   ├── template.html           # Page layout and behaviour
│   └── build_dashboard.py      # Builds index.html
├── fonts/                      # Lato (SIL Open Font License)
├── plots/                      # 6 PNG charts (160 dpi)
│   ├── 01_price_trend_ma.png
│   ├── 02_returns_distribution.png
│   ├── 03_cumulative_returns.png
│   ├── 04_bollinger_bands.png
│   ├── 05_price_rsi.png
│   └── 06_drawdown.png
├── AAPL_Stock_Case_Study_Report.pdf  # PDF version of the report
├── AAPL_One_Pager.pdf          # One-page summary
└── README.md
```

## <img src="assets/icon-code.svg" width="22" alt=""> How to run it

```bash
git clone https://github.com/soumyakantabera/apple-stock-analysis-case-study
cd apple-stock-analysis-case-study
pip install pandas numpy matplotlib reportlab
python aapl_case_study.py
python docs/build_dashboard.py
python build_report.py
python build_onepager.py
sqlite3 finance_case_study.db < sql_analysis_tables.sql   # optional
```

MIT licensed. See [LICENSE](LICENSE).
