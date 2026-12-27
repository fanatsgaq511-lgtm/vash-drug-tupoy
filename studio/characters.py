"""Персонажи и их 2D-риг: скелет, IK рук/ног, кисти с пальцами, мимика."""
import math

from core import (INK, Frame, apply, bez_pts, capsule, ell, ell_pts, line, mul, poly, rect, smooth,
                  text, xf, Shape)

UPPER, FORE, THIGH, SHIN = 138.0, 128.0, 122.0, 118.0

CHARS = {
    "vitya": dict(name="Витя", role="главный герой, самопровозглашённый гений", voice="6ada82e315e648b6a30a2e2210844cbf",
                  voiceName="Дерзкий Парень", color="#FFD23F", skin="#F6C193", skin2="#E59C74", hair="#E8702A",
                  shirt="#FFD23F", shirt2="#F2A71B", pants="#2F6DB5", shoe="#E23B3B", head="round", w=1.0, leg=1.0),
    "lyoha": dict(name="Лёха", role="лучший друг, голос здравого смысла", voice="c962ed46edfd419abc530d1e33a7435f",
                  voiceName="Молодой Русский Рассказчик", color="#3BB7A5", skin="#EBB58B", skin2="#CF8E66",
                  hair="#3A2A2E", shirt="#2E9C8F", shirt2="#22786E", pants="#565B6E", shoe="#F4F1EA",
                  head="long", w=0.9, leg=1.22),
    "masha": dict(name="Маша", role="девушка, на которую Витя производит впечатление", voice="d567e990d9ad433892ed15ecfd70ce54",
                  voiceName="Молодой Женский Голос", color="#FF6F7D", skin="#F9CBA6", skin2="#E9A283",
                  hair="#8A3F2B", shirt="#FF6F7D", shirt2="#D94B63", pants="#3F4C86", shoe="#FFFFFF",
                  head="oval", w=0.84, leg=1.08),
    "zina": dict(name="Тётя Зина", role="соседка, слышит всё через стену", voice="2a1036d645634680b3cc69aeeb60375b",
                 voiceName="Спокойный женский голос", color="#B583D9", skin="#F1BC9A", skin2="#D69478",
                 hair="#9B6FC0", shirt="#5FA66B", shirt2="#3F7F4F", pants="#5FA66B", shoe="#E99BB5",
                 head="wide", w=1.18, leg=0.82),
    "gena": dict(name="Гена", role="официант, видевший всё", voice="563736b1eb904cb29572f5eb5d9c46d2",
                 voiceName="Анатолий", color="#C9C3B6", skin="#E5AC84", skin2="#C4835F", hair="#55423A",
                 shirt="#F4F1EA", shirt2="#2B2B36", pants="#2B2B36", shoe="#1D1D25", head="long", w=1.02, leg=1.1),
}

HEADS = {"round": (148, 148), "long": (122, 162), "oval": (128, 150), "wide": (158, 138)}

# брови: (высота, наклон), веко 0..2, рот
EXPR = {
    "neutral": (0, 0, 0, "smile_s"), "happy": (-10, -6, 0, "grin"), "smug": (-4, 10, 1, "smirk"),
    "proud": (-12, -8, 2, "grin"), "surprised": (-28, 0, 0, "o"), "confused": (-12, 14, 0, "wavy"),
    "angry": (14, 20, 0, "frown"), "sad": (-6, -20, 1, "frown"), "embarrassed": (-10, -16, 0, "wavy"),
    "sarcastic": (6, 6, 1, "smirk"), "scared": (-26, -18, 0, "yell"), "think": (-8, 10, 0, "smirk"),
    "flat": (6, 0, 1, "flat"), "excited": (-20, -6, 0, "grin"),
}


def mouth_shapes(kind):
    dark, tongue, white = "#5b1c25", "#e86a6f", "#ffffff"
    if kind == "A":
        return [ell(0, 8, 30, 30, dark), ell(0, 25, 17, 10, tongue, None, 0), rect(-21, -18, 42, 11, white, 4, None, 0)]
    if kind == "E":
        return [smooth([(-40, -6), (0, -12), (40, -6), (26, 22), (0, 28), (-26, 22)], dark),
                rect(-28, -8, 56, 11, white, 4, None, 0)]
    if kind == "O":
        return [ell(0, 6, 17, 23, dark), ell(0, 19, 9, 6, tongue, None, 0)]
    if kind == "M":
        return [line([(-24, 4), (0, 8), (24, 4)], width=7)]
    if kind == "I":
        return [smooth([(-32, -2), (0, -6), (32, -2), (16, 13), (0, 15), (-16, 13)], dark),
                rect(-20, -3, 40, 7, white, 3, None, 0)]
    if kind == "smile_s":
        return [line(bez_pts([(-32, -2), ((-12, 18), (12, 18), (32, -2))]), width=7)]
    if kind == "grin":  # с фирменной щербинкой между зубами
        return [smooth([(-52, -10), (0, -2), (52, -10), (34, 26), (0, 38), (-34, 26)], dark),
                poly([(-42, -6), (-3, -2), (-3, 13), (-38, 9)], white, None, 0),
                poly([(3, -2), (42, -6), (38, 9), (3, 13)], white, None, 0),
                ell(0, 27, 20, 8, tongue, None, 0)]
    if kind == "smirk":
        return [line(bez_pts([(-28, 6), ((-4, 12), (20, 8), (36, -12))]), width=7)]
    if kind == "frown":
        return [line(bez_pts([(-30, 14), ((-12, -8), (12, -8), (30, 14))]), width=7)]
    if kind == "o":
        return [ell(0, 10, 20, 27, dark)]
    if kind == "wavy":
        return [line([(-34, 8), (-18, -2), (0, 8), (18, -2), (34, 8)], width=7)]
    if kind == "yell":
        return [smooth([(-34, -8), (0, -18), (34, -8), (28, 34), (0, 48), (-28, 34)], dark),
                rect(-24, -13, 48, 11, white, 4, None, 0), ell(0, 34, 18, 9, tongue, None, 0)]
    return [line([(-28, 4), (28, 4)], width=7)]


def _hair_back(c, f, h, cy, rx, ry):
    col = CHARS[c]["hair"]
    if c == "masha":
        f.add(h, smooth([(-rx-14, cy-50), (-40, cy-ry-24), (60, cy-ry-18), (rx+16, cy-40), (rx+10, cy+80),
                         (rx-20, cy+140), (-rx+20, cy+140), (-rx-12, cy+80)], col))
        f.add(h, smooth([(rx-30, cy-ry+20), (rx+60, cy-ry+10), (rx+92, cy), (rx+70, cy+105), (rx+92, cy+150),
                         (rx+34, cy+128), (rx+28, cy+10)], col))
        f.add(h, rect(rx-12, cy-ry+28, 36, 26, "#ffd23f", 10))
    if c == "zina":
        f.add(h, ell(0, cy-40, rx+20, ry-10, col))


def _hair_front(c, f, h, cy, rx, ry, turn, back=False):
    col = CHARS[c]["hair"]
    if c == "vitya":  # кепка козырьком назад + рыжий вихор из прорези
        cap, cap2 = "#E23B3B", "#B5262E"
        if back:
            f.add(h, ell(0, cy+10, rx+2, ry-10, col, None, 0))
        for side in (-1, 1):
            f.add(h, poly([(side*(rx-4), cy-52), (side*(rx+22), cy-18), (side*(rx-2), cy-14),
                           (side*(rx+10), cy+12), (side*(rx-16), cy-4)], col))
        dome = ell_pts(0, cy-62, rx+8, ry-44, 24, 180, 360) + [(rx+8, cy-58), (0, cy-74), (-rx-8, cy-58)]
        f.add(h, Shape([dome], cap, INK, 6))
        if back:
            f.add(h, rect(-95, cy-80, 190, 40, cap2, 18))
            f.add(h, text("ГЕНИЙ", 34, "#ffffff", 0, cy-130))
        else:
            ox = turn * 30
            f.add(h, Shape([ell_pts(ox, cy-72, 46, 36, 14, 180, 360)], CHARS[c]["skin"], INK, 5))
            f.add(h, smooth([(ox-34, cy-76), (ox-28, cy-126), (ox-4, cy-102), (ox+14, cy-150), (ox+22, cy-104),
                             (ox+46, cy-118), (ox+30, cy-78), (ox, cy-84)], col, INK, 5, 3))
            f.add(h, rect(ox-52, cy-78, 104, 14, cap2, 7))
        f.add(h, ell(0, cy-ry-4, 16, 11, cap2))
    elif c == "lyoha":
        if back:
            f.add(h, ell(0, cy-8, rx+8, ry+4, col))
        else:
            f.add(h, smooth([(-rx-6, cy-10), (-rx-10, cy-110), (-70, cy-ry-24), (30, cy-ry-44), (rx+22, cy-ry+2),
                             (rx+8, cy-70), (rx-6, cy-20), (rx-28, cy-92), (30, cy-104), (-30, cy-86),
                             (-rx+24, cy-78)], col))
    elif c == "masha":
        if back:
            f.add(h, ell(0, cy, rx+8, ry+6, col))
        else:
            f.add(h, smooth([(-rx-6, cy+10), (-rx-4, cy-90), (-60, cy-ry-18), (50, cy-ry-20), (rx+8, cy-80),
                             (rx+4, cy), (rx-26, cy-60), (20, cy-90), (-10, cy-72), (-60, cy-86),
                             (-rx+18, cy-40)], col))
    elif c == "zina":
        if back:
            f.add(h, ell(0, cy-4, rx+6, ry, col))
        for i, (px, py) in enumerate(((-110, -108), (-44, -142), (40, -144), (108, -110))):
            if not back:
                f.add(h, ell(px, cy+py, 46, 40, col))
            f.add(h, rect(px-34, cy+py-19, 68, 34, "#FF8FB1", 15),
                  line([(px-20, cy+py-13), (px-20, cy+py+9)], width=4), line([(px+20, cy+py-13), (px+20, cy+py+9)], width=4))
    elif c == "gena":
        if back:
            f.add(h, ell(0, cy, rx+4, ry-8, col))
        else:
            for side in (-1, 1):
                f.add(h, smooth([(side*(rx-26), cy-ry+32), (side*(rx+14), cy-70), (side*(rx+8), cy+6),
                                 (side*(rx-16), cy-46)], col))
            f.add(h, line(bez_pts([(-40, cy-ry+4), ((-10, cy-ry-30), (30, cy-ry-24), (50, cy-ry+14))]), col, 10))


def draw_head(f, c, name, st, m_torso, neck_y, t, mouth):
    spec = CHARS[c]
    rx, ry = HEADS[spec["head"]]
    cy = -ry - 4
    turn = st.get("turn", 0.0)
    back = st.get("view") == "back"
    skin, skin2 = spec["skin"], spec["skin2"]
    tilt = st.get("tilt", 0.0)
    h = f.bone(f"{name}/head", mul(m_torso, xf(0, neck_y, tilt)), f"{name}/torso")
    m = f.bones[h][0]
    _hair_back(c, f, h, cy, rx, ry)
    for side in (-1, 1):
        k = 1.0 - max(0.0, side * turn) * 0.8
        er = 34 if c == "vitya" else 25
        f.add(h, ell(side*(rx-4) - turn*14, cy+14, er*k, (er+6)*k, skin))
        f.add(h, line(bez_pts([(side*(rx+2), cy-2), ((side*(rx+22), cy+6), (side*(rx+14), cy+26), (side*(rx+2), cy+28))]), skin2, 5))
    if spec["head"] == "long":
        head = smooth([(-rx, cy-40), (-rx+24, cy-ry+24), (0, cy-ry), (rx-24, cy-ry+24), (rx, cy-40),
                       (rx-6, cy+90), (44, cy+ry), (-44, cy+ry), (-rx+6, cy+90)], skin, INK, 6)
    elif spec["head"] == "oval":
        head = smooth([(-rx, cy-30), (-rx+34, cy-ry+24), (0, cy-ry), (rx-34, cy-ry+24), (rx, cy-30),
                       (rx-22, cy+84), (0, cy+ry), (-rx+22, cy+84)], skin, INK, 6)
    else:
        head = ell(0, cy, rx, ry, skin, INK, 6)
    f.add(h, head)
    if back:
        _hair_front(c, f, h, cy, rx, ry, turn, True)
        return m, cy
    if c == "masha" or st.get("blush"):
        for side in (-1, 1):
            f.add(h, ell(side*88 + turn*36, cy+42, 24, 15, "#ff5d6c", None, 0, 0.62 if st.get("blush") else 0.32))
    if c == "vitya":
        for side in (-1, 1):
            for dx, dy in ((-10, 0), (6, -8), (10, 8)):
                f.add(h, ell(side*92+dx + turn*36, cy+38+dy, 4, 4, "#c9713f", None, 0))

    by, ba, lid, emouth = EXPR.get(st.get("expr", "neutral"), EXPR["neutral"])
    # моргание: детерминированное, у каждого персонажа своя фаза
    phase = (t + {"vitya": 0.4, "lyoha": 1.7, "masha": 0.9, "zina": 2.3, "gena": 1.2}[c]) % 2.9
    if phase < 0.13:
        lid = 2
    elif phase < 0.17:
        lid = max(lid, 1)
    ew, eh = {"vitya": (43, 50), "lyoha": (31, 34), "masha": (36, 45), "zina": (30, 30), "gena": (27, 27)}[c]
    spread = {"vitya": 55, "lyoha": 50, "masha": 52, "zina": 58, "gena": 46}[c]
    gx, gy = st.get("gaze", (0.0, 0.0))
    ey = cy - 20
    for side, tag in ((-1, "l"), (1, "r")):
        ex = side*spread + turn*46
        w = ew * (1.0 - max(0.0, side*turn)*0.18)
        e = f.bone(f"{name}/eye_{tag}", mul(m, xf(ex, ey)), h)
        if lid < 2:
            f.add(e, ell(0, 0, w, eh, "#ffffff", INK, 5))
            p = f.bone(f"{name}/pupil_{tag}", mul(f.bones[e][0], xf(gx*w*0.42 + turn*5, gy*eh*0.4)), e)
            r = 17 if st.get("expr") not in ("surprised", "scared") else 11
            r = r if c != "gena" else 10
            f.add(p, ell(0, 0, r, r+2, "#3b2a22" if c != "masha" else "#2f7a4f", None, 0), ell(0, 1, r*.55, r*.6, "#14090c", None, 0),
                  ell(-r*.32, -r*.4, r*.3, r*.3, "#ffffff", None, 0))
        f2 = f.bone(f"{name}/lid_{tag}", mul(m, xf(ex, ey)), h)
        if lid == 1:
            f.add(f2, Shape([ell_pts(0, 0, w+2, eh+2, 24, 180, 360) + [(w+2, -eh*0.12), (-w-2, -eh*0.12)]], skin, INK, 5))
        elif lid == 2:
            f.add(f2, ell(0, 0, w+2, eh+2, skin, None, 0),
                  line(bez_pts([(-w, 4), ((-w*.3, eh*.45), (w*.3, eh*.45), (w, 4))]), width=7))
        if c == "masha":
            yy = -eh * (0.12 if lid == 1 else 0.7)
            if lid < 2:
                f.add(f2, line([(side*w*.7, yy), (side*(w+14), yy-12)], width=6),
                      line([(side*w*.85, yy+10), (side*(w+17), yy+4)], width=5))
        b = f.bone(f"{name}/brow_{tag}", mul(m, xf(ex, ey - eh - 17 + by, ba*(-side))), h)
        if c == "vitya":
            f.add(b, capsule_brow(48, 11, "#B4501C"))
        else:
            f.add(b, capsule_brow(36, 6 if c == "masha" else 8, "#4a3a44" if c != "zina" else "#6d4a8a"))
    if c in ("lyoha", "zina"):
        gc = "#232634" if c == "lyoha" else "#c2344f"
        g = f.bone(f"{name}/glasses", mul(m, xf(turn*46, ey)), h)
        for side in (-1, 1):
            f.add(g, Shape([ell_pts(side*spread, 0, ew+12, eh+9, 28)], None, gc, 9),
                  line([(side*(spread+ew+12), -4), (side*(rx-4) - turn*46, 2)], gc, 8))
        f.add(g, line([(-spread+ew+12, -6), (spread-ew-12, -6)], gc, 8))
    nx = turn*66
    n = f.bone(f"{name}/nose", mul(m, xf(nx, cy+24)), h)
    if c == "vitya":
        f.add(n, ell(0, 4, 30, 25, skin2, INK, 5), ell(-9, -4, 8, 6, "#ffd9bd", None, 0))
    elif c in ("lyoha", "gena"):
        f.add(n, line(bez_pts([(-4, -28), ((14, 0), (34, 16), (-8, 18))]), width=6))
    else:
        f.add(n, line(bez_pts([(-10, 8), ((-4, 18), (8, 18), (12, 6))]), width=5))
    mk = mouth or emouth
    mo = f.bone(f"{name}/mouth", mul(m, xf(turn*48, cy+78, 0, 0.9 if c in ("masha", "zina") else 1.0)), h)
    if c == "masha" and mk == "smile_s":
        f.add(mo, smooth([(-28, 0), (-10, -7), (0, -2), (10, -7), (28, 0), (0, 16)], "#d9475f"))
    else:
        f.add(mo, *mouth_shapes(mk))
    if c == "gena":
        f.add(n, smooth([(0, 26), (30, 20), (66, 34), (70, 20), (58, 50), (24, 46), (0, 36), (-24, 46), (-58, 50),
                         (-70, 20), (-66, 34), (-30, 20)], "#55423A", INK, 4, 4))
    _hair_front(c, f, h, cy, rx, ry, turn)
    return m, cy


def capsule_brow(length, r, color):
    return Shape([ell_pts(length/2, 0, r, r, 10, -90, 90) + ell_pts(-length/2, 0, r, r, 10, 90, 270)], color, None, 0)


def ik(sx, sy, tx, ty, l1, l2, bend):
    """Двухзвенная IK. Возвращает (угол1, угол2, растяжение1)."""
    dx, dy = tx - sx, ty - sy
    d = max(math.hypot(dx, dy), abs(l1 - l2) + 2)
    k = 1.0
    if d > (l1 + l2) * 0.999:
        k = d / ((l1 + l2) * 0.999)
    a, b = l1 * k, l2 * k
    ca = max(-1.0, min(1.0, (a*a + d*d - b*b) / (2*a*d)))
    base = math.atan2(dy, dx)
    a1 = base + bend * math.acos(ca)
    ex, ey = sx + a*math.cos(a1), sy + a*math.sin(a1)
    a2 = math.atan2(ty - ey, tx - ex)
    return math.degrees(a1), math.degrees(a2), k


def hand_shapes(kind, skin, skin2, side):
    """(задний слой, передний слой). Предмет рисуется между ними — пальцы его обхватывают."""
    def finger(x0, y0, x1, y1, r=10):
        a = math.atan2(y1-y0, x1-x0)
        d = math.degrees(a)
        return Shape([ell_pts(x1, y1, r, r, 8, d-90, d+90) + ell_pts(x0, y0, r, r, 8, d+90, d+270)], skin, INK, 4)

    th = -side  # большой палец смотрит внутрь
    palm = ell(22, 0, 27, 25, skin, INK, 5)
    if kind == "open":
        return [finger(30, -16, 66, -30), finger(36, -5, 80, -9), finger(36, 7, 78, 13), finger(28, 17, 60, 33),
                finger(14, th*18, 34, th*48, 11), palm], []
    if kind == "fist":
        return [palm, finger(34, -15, 46, -15, 11), finger(38, -1, 50, -1, 11), finger(34, 13, 46, 13, 11),
                finger(18, th*16, 40, th*8, 11)], []
    if kind == "point":
        return [finger(30, th*8, 92, th*10, 11), palm, finger(30, -th*2, 44, -th*2, 11),
                finger(26, -th*15, 40, -th*15, 11), finger(16, th*18, 34, th*14, 11)], []
    if kind == "thumb":
        return [finger(16, th*10, 18, -58, 13), palm, finger(34, -12, 46, -12, 11), finger(36, 3, 50, 3, 11),
                finger(32, 18, 44, 18, 11)], []
    if kind == "pinch":
        return [palm, finger(28, -th*6, 42, -th*14, 11), finger(20, -th*18, 34, -th*24, 10)], \
               [finger(30, th*2, 56, -2, 9), finger(20, th*20, 52, th*10, 10)]
    # grip: ладонь сзади, пальцы поверх предмета
    return [palm], [finger(30, -15, 60, -16, 9), finger(34, 0, 66, 0, 9), finger(30, 15, 60, 16, 9),
                    finger(12, th*20, 42, th*27, 11)]


GRIP = 46.0


def grip_target(px, py, angle, s):
    """Куда поставить запястье, чтобы точка хвата оказалась в (px,py)."""
    return (px - GRIP*s*math.cos(math.radians(angle)), py - GRIP*s*math.sin(math.radians(angle)))


def draw_character(c, name, st, t, mouth=None):
    """Возвращает dict слоёв: body, arm_l, arm_r (Frame) и точки хвата."""
    spec = CHARS[c]
    s = st.get("s", 1.0)
    X, Y = st["x"], st["y"]
    w, legk = spec["w"], spec["leg"]
    turn = st.get("turn", 0.0)
    back = st.get("view") == "back"
    skin, skin2, shirt, shirt2, pants = spec["skin"], spec["skin2"], spec["shirt"], spec["shirt2"], spec["pants"]
    f = Frame()
    root = f.bone(f"{name}/root", xf(X, Y, 0, s))
    m0 = f.bones[root][0]
    breath = math.sin(t*2.3 + X) * 3.5
    hip_y = -(THIGH+SHIN)*legk*0.95 - 16 + st.get("crouch", 0.0)
    f.add(root, ell(0, 4, 160*w, 26, "#000000", None, 0, 0.16))
    # ноги
    for side, tag, key in ((-1, "l", "fl"), (1, "r", "fr")):
        hx, hy = side*52*w, hip_y
        foot = st.get(key)
        fx_, fy_ = ((foot[0]-X)/s, (foot[1]-Y)/s) if foot else (side*66*w, -22)
        a1, a2, k = ik(hx, hy, fx_, fy_, THIGH*legk, SHIN*legk, -side*0.35)
        th = f.bone(f"{name}/thigh_{tag}", mul(m0, xf(hx, hy, a1)), root)
        kx = hx + THIGH*legk*k*math.cos(math.radians(a1))
        ky = hy + THIGH*legk*k*math.sin(math.radians(a1))
        sh = f.bone(f"{name}/shin_{tag}", mul(m0, xf(kx, ky, a2)), th)
        bare = c in ("vitya", "zina")
        f.add(th, capsule(THIGH*legk*k, 36*w, 29*w, pants))
        f.add(sh, capsule(SHIN*legk*k, 27 if bare else 30, 22, skin if bare else pants))
        if c == "vitya":
            sock = "#ffffff" if side < 0 else "#57c46b"
            f.add(sh, rect(SHIN*k-48, -25, 46, 50, sock, 8))
        ft = f.bone(f"{name}/foot_{tag}", mul(m0, xf(fx_, fy_)), sh)
        d = (side*0.45 + turn*1.2)
        d = max(-1.0, min(1.0, d))
        shoe = spec["shoe"]
        f.add(ft, smooth([(-38, -18), (8, -24), (20+d*26, -10), (46+d*34, 0), (44+d*34, 22), (-42+d*8, 22), (-46, 2)]
                         if d >= 0 else
                         [(38, -18), (-8, -24), (-20+d*26, -10), (-46+d*34, 0), (-44+d*34, 22), (42+d*8, 22), (46, 2)],
                         shoe, INK, 5))
        f.add(ft, line([(-40+d*14, 12), (40+d*30, 12)], "#ffffff" if c == "vitya" else INK, 6))
        if c == "vitya":
            f.add(ft, line([(-8+d*16, -14), (14+d*16, -4)], "#ffffff", 5), line([(-12+d*16, -4), (10+d*16, 6)], "#ffffff", 5))
    lean = st.get("lean", 0.0)
    torso = f.bone(f"{name}/torso", mul(m0, xf(0, hip_y, lean)), root)
    mt = f.bones[torso][0]
    TH = 248.0 + (18 if c in ("lyoha", "gena") else 0)
    top = -TH - breath
    if c == "zina":
        f.add(torso, smooth([(-88*w, top+10), (0, top-6), (88*w, top+10), (132*w, -40), (150*w, 90), (0, 108),
                             (-150*w, 90), (-132*w, -40)], shirt, INK, 6))
        for px, py in ((-70, -170), (50, -190), (-30, -90), (80, -60), (-92, 0), (20, 20), (90, 60), (-50, 70)):
            f.add(torso, ell(px*w, py, 15, 15, "#f7c948", None, 0), ell(px*w, py, 6, 6, "#e0567a", None, 0))
        f.add(torso, rect(-128*w, -52, 256*w, 24, shirt2, 10))
    else:
        f.add(torso, rect(-90*w, -34, 180*w, 66, pants, 28))
        f.add(torso, smooth([(-70*w, top+4), (0, top-8), (70*w, top+4), (116*w, top+40), (104*w, -90), (98*w, -6),
                             (0, 4), (-98*w, -6), (-104*w, -90), (-116*w, top+40)], shirt, INK, 6))
    if not back:
        ox = turn*36
        if c == "vitya":
            f.add(torso, ell(ox, -150, 62, 62, "#ffffff", INK, 4))
            f.add(torso, ell(ox, -168, 22, 22, "#ffd23f", INK, 4), rect(ox-11, -150, 22, 16, "#9aa3ad", 4, INK, 3))
            for a in (-150, -110, -70, -30):
                ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                f.add(torso, line([(ox+32*ca, -168+32*sa), (ox+46*ca, -168+46*sa)], "#f2a71b", 5))
            f.add(torso, text("IQ 200", 28, "#E23B3B", ox, -116))
            f.add(torso, line([(-98, -30), (98, -30)], shirt2, 8))
        elif c == "lyoha":
            f.add(torso, smooth([(-60, top), (0, top+54), (60, top), (0, top+18)], shirt2))
            f.add(torso, line([(ox-22, top+40), (ox-26, top+112)], "#ffffff", 6), line([(ox+22, top+40), (ox+26, top+104)], "#ffffff", 6))
            f.add(torso, text("ЛОГИКА", 36, "#ffffff", ox, -112))
            f.add(torso, rect(ox-66, -76, 132, 50, shirt2, 18, INK, 4))
        elif c == "masha":
            f.add(torso, poly([(ox-34, top), (ox+34, top), (ox+8, -16), (ox-8, -16)], "#ffffff", INK, 4))
            f.add(torso, line([(ox, top+60), (ox, -16)], shirt2, 6))
            f.add(torso, ell(ox-46, -170, 16, 16, "#ffd23f", INK, 4))
        elif c == "gena":
            for side in (-1, 1):
                f.add(torso, poly([(side*108, top+40), (side*46, top+8), (side*14, -90), (side*20, 0), (side*96, -8)], shirt2))
            f.add(torso, poly([(ox-44, top+2), (ox, top+22), (ox-44, top+46)], "#c2344f"),
                  poly([(ox+44, top+2), (ox, top+22), (ox+44, top+46)], "#c2344f"), ell(ox, top+22, 11, 13, "#c2344f"))
            f.add(torso, rect(ox+38, -150, 62, 26, "#ffd23f", 6, INK, 3), text("ГЕНА", 18, INK, ox+69, -137))
    elif c == "vitya":
        f.add(torso, text("НЕ УМНИЧАЙ", 26, INK, 0, -140))
    neck_y = top + 6
    f.add(torso, rect(-30, neck_y-28, 60, 46, skin, 14))
    draw_head(f, c, name, st, mt, neck_y - 6, t, mouth)
    out = {"body": f, "grip": {}}
    # руки: отдельные слои (могут быть перед мебелью)
    for side, tag, key in ((-1, "l", "hl"), (1, "r", "hr")):
        a = Frame()
        a.bones = dict(f.bones)
        sx_, sy_ = apply(mt, side*96*w, top+38)
        tgt = st.get(key)
        if tgt is None:
            tgt = (sx_ + side*44*s*w, sy_ + 236*s + breath*s)
        sh_w = (sx_, sy_)
        l1, l2 = UPPER*s, FORE*s
        bend = -side
        a1, a2, k = ik(sh_w[0], sh_w[1], tgt[0], tgt[1], l1, l2, bend)
        up = a.bone(f"{name}/upperarm_{tag}", xf(sx_, sy_, a1, s), f"{name}/torso")
        ex = sx_ + l1*k*math.cos(math.radians(a1))
        ey = sy_ + l1*k*math.sin(math.radians(a1))
        fo = a.bone(f"{name}/forearm_{tag}", xf(ex, ey, a2, s), up)
        sleeve = spec["shirt"] if c != "gena" else "#F4F1EA"
        long_sleeve = c in ("lyoha", "masha", "gena", "zina")
        a.add(up, capsule(UPPER*k, 31*w, 23, sleeve if long_sleeve else skin))
        if not long_sleeve:
            a.add(up, capsule(UPPER*0.55, 35, 31, sleeve))
        a.add(fo, capsule(FORE*k, 24, 18, sleeve if long_sleeve else skin))
        if long_sleeve:
            a.add(fo, rect(FORE*k-26, -23, 24, 46, shirt2 if c != "gena" else "#ffffff", 7))
        if c == "vitya" and side < 0:
            a.add(fo, rect(FORE*k-36, -20, 18, 40, "#57c46b", 6))
        ha = st.get(key + "a")
        if ha is None:
            ha = a2
        hx, hy = ex + l2*k*math.cos(math.radians(a2)), ey + l2*k*math.sin(math.radians(a2))
        hand = a.bone(f"{name}/hand_{tag}", xf(hx, hy, ha, s*1.06), fo)
        back_, front = hand_shapes(st.get(key + "s", "open" if st.get(key) else "fist"), skin, skin2, side)
        a.add(hand, *back_)
        out["arm_" + tag] = a
        out["front_" + tag] = (hand, front)
        out["grip"][tag] = (hx + GRIP*s*math.cos(math.radians(ha)), hy + GRIP*s*math.sin(math.radians(ha)))
    return out
