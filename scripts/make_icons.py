# 產生晴雨表圖示：網頁 icons/ 與 Android android-res/（改顏色或圖案後重跑一次即可）
import os
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG = (29, 111, 214)   # #1D6FD6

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
    # 太陽
    cx, cy, r = .40, .38, .15
    for i in range(8):
        import math
        a = math.pi / 4 * i
        x1, y1 = P(cx + math.cos(a) * (r + .04), cy + math.sin(a) * (r + .04))
        x2, y2 = P(cx + math.cos(a) * (r + .10), cy + math.sin(a) * (r + .10))
        d.line([x1, y1, x2, y2], fill=(255, 194, 58), width=int(k * .035))
    d.ellipse([*P(cx - r, cy - r), *P(cx + r, cy + r)], fill=(255, 194, 58))
    # 雲
    W = (255, 255, 255)
    d.ellipse([*P(.30, .50), *P(.56, .76)], fill=W)
    d.ellipse([*P(.44, .38), *P(.76, .70)], fill=W)
    d.ellipse([*P(.62, .52), *P(.84, .76)], fill=W)
    d.rounded_rectangle([*P(.42, .60), *P(.74, .76)], radius=int(k * .02), fill=W)
    # 雨滴
    B = (120, 190, 255)
    for x in (.42, .56, .70):
        d.line([*P(x, .82), *P(x - .025, .90)], fill=B, width=int(k * .035))
    return im.resize((size, size), Image.LANCZOS)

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
print('icons done')
