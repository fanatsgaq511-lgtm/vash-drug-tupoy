"""Ядро: векторные фигуры (полигоны), аффинные матрицы костей, текст в контурах.

Один и тот же список элементов кадра используется быстрым рендером (Skia)
и экспортом в Blender (меши + арматуры), поэтому сцены совпадают.
"""
import math
import os
from functools import lru_cache

import skia

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_PATH = os.path.join(ROOT, "assets", "fonts", "Montserrat-ExtraBold.ttf")
W, H, FPS = 1080, 1920, 24
INK = "#2a1a1f"


class Shape:
    """Неизменяемая фигура: набор контуров в локальных координатах кости."""

    __slots__ = ("contours", "fill", "stroke", "width", "closed", "alpha", "key", "_path")
    _cache: dict = {}

    def __new__(cls, contours, fill=None, stroke=INK, width=5.0, closed=True, alpha=1.0):
        c = tuple(tuple((round(x, 1), round(y, 1)) for x, y in k) for k in contours)
        key = (c, fill, stroke, width, closed, alpha)
        hit = cls._cache.get(key)
        if hit is None:
            hit = object.__new__(cls)
            hit.contours, hit.fill, hit.stroke = c, fill, stroke
            hit.width, hit.closed, hit.alpha = width, closed, alpha
            hit.key, hit._path = len(cls._cache), None
            cls._cache[key] = hit
        return hit

    def path(self):
        if self._path is None:
            p = skia.Path()
            p.setFillType(skia.PathFillType.kEvenOdd)
            for k in self.contours:
                p.addPoly([skia.Point(x, y) for x, y in k], self.closed)
            self._path = p
        return self._path


# ---------- генераторы контуров ----------
def ell_pts(cx, cy, rx, ry, n=36, a0=0.0, a1=360.0):
    full = abs(a1 - a0) >= 360
    steps = n if full else n + 1
    out = []
    for i in range(steps):
        a = math.radians(a0 + (a1 - a0) * i / n)
        out.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return out


def ell(cx, cy, rx, ry, fill, stroke=INK, width=5.0, alpha=1.0):
    return Shape([ell_pts(cx, cy, rx, ry)], fill, stroke, width, True, alpha)


def rrect_pts(x, y, w, h, r):
    r = max(0.1, min(r, w / 2, h / 2))
    out = []
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0),
                      (x + r, y + h - r, 90), (x + r, y + r, 180)):
        out += ell_pts(cx, cy, r, r, 6, a, a + 90)
    return out


def rect(x, y, w, h, fill, r=4, stroke=INK, width=5.0, alpha=1.0):
    return Shape([rrect_pts(x, y, w, h, r)], fill, stroke, width, True, alpha)


def poly(pts, fill, stroke=INK, width=5.0, alpha=1.0):
    return Shape([pts], fill, stroke, width, True, alpha)


def line(pts, color=INK, width=6.0, alpha=1.0):
    return Shape([pts], None, color, width, False, alpha)


def bez_pts(segs, n=10):
    """segs: [p0, (c1, c2, p), (c1, c2, p), ...] -> ломаная."""
    out = [segs[0]]
    p0 = segs[0]
    for c1, c2, p3 in segs[1:]:
        for i in range(1, n + 1):
            t = i / n
            u = 1 - t
            out.append(tuple(u**3 * p0[k] + 3*u*u*t * c1[k] + 3*u*t*t * c2[k] + t**3 * p3[k] for k in (0, 1)))
        p0 = p3
    return out


def smooth(pts, fill, stroke=INK, width=5.0, n=6, alpha=1.0):
    """Гладкий замкнутый контур (Catmull-Rom) через опорные точки."""
    out = []
    m = len(pts)
    for i in range(m):
        p0, p1, p2, p3 = pts[i-1], pts[i], pts[(i+1) % m], pts[(i+2) % m]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2*p1[k] + (-p0[k]+p2[k])*t + (2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t
                                    + (-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t**3) for k in (0, 1)))
    return Shape([out], fill, stroke, width, True, alpha)


def capsule(length, r0, r1, fill, stroke=INK, width=5.0):
    """Сегмент конечности вдоль оси +X кости."""
    pts = ell_pts(length, 0, r1, r1, 10, -90, 90) + ell_pts(0, 0, r0, r0, 10, 90, 270)
    return Shape([pts], fill, stroke, width)


@lru_cache(maxsize=None)
def _typeface():
    return skia.Typeface.MakeFromFile(FONT_PATH)


@lru_cache(maxsize=None)
def text(s, size, color, cx=0.0, cy=0.0, stroke=None, width=0.0, maxw=None):
    """Текст как контуры (одинаково выглядит в Skia и Blender). cx,cy — центр."""
    font = skia.Font(_typeface(), size)
    glyphs = font.textToGlyphs(s)
    widths = font.getWidths(glyphs)
    total = sum(widths)
    k = min(1.0, maxw / total) if maxw and total else 1.0
    x = -total / 2
    contours = []
    for g, adv in zip(glyphs, widths):
        p = font.getPath(g)
        if p is not None:
            contours += [[(cx + (x + px) * k, cy + (py + size * 0.36) * k) for px, py in c] for c in _flatten(p)]
        x += adv
    return Shape(contours, color, stroke, width)


def _flatten(path):
    out, cur = [], []
    it = skia.Path.Iter(path, False)
    while True:
        verb, pts = it.next()
        v = verb.name
        if v == "kDone_Verb":
            break
        p = [(q.x(), q.y()) for q in pts]
        if v == "kMove_Verb":
            if len(cur) > 2:
                out.append(cur)
            cur = [p[0]]
        elif v == "kLine_Verb":
            cur.append(p[1])
        elif v in ("kQuad_Verb", "kConic_Verb"):
            for i in range(1, 6):
                t = i / 5
                u = 1 - t
                cur.append(tuple(u*u*p[0][k] + 2*u*t*p[1][k] + t*t*p[2][k] for k in (0, 1)))
        elif v == "kCubic_Verb":
            cur += bez_pts([p[0], (p[1], p[2], p[3])], 6)[1:]
    if len(cur) > 2:
        out.append(cur)
    return out


# ---------- матрицы (a, b, c, d, tx, ty): x' = a*x + c*y + tx ----------
IDENT = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def xf(x=0.0, y=0.0, rot=0.0, sx=1.0, sy=None):
    sy = sx if sy is None else sy
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return (c * sx, s * sx, -s * sy, c * sy, x, y)


def mul(p, q):
    a, b, c, d, e, f = p
    g, h, i, j, k, l = q
    return (a*g + c*h, b*g + d*h, a*i + c*j, b*i + d*j, a*k + c*l + e, b*k + d*l + f)


def apply(m, x, y):
    return (m[0]*x + m[2]*y + m[4], m[1]*x + m[3]*y + m[5])


class Frame:
    """Упорядоченный список элементов: (uid, фигура, кость, матрица кости)."""

    def __init__(self):
        self.items = []
        self.bones = {}  # имя -> (матрица, родитель)
        self._n = {}

    def bone(self, name, m, parent=None):
        self.bones[name] = (m, parent)
        return name

    def add(self, bone, *shapes):
        m = self.bones[bone][0]
        for sh in shapes:
            if sh is None:
                continue
            i = self._n.get(bone, 0)
            self._n[bone] = i + 1
            self.items.append((f"{bone}#{i}", sh, bone, m))

    def extend(self, other):
        self.items += other.items
        self.bones.update(other.bones)
