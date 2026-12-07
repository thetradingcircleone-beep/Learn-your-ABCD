"""Blink and mouth-shape variants of the supplied Elly art (the design itself is
untouched: only eyelids and an opening mouth are painted over the original)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

EYES = [(227, 347, 27, 30), (387, 316, 26, 29)]   # cx, cy, rx, ry in elly.png pixels
MOUTH = [(238, 421, -0.35), (398, 392, 0.45)]      # smile corners either side of the trunk


def _skin(im, cx, cy, rx, ry):
    a = np.asarray(im.convert('RGB'), np.float32)
    pts = [a[int(cy + 1.45 * ry * np.sin(t)), int(cx + 1.45 * rx * np.cos(t))] for t in np.linspace(-2.6, -0.5, 9)]
    return tuple(int(v) for v in np.median(pts, 0))


_LIDS = {}


def _lid_skin(base):
    """Eye-free skin: the eyes are inpainted away so a lid can be cut from it."""
    if id(base) not in _LIDS:
        import cv2
        rgb = np.asarray(base.convert('RGB')).copy()
        m = np.zeros(rgb.shape[:2], np.uint8)
        for (cx, cy, rx, ry) in EYES:
            cv2.ellipse(m, (cx, cy), (rx + 7, ry + 7), 0, 0, 360, 255, -1)
        sk = cv2.inpaint(rgb, m, 9, cv2.INPAINT_TELEA)
        sk = cv2.GaussianBlur(sk, (0, 0), 2.5)
        _LIDS[id(base)] = Image.fromarray(sk)
    return _LIDS[id(base)]


def variant(base, blink=0.0, mouth=0.0, S=4):
    """blink 0..1 (closed), mouth 0..1 (wide open)."""
    im = base.copy()
    W, H = im.size
    if blink > 0.02:
        skin = _lid_skin(base)
        mask = Image.new('L', (W * S, H * S), 0); md = ImageDraw.Draw(mask)
        lines = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); ld = ImageDraw.Draw(lines)
        for (cx, cy, rx, ry) in EYES:
            rx2, ry2 = (rx + 7) * S, (ry + 7) * S
            top = cy * S - ry2; bot = top + 2 * ry2 * blink
            e = Image.new('L', mask.size, 0)
            ImageDraw.Draw(e).ellipse((cx * S - rx2, cy * S - ry2, cx * S + rx2, cy * S + ry2), fill=255)
            cut = Image.new('L', mask.size, 0); ImageDraw.Draw(cut).rectangle((0, 0, mask.size[0], bot), fill=255)
            mask = Image.fromarray(np.maximum(np.asarray(mask), np.minimum(np.asarray(e), np.asarray(cut))))
            # lash line along the lid edge (curves down when closed = happy closed eye)
            half = rx2 * (0.55 + 0.4 * blink)
            ld.arc((cx * S - half, bot - 12 * S * blink - 4 * S, cx * S + half, bot + 6 * S), 15, 165,
                   fill=(58, 38, 46, 255), width=int(3.2 * S))
        mask = mask.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
        im.paste(skin, (0, 0), mask)
        lines = lines.resize((W, H), Image.LANCZOS)
        im.alpha_composite(lines)
    if mouth > 0.02:
        ov = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
        for (mx, my, ang) in MOUTH:
            w = 12 * S; h = (2 + 8 * mouth) * S
            m = Image.new('RGBA', (int(w * 2.4), int(h * 2.4 + 8 * S)), (0, 0, 0, 0)); md = ImageDraw.Draw(m)
            cx, cy = m.width / 2, m.height / 2
            md.ellipse((cx - w, cy - h, cx + w, cy + h), fill=(72, 22, 36, 255))
            md.ellipse((cx - w * 0.6, cy + h * 0.1, cx + w * 0.6, cy + h * 0.95), fill=(205, 95, 115, 255))
            m = m.rotate(-ang * 57.3, resample=Image.BICUBIC, expand=True)
            ov.alpha_composite(m, (int(mx * S - m.width / 2), int(my * S - m.height / 2)))
        ov = ov.resize((W, H), Image.LANCZOS)
        im.alpha_composite(ov)
    a = np.asarray(im).copy(); a[..., 3] = np.asarray(base)[..., 3]
    return Image.fromarray(a)


def build(base):
    """Dict keyed (blink_level, mouth_level): blink 0,1,2 ; mouth 0..3."""
    out = {}
    for b, bv in enumerate((0.0, 0.55, 1.0)):
        for m, mv in enumerate((0.0, 0.35, 0.7, 1.0)):
            out[(b, m)] = variant(base, bv, mv)
    return out


if __name__ == '__main__':
    import sys
    base = Image.open('assets/elly.png').convert('RGBA')
    V = build(base)
    sheet = Image.new('RGBA', (4 * 300, 2 * 330), (190, 225, 255, 255))
    for i, k in enumerate([(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (2, 0), (2, 2), (1, 3)]):
        im = V[k].crop((140, 230, 480, 560)).resize((300, 300))
        sheet.alpha_composite(im, ((i % 4) * 300, (i // 4) * 330))
    sheet.save(sys.argv[1])
