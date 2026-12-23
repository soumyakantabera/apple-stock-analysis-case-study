"""Build AAPL_One_Pager.pdf: a one-page, two-column summary."""
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

import analysis_extras as x

ROOT = Path(__file__).resolve().parent
for n in ('Regular', 'Bold'):
    pdfmetrics.registerFont(TTFont(f'Lato-{n}', str(ROOT / 'fonts' / f'Lato-{n}.ttf')))
pdfmetrics.registerFontFamily('Lato-Regular', normal='Lato-Regular', bold='Lato-Bold')
R, B = 'Lato-Regular', 'Lato-Bold'

INK, MUTED, RULE = map(HexColor, ('#1f2430', '#6b7180', '#e6e6ea'))
# (strong, tint) pairs: bright enough to read, light enough to sit behind text
CORAL = HexColor('#ff6f61'), HexColor('#ffe9e6')
MINT = HexColor('#17b890'), HexColor('#e0f6ef')
SKY = HexColor('#2f9bff'), HexColor('#e4f1ff')
SUN = HexColor('#ffb000'), HexColor('#fff3d1')
LILAC = HexColor('#8f6ff0'), HexColor('#eee9ff')

W, H = A4
M, GAP = 36, 26
COL = (W - 2 * M - GAP) / 2
LEFT, RIGHT = M, M + COL + GAP

df = x.load()
close = df['Close']
dates = close.index
returns = close.pct_change().dropna() * 100
drawdown = (close / close.cummax() - 1) * 100
annual = ((close.iloc[-1] / close.iloc[0]) ** (252 / len(close)) - 1) * 100
vol = returns.std() * 252 ** .5

c = canvas.Canvas(str(ROOT / 'AAPL_One_Pager.pdf'), pagesize=A4)
c.setTitle('AAPL case study on one page (simulated data)')


def text(s, xx, y, size=10, color=INK, font=R, align='left'):
    c.setFillColor(color)
    c.setFont(font, size)
    {'left': c.drawString, 'right': c.drawRightString, 'center': c.drawCentredString}[align](xx, y, s)


def para(s, xx, top, width, size=9.6, lead=12.8, color=INK):
    p = Paragraph(s, ParagraphStyle('p', fontName=R, fontSize=size, leading=lead, textColor=color))
    _, h = p.wrap(width, H)
    p.drawOn(c, xx, top - h)
    return top - h


def rule(xx, y, width, color=RULE, weight=.8):
    c.setStrokeColor(color)
    c.setLineWidth(weight)
    c.line(xx, y, xx + width, y)


def heading(s, xx, top, width=COL):
    rule(xx, top, width, INK, 1)
    text(s, xx, top - 16, 12.5, INK, B)
    return top - 26


def block(xx, y, width, height, color):
    c.setFillColor(color)
    c.rect(xx, y, width, height, fill=1, stroke=0)


def line(points, color, width):
    p = c.beginPath()
    p.moveTo(*points[0])
    for pt in points[1:]:
        p.lineTo(*pt)
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.setLineJoin(1)
    c.drawPath(p, stroke=1, fill=0)


def month_labels(xx, y, width):
    for label, day in (('2023', '2023-01-02'), ('Jul', '2023-07-03'), ('2024', '2024-01-01'),
                       ('Jul', '2024-07-01'), ('2025', '2025-01-01')):
        text(label, xx + dates.searchsorted(day) / (len(dates) - 1) * width, y, 8, MUTED)


# Headline
text('Up 45.8% in 28 months,', M, H - 50, 28, INK, B)
text('and still 19.1% below the peak', M, H - 81, 28, INK, B)
para('My Apple (AAPL) stock project in Python and SQL, January 2023 to April 2025. '
     '<b>The prices are simulated.</b> They are not what Apple\'s stock did.',
     M, H - 93, W - 2 * M, 10, 14, MUTED)

# Full-width price chart, one tinted band per chapter of the story
chapters = [
    (CORAL, '2023-01-02', 'Jan to Mar 2023', 'A rough start. Three falling months and a 21.2% drop.'),
    (MINT, '2023-04-03', 'Apr to Dec 2023', 'The climb back. October added 15.4% and the year ended up 25.8%.'),
    (SKY, '2024-01-01', 'Jan to Aug 2024', 'The best stretch, peaking at $232.88 on 22 August.'),
    (SUN, '2024-08-23', 'Sep 2024 to Feb 2025', 'The long slide to $168.01, 27.9% under the peak.'),
    (LILAC, '2025-02-04', 'Feb to Apr 2025', 'A partial recovery to $188.29, still under the 200-day average.'),
]
gx, gy, gw, gh = M, H - 332, W - 2 * M, 208
lo, hi = 95, 252


def px(i):
    return gx + i / (len(close) - 1) * gw


def py(v):
    return gy + (v - lo) / (hi - lo) * gh


starts = [dates.searchsorted(ch[1]) for ch in chapters] + [len(close) - 1]
for n, (pair, *_) in enumerate(chapters):
    x0, x1 = px(starts[n]), px(starts[n + 1])
    block(x0, gy, x1 - x0, gh, pair[1])
    block(x0, gy + gh - 4, x1 - x0 - 1.5, 4, pair[0])
    text(str(n + 1), x0 + 5, gy + gh - 18, 10, INK, B)
for v in (100, 150, 200):
    rule(gx, py(v), gw, white, 1)
    text(f'${v}', gx + 3, py(v) + 3, 8, MUTED)
ma200 = close.rolling(200).mean()
line([(px(i), py(v)) for i, v in enumerate(ma200) if v == v], SUN[0], 2)
line([(px(i), py(v)) for i, v in enumerate(close)], INK, 1.1)
text('200-day average', px(330), py(130), 8.5, INK, B)
for day, label, dx, dy, align in (('2023-03-15', 'low $109.56', 7, -10, 'left'),
                                  ('2024-08-22', 'peak $232.88', -8, -1, 'right'),
                                  ('2025-02-03', '$168.01', 0, -15, 'center'),
                                  ('2025-04-25', '$188.29', 0, 22, 'right')):
    i = dates.searchsorted(day)
    c.setFillColor(INK)
    c.circle(px(i), py(close.iloc[i]), 2.6, fill=1, stroke=0)
    text(label, px(i) + dx, py(close.iloc[i]) + dy, 9, INK, B, align)
month_labels(gx, gy - 11, gw)

# Figures, set straight on the page
figures = [('Total return', f'{(close.iloc[-1] / close.iloc[0] - 1) * 100:+.1f}%', MINT),
           ('Per year', f'{annual:+.1f}%', SKY), ('Volatility', f'{vol:.1f}%', LILAC),
           ('Sharpe (rf 2%)', f'{(annual - 2) / vol:.2f}', SUN), ('Worst fall', f'{drawdown.min():.1f}%', CORAL)]
fw = (W - 2 * M) / 5
for i, (label, value, pair) in enumerate(figures):
    xx = M + i * fw
    block(xx, H - 390, c.stringWidth(value, B, 22) + 8, 11, pair[1])
    text(value, xx + 4, H - 386, 22, INK, B)
    text(label, xx + 4, H - 404, 9, MUTED)

TOP = H - 422

# Left column: story and heatmap
y = heading('What happened', LEFT, TOP)
for n, (pair, _, when, what) in enumerate(chapters, 1):
    block(LEFT, y - 14, 15, 15, pair[1])
    text(str(n), LEFT + 7.5, y - 10.5, 9.5, INK, B, 'center')
    text(when, LEFT + 23, y - 9, 10, INK, B)
    y = para(what, LEFT + 23, y - 13, COL - 23) - 9

y = heading('Month by month (%)', LEFT, y - 3)
rows = x.monthly_table(df)
cw = (COL - 28) / 12
for j, name in enumerate(rows[0][1:]):
    text(name[0], LEFT + 28 + j * cw + cw / 2, y - 6, 8, MUTED, R, 'center')
y -= 10
for row in rows[1:]:
    text(row[0], LEFT, y - 13, 8.5, INK, B)
    for j, v in enumerate(row[1:]):
        if not v:
            continue
        n = float(v)
        base = MINT[0] if n >= 0 else CORAL[0]
        strength = min(.75, .14 + abs(n) / 20)
        block(LEFT + 28 + j * cw + .5, y - 19, cw - 1, 18,
              type(base)(*(1 - (1 - k) * strength for k in base.rgb())))
        text(f'{n:+.0f}' if round(n) else '0', LEFT + 28 + j * cw + cw / 2, y - 13, 8, INK, R, 'center')
    y -= 19
rule(LEFT, y - 7, COL)
left_end = para('<b>What I would not claim:</b> each simulated day is independent of the last, so no signal '
                'here can predict anything. This is not financial advice.', LEFT, y - 14, COL)

# Right column: drawdown
y = heading('How far below the peak', RIGHT, TOP)
dx0, dy0, dw, dh = RIGHT + 24, y - 72, COL - 24, 66
pts = [(dx0 + i / (len(close) - 1) * dw, dy0 + dh + v / 30 * dh) for i, v in enumerate(drawdown)]
area = c.beginPath()
area.moveTo(dx0, dy0 + dh)
for pt in pts:
    area.lineTo(*pt)
area.lineTo(dx0 + dw, dy0 + dh)
area.close()
c.setFillColor(CORAL[1])
c.drawPath(area, stroke=0, fill=1)
line(pts, CORAL[0], .9)
for t in (0, -15, -30):
    text(f'{t}%', RIGHT, dy0 + dh + t / 30 * dh - 3, 8, MUTED)
month_labels(dx0, dy0 - 10, dw)
y = dy0 - 24

# Right column: daily returns
y = heading('Size of daily moves', RIGHT, y)
bins = [0] * 24
for v in returns:
    bins[max(0, min(23, int((v + 6) // .5)))] += 1
bw = COL / 24
for i, n in enumerate(bins):
    block(RIGHT + i * bw + .6, y - 40, bw - 1.2, n / max(bins) * 38, CORAL[0] if i < 12 else MINT[0])
rule(RIGHT, y - 40, COL, INK, .6)
for t in (-6, -3, 0, 3, 6):
    text(f'{t:+d}%' if t else '0%', RIGHT + (t + 6) / 12 * COL, y - 50, 8, MUTED,
         align='left' if t == -6 else 'right' if t == 6 else 'center')
y -= 62

# Right column: where it ends
y = heading('Where it ends', RIGHT, y)
delta = close.diff()
rsi = 100 - 100 / (1 + delta.clip(lower=0).tail(14).mean() / -delta.clip(upper=0).tail(14).mean())
ends = [('Price vs 50-day average', f'{close.iloc[-1] / close.rolling(50).mean().iloc[-1] - 1:+.1%}'),
        ('Price vs 200-day average', f'{close.iloc[-1] / ma200.iloc[-1] - 1:+.1%}'),
        ('RSI, 14 days (above 70 is high)', f'{rsi:.1f}')]
for label, value in ends:
    text(label, RIGHT, y - 8, 9.6)
    text(value, RIGHT + COL, y - 8, 10, INK, B, 'right')
    rule(RIGHT, y - 13, COL)
    y -= 19

y = heading('How I built it', RIGHT, y - 8)
y = para('Python simulates the prices and works out the indicators. SQLite keeps raw and calculated data '
         'apart, SQL window functions rebuild the core numbers, and Matplotlib draws the charts.',
         RIGHT, y + 3, COL)
right_end = y

c.showPage()
c.save()
assert min(left_end, right_end) > 14, (left_end, right_end)
print(f'Wrote AAPL_One_Pager.pdf (space left: left {left_end:.0f}pt, right {right_end:.0f}pt)')
