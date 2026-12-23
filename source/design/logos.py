"""Three Lime logo candidates, drawn as pixel art (one SVG rect per pixel). Writes logos.html to compare."""
import math, json
G, GL, FL, PITH, CORE, OR, INK = '#2f6b0c', '#8BD122', '#EAF9BA', '#cfe89a', '#5a8f1e', '#ff7a1a', '#17230E'

def slice_px(n=16, cx=None, cy=None, R=7.4, orange_from=300, orange_to=360, teeth=0):
    cx = (n - 1) / 2 if cx is None else cx; cy = (n - 1) / 2 if cy is None else cy
    px = {}
    for y in range(n):
        for x in range(n):
            dx, dy = x - cx, y - cy
            r = math.hypot(dx, dy)
            ang = (math.degrees(math.atan2(dy, dx)) + 360) % 360
            rr = R
            if teeth:
                rr = R - (0.9 if (int(ang / (360 / teeth / 2)) % 2) else 0)
            if r > rr: continue
            if r > rr - 1.0: px[(x, y)] = G; continue
            if r > rr - 1.8: px[(x, y)] = GL; continue
            if r < 1.25: px[(x, y)] = CORE; continue
            near = min(abs(((ang - a + 180) % 360) - 180) for a in range(30, 390, 60))
            if near < 9 and r > 1.3: px[(x, y)] = PITH; continue
            px[(x, y)] = OR if orange_from <= ang < orange_to or (orange_to > 360 and ang < orange_to - 360) else FL
    return px

def svg(px, w, h, extra='', cls=''):
    rects = ''.join('<rect x="%d" y="%d" width="1" height="1" fill="%s"/>' % (x, y, c) for (x, y), c in sorted(px.items()))
    return '<svg class="%s" viewBox="0 0 %d %d" shape-rendering="crispEdges" xmlns="http://www.w3.org/2000/svg">%s%s</svg>' % (cls, w, h, rects, extra)

# A: the clock slice. Orange segment lower right (the signature's own colour segment), a hand that ticks.
A = svg(slice_px(16, orange_from=0, orange_to=60), 16, 16,
        '<g class="hand" style="transform-origin:7.5px 7.5px"><rect x="7" y="2.5" width="1" height="5" fill="%s"/></g>' % INK)
# B: braces around a small slice: code that holds the city. The slice turns one segment per run.
bp = {}
for (x, y), c in slice_px(12, R=5.6, orange_from=0, orange_to=60).items():
    bp[(x + 6, y + 2)] = c
for y, row in enumerate(['..##', '.#..', '.#..', '.#..', '#...', '.#..', '.#..', '.#..', '..##']):
    for x, ch in enumerate(row):
        if ch == '#':
            bp[(x, y + 3)] = INK; bp[(23 - x, y + 3)] = INK
B = svg(bp, 24, 16)
# C: a gear-rind slice: clockwork and citrus in one; it turns while code runs
C = svg(slice_px(16, R=7.6, orange_from=0, orange_to=60, teeth=12), 16, 16)

page = """<!doctype html><meta charset=utf-8><style>
body{margin:0;font:14px system-ui;display:grid;grid-template-columns:repeat(3,1fr);gap:0}
.c{padding:24px;display:flex;flex-direction:column;gap:14px;align-items:flex-start}
.l{background:#F7F6F2;color:#17230E}.d{background:#030604;color:#E6F2D0}
svg{image-rendering:pixelated}
.big svg{width:192px;height:auto}.small svg{height:32px;width:auto}
.bar{display:flex;align-items:center;gap:10px;font:24px 'Courier New',monospace;font-weight:700}
</style>"""
for name, s in (('A · clock slice', A), ('B · braces', B), ('C · gear rind', C)):
    for mode in ('l', 'd'):
        pass
cells = ''
for mode in ('l', 'd'):
    for name, s in (('A · clock slice', A), ('B · braces', B), ('C · gear rind', C)):
        cells += '<div class="c %s"><b>%s</b><div class="big">%s</div><div class="bar small">%s<span>LIME</span></div></div>' % (mode, name, s, s)
open('logos.html', 'w').write(page + cells)
json.dump({'A': A, 'B': B, 'C': C}, open('logos.json', 'w'))
