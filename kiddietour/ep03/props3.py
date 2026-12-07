"""Episode 3 clay sprites: every A-Z object that is not taken from the supplied
artwork, plus the story props (golden envelope, castle, portal pieces)."""
import math
import numpy as np
from clay import Canvas, trim
import props

GOLD = '#ffc52e'


def envelope(open_=0.0):
    c = Canvas(520, 460)
    c.poly([(40, 170), (480, 170), (480, 430), (40, 430)], GOLD, bevel=18, gloss=0.6)
    if open_ > 0:
        # letter peeking out
        h = 150 * open_
        c.poly([(80, 190 - h), (440, 190 - h), (440, 330), (80, 330)], '#fffaf0', bevel=6, gloss=0.1)
        for k in range(3):
            c.tube([(120, 215 - h + k * 34), (400 - k * 40, 215 - h + k * 34)], 5, '#d6b98a', gloss=0)
    c.poly([(40, 430), (260, 280), (480, 430)], '#ffb21a', bevel=14, gloss=0.5)
    flap_y = 170 - 140 * open_ if open_ > 0 else 330
    c.poly([(40, 170), (480, 170), (260, flap_y)], '#ffd75e', bevel=14, gloss=0.6)
    c.ellipse(260, 300 if open_ == 0 else 205, 44, 44, '#e8323c', gloss=0.5)
    props_heart = props.heart('#ffffff')
    im = c.image()
    h = props_heart.resize((44, 40))
    cy = 300 if open_ == 0 else 205
    im.alpha_composite(h, (238, cy - 20))
    return trim(im)


def grapes(color='#8e44c9'):
    c = Canvas(380, 520)
    c.tube([(190, 110), (200, 40)], 9, '#6b4a1a')
    c.ellipse(255, 70, 70, 30, '#4cc14a', angle=-0.4)
    rows = [(5, 150), (4, 225), (4, 295), (3, 360), (2, 420), (1, 470)]
    for n, y in rows:
        for i in range(n):
            x = 190 + (i - (n - 1) / 2) * 62
            c.ellipse(x, y, 38, 40, color, gloss=0.7)
    return trim(c.image())


def house():
    c = Canvas(700, 680)
    c.poly([(120, 330), (580, 330), (580, 650), (120, 650)], '#ffd9e8', bevel=16, gloss=0.15)
    c.poly([(70, 350), (350, 90), (630, 350)], '#ff5d73', bevel=22, gloss=0.4)
    c.poly([(450, 120), (520, 120), (520, 250), (450, 190)], '#b5651d', bevel=8)
    c.poly([(300, 470), (400, 470), (400, 650), (300, 650)], '#7b4bff', bevel=10, gloss=0.3)
    c.ellipse(380, 565, 10, 10, GOLD)
    for x in (175, 445):
        c.poly([(x, 410), (x + 85, 410), (x + 85, 500), (x, 500)], '#8fd8ff', bevel=8, gloss=0.8)
        c.tube([(x + 42, 410), (x + 42, 500)], 5, '#ffffff', gloss=0)
        c.tube([(x, 455), (x + 85, 455)], 5, '#ffffff', gloss=0)
    c.ellipse(350, 250, 48, 48, '#fff3a0', gloss=0.6)
    for s in (-1, 1):
        c.ellipse(350 + s * 95, 660, 60, 26, '#4cc14a')
    return trim(c.image())


def ice_cream():
    c = Canvas(360, 640)
    c.poly([(80, 300), (280, 300), (180, 620)], '#e7a85a', bevel=20, gloss=0.2)
    for k in range(5):
        c.tube([(100 + k * 40, 305), (150 + k * 12, 560)], 3, '#b97a35', gloss=0)
    c.ellipse(180, 290, 110, 60, '#fff3f8', gloss=0.4)
    c.ellipse(180, 220, 98, 82, '#ff8fbf', gloss=0.5)
    c.ellipse(180, 125, 80, 70, '#8fe0c8', gloss=0.5)
    c.ellipse(180, 50, 30, 30, '#e8232c', gloss=0.8)
    rng = np.random.default_rng(2)
    for _ in range(14):
        a, r = rng.uniform(0, 6.28), rng.uniform(0, 70)
        c.tube([(180 + r * math.cos(a), 200 + 0.7 * r * math.sin(a)),
                (190 + r * math.cos(a), 207 + 0.7 * r * math.sin(a))], 4,
               ['#ffd21f', '#2f9bff', '#7be25b', '#ffffff'][_ % 4], gloss=0.2)
    return trim(c.image())


def juice():
    c = Canvas(380, 560)
    c.tube([(260, 40), (230, 200)], 9, '#ff4f8b', gloss=0.3)
    c.poly([(70, 160), (310, 160), (285, 540), (95, 540)], '#dff4ff', bevel=10, gloss=0.9, opacity=0.6)
    c.poly([(82, 220), (298, 220), (280, 525), (100, 525)], '#ff9a1f', bevel=12, gloss=0.6)
    c.ellipse(190, 222, 108, 14, '#ffc06a', gloss=0.2)
    c.ellipse(300, 175, 60, 60, '#ffa630', gloss=0.4)
    c.ellipse(300, 175, 46, 46, '#ffd88a', gloss=0.1)
    for k in range(6):
        a = k * math.pi / 3
        c.tube([(300, 175), (300 + 40 * math.cos(a), 175 + 40 * math.sin(a))], 2, '#ffffff', gloss=0)
    c.ellipse(130, 330, 14, 60, '#ffffff', flat=True, opacity=0.35)
    return trim(c.image())


def kite():
    c = Canvas(460, 720)
    T, R, B, L = (230, 20), (420, 230), (230, 520), (40, 230)
    c.poly([T, R, (230, 230)], '#ff4f5e', bevel=10, gloss=0.4)
    c.poly([R, B, (230, 230)], '#ffd21f', bevel=10, gloss=0.4)
    c.poly([B, L, (230, 230)], '#2f9bff', bevel=10, gloss=0.4)
    c.poly([L, T, (230, 230)], '#3ccf4e', bevel=10, gloss=0.4)
    c.tube([T, B], 4, '#7a4a1a', gloss=0); c.tube([L, R], 4, '#7a4a1a', gloss=0)
    pts = [(230 + 40 * math.sin(k * 0.9), 520 + k * 22) for k in range(9)]
    c.tube(pts, 3, '#ffffff', gloss=0)
    for k, col in enumerate(['#ff4f8b', '#ffd21f', '#9b5de5']):
        x, y = pts[2 + k * 3]
        c.ellipse(x - 18, y, 20, 10, col, angle=0.5); c.ellipse(x + 18, y, 20, 10, col, angle=-0.5)
    return trim(c.image())


def moon():
    c = Canvas(460, 460)
    c.ellipse(230, 230, 200, 200, '#fff2a8', gloss=0.25)
    for (x, y, r) in [(150, 150, 30), (300, 300, 24), (320, 140, 18), (140, 320, 16)]:
        c.ellipse(x, y, r, r, '#f0dc80', gloss=0.1)
    for s in (-1, 1):
        c.arc_line(230 + s * 60, 210, 26, 18, math.pi + 0.3, 2 * math.pi - 0.3, 9, '#7a5a1a')
        c.ellipse(230 + s * 110, 265, 30, 18, '#ffb3a0', flat=True, opacity=0.6)
    c.arc_line(230, 270, 50, 34, 0.3, math.pi - 0.3, 9, '#7a5a1a')
    return trim(c.image())


def nest():
    c = Canvas(560, 400)
    c.ellipse(280, 260, 250, 120, '#8a5a2b', gloss=0.1)
    c.ellipse(280, 215, 200, 70, '#5a3a1a', gloss=0.0)
    for (x, col) in [(200, '#bfe8ff'), (280, '#ffffff'), (360, '#bfe8ff')]:
        c.ellipse(x, 205, 42, 54, col, gloss=0.6)
        c.ellipse(x + 8, 195, 6, 6, '#7ab8e0', flat=True, opacity=0.7)
    rng = np.random.default_rng(4)
    for k in range(46):
        a = rng.uniform(0, math.pi); y = 260 + rng.uniform(-30, 100)
        x0 = 280 + 240 * math.cos(a) * rng.uniform(0.6, 1.0)
        c.tube([(x0 - 60, y + rng.uniform(-10, 10)), (x0 + 60, y + rng.uniform(-10, 10))], 4,
               ['#a8723a', '#7a4a1a', '#c48a4a'][k % 3], gloss=0.1)
    return trim(c.image())


def bird(color='#ff9f1c'):
    c = Canvas(320, 280)
    c.poly([(40, 150), (100, 120), (100, 180)], color, bevel=8)
    c.ellipse(170, 170, 110, 90, color)
    c.ellipse(200, 100, 70, 65, color)
    c.ellipse(150, 180, 55, 35, '#ffcf6a', angle=0.3, gloss=0.2)
    c.eye(220, 92, 18)
    c.poly([(262, 100), (305, 112), (262, 124)], '#ff6b1a', bevel=5)
    return trim(c.image())


def orange_fruit():
    c = Canvas(300, 320)
    c.ellipse(150, 180, 120, 118, '#ff9a1a', gloss=0.45)
    rng = np.random.default_rng(6)
    for _ in range(40):
        a, r = rng.uniform(0, 6.28), 100 * math.sqrt(rng.uniform())
        c.ellipse(150 + r * math.cos(a), 180 + r * math.sin(a), 3, 3, '#e07a00', flat=True, opacity=0.5)
    c.tube([(150, 65), (155, 35)], 7, '#6b4a1a')
    c.ellipse(190, 45, 42, 18, '#3fae3a', angle=-0.4)
    return trim(c.image())


def parrot():
    c = Canvas(420, 720)
    # tail
    for dx, col in ((-30, '#2f7de1'), (0, '#ffd21f'), (30, '#2f7de1')):
        c.poly([(210 + dx - 25, 470), (210 + dx + 25, 470), (210 + dx * 1.6 + 10, 700), (210 + dx * 1.6 - 10, 700)], col, bevel=10)
    c.ellipse(210, 380, 120, 150, '#e8232c')
    c.ellipse(140, 400, 60, 120, '#2f9bff', angle=0.2)
    c.ellipse(140, 470, 40, 70, '#3ccf4e', angle=0.2)
    c.ellipse(280, 400, 60, 120, '#2f9bff', angle=-0.2)
    c.ellipse(210, 200, 105, 100, '#e8232c')
    c.ellipse(210, 230, 70, 55, '#ffffff', gloss=0.2)
    c.eye(175, 200, 26); c.eye(245, 200, 26)
    c.poly([(185, 240), (235, 240), (230, 300), (210, 320)], '#ffcf40', bevel=12, gloss=0.5)
    c.tube([(150, 520), (150, 560)], 10, '#7a7a7a'); c.tube([(270, 520), (270, 560)], 10, '#7a7a7a')
    return trim(c.image())


def crown(scale=1.0):
    c = Canvas(int(300 * scale), int(220 * scale))
    s = scale
    c.poly([(20 * s, 200 * s), (20 * s, 60 * s), (85 * s, 130 * s), (150 * s, 20 * s), (215 * s, 130 * s),
            (280 * s, 60 * s), (280 * s, 200 * s)], GOLD, bevel=14 * s, gloss=0.7)
    for (x, col) in ((80, '#e8232c'), (150, '#2f9bff'), (220, '#3ccf4e')):
        c.ellipse(x * s, 165 * s, 18 * s, 18 * s, col, gloss=0.8)
    for x, y in ((20, 60), (150, 20), (280, 60)):
        c.ellipse(x * s, y * s, 16 * s, 16 * s, '#fff3a0', gloss=0.8)
    return trim(c.image())


def queen():
    c = Canvas(620, 1180)
    SK = '#ffd2b0'
    # gown
    c.poly([(310, 470), (90, 1150), (530, 1150)], '#b56cff', bevel=40, gloss=0.3)
    c.poly([(310, 600), (200, 1150), (420, 1150)], '#ff8fd0', bevel=30, gloss=0.3)
    for y in (760, 900, 1040):
        c.ellipse(310, y, 16, 16, GOLD, gloss=0.8)
    c.ellipse(310, 500, 120, 80, '#9b4fe0')
    # arms + wand
    c.tube([(210, 520), (150, 700), (190, 760)], 26, '#9b4fe0')
    c.ellipse(195, 770, 30, 30, SK)
    c.tube([(410, 520), (470, 640), (500, 560)], 26, '#9b4fe0')
    c.ellipse(500, 550, 30, 30, SK)
    c.tube([(500, 550), (540, 330)], 7, GOLD, gloss=0.6)
    # hair + head
    c.ellipse(310, 300, 175, 190, '#7a3b10')
    c.ellipse(310, 300, 135, 145, SK, gloss=0.2)
    c.ellipse(310, 200, 150, 70, '#7a3b10')
    for s in (-1, 1):
        c.eye(310 + s * 52, 300, 30, look=(0, 0.05))
        c.ellipse(310 + s * 92, 360, 28, 16, '#ff8fa3', flat=True, opacity=0.55)
        c.tube([(310 + s * 30, 252), (310 + s * 75, 245)], 4, '#5a2a0a', gloss=0)
    c.ellipse(310, 345, 10, 8, '#f0a888')
    c.arc_line(310, 372, 36, 24, 0.3, math.pi - 0.3, 8, '#c4405a')
    im = c.image()
    cr = crown(1.0)
    im.alpha_composite(cr, (310 - cr.width // 2, 40))
    st = props.star('#ffd21f', 60)
    im.alpha_composite(st, (540 - st.width // 2, 320 - st.height // 2))
    return trim(im)


def tiger():
    c = Canvas(640, 620)
    O, W_, K = '#ff9a2e', '#fff4e6', '#3a2210'
    c.tube([(470, 430), (560, 380), (590, 290)], [18, 15, 12], O)
    for s in (-1, 1):
        c.ellipse(320 + s * 110, 560, 55, 40, O)
    c.ellipse(320, 450, 175, 135, O)
    c.ellipse(320, 490, 100, 85, W_, gloss=0.1)
    for s in (-1, 1):
        c.ellipse(320 + s * 60, 585, 48, 30, W_)
        c.ellipse(320 + s * 150, 135, 55, 55, O); c.ellipse(320 + s * 150, 140, 30, 30, '#ffc9a0', gloss=0.1)
    c.ellipse(320, 250, 185, 160, O)
    c.ellipse(320, 305, 110, 75, W_, gloss=0.15)
    for s in (-1, 1):
        for k in range(3):
            y = 220 + k * 45
            c.tube([(320 + s * 185, y), (320 + s * 135, y + 12)], 9, K, gloss=0)
        c.eye(320 + s * 62, 235, 34, look=(0, 0.1))
    for k in range(3):
        c.tube([(290 + k * 30, 100), (300 + k * 10, 145)], 8, K, gloss=0)
    c.ellipse(320, 290, 26, 18, '#ff6f8a', gloss=0.5)
    c.arc_line(300, 312, 22, 18, 0.2, math.pi - 0.2, 6, K); c.arc_line(340, 312, 22, 18, 0.2, math.pi - 0.2, 6, K)
    for k in range(3):
        c.tube([(250 + k * 70, 380), (265 + k * 70, 440)], 10, K, gloss=0)
    return trim(c.image())


def umbrella(c1='#ff4f8b', c2='#ffd21f'):
    c = Canvas(640, 680)
    c.tube([(320, 300), (320, 600)], 10, '#7a4a1a')
    c.arc_line(350, 600, 30, 30, 0, math.pi, 18, '#7a4a1a')
    cols = [c1, c2, '#2f9bff', '#3ccf4e', '#9b5de5', c1]
    for k in range(6):
        a0 = math.pi + k * math.pi / 6; a1 = a0 + math.pi / 6
        pts = [(320, 300)] + [(320 + 290 * math.cos(a), 300 + 230 * math.sin(a)) for a in np.linspace(a0, a1, 10)]
        c.poly(pts, cols[k], bevel=20, gloss=0.5)
    c.ellipse(320, 66, 16, 16, '#ffffff', gloss=0.7)
    return trim(c.image())


def van():
    c = Canvas(820, 500)
    c.poly([(60, 150), (560, 150), (700, 260), (760, 270), (760, 400), (60, 400)], '#2fc4b2', bevel=30, gloss=0.45)
    c.poly([(60, 300), (760, 300), (760, 345), (60, 345)], '#ffd21f', bevel=8, gloss=0.3)
    for x in (100, 250, 400):
        c.poly([(x, 180), (x + 120, 180), (x + 120, 270), (x, 270)], '#bfe8ff', bevel=10, gloss=0.8)
    c.poly([(560, 180), (650, 270), (560, 270)], '#bfe8ff', bevel=10, gloss=0.8)
    c.ellipse(745, 300, 16, 20, '#fff3a0', gloss=0.8)
    for x in (190, 610):
        c.ellipse(x, 410, 72, 72, '#2b2b33'); c.ellipse(x, 410, 32, 32, '#d9d9e0')
    for k, col in enumerate(['#ff4f5e', '#ff9f1c', '#ffd21f', '#3ccf4e', '#2f9bff']):
        c.ellipse(120 + k * 90, 135, 30, 30, col, gloss=0.4)
    return trim(c.image())


def watermelon():
    c = Canvas(560, 400)
    c.ellipse(280, 210, 260, 175, '#2f9a3a', gloss=0.35)
    for k in range(7):
        x = 60 + k * 72
        c.tube([(x, 60 + abs(k - 3) * 18), (x + 10, 210), (x, 360 - abs(k - 3) * 18)], 12, '#1f6b1f', gloss=0.1)
    return trim(c.image())


def melon_slice():
    c = Canvas(420, 260)
    pts_o = [(210 + 200 * math.cos(a), 30 + 200 * math.sin(a)) for a in np.linspace(0.05, math.pi - 0.05, 30)]
    c.poly([(10, 30)] + pts_o + [(410, 30)], '#2f9a3a', bevel=10, gloss=0.3)
    pts_w = [(210 + 182 * math.cos(a), 30 + 182 * math.sin(a)) for a in np.linspace(0.05, math.pi - 0.05, 30)]
    c.poly([(28, 30)] + pts_w + [(392, 30)], '#f4ffe0', bevel=6)
    pts_r = [(210 + 168 * math.cos(a), 30 + 168 * math.sin(a)) for a in np.linspace(0.05, math.pi - 0.05, 30)]
    c.poly([(42, 30)] + pts_r + [(378, 30)], '#ff4f5e', bevel=14, gloss=0.4)
    for (x, y) in [(130, 70), (210, 90), (290, 70), (170, 130), (250, 130), (210, 160)]:
        c.ellipse(x, y, 7, 11, '#2a1a10', gloss=0.6)
    return trim(c.image())


def xylophone():
    c = Canvas(900, 460)
    c.tube([(60, 140), (840, 230)], 14, '#8a5a2b'); c.tube([(60, 400), (840, 330)], 14, '#8a5a2b')
    cols = ['#ff4f5e', '#ff9f1c', '#ffd21f', '#3ccf4e', '#2fc4b2', '#2f9bff', '#7b5cff', '#ff6fae']
    for k, col in enumerate(cols):
        x = 110 + k * 92; top = 120 + k * 12; bot = 420 - k * 9
        c.poly([(x - 36, top), (x + 36, top), (x + 36, bot), (x - 36, bot)], col, bevel=14, gloss=0.6)
        c.ellipse(x, top + 30, 8, 8, '#e0e0e0'); c.ellipse(x, bot - 30, 8, 8, '#e0e0e0')
    return trim(c.image())


def mallet(col='#ff4f8b'):
    c = Canvas(120, 360)
    c.tube([(60, 90), (60, 350)], 8, '#c48a4a')
    c.ellipse(60, 60, 50, 50, col, gloss=0.6)
    return trim(c.image())


def yoyo(spin=0.0):
    c = Canvas(300, 300)
    c.ellipse(150, 150, 135, 135, '#e8232c', gloss=0.6)
    c.ellipse(150, 150, 100, 100, '#ff6f7a', gloss=0.3)
    for k in range(4):
        a = spin + k * math.pi / 2
        c.ellipse(150 + 60 * math.cos(a), 150 + 60 * math.sin(a), 18, 18, '#ffd21f', gloss=0.5)
    c.ellipse(150, 150, 30, 30, '#ffffff', gloss=0.6)
    return trim(c.image())


def zebra():
    c = Canvas(700, 860)
    Wt, K = '#ffffff', '#2b2b33'
    c.tube([(520, 470), (580, 520), (590, 600)], [9, 8, 6], '#dcdce4')
    c.ellipse(592, 615, 14, 26, K)
    for x in (230, 470):
        c.tube([(x, 560), (x, 790)], 40, Wt)
        for y in (640, 700): c.tube([(x - 38, y), (x + 38, y)], 10, K, gloss=0)
        c.ellipse(x, 805, 44, 24, K)
    c.ellipse(350, 500, 220, 150, Wt)
    for k in range(6):
        x = 220 + k * 55
        c.tube([(x, 370), (x + 20, 450), (x - 5, 520)], [14, 12, 8], K, gloss=0)
    for x in (300, 400):
        c.tube([(x, 600), (x, 810)], 40, Wt)
        for y in (680, 740): c.tube([(x - 38, y), (x + 38, y)], 10, K, gloss=0)
        c.ellipse(x, 825, 44, 24, K)
    for k in range(8):
        c.ellipse(232 + k * 9, 150 + k * 34, 24, 20, K)
    c.tube([(230, 430), (190, 260)], [75, 62], Wt)
    for k in range(4):
        y = 300 + k * 35
        c.tube([(140 + k * 8, y), (235 + k * 6, y + 10)], 9, K, gloss=0)
    for s in (-1, 1):
        c.ellipse(190 + s * 62, 70, 26, 46, Wt, angle=s * 0.4); c.ellipse(190 + s * 62, 76, 12, 28, '#ffb3c8', angle=s * 0.4, gloss=0.1)
    c.ellipse(190, 160, 105, 105, Wt)
    c.ellipse(190, 230, 75, 55, '#4a4a55', gloss=0.3)
    for s in (-1, 1):
        c.eye(190 + s * 42, 150, 26)
        c.ellipse(190 + s * 26, 230, 9, 7, '#1a1a1f')
        c.ellipse(190 + s * 82, 195, 22, 13, '#ff8fa3', flat=True, opacity=0.5)
    c.arc_line(190, 250, 30, 18, 0.3, math.pi - 0.3, 6, '#1a1a1f')
    return trim(c.image())


def castle():
    c = Canvas(1100, 820)
    P, P2, R = '#ffe3f2', '#f6c6e3', '#9b5de5'
    for x in (120, 980):
        c.poly([(x - 80, 300), (x + 80, 300), (x + 80, 800), (x - 80, 800)], P2, bevel=18, gloss=0.2)
        c.poly([(x - 100, 310), (x, 120), (x + 100, 310)], R, bevel=18, gloss=0.5)
        c.ellipse(x, 470, 34, 50, '#8fd8ff', gloss=0.8)
    c.poly([(200, 380), (900, 380), (900, 800), (200, 800)], P, bevel=22, gloss=0.2)
    for k in range(8):
        x = 220 + k * 92
        c.poly([(x, 340), (x + 60, 340), (x + 60, 390), (x, 390)], P, bevel=8)
    c.poly([(430, 200), (670, 200), (670, 420), (430, 420)], P2, bevel=18, gloss=0.2)
    c.poly([(400, 215), (550, 10), (700, 215)], '#ff4f8b', bevel=22, gloss=0.5)
    c.poly([(470, 560), (630, 560), (630, 800), (470, 800)], '#7b4bff', bevel=14, gloss=0.3)
    c.ellipse(550, 560, 80, 70, '#7b4bff', gloss=0.3)
    for x in (300, 800):
        c.ellipse(x, 560, 40, 56, '#8fd8ff', gloss=0.8)
    c.ellipse(550, 300, 56, 56, '#fff3a0', gloss=0.6)
    return trim(c.image())


def raindrop():
    c = Canvas(60, 90)
    c.ellipse(30, 60, 22, 24, '#7fc8ff', gloss=0.8, opacity=0.85)
    c.poly([(10, 58), (50, 58), (30, 6)], '#7fc8ff', bevel=6, gloss=0.6, opacity=0.85)
    return trim(c.image())


def note(col='#ff4f8b'):
    c = Canvas(160, 220)
    c.tube([(110, 20), (110, 170)], 9, col)
    c.tube([(110, 20), (150, 50), (150, 85)], 8, col)
    c.ellipse(80, 175, 38, 30, col, angle=-0.4)
    return trim(c.image())


def build_all():
    S = props.build_all()
    S['env0'] = envelope(0.0); S['env1'] = envelope(1.0)
    S['grapes'] = grapes(); S['house'] = house(); S['icecream'] = ice_cream(); S['juice'] = juice()
    S['kite'] = kite(); S['moon'] = moon(); S['nest'] = nest(); S['bird'] = bird(); S['bird2'] = bird('#5fb3ff')
    S['orange'] = orange_fruit(); S['parrot'] = parrot(); S['crown'] = crown(); S['queen'] = queen()
    S['tiger'] = tiger(); S['umbrella'] = umbrella(); S['van'] = van(); S['watermelon'] = watermelon()
    S['slice'] = melon_slice(); S['xylophone'] = xylophone(); S['mallet'] = mallet()
    S['yoyo'] = [yoyo(k * math.pi / 8) for k in range(4)]
    S['zebra'] = zebra(); S['castle'] = castle(); S['raindrop'] = raindrop()
    S['notes'] = [note(c) for c in ('#ff4f8b', '#2f9bff', '#ffd21f', '#3ccf4e')]
    S['ball_red'] = props.ball('#e8232c', '#ffd21f'); S['ball_y'] = props.ball('#ffd21f', '#2f9bff')
    S['tree_orange'] = props.tree(5, '#3fae3a'); S['tree_pink'] = props.tree(7, '#ff9ad5')
    S['flower_y'] = props.flower('#ffd21f', '#ff9f1c')
    S['balloon_blue'] = props.balloon('#2f7de1'); S['balloon_green'] = props.balloon('#36b23a')
    S['star_c'] = [props.star(c, 60) for c in ('#ff4f8b', '#ffd21f', '#4fc3ff', '#7be25b', '#b56cff')]
    return S


if __name__ == '__main__':
    import sys
    from PIL import Image
    S = build_all()
    keys = ['env0', 'env1', 'grapes', 'house', 'icecream', 'juice', 'kite', 'moon', 'nest', 'bird', 'orange',
            'parrot', 'queen', 'tiger', 'umbrella', 'van', 'watermelon', 'slice', 'xylophone', 'zebra', 'castle', 'sun']
    sheet = Image.new('RGBA', (1920, 1080), (210, 235, 255, 255))
    for i, k in enumerate(keys):
        im = S[k]; s = 220 / max(im.width, im.height); im = im.resize((int(im.width * s), int(im.height * s)))
        x, y = (i % 8) * 240 + 10, (i // 8) * 340 + 40
        sheet.alpha_composite(im, (x, y))
    sheet.save(sys.argv[1])
