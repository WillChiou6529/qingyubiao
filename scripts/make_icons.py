# 產生騎士預報圖示：網頁 icons/ 與 Android android-res/（改顏色或圖案後重跑一次即可）
import os
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG = (29, 111, 214)   # #1D6FD6

# 圖案（單位座標 0~1，朝右的重機側面剪影＋右上小太陽）；SVG 版用同一組座標，見 svg()
SUN = (255, 194, 58)
W = (255, 255, 255)
def smooth(pts, n=2):
    """Chaikin 平滑：把折線的尖角磨圓（封閉多邊形）"""
    for _ in range(n):
        out = []
        for i, (x1, y1) in enumerate(pts):
            x2, y2 = pts[(i + 1) % len(pts)]
            out += [(x1 * .75 + x2 * .25, y1 * .75 + y2 * .25), (x1 * .25 + x2 * .75, y1 * .25 + y2 * .75)]
        pts = out
    return pts


SHAPES = [
    ('circle', SUN, (.80, .20, .09)),
    ('ring', W, (.245, .68, .165, .058)),          # 後輪（寬胎）
    ('ring', W, (.775, .68, .165, .058)),          # 前輪
    ('circle', W, (.245, .68, .04)),
    ('circle', W, (.775, .68, .04)),
    ('poly', W, [(.245, .655), (.44, .585), (.47, .645), (.26, .71)]),                         # 後搖臂
    ('line', W, (.695, .40, .775, .68, .065)),     # 前叉
    # 一體車身：車尾 → 座墊 → 油箱 → 擋風鏡 → 車頭整流罩 → 下整流罩 → 引擎下緣
    ('poly', W, smooth([(.10, .47), (.13, .43), (.18, .425), (.37, .47), (.43, .405), (.57, .355), (.64, .36),
                 (.69, .315), (.74, .32), (.73, .375), (.81, .435), (.80, .49), (.74, .525), (.69, .56),
                 (.65, .665), (.52, .735), (.41, .705), (.31, .60), (.18, .525)])),
    ('poly', SUN, [(.775, .43), (.825, .445), (.81, .475), (.77, .462)]),   # 大燈
]


def art(size, bg=True, shape='rr', pad=0.0):
    S = size * 4
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if bg:
        if shape == 'circle':
            d.ellipse([0, 0, S - 1, S - 1], fill=BG)
        elif shape == 'rr':
            d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * .22), fill=BG)
        else:
            d.rectangle([0, 0, S, S], fill=BG)
    k = S * (1 - 2 * pad)
    o = S * pad
    P = lambda x, y: (o + x * k, o + y * k)
    hole = BG if bg else (0, 0, 0, 0)
    for kind, col, a in SHAPES:
        if kind == 'circle':
            x, y, r = a
            d.ellipse([*P(x - r, y - r), *P(x + r, y + r)], fill=col)
        elif kind == 'ring':
            x, y, r, w = a
            d.ellipse([*P(x - r, y - r), *P(x + r, y + r)], fill=col)
            d.ellipse([*P(x - r + w, y - r + w), *P(x + r - w, y + r - w)], fill=hole)
        elif kind == 'poly':
            d.polygon([P(*q) for q in a], fill=col)
        elif kind == 'line':
            x1, y1, x2, y2, w = a
            d.line([P(x1, y1), P(x2, y2)], fill=col, width=int(k * w))
            for x, y in ((x1, y1), (x2, y2)):
                r = w / 2
                d.ellipse([*P(x - r, y - r), *P(x + r, y + r)], fill=col)
    return im.resize((size, size), Image.LANCZOS)


def svg(bg='#1d6fd6'):
    """同一個圖案的 SVG（64×64），網頁圖示與頁首用"""
    f = lambda v: ('%.2f' % (v * 64)).rstrip('0').rstrip('.')
    hx = lambda c: '#%02x%02x%02x' % c
    out = [f"<rect width='64' height='64' rx='14' fill='{bg}'/>"] if bg else []
    for kind, col, a in SHAPES:
        c = hx(col)
        if kind == 'circle':
            out.append(f"<circle cx='{f(a[0])}' cy='{f(a[1])}' r='{f(a[2])}' fill='{c}'/>")
        elif kind == 'ring':
            out.append(f"<circle cx='{f(a[0])}' cy='{f(a[1])}' r='{f(a[2] - a[3] / 2)}' fill='none' stroke='{c}' stroke-width='{f(a[3])}'/>")
        elif kind == 'poly':
            out.append(f"<path d='M{' L'.join(f(x) + ' ' + f(y) for x, y in a)}Z' fill='{c}'/>")
        elif kind == 'line':
            out.append(f"<path d='M{f(a[0])} {f(a[1])}L{f(a[2])} {f(a[3])}' stroke='{c}' stroke-width='{f(a[4])}' stroke-linecap='round'/>")
    return "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'>" + ''.join(out) + '</svg>'


def save(im, *parts):
    p = os.path.join(ROOT, *parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p)

save(art(192), 'icons', 'icon-192.png')
save(art(512), 'icons', 'icon-512.png')
save(art(512, shape='sq', pad=.12), 'icons', 'maskable-512.png')
save(art(180, shape='sq'), 'icons', 'apple-touch-icon.png')
for name, px in [('mdpi', 48), ('hdpi', 72), ('xhdpi', 96), ('xxhdpi', 144), ('xxxhdpi', 192)]:
    save(art(px), 'android-res', f'mipmap-{name}', 'ic_launcher.png')
    save(art(px, shape='circle', pad=.06), 'android-res', f'mipmap-{name}', 'ic_launcher_round.png')
    save(art(px * 108 // 48, bg=False, pad=.22), 'android-res', f'mipmap-{name}', 'ic_launcher_foreground.png')
save(art(288, bg=False), 'android-res', 'drawable-nodpi', 'splash_logo.png')
open(os.path.join(ROOT, 'icons', 'icon.svg'), 'w', encoding='utf-8').write(svg())
print('icons done')
