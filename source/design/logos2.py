"""Lime logo candidates, refined (pixel art, one rect per pixel). Writes logos2.html and marks.json (the SVG parts)."""
import math, json
K, R, RL, W, F, C, O, OD, INK = '#24510a', '#4e8f12', '#8BD122', '#F6FCE4', '#D4EE96', '#3f7a10', '#ff7a1a', '#e0600a', '#17230E'

def lime_slice(n, R0, ox=0, oy=0, seg_lines=8, orange=(0, 45)):
    cx = cy = (n - 1) / 2
    px = {}
    for y in range(n):
        for x in range(n):
            dx, dy = x - cx, y - cy
            r = math.hypot(dx, dy)
            if r > R0: continue
            key = (x + ox, y + oy)
            if r > R0 - 1.0: px[key] = K; continue
            if r > R0 - 2.0: px[key] = R; continue
            if r > R0 - 2.7: px[key] = RL; continue
            if r < 1.6: px[key] = C; continue
            ang = (math.degrees(math.atan2(dy, dx)) + 360) % 360
            pith = False
            for i in range(seg_lines):
                a = math.radians(i * 360 / seg_lines)
                d = abs(-math.sin(a) * dx + math.cos(a) * dy)        # distance from the line through the centre
                along = math.cos(a) * dx + math.sin(a) * dy
                if d < 0.55 and along > 0: pith = True
            if pith: px[key] = W; continue
            px[key] = O if orange[0] <= ang < orange[1] else F
    return px

def rects(px):
    return ''.join('<rect x="%d" y="%d" width="1" height="1" fill="%s"/>' % (x, y, c) for (x, y), c in sorted(px.items()))

def svg(body, w, h, cls=''):
    return '<svg class="%s" viewBox="0 0 %d %d" shape-rendering="crispEdges" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">%s</svg>' % (cls, w, h, body)

N = 20
# A: clock slice: a 20 px lime cross-section, one orange segment, and a clock hand that ticks while code runs
slA = lime_slice(N, 9.6, orange=(0, 45))
hand = '<g class="lg-hand" style="transform-origin:10px 10px"><rect x="9.5" y="3" width="1" height="7" fill="%s"/></g>' % INK
A = svg(rects(slA) + hand, N, N, 'lg lg-a')
# B: braces + clock slice: code holding the city's clock. Braces part while code runs; the hand ticks.
brace = ['...##', '..#..', '..#..', '..#..', '..#..', '.#...', '#....', '.#...', '..#..', '..#..', '..#..', '..#..', '...##']
bp = {}
for y, row in enumerate(brace):
    for x, ch in enumerate(row):
        if ch == '#': bp[(x, y + 3)] = 'L'; bp[(31 - x, y + 3)] = 'R'
lb = ''.join('<rect x="%d" y="%d" width="1" height="1"/>' % (x, y) for (x, y), s in bp.items() if s == 'L')
rb = ''.join('<rect x="%d" y="%d" width="1" height="1"/>' % (x, y) for (x, y), s in bp.items() if s == 'R')
slB = lime_slice(N, 9.6, ox=6, oy=0, orange=(0, 45))
handB = '<g class="lg-hand" style="transform-origin:16px 10px"><rect x="15.5" y="3" width="1" height="7" fill="%s"/></g>' % INK
B = svg('<g class="lg-br lg-bl" fill="currentColor">%s</g><g class="lg-br lg-brr" fill="currentColor">%s</g>' % (lb, rb) + rects(slB) + handB, 32, N, 'lg lg-b')
# C: cursor slice: the slice as the prompt's dot, a blinking block cursor after it
slC = lime_slice(N, 9.6, orange=(0, 45))
C_ = svg(rects(slC) + '<rect class="lg-cur" x="22" y="12" width="5" height="7" fill="currentColor"/>', 28, N, 'lg lg-c')

page = """<!doctype html><meta charset=utf-8><style>
body{margin:0;font:14px system-ui;display:grid;grid-template-columns:repeat(3,1fr)}
.c{padding:24px;display:flex;flex-direction:column;gap:16px;align-items:flex-start}
.l{background:#F7F6F2;color:#17230E}.d{background:#030604;color:#E6F2D0}
svg{image-rendering:pixelated}
.big svg{height:200px;width:auto}.small svg{height:40px;width:auto}
.bar{display:flex;align-items:center;gap:10px;font:24px 'Courier New',monospace;font-weight:700}
</style>"""
cells = ''
for mode in ('l', 'd'):
    for name, s in (('A · clock slice', A), ('B · braces + clock', B), ('C · prompt cursor', C_)):
        cells += '<div class="c %s"><b>%s</b><div class="big">%s</div><div class="bar small">%s<span>LIME</span></div></div>' % (mode, name, s, s)
open('logos2.html', 'w').write(page + cells)
json.dump({'A': A, 'B': B, 'C': C_, 'sliceA': rects(slA)}, open('marks.json', 'w'))
