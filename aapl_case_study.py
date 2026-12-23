#!/usr/bin/env python3
"""
AAPL stock case study.

Builds simulated daily prices, saves them to CSV and SQLite, computes
technical indicators and draws six charts.

The prices come from Geometric Brownian Motion because no live data feed
was available. They are not real AAPL prices.

Date: April 2026
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib import font_manager
import glob
import sqlite3
import os
from datetime import datetime

# Chart style, shared by all six figures
for _font in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', '*.ttf')):
    font_manager.fontManager.addfont(_font)

INK, MUTED, GRID = '#14213d', '#5b6478', '#e6e9f0'
BLUE, ORANGE, AQUA, RED = '#2a78d6', '#eb6834', '#1baf7a', '#d03b3b'

plt.rcParams.update({
    'font.family': ['Lato', 'DejaVu Sans'],
    'font.size': 15, 'text.color': INK, 'axes.labelcolor': MUTED,
    'xtick.color': MUTED, 'ytick.color': MUTED,
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.spines.left': False,
    'axes.axisbelow': True, 'axes.edgecolor': GRID, 'axes.grid': True, 'axes.grid.axis': 'y', 'grid.color': GRID,
    'xtick.major.size': 0, 'ytick.major.size': 0,
    'axes.titlesize': 20, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left',
    'axes.titlepad': 44, 'legend.frameon': False,
})

TICKER = 'AAPL'
START_DATE = '2023-01-01'
END_DATE = '2025-04-25'
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'finance_case_study.db')
CSV_PATH = os.path.join(BASE_DIR, 'aapl_stock_data.csv')
PLOTS_DIR = os.path.join(BASE_DIR, 'plots', '')

def generate_mock_yfinance_data(start_date: str, end_date: str, ticker: str) -> pd.DataFrame:
    """
    Simulate AAPL-like daily data in the shape yfinance.download() returns:
    Open, High, Low, Close, Adj Close, Volume.
    """
    dates = pd.date_range(start=start_date, end=end_date, freq='B')  # Business days only
    n = len(dates)
    
    np.random.seed(42)  # Reproducible results
    
    # Parameters chosen to resemble AAPL over 2023-2025
    # ~0.09% daily drift (~25% annualized), ~1.6% daily vol (~25% ann. vol)
    daily_drift = 0.00092
    daily_vol = 0.0165
    
    returns = np.random.normal(daily_drift, daily_vol, n)
    close_prices = 128.0 * np.cumprod(1 + returns)  # Start near $128-130 in early 2023
    
    # Build open, high and low around the close
    open_prices = close_prices * (1 + np.random.uniform(-0.004, 0.004, n))
    high_prices = np.maximum(open_prices, close_prices) * (1 + np.random.uniform(0.003, 0.022, n))
    low_prices = np.minimum(open_prices, close_prices) * (1 + np.random.uniform(-0.022, -0.003, n))
    
    # Volume: a random base, scaled up on large-move days
    base_volume = np.random.randint(45_000_000, 95_000_000, n)
    volume = (base_volume * (1 + np.abs(returns) * 8)).astype(int)
    
    df = pd.DataFrame({
        'Date': dates,
        'Open': np.round(open_prices, 2),
        'High': np.round(high_prices, 2),
        'Low': np.round(low_prices, 2),
        'Close': np.round(close_prices, 2),
        'Adj Close': np.round(close_prices, 2),  # Simplified - no splits/dividends modeled
        'Volume': volume
    })
    
    # Make sure High and Low bracket Open and Close
    df['High'] = df[['Open', 'Close', 'High']].max(axis=1)
    df['Low'] = df[['Open', 'Close', 'Low']].min(axis=1)
    
    df.set_index('Date', inplace=True)
    return df

def calculate_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Add returns, moving averages, volatility, RSI, Bollinger Bands and drawdown."""
    df = df.copy()
    
    # Returns
    df['daily_return'] = df['Close'].pct_change()
    df['log_return'] = np.log(df['Close'] / df['Close'].shift(1))
    
    # Moving Averages (trend following)
    df['ma_20'] = df['Close'].rolling(window=20).mean()
    df['ma_50'] = df['Close'].rolling(window=50).mean()
    df['ma_200'] = df['Close'].rolling(window=200).mean()
    
    # Rolling Volatility (annualized)
    df['volatility_30d'] = df['daily_return'].rolling(window=30).std() * np.sqrt(252)
    
    # RSI (14-period) - momentum oscillator
    delta = df['Close'].diff()
    gain = delta.where(delta > 0, 0).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['rsi_14'] = 100 - (100 / (1 + rs))
    
    # Bollinger Bands (20, 2)
    bb_std = df['Close'].rolling(window=20).std()
    df['bb_middle'] = df['ma_20']
    df['bb_upper'] = df['ma_20'] + (bb_std * 2)
    df['bb_lower'] = df['ma_20'] - (bb_std * 2)
    
    # Drawdown (for risk analysis)
    df['cum_max'] = df['Close'].cummax()
    df['drawdown'] = (df['Close'] - df['cum_max']) / df['cum_max']
    
    return df

def create_sql_database(df: pd.DataFrame, df_ind: pd.DataFrame, db_path: str):
    """Create SQLite database with two tables: raw prices + calculated variables."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Clean previous runs
    cursor.execute("DROP TABLE IF EXISTS stock_prices")
    cursor.execute("DROP TABLE IF EXISTS technical_indicators")
    
    # Table 1: Raw stock prices (as from yfinance)
    cursor.execute("""
        CREATE TABLE stock_prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL UNIQUE,
            open REAL NOT NULL,
            high REAL NOT NULL,
            low REAL NOT NULL,
            close REAL NOT NULL,
            adj_close REAL NOT NULL,
            volume INTEGER NOT NULL
        )
    """)
    
    # Insert raw data
    df_reset = df.reset_index()
    df_reset['Date'] = df_reset['Date'].dt.strftime('%Y-%m-%d')
    for _, row in df_reset.iterrows():
        cursor.execute("""
            INSERT INTO stock_prices (date, open, high, low, close, adj_close, volume)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            row['Date'], float(row['Open']), float(row['High']), float(row['Low']),
            float(row['Close']), float(row['Adj Close']), int(row['Volume'])
        ))
    
    # Table 2: Technical indicators & derived variables
    cursor.execute("""
        CREATE TABLE technical_indicators (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL UNIQUE,
            daily_return REAL,
            log_return REAL,
            ma_20 REAL,
            ma_50 REAL,
            ma_200 REAL,
            volatility_30d REAL,
            rsi_14 REAL,
            bb_upper REAL,
            bb_middle REAL,
            bb_lower REAL,
            drawdown REAL
        )
    """)
    
    # Prepare indicators (replace NaN with NULL for SQLite)
    df_ind_reset = df_ind.reset_index()
    df_ind_reset = df_ind_reset.where(pd.notnull(df_ind_reset), None)
    df_ind_reset['Date'] = df_ind_reset['Date'].dt.strftime('%Y-%m-%d')
    
    for _, row in df_ind_reset.iterrows():
        cursor.execute("""
            INSERT INTO technical_indicators 
            (date, daily_return, log_return, ma_20, ma_50, ma_200, 
             volatility_30d, rsi_14, bb_upper, bb_middle, bb_lower, drawdown)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            row['Date'],
            row['daily_return'], row['log_return'],
            row['ma_20'], row['ma_50'], row['ma_200'],
            row['volatility_30d'], row['rsi_14'],
            row['bb_upper'], row['bb_middle'], row['bb_lower'],
            row['drawdown']
        ))
    
    conn.commit()
    
    # Quick verification
    print("\n[SQL] Verification queries:")
    print("stock_prices sample:")
    print(pd.read_sql_query("SELECT * FROM stock_prices LIMIT 3", conn).to_string(index=False))
    print("\ntechnical_indicators sample (non-null MA):")
    print(pd.read_sql_query(
        "SELECT date, ROUND(daily_return*100,2) as ret_pct, ROUND(ma_50,2) as ma50, ROUND(rsi_14,1) as rsi FROM technical_indicators WHERE ma_50 IS NOT NULL LIMIT 3", 
        conn
    ).to_string(index=False))
    
    conn.close()
    print(f"\n[SQL] Database saved to: {db_path}")
    print("[SQL] See sql_analysis_tables.sql for additional pure-SQL analysis tables (written for SQLite)")

def generate_visualizations(df: pd.DataFrame, df_ind: pd.DataFrame, plots_dir: str, ticker: str):
    """Draw the six charts and save them as PNG files."""
    os.makedirs(plots_dir, exist_ok=True)
    
    def save(fig, name):
        for ax in fig.axes:
            if not name.startswith('02'):
                ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 7)))
                ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
        fig.tight_layout()
        fig.savefig(f'{plots_dir}{name}', dpi=160)
        plt.close(fig)

    def legend(ax, n):
        ax.legend(loc='lower left', bbox_to_anchor=(-0.01, 1.0), ncol=n, fontsize=14, handlelength=1.4)

    # 1. Price and moving averages
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.plot(df.index, df['Close'], label='Close', linewidth=1.6, color=INK)
    ax.plot(df.index, df_ind['ma_20'], label='20-day average', linewidth=1.3, color=AQUA)
    ax.plot(df.index, df_ind['ma_50'], label='50-day average', linewidth=1.8, color=BLUE)
    ax.plot(df.index, df_ind['ma_200'], label='200-day average', linewidth=2.2, color=ORANGE)
    ax.set_title(f'{ticker} price and moving averages (simulated, USD)')
    legend(ax, 4)
    save(fig, '01_price_trend_ma.png')

    # 2. Daily return distribution
    fig, ax = plt.subplots(figsize=(10, 5.8))
    returns = df_ind['daily_return'].dropna() * 100
    ax.hist(returns, bins=50, color=BLUE, edgecolor='white', linewidth=1.2)
    mean_ret, std_ret = returns.mean(), returns.std()
    ax.axvline(mean_ret, color=INK, linewidth=1.8, label=f'Mean {mean_ret:.2f}%')
    ax.axvline(mean_ret + std_ret, color=INK, linestyle=':', label=f'One standard deviation either side ({std_ret:.2f}%)')
    ax.axvline(mean_ret - std_ret, color=INK, linestyle=':')
    ax.set_title(f'{ticker} daily returns (%), number of days')
    legend(ax, 2)
    save(fig, '02_returns_distribution.png')

    # 3. Cumulative return
    cum = ((1 + df_ind['daily_return'].fillna(0)).cumprod() - 1) * 100
    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(df.index, cum, color=BLUE, linewidth=2)
    ax.fill_between(df.index, cum, 0, alpha=0.12, color=BLUE)
    ax.axhline(0, color=INK, linewidth=1)
    ax.annotate(f'{cum.iloc[-1]:+.1f}%', (df.index[-1], cum.iloc[-1]), xytext=(6, 0),
                textcoords='offset points', va='center', fontweight='bold', annotation_clip=False)
    ax.set_title(f'{ticker} cumulative return (%)')
    save(fig, '03_cumulative_returns.png')

    # 4. Bollinger Bands
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.fill_between(df.index, df_ind['bb_upper'], df_ind['bb_lower'], color=BLUE, alpha=0.16,
                    linewidth=0, label='Band (\u00b12 standard deviations)')
    ax.plot(df.index, df_ind['bb_middle'], color=BLUE, linewidth=1.4, label='20-day average')
    ax.plot(df.index, df['Close'], color=INK, linewidth=1.3, label='Close')
    ax.set_title(f'{ticker} Bollinger Bands (USD)')
    legend(ax, 3)
    save(fig, '04_bollinger_bands.png')

    # 5. Price and RSI, two panels sharing the date axis
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7.4), sharex=True,
                                   gridspec_kw={'height_ratios': [2.6, 1]})
    ax1.plot(df.index, df['Close'], color=INK, linewidth=1.5)
    ax1.set_title(f'{ticker} price (USD) and 14-day RSI')
    ax2.plot(df.index, df_ind['rsi_14'], color=BLUE, linewidth=1.3)
    ax2.axhspan(30, 70, color=BLUE, alpha=0.07, linewidth=0)
    ax2.set_yticks([30, 50, 70])
    ax2.set_ylim(0, 100)
    ax2.set_ylabel('RSI')
    save(fig, '05_price_rsi.png')

    # 6. Drawdown
    fig, ax = plt.subplots(figsize=(10, 5.2))
    dd = df_ind['drawdown'] * 100
    ax.fill_between(df.index, dd, 0, color=RED, alpha=0.18, linewidth=0)
    ax.plot(df.index, dd, color=RED, linewidth=1.4)
    low = dd.idxmin()
    ax.annotate(f'{dd.min():.1f}% on {low:%d %b %Y}', (low, dd.min()), xytext=(-12, -2),
                textcoords='offset points', ha='right', va='center', fontweight='bold')
    ax.set_ylim(dd.min() * 1.12, 0)
    ax.set_title(f'{ticker} drawdown from the running peak (%)')
    save(fig, '06_drawdown.png')
    
    print(f"\n[Visualizations] All 6 plots saved to {plots_dir}")

def main():
    print("=" * 70)
    print("AAPL STOCK CASE STUDY (simulated data)")
    print("=" * 70)
    
    # Step 1: "Download" data (mock yfinance)
    print("\n[1/6] Generating mock yfinance data (AAPL-like, 2023-2025)...")
    df = generate_mock_yfinance_data(START_DATE, END_DATE, TICKER)
    print(f"       → {len(df)} trading days | Close range: ${df['Close'].min():.2f} to ${df['Close'].max():.2f}")
    
    # Step 2: CSV Export
    print("\n[2/6] Exporting to CSV...")
    df.to_csv(CSV_PATH, index=True, index_label='Date')
    print(f"       → Saved: {CSV_PATH}")
    
    # Step 3: Calculate indicators
    print("\n[3/6] Computing technical indicators & risk variables...")
    df_ind = calculate_technical_indicators(df)
    
    # Step 4: SQL tables
    print("\n[4/6] Creating SQLite database with raw + derived tables...")
    create_sql_database(df, df_ind, DB_PATH)
    
    # Step 5: Analysis summary
    print("\n[5/6] Running quantitative analysis...")
    total_ret = (df['Close'].iloc[-1] / df['Close'].iloc[0] - 1) * 100
    ann_ret = ((df['Close'].iloc[-1] / df['Close'].iloc[0]) ** (252 / len(df)) - 1) * 100
    ann_vol = df_ind['daily_return'].std() * np.sqrt(252) * 100
    sharpe = (ann_ret / 100 - 0.02) / (ann_vol / 100)
    max_dd = df_ind['drawdown'].min() * 100
    avg_vol_m = df['Volume'].mean() / 1_000_000
    
    print(f"""
    ╔══════════════════════════════════════════════════════════════════╗
    ║                    KEY PERFORMANCE METRICS                       ║
    ╠══════════════════════════════════════════════════════════════════╣
    ║  Period: {START_DATE} to {END_DATE} ({len(df)} trading days)     ║
    ║  Total Return:          {total_ret:>8.2f}%                              ║
    ║  Annualized Return:     {ann_ret:>8.2f}%                              ║
    ║  Annualized Volatility: {ann_vol:>8.2f}%                              ║
    ║  Sharpe Ratio (rf=2%):  {sharpe:>8.2f}                               ║
    ║  Maximum Drawdown:      {max_dd:>8.2f}%                              ║
    ║  Avg Daily Volume:      {avg_vol_m:>8.1f}M shares                         ║
    ╚══════════════════════════════════════════════════════════════════╝
    """)
    
    last_row = df_ind.iloc[-1]
    print(f"    Latest Close ({last_row.name.strftime('%Y-%m-%d')}): ${last_row['Close']:.2f}")
    print(f"    50-MA: ${last_row['ma_50']:.2f}  |  200-MA: ${last_row['ma_200']:.2f}")
    print(f"    RSI(14): {last_row['rsi_14']:.1f}  |  30d Ann. Vol: {last_row['volatility_30d']*100:.1f}%")
    
    # Step 6: Visualizations
    print("\n[6/6] Generating charts...")
    generate_visualizations(df, df_ind, PLOTS_DIR, TICKER)
    
    print("\n" + "=" * 70)
    print("CASE STUDY COMPLETE")
    print(f"  • CSV:           {CSV_PATH}")
    print(f"  • SQLite DB:     {DB_PATH} (2 tables: stock_prices + technical_indicators)")
    print(f"  • Visualizations: {PLOTS_DIR} (6 PNG files)")
    print("=" * 70)

if __name__ == "__main__":
    main()