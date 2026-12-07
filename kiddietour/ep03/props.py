"""Clay-style sprites: Gigi the giraffe and every prop used in Episode 2."""
import math
import numpy as np
from clay import Canvas, trim

BROWN = '#a8611f'


def gigi():
    c = Canvas(640, 1120)
    Y, SP = '#f7cf3f', '#b5651d'
    # tail
    c.tube([(430, 690), (470, 740), (488, 800)], [7, 6, 5], '#e8bb2e')
    c.ellipse(492, 815, 16, 24, SP)
    # back legs
    for x in (232, 368):
        c.tube([(x, 760), (x, 940)], 36, '#e9bd34')
        c.ellipse(x, 955, 40, 24, '#7a4318')
    # body
    c.ellipse(300, 700, 152, 128, Y)
    for (x, y, r) in [(220, 660, 24), (300, 735, 30), (380, 665, 22), (250, 770, 18), (365, 760, 20), (300, 640, 16)]:
        c.ellipse(x, y, r, r * 0.8, SP, flat=True, opacity=0.85)
    # front legs
    for x in (258, 342):
        c.tube([(x, 800), (x - (8 if x < 300 else -8), 975)], 40, Y)
        c.ellipse(x - (8 if x < 300 else -8), 992, 45, 26, '#7a4318')
    # neck
    c.tube([(300, 640), (300, 330)], [62, 46], Y)
    for (x, y, r) in [(282, 560, 18), (318, 480, 15), (285, 410, 13), (316, 605, 13)]:
        c.ellipse(x, y, r, r * 0.85, SP, flat=True, opacity=0.85)
    # ossicones + ears
    for s in (-1, 1):
        c.tube([(300 + s * 48, 175), (300 + s * 62, 92)], 12, '#e9bd34')
        c.ellipse(300 + s * 62, 86, 21, 20, SP)
        c.ellipse(300 + s * 145, 195, 52, 24, Y, angle=s * 0.45)
        c.ellipse(300 + s * 149, 200, 34, 13, '#f7a9b8', angle=s * 0.45, gloss=0.1)
    # head
    c.ellipse(300, 250, 140, 122, Y)
    c.ellipse(300, 175, 30, 18, SP, gloss=0.1)  # tuft
    c.ellipse(300, 318, 86, 58, '#ffe9a8', gloss=0.25)
    for s in (-1, 1):
        c.eye(300 + s * 50, 232, 37, look=(0.1, 0.05))
        c.ellipse(300 + s * 95, 292, 28, 17, '#ff8fa3', flat=True, opacity=0.5)
        c.ellipse(300 + s * 20, 305, 7, 5, '#7a4318')
    c.arc_line(300, 318, 34, 22, 0.35, math.pi - 0.35, 7, '#7a3b10')
    return trim(c.image())


def apple(color='#e3262e'):
    c = Canvas(300, 320)
    c.ellipse(115, 185, 92, 105, color); c.ellipse(185, 185, 92, 105, color)
    c.ellipse(150, 190, 100, 110, color)
    c.tube([(150, 95), (160, 45)], 8, '#6b3a12')
    c.ellipse(195, 60, 40, 18, '#3fae3a', angle=-0.5)
    c.ellipse(110, 140, 22, 34, '#ffffff', flat=True, opacity=0.35, angle=0.4)
    return trim(c.image())


def balloon(color='#e3262e'):
    c = Canvas(260, 520)
    c.tube([(130, 300), (120, 360), (140, 420), (125, 500)], 2.5, '#eeeeee', gloss=0)
    c.poly([(115, 300), (145, 300), (130, 280)], color, bevel=4)
    c.ellipse(130, 160, 108, 135, color, gloss=0.6)
    c.ellipse(90, 100, 18, 34, '#ffffff', flat=True, opacity=0.4, angle=0.5)
    return trim(c.image())


def flower(color='#e3262e', center='#ffd23f', stem=True):
    c = Canvas(300, 520)
    if stem:
        c.tube([(150, 160), (145, 330), (150, 500)], 10, '#3fae3a')
        c.ellipse(105, 380, 45, 18, '#45b840', angle=0.5)
        c.ellipse(195, 330, 45, 18, '#45b840', angle=-0.5)
    for k in range(6):
        a = k * math.pi / 3
        c.ellipse(150 + 62 * math.cos(a), 150 + 62 * math.sin(a), 52, 40, color, angle=a, gloss=0.25)
    c.ellipse(150, 150, 42, 42, center, gloss=0.4)
    return trim(c.image())


def toy_car(color='#e3262e'):
    c = Canvas(520, 340)
    c.ellipse(260, 150, 120, 80, color)
    c.ellipse(205, 135, 42, 40, '#bfe8ff', gloss=0.8); c.ellipse(315, 135, 42, 40, '#bfe8ff', gloss=0.8)
    c.tube([(70, 210), (450, 210)], 62, color)
    c.ellipse(455, 200, 18, 14, '#fff3a0', gloss=0.8)
    for x in (140, 380):
        c.ellipse(x, 270, 52, 52, '#2b2b33'); c.ellipse(x, 270, 22, 22, '#d9d9e0')
    return trim(c.image())


def fish(color='#2f7de1', fin='#5fb3ff'):
    c = Canvas(420, 300)
    c.poly([(300, 150), (400, 70), (380, 150), (400, 230)], fin, bevel=8)
    c.ellipse(190, 150, 140, 95, color)
    c.ellipse(190, 70, 50, 22, fin, angle=0.2)
    c.ellipse(220, 200, 40, 18, fin, angle=-0.4)
    c.eye(110, 130, 24, look=(-0.2, 0))
    c.arc_line(80, 175, 18, 10, 0.2, math.pi - 0.2, 5, '#123b7a')
    for x in (180, 230):
        c.arc_line(x, 150, 30, 45, -1.0, 1.0, 5, '#5fb3ff')
    return trim(c.image())


def butterfly(color='#2f7de1', open_=1.0):
    c = Canvas(360, 300)
    w = max(0.15, open_)
    for s in (-1, 1):
        c.ellipse(180 + s * 85 * w, 115, 80 * w, 70, color, angle=s * 0.3, gloss=0.4)
        c.ellipse(180 + s * 60 * w, 200, 55 * w, 48, color, angle=-s * 0.4, gloss=0.4)
        c.ellipse(180 + s * 95 * w, 105, 25 * w, 22, '#ffffff', flat=True, opacity=0.55)
    c.tube([(180, 80), (180, 240)], 12, '#3a2a55')
    c.tube([(178, 85), (150, 30)], 3, '#3a2a55'); c.tube([(182, 85), (210, 30)], 3, '#3a2a55')
    return trim(c.image())


def cloud(color='#ffffff'):
    c = Canvas(560, 300)
    for (x, y, r) in [(160, 180, 90), (280, 140, 120), (400, 180, 95), (230, 205, 80), (340, 210, 80)]:
        c.ellipse(x, y, r, r * 0.85, color, gloss=0.05)
    return trim(c.image())


def ball(c1='#2f7de1', c2='#ffffff'):
    c = Canvas(300, 300)
    c.ellipse(150, 150, 120, 120, c1, gloss=0.5)
    c.ellipse(150, 150, 40, 120, c2, gloss=0.3, opacity=0.85)
    return trim(c.image())


def star(color='#ffd21f', r=130):
    c = Canvas(2 * r + 20, 2 * r + 20)
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.47
        pts.append((r + 10 + rr * math.cos(a), r + 10 + rr * math.sin(a)))
    c.poly(pts, color, bevel=r * 0.3, gloss=0.5)
    return trim(c.image())


def banana():
    c = Canvas(460, 300)
    pts = [(60 + 340 * t, 120 + 130 * math.sin(t * math.pi) - 60 * t) for t in np.linspace(0, 1, 14)]
    rad = [10 + 42 * math.sin(t * math.pi) for t in np.linspace(0, 1, 14)]
    c.tube(pts, rad, '#ffd83a', gloss=0.35)
    c.ellipse(pts[0][0], pts[0][1], 12, 12, '#6b4b1a'); c.ellipse(pts[-1][0], pts[-1][1], 10, 10, '#7a9a2a')
    return trim(c.image())


def sunflower():
    c = Canvas(340, 640)
    c.tube([(170, 200), (165, 420), (170, 630)], 12, '#3a9a35')
    c.ellipse(115, 430, 55, 22, '#45b840', angle=0.5); c.ellipse(225, 360, 55, 22, '#45b840', angle=-0.5)
    for k in range(14):
        a = k * 2 * math.pi / 14
        c.ellipse(170 + 92 * math.cos(a), 170 + 92 * math.sin(a), 48, 22, '#ffcc1a', angle=a, gloss=0.2)
    c.ellipse(170, 170, 72, 72, '#7a4a1a', gloss=0.2)
    rng = np.random.default_rng(3)
    for _ in range(40):
        a, r = rng.uniform(0, 6.28), 60 * math.sqrt(rng.uniform())
        c.ellipse(170 + r * math.cos(a), 170 + r * math.sin(a), 5, 5, '#4a2a0a', flat=True, opacity=0.6)
    return trim(c.image())


def sun_face():
    c = Canvas(420, 420)
    c.ellipse(210, 210, 150, 150, '#ffd21f', gloss=0.3)
    for s in (-1, 1):
        c.eye(210 + s * 50, 185, 22)
        c.ellipse(210 + s * 95, 245, 26, 16, '#ff8a3d', flat=True, opacity=0.5)
    c.arc_line(210, 235, 50, 35, 0.3, math.pi - 0.3, 9, '#b3560a')
    return trim(c.image())


def tree(seed=0, canopy='#3fae3a'):
    rng = np.random.default_rng(seed)
    c = Canvas(560, 820)
    c.tube([(280, 820), (275, 560), (285, 420)], [55, 42, 36], '#8a5a2b', gloss=0.1)
    for _ in range(9):
        x, y = 280 + rng.uniform(-160, 160), 300 + rng.uniform(-160, 120)
        r = rng.uniform(95, 140)
        c.ellipse(x, y, r, r * 0.92, canopy, gloss=0.12)
    return trim(c.image())


def leaf(color='#45b840'):
    c = Canvas(240, 160)
    c.ellipse(120, 80, 100, 52, color, gloss=0.3)
    c.tube([(25, 80), (210, 80)], 3, '#2a7a25', gloss=0)
    return trim(c.image())


def frog():
    c = Canvas(420, 360)
    G = '#4cc14a'
    for s in (-1, 1):
        c.ellipse(210 + s * 125, 300, 70, 32, G)
    c.ellipse(210, 230, 150, 110, G)
    c.ellipse(210, 270, 95, 55, '#c8f08a', gloss=0.1)
    for s in (-1, 1):
        c.ellipse(210 + s * 65, 115, 52, 52, G)
        c.eye(210 + s * 65, 112, 32, look=(0, 0.1))
        c.ellipse(210 + s * 55, 330, 30, 18, G)
    c.arc_line(210, 200, 70, 30, 0.25, math.pi - 0.25, 7, '#1f6b1f')
    for s in (-1, 1):
        c.ellipse(210 + s * 100, 210, 22, 13, '#ff8fa3', flat=True, opacity=0.45)
    return trim(c.image())


def bubble():
    c = Canvas(120, 120)
    c.ellipse(60, 60, 54, 54, '#bfe8ff', gloss=0.9, opacity=0.35)
    c.ellipse(42, 40, 12, 9, '#ffffff', flat=True, opacity=0.8, angle=0.6)
    return trim(c.image())


def sparkle(color='#ffffff', r=40):
    c = Canvas(2 * r + 4, 2 * r + 4)
    pts = []
    for k in range(8):
        a = -math.pi / 2 + k * math.pi / 4
        rr = r if k % 2 == 0 else r * 0.22
        pts.append((r + 2 + rr * math.cos(a), r + 2 + rr * math.sin(a)))
    c.poly(pts, color, flat=True)
    return trim(c.image())


def heart(color='#ff4f8b'):
    c = Canvas(220, 200)
    c.ellipse(75, 75, 55, 55, color); c.ellipse(145, 75, 55, 55, color)
    c.poly([(26, 100), (194, 100), (110, 190)], color, bevel=20)
    return trim(c.image())


def build_all():
    S = {}
    S['gigi'] = gigi()
    S['apple'] = apple(); S['balloon_red'] = balloon('#e3262e'); S['flower_red'] = flower('#e3262e')
    S['car'] = toy_car()
    S['fish'] = fish(); S['fish2'] = fish('#1f5fc4', '#7ac4ff')
    S['bfly_blue'] = [butterfly('#2f7de1', o) for o in (1.0, 0.7, 0.4, 0.2)]
    S['bfly_pink'] = [butterfly('#ff6fae', o) for o in (1.0, 0.7, 0.4, 0.2)]
    S['cloud'] = cloud('#ffffff'); S['cloud_blue'] = cloud('#8fc8ff'); S['ball_blue'] = ball()
    S['star_y'] = star('#ffd21f'); S['banana'] = banana(); S['balloon_yellow'] = balloon('#ffd21f')
    S['sunflower'] = sunflower(); S['sun'] = sun_face()
    S['trees'] = [tree(i, c) for i, c in enumerate(['#3fae3a', '#2f9a3a', '#56c246'])]
    S['leaf'] = leaf(); S['leaf2'] = leaf('#7ad04a'); S['frog'] = frog()
    S['bubble'] = bubble(); S['sparkle'] = sparkle(); S['heart'] = heart()
    S['flowers_mix'] = [flower(c, stem=True) for c in ('#ff6fae', '#b56cff', '#ff9a3d', '#5fb3ff')]
    S['star_c'] = [star(c, 60) for c in ('#ff4f8b', '#ffd21f', '#4fc3ff', '#7be25b', '#b56cff')]
    S['leaf_g'] = leaf('#3fae3a')
    return S
