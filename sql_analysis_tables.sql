-- =====================================================
-- SQL Analysis Tables for AAPL Case Study
-- Written for SQLite. Run after aapl_case_study.py has created stock_prices.
-- =====================================================

-- 1. Daily returns (LAG gives the previous close)
DROP TABLE IF EXISTS daily_returns;
CREATE TABLE daily_returns (
    date TEXT PRIMARY KEY,
    close REAL,
    prev_close REAL,
    daily_return REAL,
    log_return REAL
);

INSERT INTO daily_returns
SELECT 
    date,
    close,
    LAG(close, 1) OVER (ORDER BY date) AS prev_close,
    CASE 
        WHEN LAG(close, 1) OVER (ORDER BY date) IS NOT NULL 
        THEN (close - LAG(close, 1) OVER (ORDER BY date)) / LAG(close, 1) OVER (ORDER BY date)
        ELSE NULL 
    END AS daily_return,
    CASE 
        WHEN LAG(close, 1) OVER (ORDER BY date) IS NOT NULL 
        THEN LN(close / LAG(close, 1) OVER (ORDER BY date))
        ELSE NULL 
    END AS log_return
FROM stock_prices;

-- 2. Moving averages and the Bollinger middle band
-- Each average stays NULL until its window is full, matching the pandas output.
-- bb_upper and bb_lower are left NULL: SQLite has no built-in standard
-- deviation, so the Python script calculates them.
DROP TABLE IF EXISTS moving_averages;
CREATE TABLE moving_averages (
    date TEXT PRIMARY KEY,
    close REAL,
    ma_20 REAL,
    ma_50 REAL,
    ma_200 REAL,
    bb_middle REAL,
    bb_upper REAL,
    bb_lower REAL
);

INSERT INTO moving_averages
SELECT 
    date,
    close,
    CASE WHEN COUNT(*) OVER (ORDER BY date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) = 20
         THEN AVG(close) OVER (ORDER BY date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) END AS ma_20,
    CASE WHEN COUNT(*) OVER (ORDER BY date ROWS BETWEEN 49 PRECEDING AND CURRENT ROW) = 50
         THEN AVG(close) OVER (ORDER BY date ROWS BETWEEN 49 PRECEDING AND CURRENT ROW) END AS ma_50,
    CASE WHEN COUNT(*) OVER (ORDER BY date ROWS BETWEEN 199 PRECEDING AND CURRENT ROW) = 200
         THEN AVG(close) OVER (ORDER BY date ROWS BETWEEN 199 PRECEDING AND CURRENT ROW) END AS ma_200,
    CASE WHEN COUNT(*) OVER (ORDER BY date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) = 20
         THEN AVG(close) OVER (ORDER BY date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) END AS bb_middle,
    NULL AS bb_upper,
    NULL AS bb_lower
FROM stock_prices;

-- 3. Drawdown from the running maximum
DROP TABLE IF EXISTS drawdown_analysis;
CREATE TABLE drawdown_analysis (
    date TEXT PRIMARY KEY,
    close REAL,
    running_max REAL,
    drawdown REAL
);

INSERT INTO drawdown_analysis
SELECT 
    date,
    close,
    MAX(close) OVER (ORDER BY date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_max,
    (close - MAX(close) OVER (ORDER BY date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)) / 
        MAX(close) OVER (ORDER BY date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS drawdown
FROM stock_prices;

-- 4. Yearly performance
-- max_drawdown is measured inside each calendar year.
DROP TABLE IF EXISTS yearly_performance;
CREATE TABLE yearly_performance (
    year TEXT PRIMARY KEY,
    start_close REAL,
    end_close REAL,
    total_return REAL,
    avg_daily_vol REAL,   -- millions of shares
    max_drawdown REAL,
    trading_days INTEGER
);

WITH daily AS (
    SELECT
        strftime('%Y', date) AS year,
        close,
        volume,
        FIRST_VALUE(close) OVER (PARTITION BY strftime('%Y', date) ORDER BY date) AS start_close,
        FIRST_VALUE(close) OVER (PARTITION BY strftime('%Y', date) ORDER BY date DESC) AS end_close,
        MAX(close) OVER (PARTITION BY strftime('%Y', date) ORDER BY date) AS running_max
    FROM stock_prices
)
INSERT INTO yearly_performance
SELECT
    year,
    MIN(start_close),
    MIN(end_close),
    (MIN(end_close) - MIN(start_close)) / MIN(start_close),
    AVG(volume) / 1000000,
    MIN((close - running_max) / running_max),
    COUNT(*)
FROM daily
GROUP BY year;

-- 5. Moving-average crossovers
DROP TABLE IF EXISTS technical_signals;
CREATE TABLE technical_signals (
    signal_date TEXT,
    signal_type TEXT,
    close_price REAL,
    description TEXT
);

-- Golden Cross: 50-day MA crosses above 200-day MA
INSERT INTO technical_signals
SELECT 
    m1.date,
    'Golden Cross' AS signal_type,
    m1.close,
    '50-day MA crossed above 200-day MA: bullish signal' AS description
FROM moving_averages m1
JOIN moving_averages m2 ON m1.date = m2.date
WHERE m1.ma_50 > m1.ma_200 
  AND (SELECT ma_50 FROM moving_averages WHERE date < m1.date ORDER BY date DESC LIMIT 1) <= 
      (SELECT ma_200 FROM moving_averages WHERE date < m1.date ORDER BY date DESC LIMIT 1)
  AND m1.ma_50 IS NOT NULL AND m1.ma_200 IS NOT NULL;

-- Death Cross: 50-day MA crosses below 200-day MA
INSERT INTO technical_signals
SELECT 
    m1.date,
    'Death Cross' AS signal_type,
    m1.close,
    '50-day MA crossed below 200-day MA: bearish signal' AS description
FROM moving_averages m1
JOIN moving_averages m2 ON m1.date = m2.date
WHERE m1.ma_50 < m1.ma_200 
  AND (SELECT ma_50 FROM moving_averages WHERE date < m1.date ORDER BY date DESC LIMIT 1) >= 
      (SELECT ma_200 FROM moving_averages WHERE date < m1.date ORDER BY date DESC LIMIT 1)
  AND m1.ma_50 IS NOT NULL AND m1.ma_200 IS NOT NULL;

-- 6. Inputs for RSI: price change, gain and loss
DROP TABLE IF EXISTS rsi_base;
CREATE TABLE rsi_base (
    date TEXT PRIMARY KEY,
    close REAL,
    price_change REAL,
    gain REAL,
    loss REAL
);

INSERT INTO rsi_base
SELECT 
    date,
    close,
    close - LAG(close, 1) OVER (ORDER BY date) AS price_change,
    MAX(0, close - LAG(close, 1) OVER (ORDER BY date)) AS gain,
    MAX(0, LAG(close, 1) OVER (ORDER BY date) - close) AS loss
FROM stock_prices;

-- =====================================================
-- Example queries (run after the tables exist)
-- =====================================================

-- Query 1: Latest moving averages
-- SELECT * FROM moving_averages ORDER BY date DESC LIMIT 5;

-- Query 2: Days with a drop of more than 3%
-- SELECT date, close, daily_return FROM daily_returns WHERE daily_return < -0.03 ORDER BY date;

-- Query 3: Years ranked by return
-- SELECT year, ROUND(total_return * 100, 2) || '%' as return_pct, trading_days FROM yearly_performance ORDER BY total_return DESC;

-- Query 4: Count of each signal type
-- SELECT signal_type, COUNT(*) as occurrences FROM technical_signals GROUP BY signal_type;