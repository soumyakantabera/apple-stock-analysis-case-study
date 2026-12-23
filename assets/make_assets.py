"""Draw the README and button icons as SVG files."""
from pathlib import Path

OUT = Path(__file__).resolve().parent


def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{label}">{body}</svg>\n')


# Line icons on a 24 x 24 grid
ICONS = {
    'download': '<path d="M12 3v12m-5-5 5 5 5-5M4 20h16"/>',
    'report': '<path d="M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6"/>',
    'code': '<path d="m8 7-5 5 5 5m8-10 5 5-5 5M14 4l-4 16"/>',
    'database': '<ellipse cx="12" cy="5.5" rx="8" ry="2.8"/><path d="M4 5.5v13c0 1.5 3.6 2.8 8 2.8s8-1.3 8-2.8v-13M4 12c0 1.5 3.6 2.8 8 2.8s8-1.3 8-2.8"/>',
    'chart': '<path d="M4 4v16h16M7 15l4-5 3 3 5-7"/>',
    'story': '<path d="M12 6c-2-2-5-2-8-1v14c3-1 6-1 8 1 2-2 5-2 8-1V5c-3-1-6-1-8 1zm0 0v14"/>',
}


def icon(name, color):
    body = (f'<g fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round">{ICONS[name]}</g>')
    return svg(24, 24, body, name)


for name in ICONS:
    (OUT / f'icon-{name}.svg').write_text(icon(name, '#2a78d6'))
