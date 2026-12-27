"""Реквизит и комические эффекты. Каждый предмет — отдельная кость (bone)."""
import math

from core import INK, bez_pts, ell, ell_pts, line, mul, poly, rect, smooth, text, xf, Shape


def star(cx, cy, r1, r2, n, fill, stroke=INK, width=5, rot=0.0):
    pts = []
    for i in range(n*2):
        a = math.radians(rot + i*180/n - 90)
        r = r1 if i % 2 == 0 else r2
        pts.append((cx + r*math.cos(a), cy + r*math.sin(a)))
    return poly(pts, fill, stroke, width)


def draw_prop(f, name, kind, st, t, mat=None):
    """Добавляет предмет в Frame f. st: x,y,rot,s,v(вариант),p(параметр)."""
    m = mat or xf(st["x"], st["y"], st.get("rot", 0.0), st.get("s", 1.0))
    b = f.bone(f"prop/{name}", m)
    v = st.get("v", "")
    p = st.get("p", 0.0)
    add = lambda *s: f.add(b, *s)
    if kind == "egg":
        add(smooth([(0, -34), (22, -16), (27, 10), (0, 30), (-27, 10), (-22, -16)], "#fff3dd", INK, 5),
            ell(-9, -12, 5, 8, "#ffffff", None, 0))
    elif kind == "carton":
        add(rect(-95, -5, 190, 50, "#b9a58a", 10))
        for i in range(3):
            add(ell(-55 + i*55, -6, 21, 25, "#fff3dd"))
        add(rect(-95, 8, 190, 36, "#cdb998", 8), text("ЯЙЦА С0", 24, INK, 0, 27))
    elif kind == "yolk_splat":
        add(smooth([(-70, 0), (-40, -30), (-20, -12), (10, -44), (26, -16), (66, -24), (52, 8), (80, 28), (30, 22),
                    (14, 52), (-14, 24), (-58, 34)], "#fffdf5", INK, 5), ell(2, 2, 26, 23, "#ffb818"), ell(-6, -6, 7, 6, "#fff1a8", None, 0))
    elif kind == "pan":
        col = "#3b3d47"
        add(rect(95, -14, 150, 26, "#22232b", 12), ell(232, -1, 7, 7, "#9aa0aa", None, 0))
        add(poly([(-118, -14), (118, -14), (92, 34), (-92, 34)], col), ell(0, -14, 118, 22, "#575a66"), ell(0, -14, 98, 15, "#2d2e36", None, 0))
        if v == "egg":
            add(smooth([(-70, -14), (-20, -28), (50, -24), (74, -12), (20, -3), (-40, -5)], "#fffdf5", INK, 4), ell(4, -19, 24, 12, "#ffb818"))
        elif v == "shell":
            add(smooth([(-60, -12), (0, -26), (60, -16), (10, -4)], "#fffdf5", INK, 4))
            for dx in (-34, 0, 30):
                add(poly([(dx-14, -14), (dx, -32), (dx+16, -18), (dx+6, -8)], "#fff3dd", INK, 4))
        elif v == "burnt":
            add(smooth([(-72, -14), (-24, -32), (46, -30), (78, -10), (16, -2), (-44, -4)], "#1c1512", INK, 4),
                ell(2, -22, 24, 12, "#3a2015", None, 0))
    elif kind == "fire":
        k = int(t*10) % 3
        for i, dx in enumerate((-60, 0, 62)):
            h = (120, 175, 105)[(i + k) % 3] * st.get("p", 1.0)
            add(smooth([(dx-42, 0), (dx-30, -h*.5), (dx-6, -h*.42), (dx+(k-1)*14, -h), (dx+22, -h*.5), (dx+44, -h*.62), (dx+40, 0)], "#ff6a21", INK, 5, 4))
            add(smooth([(dx-22, 0), (dx-8, -h*.34), (dx+(1-k)*8, -h*.56), (dx+20, -h*.3), (dx+22, 0)], "#ffd23f", None, 0, 4))
    elif kind == "smoke":
        for i in range(6):
            q = (t*0.55 + i/6.0) % 1.0
            r = 26 + 62*q
            add(ell(math.sin(i*2.1 + t)*40*q, -q*330, r, r*.85, "#8a8690" if v != "dark" else "#47424c", None, 0, round(0.75*(1-q*.7), 1)))
    elif kind == "phone":
        add(rect(-42, -76, 84, 152, "#20222c", 16, INK, 5))
        scr = {"": "#6fc3ff", "dark": "#343848", "camera": "#9be28f", "photo": "#ffe1c2", "heart": "#ffc2d4", "torch": "#fffbe0", "call": "#57c46b"}[v]
        add(rect(-34, -64, 68, 124, scr, 8, None, 0), ell(0, -70, 4, 4, "#5a5f70", None, 0))
        if v == "":
            for i in range(9):
                add(rect(-28 + (i % 3)*21, -52 + (i//3)*25, 15, 15, ("#ff6f7d", "#ffd23f", "#57c46b")[(i + i//3) % 3], 4, None, 0))
        elif v == "camera":
            add(ell(0, -10, 20, 20, None, "#ffffff", 5), ell(0, 40, 13, 13, "#ffffff", INK, 3))
        elif v == "photo":
            add(ell(0, -4, 26, 30, "#f6c193", INK, 3), ell(0, 6, 12, 11, "#e59c74", None, 0), ell(-6, -14, 5, 6, INK, None, 0),
                ell(12, -14, 5, 6, INK, None, 0), rect(-30, -44, 60, 14, "#e23b3b", 6, None, 0))
        elif v == "heart":
            add(smooth([(0, -18), (18, -36), (30, -14), (0, 22), (-30, -14), (-18, -36)], "#ff3b63", None, 0))
        elif v == "call":
            add(text("МАМА", 22, "#ffffff", 0, -18), ell(0, 30, 15, 15, "#e23b3b", None, 0))
        elif v == "torch":
            add(star(0, -5, 30, 12, 8, "#ffd23f", None, 0))
    elif kind == "polaroid":
        add(rect(-250, -310, 500, 640, "#ffffff", 14, INK, 8), rect(-222, -282, 444, 488, "#8fd6ff", 4, INK, 4))
        add(rect(-220, 20, 440, 184, "#f6c193", 0, None, 0))
        add(Shape([ell_pts(0, 56, 205, 200, 30, 180, 360) + [(205, 66), (0, 40), (-205, 66)]], "#e23b3b", INK, 7))
        add(Shape([ell_pts(0, 40, 80, 62, 16, 180, 360)], "#f6c193", INK, 6))
        add(smooth([(-55, 38), (-44, -44), (-8, -4), (20, -76), (34, -8), (70, -28), (50, 34), (0, 24)], "#e8702a", INK, 5, 3))
        for dx, dy in ((-130, 130), (-100, 112), (-84, 146), (100, 126), (132, 144)):
            add(ell(dx, dy, 8, 8, "#c9713f", None, 0))
        add(line([(-90, 190), (-30, 176)], "#b4501c", 16), line([(30, 176), (90, 190)], "#b4501c", 16))
        add(text("СЕЛФИ ГЕНИЯ", 48, INK, 0, 268, maxw=440))
    elif kind == "hammer":  # хват за рукоять в (0,0), боёк вверху
        add(rect(-11, -120, 22, 170, "#c88a4a", 9), rect(-52, -158, 104, 50, "#7b8290", 10), rect(-52, -158, 26, 50, "#5c626e", 8))
    elif kind == "screwdriver":
        add(rect(-6, -110, 12, 90, "#aab2bf", 4), rect(-15, -28, 30, 62, "#e23b3b", 10))
    elif kind == "tape":
        add(ell(0, 0, 48, 44, "#a9b0bb"), ell(0, 0, 20, 18, "#5d4a3a"))
    elif kind == "spoon":
        add(rect(-7, -100, 14, 140, "#c99a62", 6), ell(0, -112, 24, 32, "#c99a62"))
    elif kind == "monitor":
        add(rect(-34, 110, 68, 46, "#3b3d47", 4), rect(-90, 148, 180, 22, "#2b2d36", 8))
        add(rect(-190, -140, 380, 260, "#2b2d36", 20))
        bg = {"": "#57b7ff", "error": "#2547c9", "broken": "#11131a", "ok": "#57c46b", "off": "#1b1d26", "cat": "#ffcf7a"}[v]
        add(rect(-170, -122, 340, 224, bg, 6, None, 0))
        if v == "":
            add(rect(-150, -100, 90, 70, "#ffffff", 8, None, 0), rect(-40, -100, 170, 24, "#ffffff", 8, None, 0),
                rect(-40, -60, 120, 18, "#d9efff", 8, None, 0), rect(-170, 74, 340, 28, "#20408a", 2, None, 0))
        elif v == "error":
            add(text(":(", 90, "#ffffff", -90, -50), text("ОШИБКА 404", 42, "#ffffff", 0, 26, maxw=300), text("МОЗГ НЕ НАЙДЕН", 26, "#cfe0ff", 0, 70, maxw=300))
        elif v == "broken":
            for q in ((-160, -110), (150, -120), (170, 40), (-90, 100), (-170, 20), (60, 100)):
                add(line([(10, -20), ((q[0]+10)/2 + 18, (q[1]-20)/2 - 12), q], "#cfd6e6", 5))
            add(star(10, -20, 48, 18, 9, "#3a3f52", "#cfd6e6", 4))
        elif v == "ok":
            add(text("ОБНОВЛЕНИЕ", 40, "#ffffff", 0, -40, maxw=300), text("ГОТОВО 100%", 34, "#ffffff", 0, 20, maxw=300))
        elif v == "cat":
            add(text("КОТИКИ", 58, INK, 0, -30), text("2 000 вкладок", 30, INK, 0, 34, maxw=300))
    elif kind == "tower":
        add(rect(-80, -130, 160, 260, "#d9d4c7", 12), rect(-56, -108, 112, 24, "#9f9a8e", 5), rect(-56, -74, 112, 24, "#9f9a8e", 5),
            ell(0, -20, 15, 15, "#57c46b" if v != "dead" else "#e23b3b"), text("СУПЕР-ПК", 22, INK, 0, 26))
        for i in range(4):
            add(line([(-48, 58 + i*16), (48, 58 + i*16)], "#8d887d", 5))
        if v == "dead":
            add(line([(-60, -120), (-10, -40), (-44, 10), (20, 80)], INK, 7), star(52, 40, 28, 12, 7, "#1c1512", None, 0))
    elif kind == "plank":
        add(rect(-190, -18, 380, 36, "#d9a05b", 6), line([(-160, -4), (-60, 2), (40, -6)], "#b57f3f", 4),
            line([(30, 8), (160, 3)], "#b57f3f", 4), ell(-166, 0, 6, 6, "#7a5128", None, 0), ell(166, 0, 6, 6, "#7a5128", None, 0))
    elif kind == "stool":  # «шедевр»: кривая конструкция
        wob = math.sin(t*9)*p*6
        for x0, x1 in ((-130, -168), (130, 112), (-40, 20), (60, -30)):
            add(poly([(x0-16+wob, -170), (x0+16+wob, -170), (x1+16, 0), (x1-16, 0)], "#c58b49"))
        add(rect(-180+wob, -205, 360, 38, "#d9a05b", 6), rect(-60+wob, -330, 36, 130, "#d9a05b", 6), rect(-150+wob, -350, 210, 34, "#e0ac6a", 6),
            line([(-160+wob, -188), (-90+wob, -184)], "#a9b0bb", 14), line([(60+wob, -188), (140+wob, -190)], "#a9b0bb", 14))
    elif kind == "heap":
        for dx, dy, a in ((-110, -16, -12), (80, -24, 18), (0, -60, -4), (130, -10, -30), (-60, -40, 36)):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            add(poly([(dx + x*c - y*s, dy + x*s + y*c) for x, y in ((-120, -15), (120, -15), (120, 15), (-120, 15))], "#d9a05b"))
    elif kind == "manual":
        add(rect(-70, -90, 140, 180, "#f7f4ea", 6), text("ИНСТРУКЦИЯ", 19, INK, 0, -66, maxw=120))
        add(rect(-48, -36, 96, 14, "#c9c3b6", 3, INK, 3), line([(-40, -22), (-44, 40)]), line([(40, -22), (44, 40)]), text("1 2 3 … 48", 18, "#E23B3B", 0, 66))
    elif kind == "box":
        add(rect(-150, -190, 300, 190, "#c79a62", 6), poly([(-150, -190), (-200, -232), (-40, -232), (0, -190)], "#d9ad75"),
            poly([(150, -190), (196, -240), (40, -236), (0, -190)], "#d9ad75"), text("МЕБЕЛЬ", 40, INK, 0, -125), text("«ПОЧТИ СТУЛ»", 30, "#8a2b2b", 0, -72, maxw=270))
    elif kind == "glass":
        level = st.get("p", 0.8)
        add(poly([(-38, -62), (38, -62), (28, 56), (-28, 56)], "#d9f3ff", INK, 5, 0.6))
        if level > 0.05:
            yy = 52 - 100*level
            k = 27 + (38-28)*level*0.9
            add(poly([(-k, yy), (k, yy), (25, 52), (-25, 52)], "#ff9d2e", None, 0))
        add(poly([(-38, -62), (38, -62), (28, 56), (-28, 56)], None, INK, 5), line([(-20, -44), (-15, 30)], "#ffffff", 7))
        if v == "straw":
            add(line([(6, 30), (22, -96), (48, -108)], "#e23b3b", 9))
    elif kind == "flowers":
        add(poly([(-44, -46), (44, -46), (8, 60), (-8, 60)], "#f7e3b5"))
        cols = ("#ff5d8f", "#ffd23f", "#ffffff", "#ff8a3d", "#c77dff") if v != "cactus" else ()
        for i, (dx, dy) in enumerate(((-34, -66), (30, -72), (-4, -94), (-16, -54), (20, -48))):
            if cols:
                add(star(dx, dy, 27, 17, 6, cols[i], INK, 4), ell(dx, dy, 8, 8, "#8a5a1f", None, 0))
        if v == "cactus":
            add(rect(-22, -130, 44, 110, "#4f9d55", 22), rect(-52, -106, 30, 22, "#4f9d55", 11), rect(22, -88, 30, 22, "#4f9d55", 11),
                star(0, -138, 17, 9, 6, "#ff5d8f", INK, 3))
            for dx, dy in ((-8, -100), (10, -74), (-6, -50), (8, -116)):
                add(line([(dx, dy), (dx+7, dy-7)], INK, 4))
    elif kind == "plate":
        add(ell(0, 0, 90, 20, "#ffffff"))
        if v == "cake":
            add(poly([(-44, -4), (-44, -50), (42, -66), (42, -12)], "#7a4a2e"), poly([(-44, -50), (10, -84), (42, -66)], "#ffb3c7"), ell(8, -86, 13, 13, "#e23b3b"))
    elif kind == "chalk":
        add(rect(-9, -26, 18, 52, "#ffffff", 5, INK, 4))
    elif kind == "stroke":  # след мела: ломаная в мировых координатах, растёт по p
        pts = st["pts"]
        n = int(p*(len(pts)-1) + 1e-6)
        for i in range(n):
            add(line([pts[i], pts[i+1]], "#f6fff2", 10))
    elif kind == "sponge":
        add(rect(-55, -28, 110, 56, "#f2c94c", 14), rect(-55, 8, 110, 20, "#3f8f5a", 8))
    elif kind == "pointer":
        add(rect(-6, -250, 12, 300, "#a9713c", 5), ell(0, -256, 11, 11, "#e23b3b"))
    elif kind == "door":  # p: открытие 0..1; петли слева
        o = max(0.0, min(1.0, p))
        add(rect(-150, -760, 300, 760, "#2a2233", 6, "#6d4a34", 22))
        wd = 300*(1 - o*0.82)
        sk = o*46
        add(poly([(-150, -760), (-150+wd, -760+sk), (-150+wd, -sk), (-150, 0)], "#a86b42"))
        add(poly([(-150+wd*.14, -690+sk*.3), (-150+wd*.84, -690+sk*.8), (-150+wd*.84, -440), (-150+wd*.14, -440)], "#955b36", INK, 4))
        add(poly([(-150+wd*.14, -340), (-150+wd*.84, -340), (-150+wd*.84, -90-sk*.8), (-150+wd*.14, -90-sk*.3)], "#955b36", INK, 4))
        add(ell(-150+wd*.86, -390, 17*(1-o*.5), 17, "#ffd23f"))
    elif kind == "cat":
        s_ = math.sin(t*3.2)*18
        fur = "#4a4652"
        add(line(bez_pts([(48, -10), ((110, -6), (118, -80), (84+s_, -112))]), INK, 30), line(bez_pts([(48, -10), ((110, -6), (118, -80), (84+s_, -112))]), fur, 20))
        add(smooth([(-52, 0), (-46, -70), (0, -96), (46, -70), (54, 0)], fur))
        for side in (-1, 1):
            add(poly([(side*16, -160), (side*46, -188), (side*48, -138)], fur))
        add(ell(0, -126, 52, 44, fur), ell(0, -46, 24, 38, "#e9e4f0", None, 0))
        big = 18 if v == "shock" else 12
        for side in (-1, 1):
            add(ell(side*20, -132, big, big if v == "shock" else (3 if (t % 3.4) < 0.12 else 13), "#ffd23f", INK, 4))
            if (t % 3.4) >= 0.12 or v == "shock":
                add(ell(side*20, -132, 3, 9, INK, None, 0))
            add(line([(side*16, -108), (side*66, -114)], "#ffffff", 3), line([(side*16, -102), (side*62, -94)], "#ffffff", 3))
        add(poly([(-7, -114), (7, -114), (0, -105)], "#ff8fb1", None, 0))
    elif kind == "burst":
        k = 1.0 + 0.06*(int(t*12) % 2)
        add(star(0, 0, 230*k, 150*k, 13, "#ffd23f", INK, 8), star(0, 0, 175*k, 120*k, 13, "#ff6a21", None, 0, 14))
        add(text(v or "БАБАХ!", 92, "#ffffff", 0, 0, INK, 7, maxw=300))
    elif kind == "label":
        add(rect(-p/2, -46, p, 92, "#ffffff", 26), text(v, 52, INK, 0, 0, maxw=p-40))
    elif kind == "sign":
        add(text(v, 72, "#ffd23f", 0, 0, INK, 6, maxw=900))


def draw_fx(f, name, kind, x, y, s, t):
    b = f.bone(f"fx/{name}/{kind}", xf(x, y, 0, s*(1 + 0.07*math.sin(t*9))))
    if kind == "sweat":
        q = (t*1.3) % 1.0
        for dx, dy in ((0, q*40), (34, 34 + q*40)):
            f.add(b, smooth([(dx, dy-30), (dx+14, dy), (dx, dy+14), (dx-14, dy)], "#8fd6ff", INK, 4))
    elif kind == "anger":
        for a in (0, 90, 180, 270):
            c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
            f.add(b, line([(c*x0 - s_*y0, s_*x0 + c*y0) for x0, y0 in ((10, 34), (10, 10), (34, 10))], "#e23b3b", 10))
    elif kind == "question":
        f.add(b, text("?", 130, "#ffd23f", 0, 0, INK, 7), text("?", 76, "#ffffff", 66, 30, INK, 5))
    elif kind == "exclaim":
        f.add(b, text("!", 140, "#ff4d5e", 0, 0, INK, 7))
    elif kind == "idea":
        f.add(b, star(0, -6, 80, 48, 10, "#fff3a6", None, 0, t*40), ell(0, -10, 36, 38, "#ffd23f"), rect(-18, 24, 36, 28, "#9aa3ad", 6))
    elif kind == "stars":
        for i in range(3):
            a = t*5 + i*2.09
            f.add(b, star(math.cos(a)*105, math.sin(a)*30, 27, 12, 5, "#ffd23f", INK, 4, t*90))
    elif kind == "hearts":
        for i in range(3):
            q = (t*0.7 + i/3) % 1
            hx, hy, r = math.sin(i*3 + t*2)*40 + i*36 - 36, -q*130, 0.6 + 0.4*q
            f.add(b, smooth([(hx, hy-12*r), (hx+16*r, hy-26*r), (hx+28*r, hy-8*r), (hx, hy+22*r), (hx-28*r, hy-8*r), (hx-16*r, hy-26*r)], "#ff3b63", INK, 4))
