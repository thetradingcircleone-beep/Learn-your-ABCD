"""Soft 3D "clay" sprite painter: shaded ellipses, capsules, tubes and bevelled
polygons rendered with numpy so props and Gigi share one lit, toy-like look."""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt

LIGHT = np.array([-0.45, -0.65, 0.62]); LIGHT /= np.linalg.norm(LIGHT)
HALF = LIGHT + np.array([0, 0, 1.0]); HALF /= np.linalg.norm(HALF)


def hexc(c):
    if isinstance(c, str):
        c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(c[:3])


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.rgb = np.zeros((h, w, 3), np.float32)
        self.a = np.zeros((h, w), np.float32)

    # -- compositing -------------------------------------------------------
    def _over(self, x0, y0, col, alpha):
        h, w = alpha.shape
        sl = (slice(y0, y0 + h), slice(x0, x0 + w))
        A = self.a[sl]; C = self.rgb[sl]
        out_a = alpha + A * (1 - alpha)
        num = col * alpha[..., None] + C * (A * (1 - alpha))[..., None]
        C[:] = np.where(out_a[..., None] > 1e-6, num / np.maximum(out_a, 1e-6)[..., None], 0)
        A[:] = out_a

    def _bbox(self, x0, y0, x1, y1):
        x0 = max(0, int(math.floor(x0)) - 2); y0 = max(0, int(math.floor(y0)) - 2)
        x1 = min(self.w, int(math.ceil(x1)) + 2); y1 = min(self.h, int(math.ceil(y1)) + 2)
        if x1 <= x0 or y1 <= y0:
            return None
        ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        return x0, y0, xs + 0.5, ys + 0.5

    @staticmethod
    def _shade(color, nx, ny, nz, gloss=0.35, amb=0.62):
        col = np.array(hexc(color), np.float32) / 255
        lam = np.clip(nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2], 0, 1)
        spec = np.clip(nx * HALF[0] + ny * HALF[1] + nz * HALF[2], 0, 1) ** 28 * gloss
        rim = (1 - nz) ** 3 * 0.12
        shade = amb + 0.48 * lam
        return np.clip(col[None, None] * shade[..., None] + spec[..., None] + rim[..., None] * col, 0, 1)

    # -- primitives --------------------------------------------------------
    def ellipse(self, cx, cy, rx, ry, color, angle=0.0, gloss=0.35, flat=False, opacity=1.0):
        R = max(rx, ry)
        b = self._bbox(cx - R, cy - R, cx + R, cy + R)
        if b is None:
            return
        x0, y0, xs, ys = b
        ca, sa = math.cos(angle), math.sin(angle)
        dx, dy = xs - cx, ys - cy
        u = (dx * ca + dy * sa) / rx; v = (-dx * sa + dy * ca) / ry
        r = np.sqrt(u * u + v * v)
        alpha = np.clip((1 - r) * min(rx, ry) + 0.5, 0, 1) * opacity
        if flat:
            col = np.broadcast_to(np.array(hexc(color), np.float32) / 255, alpha.shape + (3,))
        else:
            z = np.sqrt(np.clip(1 - r * r, 0, 1))
            nxl, nyl = u, v
            nx = nxl * ca - nyl * sa; ny = nxl * sa + nyl * ca
            col = self._shade(color, nx, ny, z, gloss)
        self._over(x0, y0, col, alpha)

    def tube(self, pts, radius, color, gloss=0.3, opacity=1.0):
        """Shaded tube along a polyline; radius may be scalar or per-point list."""
        pts = np.asarray(pts, np.float32)
        rad = np.broadcast_to(np.asarray(radius, np.float32), (len(pts),))
        R = rad.max()
        b = self._bbox(pts[:, 0].min() - R, pts[:, 1].min() - R, pts[:, 0].max() + R, pts[:, 1].max() + R)
        if b is None:
            return
        x0, y0, xs, ys = b
        best = np.full(xs.shape, 1e9, np.float32); bx = np.zeros_like(xs); by = np.zeros_like(xs); br = np.ones_like(xs)
        for i in range(len(pts) - 1):
            p, q = pts[i], pts[i + 1]
            d = q - p; L2 = float(d @ d) or 1e-6
            t = np.clip(((xs - p[0]) * d[0] + (ys - p[1]) * d[1]) / L2, 0, 1)
            px, py = p[0] + t * d[0], p[1] + t * d[1]
            rr = rad[i] + (rad[i + 1] - rad[i]) * t
            dist = np.sqrt((xs - px) ** 2 + (ys - py) ** 2) / rr
            m = dist < best
            best = np.where(m, dist, best); bx = np.where(m, px, bx); by = np.where(m, py, by); br = np.where(m, rr, br)
        alpha = np.clip((1 - best) * br + 0.5, 0, 1) * opacity
        nx = (xs - bx) / br; ny = (ys - by) / br
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
        self._over(x0, y0, self._shade(color, nx, ny, nz, gloss), alpha)

    def poly(self, pts, color, bevel=10, gloss=0.25, opacity=1.0, flat=False):
        pts = np.asarray(pts, np.float32)
        b = self._bbox(pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max())
        if b is None:
            return
        x0, y0, xs, ys = b
        h, w = xs.shape; S = 3
        m = Image.new('L', (w * S, h * S), 0)
        ImageDraw.Draw(m).polygon([((x - x0) * S, (y - y0) * S) for x, y in pts], fill=255)
        hi = np.asarray(m, np.float32) / 255
        alpha = hi.reshape(h, S, w, S).mean(axis=(1, 3)) * opacity
        if flat:
            col = np.broadcast_to(np.array(hexc(color), np.float32) / 255, alpha.shape + (3,))
        else:
            dist = distance_transform_edt(alpha > 0.5)
            hgt = np.clip(dist / bevel, 0, 1)
            gy, gx = np.gradient(np.sqrt(1 - (1 - hgt) ** 2))
            n = np.sqrt(gx * gx + gy * gy + 0.04)
            col = self._shade(color, -gx / n * 0.9, -gy / n * 0.9, 0.2 / n + 0.0, gloss)
        self._over(x0, y0, col, alpha)

    def arc_line(self, cx, cy, rx, ry, a0, a1, width, color, n=24):
        pts = [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(a0, a1, n)]
        self.tube(pts, width / 2, color, gloss=0.1)

    def eye(self, cx, cy, r, look=(0.15, 0.05)):
        self.ellipse(cx, cy, r, r * 1.12, '#ffffff', gloss=0.2)
        self.ellipse(cx + look[0] * r, cy + look[1] * r, r * 0.72, r * 0.8, '#5a3418', gloss=0.4)
        self.ellipse(cx + look[0] * r, cy + look[1] * r, r * 0.45, r * 0.5, '#1a0d05', gloss=0.6)
        self.ellipse(cx - r * 0.18, cy - r * 0.32, r * 0.24, r * 0.24, '#ffffff', flat=True)
        self.ellipse(cx + r * 0.32, cy + r * 0.25, r * 0.1, r * 0.1, '#ffffff', flat=True)

    def image(self):
        a = np.clip(self.a, 0, 1)
        arr = np.dstack([np.clip(self.rgb, 0, 1) * 255, a * 255]).astype(np.uint8)
        return Image.fromarray(arr, 'RGBA')


def trim(im):
    bb = im.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox()
    return im.crop(bb) if bb else im
