"""KiddieTour Ep.3 frame renderer: worlds, characters (Elly with blinking and a
voice-driven mouth), A-Z letter graphics, object actions, camera, transitions,
then a parallel encode and a mux with the audio mix and subtitles."""
import json, math, os, sys, subprocess, pickle
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import props3, refs, elly_face
from clay import Canvas, trim
from script import LETTERS, NAMES

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, 'build')
W, H = 1920, 1080
FONT = os.path.join(HERE, 'assets', 'Fredoka.ttf')
RAINBOW = ['#ff4f5e', '#ff9f1c', '#f5c400', '#3ccf4e', '#2f9bff', '#9b5de5']
CAST = ['gigi', 'rio', 'mia', 'leo', 'elly']
HEIGHT = {'elly': 400, 'leo': 300, 'rio': 470, 'mia': 470, 'gigi': 520}
PILLC = {'elly': '#2f9bff', 'rio': '#ff4f5e', 'mia': '#9b5de5', 'leo': '#ff9f1c', 'gigi': '#e0a800'}
LETTER_ROW = {r[0]: r for r in LETTERS}
ALPHA = [r[0] for r in LETTERS]
OBJ = (1390, 790)          # object spot in letter worlds
BADGE = (1390, 280)        # big letter
ELLY_TIP = (362, 538)      # trunk tip in elly.png pixels
BPM = 116


def hexc(c):
    c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(x):
    x = clamp(x); return x * x * (3 - 2 * x)


def out_back(x, s=1.9):
    x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2


def elastic(x):
    x = clamp(x)
    if x in (0, 1):
        return x
    return 2 ** (-10 * x) * math.sin((x * 10 - 0.75) * 2 * math.pi / 3) + 1


def bell(k, a, b, ramp=0.3):
    """1 inside [a, b] with smooth ramps."""
    return smooth((k - a) / ramp) * smooth((b - k) / ramp)


_FONTS = {}


def font(size):
    if size not in _FONTS:
        f = ImageFont.truetype(FONT, size)
        try:
            f.set_variation_by_name('Bold')
        except Exception:
            pass
        _FONTS[size] = f
    return _FONTS[size]


_TC = {}


def text_img(text, size, fill, stroke='#ffffff', sw=None, shadow=True):
    key = (text, size, fill, stroke, sw, shadow)
    if key in _TC:
        return _TC[key]
    f = font(size); sw = int(size * 0.09) if sw is None else sw
    bb = f.getbbox(text, stroke_width=sw)
    w, h = bb[2] - bb[0] + 24, bb[3] - bb[1] + 30
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ox, oy = 12 - bb[0], 10 - bb[1]
    if shadow:
        sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((ox + 4, oy + 9), text, font=f, fill=(40, 20, 60, 110), stroke_width=sw, stroke_fill=(40, 20, 60, 110))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(im)
    d.text((ox, oy), text, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    hl = Image.new('L', (w, h), 0)
    ImageDraw.Draw(hl).text((ox, oy), text, font=f, fill=255)
    grad = Image.linear_gradient('L').resize((w, h)).point(lambda v: max(0, 90 - v))
    hl = ImageChops.multiply(hl, grad)
    white = Image.new('RGBA', (w, h), (255, 255, 255, 0)); white.putalpha(hl)
    im = Image.alpha_composite(im, white)
    _TC[key] = im
    return im


def pill(text, size, bg, fg='#ffffff'):
    key = ('pill', text, size, bg, fg)
    if key in _TC:
        return _TC[key]
    f = font(size); bb = f.getbbox(text)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw, ph = tw + size * 1.2, th + size * 0.75
    im = Image.new('RGBA', (int(pw) + 16, int(ph) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 12, pw + 8, ph + 12), radius=ph / 2, fill=(0, 0, 0, 60))
    d.rounded_rectangle((8, 6, pw + 8, ph + 6), radius=ph / 2, fill=bg, outline='#ffffff', width=max(3, size // 9))
    d.text((8 + pw / 2 - tw / 2 - bb[0], 6 + ph / 2 - th / 2 - bb[1]), text, font=f, fill=fg)
    _TC[key] = im
    return im


def paste_c(frame, im, cx, cy, scale=1.0, rot=0.0, alpha=1.0, flip=False):
    if scale <= 0.01 or alpha <= 0.01:
        return
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if abs(rot) > 0.2:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = im.getchannel('A').point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    frame.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)


def word_letters(frame, word, size, fill, stroke, cx, cy, t, stagger=0.07, dur=0.6, wobble=True, palette=None, scale=1.0):
    f = font(size)
    adv = [f.getlength(ch) for ch in word]; total = sum(adv) * scale
    x = cx - total / 2
    for i, ch in enumerate(word):
        if ch == ' ':
            x += adv[i] * scale; continue
        col = palette[i % len(palette)] if palette else fill
        img = text_img(ch, size, col, stroke)
        p = (t - i * stagger) / dur
        if p <= 0:
            x += adv[i] * scale; continue
        s = elastic(p) * scale
        dy = -(1 - smooth(p)) * 160
        wob = math.sin(t * 4 + i * 0.9) * 8 if wobble and p > 1 else 0
        rot = math.sin(t * 3 + i) * 4 if wobble and p > 1 else 0
        paste_c(frame, img, x + adv[i] * scale / 2, cy + dy + wob, s, rot)
        x += adv[i] * scale


# ---------------------------------------------------------------- backgrounds
def vgrad(stops, w=W, h=H):
    ys = np.linspace(0, 1, h)
    cols = np.zeros((h, 3), np.float32)
    pos = [p for p, _ in stops]; rgb = [hexc(c) for _, c in stops]
    for k in range(3):
        cols[:, k] = np.interp(ys, pos, [c[k] for c in rgb])
    return Image.fromarray(np.repeat(cols[:, None, :], w, axis=1).astype(np.uint8), 'RGB').convert('RGBA')


def hills(c, y, color, n, seed, rmin=420, rmax=700):
    rng = np.random.default_rng(seed)
    for i in range(n):
        x = (i + rng.uniform(-0.3, 0.3)) * W / (n - 1 if n > 1 else 1)
        rx = rng.uniform(rmin, rmax); ry = rx * rng.uniform(0.35, 0.5)
        c.ellipse(x, y + ry * 0.55, rx, ry, color, gloss=0.08)


def stamp(img, spr, x, ybottom, h):
    s = h / spr.height; im = spr.resize((max(1, int(spr.width * s)), max(1, int(h))), Image.LANCZOS)
    img.alpha_composite(im, (int(x - im.width / 2), int(ybottom - im.height)))


def stamp_c(img, spr, x, y, h, rot=0):
    s = h / spr.height; im = spr.resize((max(1, int(spr.width * s)), max(1, int(h))), Image.LANCZOS)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))


def scatter(n, y0, y1, seed, hmin, hmax, xs=(0, W)):
    rng = np.random.default_rng(seed)
    items = [(rng.uniform(*xs), rng.uniform(y0, y1), rng.uniform(hmin, hmax), int(rng.integers(0, 1000))) for _ in range(n)]
    return sorted(items, key=lambda a: a[1])


def land(sky, h1, h2, ground=None, seed=0, y1=640, y2=770):
    img = vgrad(sky)
    c = Canvas(W, H)
    hills(c, y1, h1, 5, seed); hills(c, y2, h2, 6, seed + 1, 380, 560)
    if ground:
        c.ellipse(W / 2, 1230, 1500, 330, ground, gloss=0.03)
    img.alpha_composite(c.image())
    return img


def flowers(img, S, n, seed, y0=720, y1=860, hmin=60, hmax=120, xs=(0, W)):
    for (x, y, h, k) in scatter(n, y0, y1, seed, hmin, hmax, xs):
        stamp(img, S['flowers_mix'][k % 4], x, y, h)


def fruit_tree(S, fruit, seed, canopy='#3fae3a', n=9):
    t = props3.props.tree(seed, canopy).copy()
    rng = np.random.default_rng(seed + 50)
    fw = int(t.width * 0.12)
    f = fruit.resize((fw, int(fruit.height * fw / fruit.width)), Image.LANCZOS)
    for _ in range(n):
        x, y = rng.uniform(0.15, 0.8) * t.width, rng.uniform(0.08, 0.5) * t.height
        t.alpha_composite(f, (int(x), int(y)))
    return t


def build_backgrounds(S, plates):
    B = {}
    # intro garden with the magic tree
    img = land([(0, '#ff9ad5'), (0.4, '#c7a8ff'), (0.75, '#a6e6ff'), (1, '#e6fbff')], '#8fdc7a', '#6cc65c', '#f6d9a6', 1)
    flowers(img, S, 24, 3)
    B['intro'] = img
    # portal meadow
    img = land([(0, '#59bdfc'), (0.6, '#bfeaff'), (1, '#e8fbff')], '#8fdc7a', '#62c255', '#58b84c', 4)
    flowers(img, S, 22, 6)
    B['portal'] = img
    # kingdom / finale
    img = vgrad([(0, '#7fd0ff'), (0.45, '#ffd6f0'), (1, '#fff3c4')])
    for (x, y, s) in [(260, 300, 0.5), (1650, 250, 0.6), (700, 140, 0.35), (1250, 120, 0.3)]:
        stamp_c(img, S['cloud'], x, y, 160 * s / 0.5)
    c = Canvas(W, H); hills(c, 680, '#a5e88f', 5, 15); img.alpha_composite(c.image())
    stamp(img, S['castle'], W / 2, 820, 640)
    c = Canvas(W, H); hills(c, 800, '#7fd36a', 6, 16, 380, 560)
    c.poly([(890, 820), (1030, 820), (1300, 1080), (620, 1080)], '#ffe28a', bevel=20, gloss=0.4)
    img.alpha_composite(c.image())
    flowers(img, S, 22, 17, 820, 900, xs=(0, 600)); flowers(img, S, 22, 18, 820, 900, xs=(1320, W))
    B['kingdom'] = img
    # ---------------- letter worlds
    sky = [(0, '#59bdfc'), (0.6, '#bfeaff'), (1, '#e8fbff')]
    # A orchard
    img = land(sky, '#9fe07f', '#79cc63', '#6cc65c', 7)
    tr = fruit_tree(S, S['apple'], 1)
    for x, h in ((120, 700), (520, 560), (1100, 540), (1720, 720)):
        stamp(img, tr, x, 830, h)
    flowers(img, S, 10, 8, 840, 900)
    B['A'] = img
    B['B'] = plates['ball']
    # C playroom
    img = vgrad([(0, '#9fd8e8'), (0.62, '#c8ecf2'), (0.621, '#c98a4e'), (1, '#a8683a')])
    d = ImageDraw.Draw(img)
    for k in range(9):
        y = 670 + k * 52 + k * k * 2; d.line((0, y, W, y), fill=(140, 90, 50), width=3)
    d.rounded_rectangle((1240, 120, 1700, 470), 26, fill='#ffffff'); d.rounded_rectangle((1260, 140, 1680, 450), 20, fill='#bfeaff')
    d.line((1470, 140, 1470, 450), fill='#ffffff', width=12); d.line((1260, 295, 1680, 295), fill='#ffffff', width=12)
    c = Canvas(W, H)
    c.ellipse(1100, 930, 700, 120, '#ff8fbf', gloss=0.1); c.ellipse(1100, 930, 560, 90, '#ffd1e6', gloss=0.1)
    for (x, y, col) in [(120, 640, '#ff4f5e'), (230, 640, '#2f9bff'), (175, 545, '#ffd21f')]:
        c.poly([(x - 50, y - 50), (x + 50, y - 50), (x + 50, y + 50), (x - 50, y + 50)], col, bevel=12, gloss=0.4)
    img.alpha_composite(c.image())
    B['C'] = img
    # D garden with fence
    img = land(sky, '#9fe07f', '#7fd36a', '#6cc65c', 9, 600, 720)
    c = Canvas(W, H)
    for x in range(40, W, 110):
        c.poly([(x - 22, 560), (x, 530), (x + 22, 560), (x + 22, 720), (x - 22, 720)], '#ffffff', bevel=8, gloss=0.2)
    c.tube([(0, 600), (W, 600)], 10, '#f4f4f4', gloss=0.1); c.tube([(0, 680), (W, 680)], 10, '#f4f4f4', gloss=0.1)
    img.alpha_composite(c.image())
    flowers(img, S, 30, 10, 730, 880)
    B['D'] = img
    B['E'] = plates['elephant']
    B['F'] = plates['fish']
    # G vineyard
    img = land([(0, '#c79bff'), (0.6, '#ffd1f0'), (1, '#fff0fa')], '#a9de7a', '#86cc5a', '#7fc35a', 11)
    c = Canvas(W, H)
    for y in (520, 600):
        c.tube([(0, y), (W, y + 10)], 7, '#8a5a2b', gloss=0.1)
    for x in range(80, W, 260):
        c.tube([(x, 500), (x, 760)], 10, '#7a4a1a', gloss=0.1)
    img.alpha_composite(c.image())
    for x in range(160, W, 260):
        stamp(img, S['grapes'], x, 690, 120); stamp(img, S['leaf'], x + 50, 560, 60)
    B['G'] = img
    # H village
    img = land(sky, '#9fe07f', '#79cc63', None, 12)
    for (x, h) in ((220, 260), (560, 200), (1700, 240)):
        stamp(img, S['house'], x, 760, h)
    c = Canvas(W, H); c.poly([(860, 1080), (1060, 1080), (1000, 760), (920, 760)], '#ffe2a8', bevel=20); img.alpha_composite(c.image())
    flowers(img, S, 16, 13, 820, 900)
    B['H'] = img
    # I ice cream land
    img = vgrad([(0, '#ffb3d9'), (0.55, '#ffe0f0'), (1, '#e9fff6')])
    c = Canvas(W, H)
    for i, (x, col) in enumerate([(150, '#8fe0c8'), (520, '#fff3a0'), (900, '#ffb3d9'), (1300, '#c9b3ff'), (1750, '#8fe0c8')]):
        c.ellipse(x, 760, 330, 230, col, gloss=0.3)
    c.ellipse(W / 2, 1200, 1500, 360, '#fff0f6', gloss=0.2)
    img.alpha_composite(c.image())
    rng = np.random.default_rng(14); d = ImageDraw.Draw(img)
    for _ in range(140):
        x, y = rng.uniform(0, W), rng.uniform(560, 1050); a = rng.uniform(0, 3.14)
        d.line((x, y, x + 16 * math.cos(a), y + 16 * math.sin(a)), fill=RAINBOW[_ % 6], width=6)
    for x in (300, 1650):
        stamp(img, S['icecream'], x, 640, 220)
    B['I'] = img
    # J juice shop
    img = vgrad([(0, '#ffcf8a'), (0.6, '#ffe8c4'), (1, '#fff6e6')])
    c = Canvas(W, H)
    for y in (260, 460):
        c.poly([(80, y), (900, y), (900, y + 24), (80, y + 24)], '#b5651d', bevel=6)
    c.poly([(0, 760), (W, 760), (W, 1080), (0, 1080)], '#ff9a3d', bevel=30, gloss=0.2)
    c.poly([(0, 740), (W, 740), (W, 780), (0, 780)], '#ffffff', bevel=10)
    img.alpha_composite(c.image())
    for i, x in enumerate(range(150, 880, 160)):
        stamp(img, S['juice'] if i % 2 == 0 else S['orange'], x, 262, 150 if i % 2 == 0 else 110)
        stamp(img, S['orange'] if i % 2 == 0 else S['juice'], x, 462, 110 if i % 2 == 0 else 150)
    d = ImageDraw.Draw(img)
    for i, x in enumerate(range(0, W, 120)):
        d.polygon([(x, 0), (x + 120, 0), (x + 60, 90)], fill=['#ff4f5e', '#ffffff'][i % 2])
    B['J'] = img
    # K windy sky
    img = land([(0, '#3aa8ff'), (0.7, '#bfe8ff'), (1, '#e8fbff')], '#9fe07f', '#79cc63', '#6cc65c', 15, 760, 860)
    for (x, y, h) in ((300, 300, 130), (700, 200, 90)):
        stamp_c(img, S['kite'], x, y, h, rot=15)
    B['K'] = img
    # L savanna
    img = land([(0, '#ffb347'), (0.55, '#ffe29a'), (1, '#fff4d6')], '#e8c35a', '#d9a93f', '#cf9a35', 17)
    c = Canvas(W, H)
    for x, s in ((260, 1.0), (1650, 0.8)):
        c.tube([(x, 760), (x + 10, 520 * s + 120)], 18 * s, '#7a4a1a', gloss=0.1)
        for dx in (-120, 0, 120):
            c.ellipse(x + dx * s, 470 * s + 140, 150 * s, 50 * s, '#4f9a3a', gloss=0.1)
    img.alpha_composite(c.image())
    B['L'] = img
    # M moon world
    img = vgrad([(0, '#0d1240'), (0.6, '#2b2a8a'), (1, '#5b3cc4')])
    c = Canvas(W, H)
    c.ellipse(W / 2, 1150, 1500, 420, '#9a9ab8', gloss=0.2)
    for (x, y, r) in ((300, 900, 90), (800, 1000, 60), (1500, 930, 110), (1150, 860, 50)):
        c.ellipse(x, y, r, r * 0.35, '#7a7a98', gloss=0.1)
    img.alpha_composite(c.image())
    B['M'] = img
    # N forest branch
    img = vgrad([(0, '#7fd6ff'), (0.5, '#c9f2d0'), (1, '#e9ffe9')])
    for i in range(9):
        stamp(img, S['trees'][i % 3], i * 240 + 40, 860, 600 + (i % 3) * 40)
    c = Canvas(W, H)
    c.ellipse(W / 2, 1250, 1700, 460, '#5cc24a', gloss=0.04)
    c.tube([(W, 760), (1500, 790), (1100, 820)], [40, 30, 18], '#8a5a2b', gloss=0.1)
    img.alpha_composite(c.image())
    B['N'] = img
    # O orange orchard
    img = land([(0, '#ffcf8a'), (0.6, '#fff0d0'), (1, '#fffaf0')], '#a9de7a', '#86cc5a', '#7fc35a', 19)
    tr = fruit_tree(S, S['orange'], 3)
    for x, h in ((140, 680), (560, 520), (1760, 700)):
        stamp(img, tr, x, 830, h)
    B['O'] = img
    # P jungle
    img = vgrad([(0, '#6fd6a0'), (0.6, '#c8f5d8'), (1, '#eafff0')])
    c = Canvas(W, H); rng = np.random.default_rng(21)
    for _ in range(26):
        x, y = rng.uniform(0, W), rng.uniform(0, 380)
        c.ellipse(x, y, rng.uniform(140, 260), rng.uniform(60, 110), ['#2f9a3a', '#3fae3a', '#56c246'][_ % 3], angle=rng.uniform(-0.6, 0.6), gloss=0.1)
    for x in (200, 700, 1700):
        c.tube([(x, 0), (x + 30, 220), (x - 10, 420)], 7, '#3a7a25', gloss=0.1)
    c.ellipse(W / 2, 1220, 1500, 380, '#4fb83f', gloss=0.04)
    c.tube([(1180, 800), (1600, 800)], 14, '#8a5a2b', gloss=0.1)
    c.tube([(1570, 800), (1600, 1040)], 14, '#8a5a2b', gloss=0.1)
    img.alpha_composite(c.image())
    B['P'] = img
    # Q castle courtyard
    img = vgrad([(0, '#ff9ad5'), (0.5, '#ffd6f0'), (1, '#fff3f9')])
    stamp(img, S['castle'], 820, 780, 640)
    c = Canvas(W, H); c.ellipse(W / 2, 1180, 1500, 360, '#9fe07f', gloss=0.04)
    for x in (90, 1830):
        c.tube([(x, 1000), (x, 300)], 10, '#c4a35a', gloss=0.4)
        c.poly([(x, 300), (x + (90 if x < 900 else -90), 340), (x, 380)], '#9b5de5', bevel=6)
    img.alpha_composite(c.image())
    B['Q'] = img
    # R rainbow bridge in the clouds
    img = vgrad([(0, '#7fc8ff'), (0.55, '#dff1ff'), (1, '#ffffff')])
    rb, _ = rainbow_img(820, 52)
    img.alpha_composite(rb.resize((int(rb.width * 1.0), int(rb.height * 1.0))), (W // 2 - rb.width // 2 + 200, 860 - rb.height))
    c = Canvas(W, H)
    for k in range(14):
        c.ellipse(k * 150, 980 + 40 * math.sin(k), 170, 110, '#ffffff', gloss=0.05)
    img.alpha_composite(c.image())
    B['R'] = img
    # S sunflower garden
    img = land([(0, '#ffcf3f'), (0.5, '#fff0a8'), (1, '#fffbe0')], '#c9e86a', '#a9d84f', '#9fd04a', 22)
    for (x, y, h, k) in scatter(14, 700, 830, 12, 180, 260, (0, 900)):
        stamp(img, S['sunflower'], x, y, h)
    B['S'] = img
    # T tall-grass jungle
    img = land([(0, '#9fe0ff'), (0.55, '#e0f7d0'), (1, '#f0ffe0')], '#7fd36a', '#5cbf4a', '#4fb83f', 23)
    gr = grass_tuft()
    for (x, y, h, k) in scatter(40, 740, 1060, 24, 70, 140):
        stamp(img, gr, x, y, h)
    for x in (150, 1800):
        c = Canvas(W, H); c.tube([(x, 800), (x + 30, 400), (x + 60, 220)], [24, 18, 14], '#9a6a3a', gloss=0.1)
        for a in range(6):
            ang = a * math.pi / 3 + 0.3
            c.ellipse(x + 60 + 120 * math.cos(ang), 220 + 50 * math.sin(ang), 140, 32, '#3fae3a', angle=ang, gloss=0.1)
        img.alpha_composite(c.image())
    B['T'] = img
    # U rainy park
    img = land([(0, '#7f9ec8'), (0.6, '#c8d8ee'), (1, '#e6eef8')], '#7fc36a', '#62b055', '#58a84c', 25)
    c = Canvas(W, H)
    for (x, y, r) in ((500, 980, 160), (1100, 1020, 220), (1700, 960, 130)):
        c.ellipse(x, y, r, r * 0.22, '#9fc8f0', gloss=0.8, opacity=0.9)
    img.alpha_composite(c.image())
    for (x, y, s) in [(300, 140, 1.2), (900, 100, 1.4), (1550, 160, 1.2)]:
        stamp_c(img, S['cloud_grey'], x, y, 200 * s)
    B['U'] = img
    # V road
    img = land(sky, '#9fe07f', '#79cc63', None, 27, 600, 700)
    c = Canvas(W, H); c.poly([(0, 870), (W, 870), (W, 1010), (0, 1010)], '#6a6a78', bevel=10, gloss=0.1)
    img.alpha_composite(c.image())
    flowers(img, S, 18, 28, 760, 860)
    B['V'] = img
    # W watermelon field
    img = land(sky, '#9fe07f', '#79cc63', '#6cc65c', 29)
    for (x, y, h, k) in scatter(14, 760, 900, 30, 60, 110, (0, 1000)):
        stamp(img, S['watermelon'], x, y, h)
    B['W'] = img
    # X music stage
    img = vgrad([(0, '#2b2a8a'), (0.55, '#7d5cff'), (1, '#ff9bd2')])
    c = Canvas(W, H); c.ellipse(W / 2, 1230, 1400, 330, '#ffb86b', gloss=0.25)
    for x in range(0, W, 160):
        c.ellipse(x, 30, 90, 70, '#ff4f8b', gloss=0.3)
    img.alpha_composite(c.image())
    B['X'] = img
    # Y toy room
    img = vgrad([(0, '#8fe0d0'), (0.6, '#c8f5ec'), (0.601, '#ffcf8a'), (1, '#e8a85a')])
    c = Canvas(W, H)
    for y in (240, 440):
        c.poly([(1000, y), (1880, y), (1880, y + 24), (1000, y + 24)], '#b5651d', bevel=6)
    img.alpha_composite(c.image())
    toys = [S['ball_red'], S['star_y'], S['car'], S['ball_y'], S['yoyo'][0], S['balloon_blue']]
    for i, x in enumerate(range(1080, 1880, 150)):
        stamp(img, toys[i % 6], x, 240, 100); stamp(img, toys[(i + 3) % 6], x + 40, 440, 100)
    B['Y'] = img
    # Z grassland
    img = land([(0, '#7fd0ff'), (0.6, '#d6f5ff'), (1, '#f0fff0')], '#b5e07f', '#93cf63', '#86c85a', 31)
    flowers(img, S, 26, 32, 760, 880)
    B['Z'] = img
    return B


def grass_tuft():
    c = Canvas(200, 160)
    for k, (dx, h, col) in enumerate([(-40, 110, '#3fae3a'), (-15, 150, '#4cc14a'), (10, 125, '#36a033'), (35, 100, '#56c246'), (55, 70, '#3fae3a')]):
        c.tube([(100 + dx, 158), (100 + dx * 1.3, 158 - h * 0.6), (100 + dx * 1.7, 158 - h)], [9, 6, 2], col, gloss=0.2)
    return trim(c.image())


def rainbow_img(R=760, band=46):
    w, h = 2 * R + 40, R + 40
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2, h - 10
    d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
    ang = np.arctan2(-(ys - cy), xs - cx)
    rgb = np.zeros((h, w, 3), np.float32); a = np.zeros((h, w), np.float32)
    for i, col in enumerate(RAINBOW):
        r1 = R - i * band; r0 = r1 - band
        m = np.clip(np.minimum(d - r0, r1 - d) + 0.5, 0, 1)
        shade = 0.85 + 0.25 * np.clip(1 - np.abs((d - (r0 + r1) / 2) / band * 2), 0, 1)
        rgb += np.array(hexc(col), np.float32)[None, None] * (m * shade)[..., None]
        a = np.maximum(a, m)
    rgb = np.clip(rgb, 0, 255)
    img = Image.fromarray(np.dstack([rgb, a * 235]).astype(np.uint8), 'RGBA')
    return img, (np.pi - ang)


def ring_img(R=330, band=26):
    w = 2 * R + 20
    ys, xs = np.mgrid[0:w, 0:w].astype(np.float32)
    d = np.sqrt((xs - w / 2) ** 2 + (ys - w / 2) ** 2)
    ang = np.arctan2(ys - w / 2, xs - w / 2)
    rgb = np.zeros((w, w, 3), np.float32); a = np.zeros((w, w), np.float32)
    for i, col in enumerate(RAINBOW):
        r1 = R - i * band; r0 = r1 - band
        m = np.clip(np.minimum(d - r0, r1 - d) + 0.5, 0, 1)
        rgb += np.array(hexc(col), np.float32)[None, None] * m[..., None]
        a = np.maximum(a, m)
    # swirl highlight
    hl = (0.5 + 0.5 * np.sin(ang * 3 + d / 30)) * (a > 0)
    rgb = np.clip(rgb + hl[..., None] * 60, 0, 255)
    inner = np.clip(1 - d / (R - 6 * band), 0, 1) ** 0.6
    rgb = rgb * (1 - inner[..., None]) + np.array([255, 246, 200], np.float32) * inner[..., None]
    a = np.maximum(a, inner * 0.92)
    return Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8), 'RGBA')


_C = {}


def glow(col, r=200, a=170):
    key = ('glow', col, r, a)
    if key not in _C:
        im = Image.new('RGBA', (r * 3, r * 3), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((r * 0.5, r * 0.5, r * 2.5, r * 2.5), fill=hexc(col) + (a,))
        _C[key] = im.filter(ImageFilter.GaussianBlur(r * 0.3))
    return _C[key]


def badge_img():
    if 'badge' not in _C:
        c = Canvas(560, 400)
        c.poly([(40, 60), (520, 60), (520, 360), (40, 360)], '#ffffff', bevel=60, gloss=0.35)
        _C['badge'] = trim(c.image())
    return _C['badge']


def bubble_q():
    if 'q' not in _C:
        c = Canvas(260, 240)
        c.ellipse(130, 110, 115, 95, '#ffffff', gloss=0.3)
        c.ellipse(60, 205, 22, 18, '#ffffff'); c.ellipse(30, 230, 12, 10, '#ffffff')
        im = c.image()
        q = text_img('?', 150, '#9b5de5')
        im.alpha_composite(q, (130 - q.width // 2, 110 - q.height // 2))
        _C['q'] = trim(im)
    return _C['q']


def timer_img(p):
    q = round(p * 40) / 40
    key = ('timer', q)
    if key not in _C:
        im = Image.new('RGBA', (240, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((10, 14, 230, 234), fill=(40, 20, 60, 70))
        d.ellipse((10, 8, 230, 228), fill='#ffffff')
        d.arc((22, 20, 218, 216), -90, -90 + 360 * (1 - q), fill='#ffd21f', width=18)
        _C[key] = im
    return _C[key]


def slot_img(filled):
    key = ('slot', filled)
    if key not in _C:
        c = Canvas(70, 70)
        c.ellipse(35, 35, 31, 31, '#ffffff' if filled else '#e9e0ff', gloss=0.4, opacity=1 if filled else 0.75)
        _C[key] = trim(c.image())
    return _C[key]


def letter_col(L):
    return RAINBOW[ALPHA.index(L) % 6]


def letter_pair(L, size=250):
    key = ('pair', L, size)
    if key not in _C:
        col = letter_col(L); col2 = RAINBOW[(ALPHA.index(L) + 2) % 6]
        a = text_img(L, size, col); b = text_img(L.lower(), int(size * 0.82), col2)
        im = Image.new('RGBA', (a.width + b.width - 10, max(a.height, b.height)), (0, 0, 0, 0))
        im.alpha_composite(a, (0, im.height - a.height)); im.alpha_composite(b, (a.width - 10, im.height - b.height))
        _C[key] = im
    return _C[key]


def icon_thumb():
    c = Canvas(120, 120)
    c.poly([(20, 55), (45, 55), (45, 110), (20, 110)], '#ffffff', bevel=6)
    c.poly([(50, 55), (70, 10), (85, 14), (80, 50), (110, 55), (104, 110), (50, 110)], '#ffffff', bevel=8)
    return trim(c.image())


def icon_bell():
    c = Canvas(120, 130)
    c.poly([(60, 10), (95, 40), (100, 95), (112, 105), (8, 105), (20, 95), (25, 40)], '#ffffff', bevel=10)
    c.ellipse(60, 115, 14, 12, '#ffffff')
    return trim(c.image())


# ---------------------------------------------------------------- episode model
class Episode:
    def __init__(self):
        self.TL = json.load(open(os.path.join(BUILD, 'timeline.json')))
        self.fps = self.TL['fps']
        self.ev = {}
        for e in self.TL['events']:
            self.ev.setdefault((e['scene'], e['name']), []).append(e)
        self.S = S = pickle.load(open(os.path.join(BUILD, 'sprites.pkl'), 'rb'))
        self.bg = {}
        for k in ['intro', 'portal', 'kingdom'] + ALPHA:
            self.bg[k] = Image.open(os.path.join(BUILD, f'bg_{k}.png')).convert('RGBA')
        self.cuts = {k: Image.open(os.path.join(BUILD, f'cut_{k}.png')).convert('RGBA') for k in
                     ('kitten', 'puppy', 'fish_blue', 'fish_pink')}
        self.rainbow, self.rb_ang = rainbow_img()
        self.ring = ring_img()
        self.chars = {}
        for n in CAST:
            im = S['gigi'] if n == 'gigi' else Image.open(os.path.join(HERE, 'assets', f'{n}.png')).convert('RGBA')
            s = HEIGHT[n] * 1.12 / im.height
            self.chars[n] = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        base = Image.open(os.path.join(HERE, 'assets', 'elly.png')).convert('RGBA')
        s = HEIGHT['elly'] * 1.12 / base.height
        self.elly_scale = s
        self.elly = {k: v.resize((int(v.width * s), int(v.height * s)), Image.LANCZOS) for k, v in elly_face.build(base).items()}
        self.chars['elly'] = self.elly[(0, 0)]
        sh = Image.new('L', (300, 80), 0); ImageDraw.Draw(sh).ellipse((20, 15, 280, 65), fill=120)
        self.shadow = sh.filter(ImageFilter.GaussianBlur(9))
        self.scn = {s['id']: s for s in self.TL['scenes']}
        self.collect_t = {}
        for s in self.TL['scenes']:
            if s.get('letter'):
                e = self.ev.get((s['id'], 'collect'))
                self.collect_t[s['letter']] = e[0]['t'] if e else s['t1']
        k = self.ev.get(('kingdom', 'slots'))
        self.slots_t = k[0]['t'] if k else 1e9
        self.fly_t = self.ev[('finale', 'fly')][0]['t']

    # ---- lookups
    def scene_at(self, t):
        for s in self.TL['scenes']:
            if s['t0'] <= t < s['t1']:
                return s
        return self.TL['scenes'][-1]

    def events(self, scene, name):
        return self.ev.get((scene, name), [])

    def last(self, scene, name, t, arg=None):
        best = None
        for e in self.events(scene, name):
            if e['t'] <= t and (arg is None or (e['args'] and e['args'][0] == arg)):
                best = e
        return best

    def since(self, scene, name, t, arg=None):
        e = self.last(scene, name, t, arg)
        return t - e['t'] if e else None

    def line_at(self, t):
        for L in self.TL['lines']:
            if L['t0'] <= t < L['t1']:
                return L
            if L['t0'] > t:
                break
        return None

    def env(self, name, t):
        L = self.line_at(t)
        if not L or (L['who'] != name and not (L['who'] == 'all' and name in CAST)):
            return 0.0
        i = int((t - L['t0']) * self.fps)
        return L['env'][i] if 0 <= i < len(L['env']) else 0.0

    # ---- formation
    def formation(self, sc, t):
        sid = sc['id']
        if sid == 'intro':
            return {'elly': (self.intro_elly_x(sc, t), 1000), 'rio': (330, 990), 'mia': (600, 990),
                    'leo': (1420, 985), 'gigi': (1680, 990)}
        if sid == 'portal':
            return {'gigi': (170, 990), 'rio': (370, 990), 'mia': (560, 990), 'leo': (740, 985), 'elly': (930, 1000)}
        if sid in ('kingdom',):
            return {'gigi': (260, 1000), 'rio': (560, 1000), 'elly': (960, 1010), 'mia': (1330, 1000), 'leo': (1640, 1000)}
        if sid == 'finale':
            return {'gigi': (190, 1010), 'rio': (430, 1010), 'elly': (680, 1015), 'mia': (1260, 1010), 'leo': (1520, 1010)}
        f = {'elly': (500, 1010)}
        fr = sc.get('friend')
        if fr in CAST and fr != 'leo' or (fr == 'leo' and sc['letter'] != 'L'):
            f[fr] = (200, 1000)
        if sc['letter'] == 'L':
            f['leo'] = (OBJ[0], 1000)
        return f

    def intro_elly_x(self, sc, t):
        sid = 'intro'
        w = self.last(sid, 'walk', t)
        if not w:
            return -300
        x = -300 + (760 + 300) * smooth((t - w['t']) / 3.2)
        n = self.last(sid, 'notice', t)
        if n:
            x = 760 + (1080 - 760) * smooth((t - n['t'] - 0.6) / 1.6)
        a = self.last(sid, 'letter_away', t)
        if a:
            x = 1080 + (980 - 1080) * smooth((t - a['t']) / 1.0)
        return x

    # ---- characters
    def char_state(self, n, t, sc):
        sid = sc['id']
        F = self.formation(sc, t)
        if n not in F:
            return None
        x, gy = F[n]
        idx = CAST.index(n)
        st = dict(x=x, gy=gy, y=0.0, sx=1.0, sy=1.0, rot=0.0, scale=1.0, vis=True, shadow=1.0, alpha=1.0)
        if sid.startswith('L') and n != 'elly' and not (n == 'leo' and sc['letter'] == 'L'):
            st['scale'] = 0.8
        ph = idx * 1.7
        st['sy'] += 0.014 * math.sin(t * 2.6 + ph); st['sx'] -= 0.008 * math.sin(t * 2.6 + ph)
        st['rot'] += 1.6 * math.sin(t * 1.3 + ph)
        if sid == 'intro':
            if n == 'elly':
                w = self.since(sid, 'walk', t)
                if w is None:
                    st['vis'] = False; return st
                walking = (w < 3.2) or (self.since(sid, 'notice', t) is not None and 0.6 < self.since(sid, 'notice', t) < 2.2)
                if walking:
                    st['y'] -= abs(math.sin(t * math.pi * 2.6)) * 22; st['rot'] -= 4 * math.sin(t * math.pi * 2.6)
                k = self.since(sid, 'pickup', t)
                if k is not None and k < 1.6:
                    w_ = bell(k, 0.0, 1.2, 0.35); st['rot'] -= 10 * w_; st['sy'] -= 0.06 * w_; st['sx'] += 0.03 * w_
                k = self.since(sid, 'surprise', t)
                if k is not None:
                    self._jump(st, k, 120)
                k = self.since(sid, 'notice', t)
                if k is not None and k < 0.6:
                    st['rot'] += 8 * bell(k, 0, 0.6, 0.15)
            else:
                e = self.last(sid, 'enter', t, n)
                if not e:
                    st['vis'] = False; return st
                p = (t - e['t']) / 1.3
                if p < 1:
                    side = {'rio': -1, 'mia': -1, 'leo': 1, 'gigi': 1}[n]
                    x0 = -260 if side < 0 else W + 260
                    st['x'] = x0 + (x - x0) * smooth(p)
                    st['y'] -= abs(math.sin(p * math.pi * 2)) * 150; st['rot'] += side * -10 * (1 - p)
        a = self.last(sid, 'arrive', t)
        if a and sid != 'intro':
            p = (t - a['t'] - idx * 0.1) / 1.8
            if p < 1:
                st['x'] = x - 1200 * (1 - smooth(max(0, p)))
                st['y'] -= abs(math.sin(max(0, p) * math.pi * 5)) * 26
                st['rot'] -= 6 * (1 - p)
        if sid == 'portal':
            k = self.since(sid, 'jump_in', t)
            if k is not None:
                order = ['elly', 'leo', 'mia', 'rio', 'gigi']
                kk = (k - order.index(n) * 0.35) / 0.9
                if kk > 0:
                    p = clamp(kk)
                    tx, ty = 1300, 560
                    st['x'] = x + (tx - x) * smooth(p)
                    st['gy'] = gy + (ty + 150 - gy) * p
                    st['y'] -= 380 * 4 * p * (1 - p) * 0.6
                    st['rot'] += 360 * p * (1 if idx % 2 else -1) * 0.6
                    st['scale'] *= 1 - 0.9 * p
                    st['shadow'] = 0
                    if p >= 1:
                        st['vis'] = False
        # talking
        en = self.env(n, t)
        if en > 0:
            st['sy'] += 0.05 * en; st['sx'] -= 0.022 * en; st['y'] -= 9 * en
            st['rot'] += 2.2 * en * math.sin(t * 11 + ph)
        L = self.line_at(t)
        if L and L['who'] in F and L['who'] != n:
            sx_ = F[L['who']][0]
            w = smooth((t - L['t0']) / 0.3) * smooth((L['t1'] - t) / 0.3)
            st['rot'] -= 3.0 * w * (1 if sx_ > x else -1)
        jumps = []
        for e in self.events(sid, 'jump'):
            if e['args'][0] in ('all', n):
                jumps.append(e['t'] + (idx * 0.07 if e['args'][0] == 'all' else 0))
        for e in self.events(sid, 'point'):
            if e['args'][0] == n:
                jumps.append(e['t'])
        for j in jumps:
            self._jump(st, t - j)
        d = self.last(sid, 'dance', t)
        if d:
            bt = (t - d['t']) * BPM / 60; ramp = smooth((t - d['t']) / 1.0)
            st['y'] -= abs(math.sin(math.pi * bt)) * 30 * ramp
            st['rot'] += 7 * math.sin(math.pi * bt + (idx % 2) * math.pi) * ramp
            sq = 1 - abs(math.sin(math.pi * bt))
            st['sy'] -= 0.05 * sq * ramp; st['sx'] += 0.04 * sq * ramp
        wv = self.last(sid, 'wave', t)
        if wv:
            k = t - wv['t']
            if k < 4:
                st['rot'] += 11 * math.sin(k * 14 + idx) * smooth(k / 0.3) * smooth((4 - k) / 0.5)
        # letter-specific body acting
        if sid.startswith('L'):
            Lr = sc['letter']; k = self.since(sid, 'action', t)
            if k is not None and k < 3.5:
                if n == 'elly' and Lr in 'BEGIKORVWYZ':
                    st['rot'] += 6 * math.sin(k * 8) * bell(k, 0, 3, 0.4)
                if Lr == 'M' and n == 'elly':
                    st['y'] -= 90 * math.sin(math.pi * clamp(k / 3.0))
                if Lr == 'Z':
                    bt = k * BPM / 60
                    st['y'] -= abs(math.sin(math.pi * bt)) * 26; st['rot'] += 8 * math.sin(math.pi * bt + idx)
                if Lr == 'L' and n == 'leo':
                    p = bell(k, 0.1, 1.6, 0.2)
                    st['sx'] += 0.12 * p; st['sy'] += 0.12 * p; st['y'] -= 40 * p
        if st['y'] < 0:
            st['shadow'] = min(st['shadow'], max(0.3, 1 + st['y'] / 260))
        return st

    @staticmethod
    def _jump(st, k, H_=130, dur=0.75):
        if k < 0 or k > dur:
            return
        if k < 0.1:
            p = k / 0.1; st['sy'] -= 0.1 * p; st['sx'] += 0.07 * p
        elif k < 0.62:
            p = (k - 0.1) / 0.52; st['y'] -= H_ * 4 * p * (1 - p); st['sy'] += 0.07; st['sx'] -= 0.04
        else:
            p = (k - 0.62) / (dur - 0.62); s = math.sin(math.pi * p)
            st['sy'] -= 0.1 * s; st['sx'] += 0.07 * s

    def elly_sprite(self, t):
        ph = (t + 0.7) % 3.9
        b = 0
        if ph < 0.2:
            b = 2 if 0.05 < ph < 0.15 else 1
        en = self.env('elly', t)
        m = 3 if en > 0.62 else 2 if en > 0.36 else 1 if en > 0.12 else 0
        return self.elly[(b, m)]

    def draw_char(self, frame, n, st, t):
        if not st or not st['vis']:
            return None
        spr = self.elly_sprite(t) if n == 'elly' else self.chars[n]
        base = HEIGHT[n] / spr.height * 1.12 * st['scale'] if n == 'elly' else HEIGHT[n] / spr.height * st['scale']
        if n == 'elly':
            base = st['scale']
        w = max(2, int(spr.width * base * st['sx'])); h = max(2, int(spr.height * base * st['sy']))
        sw = int(w * 0.85 * st['shadow']); shh = int(34 * st['scale'] * st['shadow'])
        if sw > 4 and shh > 2:
            sh = self.shadow.resize((sw, shh))
            frame.paste((40, 30, 60), (int(st['x'] - sw / 2), int(st['gy'] - shh / 2 - 4)), sh)
        im = spr.resize((w, h), Image.BILINEAR)
        a = st['rot']
        if abs(a) > 0.3:
            im = im.rotate(a, resample=Image.BILINEAR, expand=True)
        r = math.radians(a)
        px = st['x'] - im.width / 2 - math.sin(r) * h / 2
        py = st['gy'] + st['y'] - im.height / 2 - math.cos(r) * h / 2
        frame.paste(im, (int(px), int(py)), im)
        if n == 'elly':
            # trunk tip in frame coordinates (rotation about the sprite centre)
            s = self.elly_scale
            ox = (ELLY_TIP[0] * s - spr.width / 2) * st['sx'] * st['scale']
            oy = (ELLY_TIP[1] * s - spr.height / 2) * st['sy'] * st['scale']
            cx = st['x'] - math.sin(r) * h / 2; cy = st['gy'] + st['y'] - math.cos(r) * h / 2
            return (cx + ox * math.cos(r) + oy * math.sin(r), cy - ox * math.sin(r) + oy * math.cos(r))
        return None

    # ---- frame
    def render(self, f):
        t = f / self.fps
        sc = self.scene_at(t); sid = sc['id']; T = t - sc['t0']
        key = sc['letter'] if sc.get('letter') else ('kingdom' if sid == 'finale' else sid)
        frame = self.bg[key].copy()
        self.world_back(frame, sc, t)
        self.tip = None; self._held = None; self._kite = None
        st = {n: self.char_state(n, t, sc) for n in CAST}
        for n in CAST:
            if n == 'elly':
                continue
            if n == 'leo' and sc.get('letter') == 'L':
                continue
            self.draw_char(frame, n, st[n], t)
        self.world_mid(frame, sc, t, st)
        tip = self.draw_char(frame, 'elly', st['elly'], t)
        self.tip = tip
        if sc.get('letter') == 'L':
            self.draw_char(frame, 'leo', st['leo'], t)
        self.world_front(frame, sc, t, tip)
        frame = self.camera(frame, sc, t)
        self.hud(frame, sc, t)
        self.transition(frame, sc, t)
        return frame.convert('RGB')

    def camera(self, frame, sc, t):
        sid = sc['id']; T = t - sc['t0']
        z = 1.0 + 0.035 * smooth(T / 10.0); cx, cy = W / 2, H * 0.6
        if sid.startswith('L'):
            k = self.since(sid, 'action', t)
            if k is not None:
                w = bell(k, 0.0, 3.4, 0.6)
                z += 0.11 * w; cx += (OBJ[0] - 120 - cx) * w; cy += (OBJ[1] - cy) * w
            k = self.since(sid, 'obj', t)
        if sid == 'intro':
            k = self.since(sid, 'open', t)
            if k is not None:
                w = bell(k, 0.0, 6.5, 0.8)
                z = 1.0 + 0.18 * w; cx = W / 2 + (self.intro_elly_x(sc, t) + 60 - W / 2) * w; cy = H * 0.6 + (520 - H * 0.6) * w
            elif t < 6.5:
                z = 1.0
        if z <= 1.001:
            return frame
        cw, ch = W / z, H / z
        x0 = clamp(cx - cw / 2, 0, W - cw); y0 = clamp(cy - ch * 0.6, 0, H - ch)
        return frame.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

    # ---- world layers
    def world_back(self, fr, sc, t):
        sid = sc['id']; S = self.S; Lr = sc.get('letter')
        if sid in ('intro', 'portal', 'kingdom', 'finale') or Lr in ('A', 'D', 'G', 'H', 'K', 'O', 'S', 'V', 'W', 'Z', 'L', 'T'):
            for i, (y, sp, s) in enumerate([(140, 16, 0.5), (250, 10, 0.38), (100, 6, 0.3)]):
                x = (i * 700 + t * sp) % (W + 600) - 300
                paste_c(fr, S['cloud'], x, y, s, alpha=0.9)
        if sid in ('intro', 'kingdom', 'finale') or Lr in ('M', 'X', 'R', 'Q'):
            rng = np.random.default_rng(21)
            for i in range(26 if Lr == 'M' else 18):
                x, y = rng.uniform(0, W), rng.uniform(20, 560 if Lr == 'M' else 480); ph = rng.uniform(0, 6)
                tw = 0.5 + 0.5 * math.sin(t * 3 + ph)
                paste_c(fr, S['sparkle'], x, y, 0.22 + 0.3 * tw, alpha=0.5 + 0.5 * tw)
        if sid == 'intro':
            # the magic tree and the glowing envelope on the ground
            paste_c(fr, S['tree_pink'], 1560, 560, 0.75)
            k = self.since(sid, 'glow', t)
            if k is not None and self.since(sid, 'pickup', t) is None:
                g = 0.6 + 0.4 * math.sin(t * 5)
                paste_c(fr, glow('#ffe066', 140), 1260, 930, (0.7 + 0.2 * g) * smooth(k / 0.8), alpha=smooth(k / 0.8))
                for j in range(6):
                    a = t * 1.5 + j * math.pi / 3
                    paste_c(fr, S['sparkle'], 1260 + 110 * math.cos(a), 900 + 60 * math.sin(a), 0.4 * g, alpha=smooth(k / 0.8))
        if sid == 'portal':
            k = self.since(sid, 'portal', t)
            if k is not None:
                s = elastic(k / 1.4) * (1 + 0.03 * math.sin(t * 4))
                paste_c(fr, glow('#fff1a8', 260, 200), 1300, 560, s * 1.1)
                paste_c(fr, self.ring, 1300, 560, s, rot=(t * 40) % 360)
                for j in range(16):
                    a = t * 2 + j * 2 * math.pi / 16; r = 420 - ((t * 120 + j * 40) % 380)
                    paste_c(fr, S['sparkle'], 1300 + r * math.cos(a), 560 + r * math.sin(a), 0.4 * s, alpha=min(1, r / 200))
        if sid == 'finale':
            e = self.last(sid, 'rainbow', t)
            if e:
                self.draw_rainbow(fr, (t - e['t']) / 2.0, W / 2, 820, 1.12)
            k = self.since(sid, 'queen_in', t)
            if k is not None:
                paste_c(fr, glow('#ffe066', 220, 120), 960, 700, out_back(k / 0.8))
                en = self.env('queen', t)
                paste_c(fr, S['queen'], 975, 985 - 290 - 8 * en, 0.5 * out_back(k / 0.8) * (1 + 0.03 * en), rot=2 * math.sin(t * 1.4))
        if Lr == 'M':
            k = self.since(sid, 'obj', t)
            if k is not None:
                g = 1 + 0.08 * math.sin(t * 2)
                ka = self.since(sid, 'action', t)
                if ka is not None:
                    g += 0.15 * bell(ka, 0, 3, 0.5)
                paste_c(fr, glow('#fff6c0', 260, 150), 930, 330, g * elastic(k / 0.8))
                paste_c(fr, S['moon'], 930, 330, 0.75 * elastic(k / 0.8) * g, rot=5 * math.sin(t))
        if Lr == 'S':
            d = ImageDraw.Draw(fr); cx, cy = 930, 330
            k = self.since(sid, 'obj', t)
            if k is not None:
                s = elastic(k / 0.8)
                ka = self.since(sid, 'action', t); pulse = bell(ka, 0, 3, 0.4) if ka is not None else 0
                for j in range(14):
                    a0 = t * 0.3 + j * 2 * math.pi / 14; L_ = 900 * s * (1 + 0.2 * pulse)
                    pts = [(cx, cy), (cx + L_ * math.cos(a0 - 0.07), cy + L_ * math.sin(a0 - 0.07)), (cx + L_ * math.cos(a0 + 0.07), cy + L_ * math.sin(a0 + 0.07))]
                    d.polygon(pts, fill=(255, 243, 170))
                paste_c(fr, S['sun'], cx, cy, 0.75 * s * (1 + 0.12 * pulse), rot=4 * math.sin(t))
        if Lr == 'U':
            rain = 1.0
            for i in range(60):
                x = (i * 97 + 37 * (i % 7)) % W; y = (t * 900 + i * 173) % (H + 100) - 50
                paste_c(fr, S['raindrop'], x - 0.2 * y, y, 0.4, alpha=0.7 * rain)
        if Lr == 'X':
            d = ImageDraw.Draw(fr)
            for j, x in enumerate((300, 960, 1600)):
                a = 0.5 + 0.5 * math.sin(t * 1.5 + j * 2)
                ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
                od.polygon([(x - 40, 0), (x + 40, 0), (x + 300 * math.sin(t * 0.7 + j), 1000), (x - 300 + 300 * math.sin(t * 0.7 + j), 1000)],
                           fill=(255, 245, 200, int(40 + 30 * a)))
                fr.alpha_composite(ov)
        if Lr == 'R':
            k = self.since(sid, 'action', t)
            if k is not None and k < 3.6:
                for j in range(12):
                    p = (k * 0.5 + j / 12) % 1
                    ang = math.pi * (1 - p)
                    x = W // 2 + 200 + 790 * math.cos(ang); y = 860 - 790 * math.sin(ang)
                    paste_c(fr, S['sparkle'], x, y, 0.6, alpha=bell(k, 0, 3.4, 0.4))
            k = self.since(sid, 'obj', t)
            if k is not None and k < 1.2:
                paste_c(fr, glow('#ffffff', 300, 200), W // 2 + 200, 600, 1.2, alpha=1 - k / 1.2)

    def draw_rainbow(self, fr, p, cx, base_y, scale):
        if p <= 0:
            return
        img = self.rainbow
        if p < 1:
            a = np.asarray(img).copy()
            m = self.rb_ang <= smooth(p) * math.pi + 0.02
            a[..., 3] = (a[..., 3] * m).astype(np.uint8)
            img = Image.fromarray(a, 'RGBA')
        im = img.resize((int(img.width * scale), int(img.height * scale)), Image.BILINEAR)
        fr.paste(im, (int(cx - im.width / 2), int(base_y - im.height)), im)

    def pop_fx(self, fr, k, x, y, col='#ffffff'):
        if 0 <= k < 0.8:
            for j in range(8):
                a = j * math.pi / 4; r = 50 + 260 * k
                paste_c(fr, self.S['sparkle'], x + r * math.cos(a), y + r * math.sin(a), 0.45 * (1 - k / 0.8))

    def world_mid(self, fr, sc, t, st):
        """Objects that sit behind Elly but in front of the friend."""
        sid = sc['id']; S = self.S; Lr = sc.get('letter')
        if not Lr:
            if sid == 'intro':
                self.intro_envelope(fr, sc, t, behind=True)
            return
        ko = self.since(sid, 'obj', t)
        if ko is None:
            return
        ka = self.since(sid, 'action', t)
        s = elastic(ko / 0.7)
        x, y = OBJ
        self.pop_fx(fr, ko, x, y - 60)
        a = ka if ka is not None else -1
        if Lr == 'A':
            # hanging apple sways, then drops into Elly's trunk
            if a < 0.3:
                paste_c(fr, glow('#ff8080', 130, 110), x, 500, s)
                paste_c(fr, S['apple'], x, 500 + 6 * math.sin(t * 3), 0.6 * s, rot=6 * math.sin(t * 2.2))
            else:
                self._held = ('apple', 0.42, a)
        elif Lr == 'B':
            b = S['ball_red']
            hop = abs(math.sin(t * 4.2)) * 110 if a < 0 or a > 3.2 else abs(math.sin(a * 5.5)) * 260
            xx = x if a < 0 or a > 3.2 else x - 420 * math.sin(math.pi * clamp(a / 3.2))
            sq = 1 - 0.12 * (1 - min(1, hop / 40))
            paste_c(fr, b, xx, 900 - hop, 0.6 * s, rot=(t * 200) % 360)
        elif Lr == 'C':
            c = self.cuts['kitten']
            jump = 0; dx = 0; rot = 3 * math.sin(t * 2)
            if a >= 0:
                for j in range(2):
                    kk = a - j * 1.2
                    if 0 <= kk < 0.8:
                        jump = 160 * 4 * (kk / 0.8) * (1 - kk / 0.8); rot = -10 * math.sin(math.pi * kk / 0.8)
                dx = -60 * math.sin(math.pi * clamp(a / 2.6))
            paste_c(fr, c, x + dx, 830 - jump, 0.45 * s, rot=rot)
        elif Lr == 'D':
            c = self.cuts['puppy']
            hop = abs(math.sin(t * 6)) * 30 if a >= 0 and a < 3.2 else 0
            dx = -200 * math.sin(math.pi * clamp(a / 3.2)) if a >= 0 else 0
            wag = 4 * math.sin(t * 14) if a >= 0 and a < 3.4 else 2 * math.sin(t * 6)
            paste_c(fr, c, x + dx, 810 - hop, 0.55 * s, rot=wag)
        elif Lr == 'E':
            paste_c(fr, glow('#ffd1f0', 160, 90), 1250, 560, s)
        elif Lr == 'F':
            fb = self.cuts['fish_blue']; fp = self.cuts['fish_pink']
            sp = 1.0 if a < 0 else 2.2
            px = 1050 + 150 * math.sin(t * 0.6 * sp); py = 640 + 40 * math.sin(t * 1.1)
            paste_c(fr, fp, px, py, 0.42 * s, rot=4 * math.sin(t * 2), flip=math.cos(t * 0.6 * sp) < 0)
            bx = 1300 + 330 * math.sin(t * 0.45 * sp + 2); by = 830 + 50 * math.sin(t * 1.3)
            paste_c(fr, fb, bx, by, 0.5 * s, rot=5 * math.sin(t * 3), flip=math.cos(t * 0.45 * sp + 2) > 0)
            for i in range(12):
                yy = 1000 - ((t * 90 + i * 83) % 900)
                paste_c(fr, S['bubble'], 1000 + i * 70 + 14 * math.sin(t * 2 + i), yy, 0.28 + 0.05 * (i % 3), alpha=0.8)
        elif Lr == 'G':
            if a < 0.3:
                paste_c(fr, S['grapes'], x, 720 + 8 * math.sin(t * 2), 0.55 * s, rot=5 * math.sin(t * 1.8))
            else:
                self._held = ('grapes', 0.32, a)
        elif Lr == 'H':
            wig = 4 * math.sin(a * 30) * bell(a, 0, 0.8, 0.1) if a >= 0 else 0
            paste_c(fr, S['house'], x + 20, 740, 0.75 * s, rot=wig)
            if a >= 0.6:
                g = bell(a, 0.6, 3.2, 0.3)
                for wx in (-145, 125):
                    paste_c(fr, glow('#fff3a0', 50, 220), x + 20 + wx * 0.75 * 1.07, 740 + 40, g)
                for j in range(4):
                    k2 = (a * 0.6 + j * 0.25) % 1
                    paste_c(fr, S['cloud'], x + 145 + 30 * k2, 470 - 200 * k2, 0.12 + 0.12 * k2, alpha=(1 - k2) * 0.8)
        elif Lr == 'I':
            if a < 0.3:
                paste_c(fr, S['icecream'], x, 760 + 10 * math.sin(t * 2), 0.65 * s)
            else:
                self._held = ('icecream', 0.38, a)
                for j in range(5):
                    k2 = (a * 0.5 + j * 0.2) % 1
                    paste_c(fr, S['heart'], 650 + 60 * j, 600 - 300 * k2, 0.22, alpha=(1 - k2))
        elif Lr == 'J':
            lift = 0
            paste_c(fr, S['juice'], x, 780, 0.75 * s)
            if a >= 0 and a < 2.0:
                k2 = a / 0.8
                if k2 < 1:
                    paste_c(fr, S['orange'], x, 300 + 380 * k2 * k2, 0.35, rot=a * 200)
                else:
                    rng = np.random.default_rng(3)
                    for j in range(14):
                        kk = a - 0.8
                        vx, vy = rng.uniform(-300, 300), rng.uniform(-600, -300)
                        paste_c(fr, S['bubble'], x + vx * kk, 640 + vy * kk + 900 * kk * kk, 0.25, alpha=max(0, 1 - kk))
            if a >= 0:
                for j in range(8):
                    k2 = (a * 0.4 + j / 8) % 1
                    paste_c(fr, S['bubble'], x - 50 + 25 * j % 100, 900 - 220 * k2, 0.12, alpha=(1 - k2) * 0.8)
        elif Lr == 'K':
            kx = 980 + 120 * math.sin(t * 0.8) + (180 * math.sin(a * 2.4) if a >= 0 else 0)
            ky = 330 + 40 * math.sin(t * 1.3) - (120 * math.sin(math.pi * clamp(a / 3.2)) if a >= 0 else 0)
            self._kite = (kx, ky + 150)
            paste_c(fr, S['kite'], kx, ky, 0.6 * s, rot=12 * math.sin(t * 1.5) + (25 * math.sin(a * 3) if a >= 0 else 0))
            if a >= 0 and a < 3.4:
                d = ImageDraw.Draw(fr)
                for j in range(5):
                    yy = 200 + j * 90; xx = (a * 900 + j * 300) % (W + 400) - 200
                    d.arc((xx, yy, xx + 260, yy + 60), 200, 340, fill=(255, 255, 255), width=6)
        elif Lr == 'L':
            if a >= 0 and a < 2.0:
                for j in range(3):
                    k2 = a - j * 0.25
                    if 0 < k2 < 1.2:
                        r = 120 + 500 * k2
                        d = ImageDraw.Draw(fr)
                        d.ellipse((x - r, 800 - r * 0.6, x + r, 800 + r * 0.6), outline=(255, 200, 80), width=int(10 * (1 - k2 / 1.2)) + 1)
        elif Lr == 'N':
            ny = 770
            if a >= 0:
                k2 = clamp(a / 0.6)
                bob = abs(math.sin(a * 8)) * 12 if a > 0.6 else 0
                paste_c(fr, S['bird2'], x + 10, ny - 40 - 80 * smooth(k2) - bob, 0.38 * elastic(k2))
                # mum flies in
                k3 = clamp((a - 0.8) / 1.4)
                if a > 0.8:
                    paste_c(fr, S['bird'], x + 500 - 380 * smooth(k3), 380 + 80 * math.sin(a * 6) * (1 - k3) + 160 * smooth(k3),
                            0.45, flip=True, rot=10 * math.sin(a * 10))
            paste_c(fr, S['nest'], x, ny, 0.65 * s)
        elif Lr == 'O':
            if a < 0.2:
                paste_c(fr, fruit_tree_cache(S), x, 640, 0.9 * s)
            else:
                paste_c(fr, fruit_tree_cache(S), x, 640, 0.9)
                k2 = a - 0.2
                if k2 < 0.7:
                    paste_c(fr, S['orange'], x - 60, 520 + 430 * (k2 / 0.7) ** 2, 0.32)
                else:
                    kk = clamp((k2 - 0.7) / 1.4)
                    paste_c(fr, S['orange'], x - 60 - 560 * smooth(kk), 950 - 40 * abs(math.sin(kk * 9)) * (1 - kk), 0.32, rot=kk * 720)
        elif Lr == 'P':
            en = self.env('parrot', t)
            flap = (0.06 * math.sin(a * 20) * bell(a, 0, 2.5, 0.2)) if a >= 0 else 0
            paste_c(fr, S['parrot'], 1390, 800 - 110 - 12 * en, 0.4 * s * (1 + flap + 0.04 * en), rot=4 * math.sin(t * 2) + 6 * en)
            if en > 0.05 or (a >= 0 and a < 3):
                paste_c(fr, pill('Hello! Hello!', 44, '#3ccf4e'), 980, 560, out_back(a / 0.4) if a >= 0 else 0)
        elif Lr == 'Q':
            en = self.env('queen', t)
            x = 1000
            paste_c(fr, glow('#ffe066', 200, 110), x, 740, s)
            paste_c(fr, S['queen'], x, 1000 - 270 - 8 * en, 0.46 * s * (1 + 0.03 * en), rot=2 * math.sin(t * 1.4))
            if a >= 0:
                k2 = clamp((a - 0.6) / 1.6)
                if a > 0.6:
                    ex = x + 120 + (560 - x - 120) * smooth(k2); ey = 420 - 260 * math.sin(math.pi * k2) + (640 - 420) * k2
                    paste_c(fr, S['env0'], ex, ey, 0.25 * (1 - 0.2 * k2), rot=360 * k2)
                    for j in range(6):
                        paste_c(fr, S['sparkle'], ex - 40 * j * (1 - k2) * 0 - j * 25, ey + 10 * math.sin(j + a * 8), 0.3 * (1 - j / 6))
        elif Lr == 'T':
            jump = 0; rot = 0
            if a >= 0:
                for j in range(2):
                    kk = a - j * 1.1
                    if 0 <= kk < 0.9:
                        jump = 150 * 4 * (kk / 0.9) * (1 - kk / 0.9); rot = -12 * math.sin(2 * math.pi * kk / 0.9)
            paste_c(fr, S['tiger'], x, 830 - jump, 0.62 * s, rot=rot + 2 * math.sin(t * 2))
        elif Lr == 'U':
            if a < 0.2:
                paste_c(fr, S['umbrella'], x, 760, 0.55 * s * 0.999, rot=6 * math.sin(t * 2))
            else:
                self._held = ('umbrella', 0.75, a)
        elif Lr == 'V':
            vx = x
            if a >= 0:
                k2 = clamp(a / 3.2)
                vx = x + (W + 700) * smooth(k2) if k2 < 0.5 else x - (W + 700) * (1 - smooth(k2))
                vx = x + 1500 * math.sin(2 * math.pi * k2) * (1 if k2 < 0.5 else 1)
            bob = abs(math.sin(t * 10)) * 4
            paste_c(fr, S['van'], vx, 860 - bob, 0.75 * s)
        elif Lr == 'W':
            if a < 0.4:
                paste_c(fr, S['watermelon'], x, 840, 0.75 * s, rot=2 * math.sin(t * 2))
            else:
                k2 = clamp((a - 0.4) / 1.0)
                for j, (dx, dy, r) in enumerate([(-170, -40, -25), (0, -60, 0), (170, -40, 25)]):
                    paste_c(fr, S['slice'], x + dx * smooth(k2), 860 + dy * smooth(k2), 0.62, rot=r * smooth(k2))
                if a < 1.0:
                    paste_c(fr, glow('#ffffff', 120, 220), x, 840, 1 - (a - 0.4) / 0.6)
        elif Lr == 'X':
            paste_c(fr, S['xylophone'], x, 840, 0.75 * s)
            if a >= 0 and a < 1.4:
                j = min(7, int(a / 0.13))
                bx = x - 0.75 * 0.75 * 380 + j * 0.75 * 0.75 * 92 * 1.06
                paste_c(fr, S['mallet'], bx + 20, 700 - 30 * abs(math.sin(a * math.pi / 0.13)), 0.7, rot=-25)
            if a >= 0:
                for j in range(8):
                    k2 = a - j * 0.13
                    if 0 < k2 < 2.2:
                        paste_c(fr, S['notes'][j % 4], x - 260 + j * 75 + 30 * math.sin(k2 * 4), 700 - 260 * k2, 0.35, alpha=1 - k2 / 2.2)
        elif Lr == 'Y':
            hx, hy = 1000, 300
            Ls = 260 + (220 * (0.5 - 0.5 * math.cos(a * 2 * math.pi / 1.1)) if a >= 0 and a < 3.3 else 40 * math.sin(t * 2))
            d = ImageDraw.Draw(fr)
            d.line((hx, hy, hx, hy + Ls), fill=(255, 255, 255), width=4)
            paste_c(fr, glow('#ff8090', 90, 120), hx, hy + Ls, s)
            paste_c(fr, S['yoyo'][int(t * 16) % 4], hx, hy + Ls + 40, 0.55 * s)
            paste_c(fr, S['star_y'], hx, hy - 10, 0.25 * s, rot=t * 40)
        elif Lr == 'Z':
            bt = (a if a >= 0 else 0) * BPM / 60
            dance = a >= 0 and a < 3.4
            paste_c(fr, S['zebra'], x, 760 - (abs(math.sin(math.pi * bt)) * 30 if dance else 0), 0.62 * s,
                    rot=(8 * math.sin(math.pi * bt) if dance else 2 * math.sin(t * 2)))
            if dance:
                for j in range(6):
                    k2 = (a * 0.5 + j / 6) % 1
                    paste_c(fr, S['notes'][j % 4], 700 + j * 170, 650 - 300 * k2, 0.35, alpha=1 - k2)

    def world_front(self, fr, sc, t, tip):
        sid = sc['id']; S = self.S; Lr = sc.get('letter')
        if sid == 'intro':
            self.intro_envelope(fr, sc, t, behind=False)
            for n in ('rio', 'mia', 'leo', 'gigi'):
                e = self.last(sid, 'enter', t, n)
                if e and 0.5 < t - e['t'] < 4.0:
                    k = t - e['t'] - 0.5
                    x, gy = self.formation(sc, t)[n]
                    paste_c(fr, pill(NAMES[n], 46, PILLC[n]), x, gy - HEIGHT[n] - 60, out_back(k / 0.45), alpha=smooth((3.5 - k) / 0.4))
        if Lr and tip:
            held = getattr(self, '_held', None)
            if held:
                name, sc_, a = held
                k2 = clamp((a - 0.3) / 0.7)
                start = {'apple': (OBJ[0], 500), 'grapes': (OBJ[0], 720), 'icecream': (OBJ[0], 760), 'umbrella': (OBJ[0], 760)}[name]
                hx, hy = tip[0] + 95, tip[1] - 20
                if name == 'umbrella':
                    hx, hy = tip[0] + 10, tip[1] - 260
                px = start[0] + (hx - start[0]) * smooth(k2); py = start[1] + (hy - start[1]) * smooth(k2) - 200 * math.sin(math.pi * k2)
                spr = {'apple': S['apple'], 'grapes': S['grapes'], 'icecream': S['icecream'], 'umbrella': S['umbrella']}[name]
                paste_c(fr, spr, px, py, sc_ * (1.0 if name != 'umbrella' else 1), rot=(1 - k2) * 25 + 4 * math.sin(t * 3))
                if name == 'umbrella' and k2 >= 1:
                    for j in range(10):
                        k3 = (a * 1.5 + j * 0.1) % 1
                        paste_c(fr, S['raindrop'], px - 200 + j * 44, py - 120 + 60 * k3 - 120 * k3 * k3, 0.3, alpha=1 - k3)
                self._held = None
            if Lr == 'E':
                k = self.since(sc['id'], 'action', t)
                if k is not None and k < 3.0:
                    rng = np.random.default_rng(7)
                    for j in range(46):
                        k0 = k - j * 0.04
                        if 0 < k0 < 1.1:
                            vx, vy = rng.uniform(500, 900), rng.uniform(-900, -600)
                            paste_c(fr, S['bubble'], tip[0] + vx * k0, tip[1] - 40 + vy * k0 + 1100 * k0 * k0, 0.26, alpha=1 - k0 / 1.1)
            if Lr == 'K':
                kp = getattr(self, '_kite', None)
                if kp:
                    d = ImageDraw.Draw(fr)
                    pts = [(tip[0] + (kp[0] - tip[0]) * u, tip[1] + (kp[1] - tip[1]) * u + 80 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 16)]
                    d.line(pts, fill=(255, 255, 255), width=3)
            if Lr == 'B' or Lr == 'D':
                pass
        if sid == 'kingdom' or sid == 'portal':
            pass

    def intro_envelope(self, fr, sc, t, behind):
        S = self.S; sid = 'intro'
        kp = self.since(sid, 'pickup', t)
        ko = self.since(sid, 'open', t)
        kg = self.since(sid, 'glow', t)
        if kg is None:
            if behind:
                paste_c(fr, S['env0'], 1260, 935, 0.22)
            return
        if kp is None:
            if behind:
                paste_c(fr, S['env0'], 1260, 935 - 6 * abs(math.sin(t * 3)), 0.22, rot=4 * math.sin(t * 3))
            return
        if behind:
            return
        tip = self.tip
        if tip is None:
            return
        k = clamp(kp / 1.0)
        hx, hy = tip[0] + 110, tip[1] - 40
        lift = clamp((kp - 1.0) / 0.7)
        hy -= 70 * smooth(lift)
        x = 1260 + (hx - 1260) * smooth(k); y = 935 + (hy - 935) * smooth(k)
        ka = self.since(sid, 'letter_away', t)
        if ka is not None:
            if ka > 0.8:
                return
            x += 900 * smooth(ka / 0.8); y -= 600 * smooth(ka / 0.8)
        spr = S['env1'] if ko is not None else S['env0']
        sc_ = 0.24 + (0.06 if ko is not None else 0)
        if ko is not None:
            paste_c(fr, glow('#ffe066', 120, 160), x, y, 1 + 0.1 * math.sin(t * 6))
            self.pop_fx(fr, ko, x, y)
        paste_c(fr, spr, x, y, sc_, rot=5 * math.sin(t * 2))

    # ---- HUD
    def hud(self, fr, sc, t):
        sid = sc['id']; S = self.S; Lr = sc.get('letter')
        # logo
        e = self.last(sid, 'logo_in', t)
        if e and sid == 'intro':
            k = t - e['t']; out = self.last(sid, 'logo_out', t)
            ko = (t - out['t']) / 0.5 if out else 0
            if ko < 1:
                s = 1 - smooth(ko)
                if s > 0.02:
                    ov = Image.new('RGBA', (W, H), (255, 255, 255, int(120 * s))); fr.alpha_composite(ov)
                    word_letters(fr, 'KiddieTour', 210, None, '#ffffff', W / 2, 420 - 300 * smooth(ko), k, palette=RAINBOW, scale=s)
                    paste_c(fr, pill('Fun learning for little explorers!', 44, '#ff4f8b'), W / 2, 610, out_back((k - 1.2) / 0.5) * s)
        # the invitation letter
        e = self.last(sid, 'read', t)
        if e and sid == 'intro':
            k = t - e['t']; ka = self.since(sid, 'letter_away', t)
            a = 1 - smooth(ka / 0.5) if ka is not None else 1
            if a > 0.01:
                paste_c(fr, invite_card(), W / 2, 470, out_back(k / 0.5) * (0.6 + 0.4 * a), alpha=a, rot=1.5 * math.sin(t))
        e = self.last(sid, 'title', t)
        if e:
            k = t - e['t']
            if k < 5.0:
                a = smooth((5.0 - k) / 0.5)
                ov = Image.new('RGBA', (W, H), (30, 10, 60, int(100 * a * smooth(k / 0.4)))); fr.alpha_composite(ov)
                paste_c(fr, pill('KiddieTour  -  Special Episode', 48, '#2f9bff'), W / 2, 220, out_back(k / 0.4), alpha=a)
                if a > 0.02:
                    word_letters(fr, "Elly's Magical", 150, None, '#ffffff', W / 2, 390, k - 0.3, palette=RAINBOW, scale=a)
                    word_letters(fr, 'Alphabet Kingdom!', 150, None, '#ffffff', W / 2, 560, k - 0.9, palette=RAINBOW[::-1], scale=a)
                    paste_c(fr, pill('A to Z Fun Learning Adventure', 46, '#ff4f8b'), W / 2, 730, out_back((k - 1.6) / 0.4) * a)
        # collection bar (kingdom -> finale until the letters fly)
        if self.slots_t <= t < self.fly_t + 0.1:
            self.bar(fr, t, Lr)
        # letter world graphics
        if Lr:
            self.letter_hud(fr, sc, t)
        # think bubble
        k = self.since(sid, 'think', t)
        if k is not None and k < 2.6 and sid.startswith('L'):
            paste_c(fr, bubble_q(), 760, 430 + 10 * math.sin(t * 4), out_back(k / 0.4) * smooth((2.6 - k) / 0.3), rot=5 * math.sin(t * 3))
        # answer countdown
        for q in self.TL['pauses']:
            if q['t0'] - 0.3 <= t < q['t1'] + 0.4:
                k = t - q['t0']; a = smooth((q['t1'] + 0.4 - t) / 0.4)
                rem = max(1, math.ceil(q['t1'] - t)) if t < q['t1'] else 1
                x, y = (900, 420) if sid.startswith('L') else (W / 2, 330)
                paste_c(fr, timer_img(clamp(k / (q['t1'] - q['t0']))), x, y, out_back((k + 0.3) / 0.4) * a)
                frac = (q['t1'] - t) % 1
                paste_c(fr, text_img(str(rem), 110, '#ff4f8b'), x, y - 4, (1 + 0.25 * max(0, frac - 0.7) / 0.3) * a)
                paste_c(fr, pill('Your turn!', 50, '#ff4f8b'), x, y + 140, out_back((k + 0.1) / 0.4) * a)
        if sid == 'kingdom':
            k = self.since(sid, 'slots', t)
            if k is not None and k < 4:
                paste_c(fr, pill('26 letters to find!', 52, '#9b5de5'), W / 2, 180, out_back(k / 0.4) * smooth((4 - k) / 0.4))
        if sid == 'finale':
            self.finale_hud(fr, sc, t)
        for e in self.events(sid, 'confetti'):
            k = t - e['t']
            if 0 <= k < 4.5:
                self.confetti(fr, k, int(e['t'] * 100))

    def slot_xy(self, i):
        return 172 + i * 63.5, 62

    def bar(self, fr, t, cur):
        a = smooth((t - self.slots_t) / 0.6) * (1 - smooth((t - self.fly_t) / 0.1))
        if a <= 0.01:
            return
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rounded_rectangle((120, 22, 1800, 104), 40, fill=(255, 255, 255, int(110 * a)), outline=(255, 255, 255, int(220 * a)), width=4)
        fr.alpha_composite(ov)
        for i, L in enumerate(ALPHA):
            x, y = self.slot_xy(i)
            ct = self.collect_t.get(L, 1e9) + 0.9
            got = t >= ct
            paste_c(fr, slot_img(got), x, y, 0.95 * a)
            if got:
                k = t - ct
                paste_c(fr, text_img(L, 44, letter_col(L), sw=4, shadow=False), x, y - 2, elastic(k / 0.6) * a)
            else:
                paste_c(fr, text_img(L, 40, '#b9a8e8', sw=0, shadow=False), x, y - 2, a, alpha=0.6)
            if L == cur and not got:
                paste_c(fr, glow('#ffe066', 40, 160), x, y, 1 + 0.15 * math.sin(t * 6), alpha=a)

    def letter_hud(self, fr, sc, t):
        sid = sc['id']; L = sc['letter']; S = self.S
        k = self.since(sid, 'letter', t)
        if k is None:
            return
        kc = self.since(sid, 'collect', t)
        col = letter_col(L)
        pair = letter_pair(L)
        if kc is None or kc < 0.05:
            s = elastic(k / 0.8)
            bx, by = BADGE
            paste_c(fr, glow(col, 230, 120), bx, by, s * (1 + 0.05 * math.sin(t * 3)))
            paste_c(fr, badge_img(), bx, by, s * 0.95)
            paste_c(fr, pair, bx, by - 8 + 6 * math.sin(t * 2.5), s * 0.98, rot=2 * math.sin(t * 1.7))
            for j in range(6):
                a = t * 1.2 + j * math.pi / 3
                paste_c(fr, S['sparkle'], bx + 300 * math.cos(a), by + 190 * math.sin(a), 0.35 * s * (0.6 + 0.4 * math.sin(t * 5 + j)))
            kw = self.since(sid, 'word', t)
            if kw is not None:
                word = sc['word']
                pal = [col] + ['#5b3cc4'] * (len(word) - 1)
                word_letters(fr, word, 120 if len(word) < 9 else 104, None, '#ffffff', bx, 505, kw, palette=pal)
            # cheer: the pair pulses when everybody says the word
            kh = self.since(sid, 'cheer', t)
            if kh is not None and kh < 1.2:
                paste_c(fr, glow('#ffffff', 220, 150), bx, by, 1.1, alpha=1 - kh / 1.2)
        else:
            p = clamp(kc / 0.9)
            i = ALPHA.index(L); tx, ty = self.slot_xy(i)
            bx = BADGE[0] + (tx - BADGE[0]) * smooth(p); by = BADGE[1] + (ty - BADGE[1]) * smooth(p) - 160 * math.sin(math.pi * p)
            if p < 1:
                paste_c(fr, glow(col, 120, 160), bx, by, 1 - 0.7 * p)
                paste_c(fr, text_img(L, 220, col), bx, by, 1 - 0.8 * p, rot=360 * p)
                for j in range(5):
                    paste_c(fr, S['sparkle'], bx - (tx - BADGE[0]) * 0.05 * j, by + 30 * math.sin(j + t * 9), 0.4 * (1 - j / 5))
            if 0.9 < kc < 1.6:
                self.pop_fx(fr, (kc - 0.9) * 1.1, tx, ty)

    def finale_hud(self, fr, sc, t):
        sid = 'finale'; S = self.S
        k = self.since(sid, 'fly', t)
        if k is not None:
            cx, cy, R = W / 2, 820, 700
            song = {e['args'][0]: e['t'] for e in self.events(sid, 'abc')}
            ke = self.since(sid, 'endcard', t)
            fade = 1 - smooth(ke / 0.5) if ke is not None else 1
            for i, L in enumerate(ALPHA):
                p = clamp((k - i * 0.05) / 1.2)
                sx, sy = self.slot_xy(i)
                ang = math.pi * (1 - i / 25)
                tx, ty = cx + R * math.cos(ang), cy - R * 0.92 * math.sin(ang)
                x = sx + (tx - sx) * smooth(p); y = sy + (ty - sy) * smooth(p) - 120 * math.sin(math.pi * p)
                s = 0.95
                if L in song and t >= song[L]:
                    kk = t - song[L]
                    s *= 1 + 0.7 * math.exp(-kk * 4) * (1 if kk < 2 else 0)
                paste_c(fr, text_img(L, 78, letter_col(L), sw=6), x, y + 5 * math.sin(t * 3 + i), s * fade, rot=4 * math.sin(t * 2 + i))
        e = self.last(sid, 'abc', t)
        if e and self.since(sid, 'endcard', t) is None:
            kk = t - e['t']; L = e['args'][0]
            if kk < 0.75:
                paste_c(fr, glow(letter_col(L), 150, 150), W / 2, 330, 1)
                paste_c(fr, letter_pair(L, 170), W / 2, 330, elastic(kk / 0.4), rot=5 * math.sin(kk * 9))
        ke = self.since(sid, 'endcard', t)
        if ke is not None:
            ov = Image.new('RGBA', (W, H), (60, 30, 140, int(200 * smooth(ke / 0.6)))); fr.alpha_composite(ov)
            word_letters(fr, 'THANK YOU', 150, None, '#ffffff', W / 2, 230, ke, palette=RAINBOW)
            word_letters(fr, 'FOR LEARNING WITH', 100, '#ffffff', '#9b5de5', W / 2, 400, ke - 0.5, palette=['#ffffff'])
            word_letters(fr, 'KIDDIETOUR!', 150, None, '#ffffff', W / 2, 560, ke - 1.0, palette=RAINBOW[::-1])
            for i, (txt, col, icon) in enumerate((('LIKE', '#2f9bff', icon_thumb()), ('SHARE', '#ff4f8b', S['heart']), ('SUBSCRIBE', '#ff3b30', icon_bell()))):
                x = [520, 960, 1420][i]; kk = ke - 2.0 - i * 0.3
                if kk > 0:
                    sc_ = out_back(kk / 0.45) * (1 + 0.04 * math.sin(t * 4 + i))
                    p = pill('      ' + txt, 60, col)
                    paste_c(fr, p, x, 790, sc_)
                    ic = icon.resize((70, int(70 * icon.height / icon.width)))
                    paste_c(fr, ic, x - p.width / 2 * sc_ + 70 * sc_, 787, sc_ * (0.9 if i != 1 else 0.85))
            paste_c(fr, self.elly_sprite(t), 200, 900, 0.62 * out_back((ke - 1.2) / 0.5), rot=6 * math.sin(t * 3))
            paste_c(fr, self.chars['leo'], 1730, 920, 0.75 * out_back((ke - 1.5) / 0.5), rot=-6 * math.sin(t * 3))

    def confetti(self, fr, k, seed):
        rng = np.random.default_rng(seed); d = ImageDraw.Draw(fr)
        cols = [hexc(c) for c in RAINBOW + ['#ff6fae', '#ffffff']]
        for i in range(120):
            side = i % 2
            x0 = -20 if side == 0 else W + 20; y0 = H * 0.75
            vx = rng.uniform(500, 1400) * (1 if side == 0 else -1); vy = rng.uniform(-1500, -700)
            drag = math.exp(-1.6 * k)
            x = x0 + vx * (1 - drag) / 1.6 + 25 * math.sin(k * 5 + i)
            y = y0 + vy * (1 - drag) / 1.6 + 380 * k * k * 0.5 + 150 * k
            if y > H + 20:
                continue
            a = k * rng.uniform(4, 9) + i; w_, h_ = rng.uniform(8, 16), rng.uniform(16, 28) * abs(math.cos(k * 6 + i))
            ca, sa = math.cos(a), math.sin(a)
            pts = [(x + ca * dx - sa * dy, y + sa * dx + ca * dy) for dx, dy in ((-w_, -h_ / 2), (w_, -h_ / 2), (w_, h_ / 2), (-w_, h_ / 2))]
            d.polygon(pts, fill=cols[i % len(cols)])

    def transition(self, fr, sc, t):
        sid = sc['id']; e = self.last(sid, 'transition', t)
        if e:
            p = smooth((t - e['t']) / max(0.3, sc['t1'] - e['t']))
            self.iris(fr, p, t)
        T = t - sc['t0']
        if sid != 'intro' and T < 0.7:
            self.iris(fr, 1 - smooth(T / 0.7), t)
        if sid == 'intro' and t < 0.6:
            ov = Image.new('RGBA', (W, H), (255, 255, 255, int(255 * (1 - t / 0.6)))); fr.alpha_composite(ov)
        if sid == 'finale' and t > self.TL['total'] - 1.2:
            a = smooth((t - (self.TL['total'] - 1.2)) / 1.2)
            ov = Image.new('RGBA', (W, H), (0, 0, 0, int(255 * a))); fr.alpha_composite(ov)

    def iris(self, fr, p, t):
        if p <= 0.001:
            return
        R = 1150 * p; d = ImageDraw.Draw(fr)
        cols = RAINBOW[::-1] + ['#ffffff']
        for i, c in enumerate(cols):
            r = R - i * 70
            if r > 0:
                d.ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), fill=c)
        if p > 0.3:
            paste_c(fr, self.elly_sprite(t), W / 2, H / 2, 1.0 * smooth((p - 0.3) / 0.5))


def fruit_tree_cache(S):
    if 'otree' not in _C:
        _C['otree'] = fruit_tree(S, S['orange'], 11, n=8)
    return _C['otree']


def invite_card():
    if 'invite' not in _C:
        c = Canvas(1100, 620)
        c.poly([(30, 30), (1070, 30), (1070, 590), (30, 590)], '#fff6dc', bevel=26, gloss=0.2)
        im = c.image(); d = ImageDraw.Draw(im)
        d.rounded_rectangle((60, 60, 1040, 560), 30, outline='#f0b93a', width=8)
        lines = [('Dear Elly!', 78, '#ff4f8b'), ('The Alphabet Kingdom has lost', 54, '#5b3cc4'),
                 ('all its letters. Please help us', 54, '#5b3cc4'), ('find A to Z before the magical', 54, '#5b3cc4'),
                 ('rainbow disappears!', 54, '#5b3cc4'), ('- Queen Lumi', 50, '#ff9f1c')]
        y = 95
        for txt, sz, col in lines:
            f = font(sz); w = f.getlength(txt)
            d.text((550 - w / 2, y), txt, font=f, fill=col)
            y += sz + 24 if sz > 60 else sz + 18
        cr = props3.crown(0.5)
        im.alpha_composite(cr, (960 - cr.width // 2, 470))
        _C['invite'] = im
    return _C['invite']


# ---------------------------------------------------------------- build steps
def prepare():
    os.makedirs(BUILD, exist_ok=True)
    info = refs.build(BUILD)
    S = props3.build_all()
    S['cloud_grey'] = props3.props.cloud('#b8c4d6')
    pickle.dump(S, open(os.path.join(BUILD, 'sprites.pkl'), 'wb'))
    plates = {k: Image.open(os.path.join(BUILD, f'plate_{k}.png')).convert('RGBA') for k in ('ball', 'elephant', 'fish')}
    B = build_backgrounds(S, plates)
    for k, b in B.items():
        b.convert('RGB').save(os.path.join(BUILD, f'bg_{k}.png'))


def render_chunk(args):
    i, f0, f1, crf = args
    ep = Episode()
    out = os.path.join(BUILD, f'chunk_{i:02d}.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(ep.fps), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-tune', 'animation',
                          '-crf', str(crf), '-pix_fmt', 'yuv420p', '-g', str(ep.fps * 2), out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(ep.render(f).tobytes())
        if (f - f0) % 600 == 0:
            print(f'chunk {i}: {f - f0}/{f1 - f0}', flush=True)
    p.stdin.close(); p.wait()
    return out


def main():
    import multiprocessing as mp
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if cmd in ('prepare', 'all'):
        prepare()
    if cmd == 'still':
        ep = Episode()
        for ts in sys.argv[2:]:
            ep.render(int(float(ts) * ep.fps)).save(os.path.join(BUILD, f'still_{ts}.png'))
        return
    if cmd in ('video', 'all', 'mux'):
        TL = json.load(open(os.path.join(BUILD, 'timeline.json')))
        nf = int(TL['total'] * TL['fps'])
        crf = int(os.environ.get('KT_CRF', '18'))
        nproc = int(os.environ.get('KT_PROCS', str(os.cpu_count() or 4)))
        nch = nproc * 3
        bounds = [(i, nf * i // nch, nf * (i + 1) // nch, crf) for i in range(nch)]
        if cmd == 'mux':
            outs = [os.path.join(BUILD, f'chunk_{i:02d}.mp4') for i in range(nch)]
        else:
            with mp.Pool(nproc) as pool:
                outs = pool.map(render_chunk, bounds)
        lst = os.path.join(BUILD, 'chunks.txt')
        open(lst, 'w').write(''.join(f"file '{o}'\n" for o in outs))
        title = "KiddieTour - Elly's Magical Alphabet Kingdom (A to Z)"
        dur = f"{nf / TL['fps']:.3f}"
        base = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
                '-i', os.path.join(BUILD, 'mix.wav'), '-i', os.path.join(BUILD, 'episode03.en.srt'),
                '-map', '0:v', '-map', '1:a', '-map', '2:s']
        meta = ['-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-metadata', f'title={title}', '-movflags', '+faststart', '-t', dur]
        # master: high quality
        master = os.path.join(BUILD, 'KiddieTour_Ellys_Magical_Alphabet_Kingdom_MASTER.mp4')
        subprocess.run(base + ['-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k'] + meta + [master], check=True)
        # web: two-pass, sized to stay under GitHub's 100 MB file limit
        web = os.path.join(BUILD, 'KiddieTour_Ellys_Magical_Alphabet_Kingdom.mp4')
        vbr = os.environ.get('KT_VBR', '760k')
        venc = ['-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-b:v', vbr, '-maxrate', '2500k', '-bufsize', '5000k',
                '-pix_fmt', 'yuv420p', '-passlogfile', os.path.join(BUILD, 'x264pass')]
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-map', '0:v'] + venc +
                       ['-pass', '1', '-f', 'mp4', '/dev/null'], check=True)
        subprocess.run(base + venc + ['-pass', '2', '-c:a', 'aac', '-b:a', '112k'] + meta + [web], check=True)
        print('wrote', master, web)


if __name__ == '__main__':
    main()
