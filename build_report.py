"""Build AAPL_Stock_Case_Study_Report.pdf. Run aapl_case_study.py first for the charts."""
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (CondPageBreak, Image, KeepTogether, PageBreak,
                                Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

import analysis_extras as x

ROOT = Path(__file__).resolve().parent
INK, MUTED, LINE, ORANGE = map(HexColor, ('#14213d', '#5b6478', '#dfe3ec', '#eb6834'))
W, H = letter
MARGIN = 54
WIDTH = W - 2 * MARGIN

# Use Lato if the TTF files are in fonts/, otherwise Helvetica.
REG, BOLD = 'Helvetica', 'Helvetica-Bold'
if (ROOT / 'fonts' / 'Lato-Regular.ttf').exists():
    for name in ('Regular', 'Bold'):
        pdfmetrics.registerFont(TTFont(f'Lato-{name}', str(ROOT / 'fonts' / f'Lato-{name}.ttf')))
    REG, BOLD = 'Lato-Regular', 'Lato-Bold'
    pdfmetrics.registerFontFamily(REG, normal=REG, bold=BOLD)


def style(name, size=12, lead=18, font=None, color=INK, **kw):
    return ParagraphStyle(name, fontName=font or REG, fontSize=size, leading=lead, textColor=color, **kw)


body = style('body', spaceAfter=8, rightIndent=36)
title = style('title', 34, 40, BOLD, spaceAfter=12)
h1 = style('h1', 21, 26, BOLD, spaceBefore=18, spaceAfter=8, keepWithNext=1)
h2 = style('h2', 14.5, 19, BOLD, spaceBefore=12, spaceAfter=6, keepWithNext=1)
small = style('small', 11, 15, color=MUTED, spaceAfter=10)
big = style('big', 22, 27, BOLD)


def P(text, s=body):
    return Paragraph(text, s)


def table(rows, widths):
    t = Table(rows, colWidths=[w * WIDTH for w in widths], repeatRows=1, hAlign='LEFT')
    t.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), REG), ('FONTSIZE', (0, 0), (-1, -1), 10.5), ('LEADING', (0, 0), (-1, -1), 14),
        ('TEXTCOLOR', (0, 0), (-1, -1), INK), ('TEXTCOLOR', (0, 0), (-1, 0), MUTED),
        ('LINEBELOW', (0, 0), (-1, 0), 1.2, INK), ('LINEBELOW', (0, 1), (-1, -1), .5, LINE),
        ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 0)]))
    return t


def chart(name):
    path = str(ROOT / 'plots' / name)
    iw, ih = ImageReader(path).getSize()
    return Image(path, WIDTH, WIDTH * ih / iw)


def figure(number, name):
    heading, look, take = x.CHARTS[name]
    return KeepTogether([P(f'{number} {heading}', h2), P(look), chart(name), Spacer(1, 6), P(take)])


def grid(rows, widths):
    """A table whose body cells wrap."""
    cell = style('cell', 10.5, 14)
    return table([rows[0]] + [[P(v, cell) for v in row] for row in rows[1:]], widths)


stats = [('Total return', '+45.8%'), ('Per year', '+17.0%'), ('Volatility', '25.5%'),
         ('Sharpe (rf 2%)', '0.59'), ('Max drawdown', '-27.9%')]
tiles = Table([[P(k, small) for k, _ in stats], [P(v, big) for _, v in stats]],
              colWidths=[WIDTH / 5] * 5)
tiles.setStyle(TableStyle([('LINEABOVE', (0, 0), (-1, 0), 1.5, INK), ('LINEBELOW', (0, -1), (-1, -1), .5, LINE),
                           ('LEFTPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, 0), 0),
                           ('BOTTOMPADDING', (0, 1), (-1, 1), 10)]))

story = [
    P('Up 45.8% in 28 months, and still 19.1% below its peak', title),
    P('A walk through an Apple (AAPL) stock project in Python and SQL, covering January 2023 to April 2025. April 26, 2026.'),
    P('<b>The prices are simulated.</b> They are not what Apple\'s stock actually did.'),
    Spacer(1, 10), tiles, Spacer(1, 14),
    chart('01_price_trend_ma.png'),
    Spacer(1, 8),
    P(x.SHORT_VERSION),
    PageBreak(),
    P('1. Why I built this', h1),
    *[P(t) for t in x.INTRO],
    P('2. The 28 months, told simply', h1),
    *[KeepTogether([P(a, h2), P(b)]) for a, b in x.STORY],
    P('3. Where the data lives', h1),
    P('With a live connection I would have downloaded prices with <b>yf.download(\'AAPL\', start=\'2023-01-01\', end=\'2025-04-25\', auto_adjust=True)</b>. Instead, a Geometric Brownian Motion model produced them, with a daily drift of 0.092% and daily volatility of 1.65%.'),
    table([['Table', 'Rows', 'Columns'],
           ['stock_prices', '605', 'id, date, open, high, low, close, adj_close, volume'],
           ['technical_indicators', '605', P('id, date, daily_return, log_return, ma_20/50/200, volatility_30d, rsi_14, bb_upper/middle/lower, drawdown', small)]], [.24, .08, .68]),
    P('The first five days', h2),
    table([['Date', 'Open', 'High', 'Low', 'Close', 'Volume (M)'],
           ['2023-01-02', '128.91', '129.88', '127.57', '129.17', '59.22'],
           ['2023-01-03', '128.83', '131.75', '126.33', '128.99', '58.62'],
           ['2023-01-04', '130.16', '132.00', '129.15', '130.49', '82.00'],
           ['2023-01-05', '134.32', '135.33', '132.61', '133.89', '100.20'],
           ['2023-01-06', '133.58', '134.17', '132.98', '133.49', '95.64']], [.2, .14, .14, .14, .14, .24]),
    CondPageBreak(300),
    P('4. The numbers', h1),
    table([['Metric', 'Value', 'What I make of it'],
           ['Total return (605 days)', '+45.77%', 'A strong result'],
           ['Annualized return', '+17.00%', 'Above the long-run stock average of about 10%'],
           ['Annualized volatility', '25.47%', 'Bumpy, as growth tech tends to be'],
           ['Sharpe ratio (rf = 2%)', '0.59', 'Decent, not outstanding'],
           ['Maximum drawdown', '-27.86%', 'August 2024 to February 2025, not recovered'],
           ['Average daily volume', '77.6 million', 'Easy to buy and sell'],
           ['RSI (14)', '64.9', 'Warm, but below 70']], [.32, .18, .5]),
    P('Looking at risk from other angles', h2),
    grid(x.risk_table(x.load()), [.28, .2, .52]),
    P('Month by month (%)', h2),
    table(x.monthly_table(x.load()), [.088] + [.076] * 12),
    P(x.MONTH_NOTE, small),
    P('The four biggest falls', h2),
    grid(x.drawdown_table(x.load()), [.2, .2, .15, .15, .3]),
    P(x.DD_NOTE, small),
    P('What each measure means', h2),
    grid(x.METHODS, [.2, .42, .38]),
    PageBreak(),
    P('5. The charts, one at a time', h1),
    *[figure(f'5.{i}', name) for i, name in enumerate(x.CHARTS, 1)],
    CondPageBreak(300),
    P('6. How it works under the hood', h1),
    *[P(f'<b>{name}.</b> {text}') for name, text in x.PIPELINE],
    P('7. What SQL gives back', h1),
    P('<b>sql_analysis_tables.sql</b> builds these tables in SQLite. The window functions would carry over to BigQuery, Snowflake or PostgreSQL, though column types and functions such as strftime would need changes.'),
    KeepTogether([P('The last five days with their averages', h2),
                  table([['Date', 'Close', 'MA20', 'MA50', 'MA200'],
                         ['2025-04-25', '188.29', '181.79', '177.45', '193.46'],
                         ['2025-04-24', '186.84', '181.47', '177.17', '193.50'],
                         ['2025-04-23', '182.59', '181.20', '176.90', '193.55'],
                         ['2025-04-22', '179.85', '180.80', '176.70', '193.63'],
                         ['2025-04-21', '182.45', '180.44', '176.49', '193.71']], [.24, .19, .19, .19, .19])]),
    KeepTogether([P('Year by year', h2),
                  table([['Year', 'Start', 'End', 'Return', 'Avg vol (M)', 'Max drawdown', 'Days'],
                         ['2023', '129.17', '162.46', '+25.8%', '76.7', '-21.2%', '260'],
                         ['2024', '160.13', '195.13', '+21.9%', '78.9', '-19.9%', '262'],
                         ['2025 (YTD)', '193.17', '188.29', '-2.5%', '76.7', '-13.9%', '83']],
                        [.18, .13, .13, .13, .15, .18, .1]),
                  P('The fall is measured afresh each year here, so it looks smaller than 27.9%.', small)]),
    KeepTogether([P('Moving-average crossovers', h2),
                  table([['Signal date', 'Type', 'Close', 'Description'],
                         ['2025-01-17', 'Death Cross', '173.23', '50-day MA crossed below 200-day MA']], [.18, .18, .12, .52]),
                  P('A "death cross" is the dramatic name for the 50-day average dropping under the 200-day one.', small)]),
    P('8. What I would not claim', h1),
    *[P(t) for t in x.CAUTION],
    P('Where I could take it next', h2),
    P('Real price data, several stocks in one portfolio, company earnings alongside prices, or a model that tries to spot calm and turbulent periods.'),
]

SimpleDocTemplate(str(ROOT / 'AAPL_Stock_Case_Study_Report.pdf'), pagesize=letter, leftMargin=MARGIN,
                  rightMargin=MARGIN, topMargin=48, bottomMargin=48,
                  title='AAPL Stock Performance Case Study').build(story)
print('Wrote AAPL_Stock_Case_Study_Report.pdf')
