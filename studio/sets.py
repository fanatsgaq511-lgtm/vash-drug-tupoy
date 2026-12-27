"""Локации. Каждая возвращает (задний план, передний план — мебель перед героями)."""
import math
from functools import lru_cache

from core import INK, W, Frame, bez_pts, ell, line, poly, rect, smooth, text, xf
from props import star

TABLE_Y = 1310


def _frames(name):
    b, fr = Frame(), Frame()
    return b, b.bone(f"set/{name}/back", xf()), fr, fr.bone(f"set/{name}/front", xf())


def _floor(f, b, y, col, col2):
    f.add(b, rect(-500, y, 2100, 900, col, 0))
    for i in range(1, 6):
        f.add(b, line([(-500, y + i*i*16 + 20), (1600, y + i*i*16 + 20)], col2, 5))
    for i in range(-6, 13):
        f.add(b, line([(540 + i*120, y), (540 + i*330, 2300)], col2, 5))


def _window(f, b, x, y, w, h, night=False):
    f.add(b, rect(x-16, y-16, w+32, h+32, "#f4efe4", 14), rect(x, y, w, h, "#24305e" if night else "#9fdcff", 6))
    if night:
        for i, (dx, hh) in enumerate(((0, .45), (.22, .66), (.44, .35), (.66, .55), (.82, .4))):
            f.add(b, rect(x+dx*w, y+h*(1-hh), w*.18, h*hh, "#161c3a", 0, None, 0))
            for j in range(3):
                f.add(b, rect(x+dx*w+10+(j % 2)*18, y+h*(1-hh)+18+j*30, 11, 14, "#ffd96b", 0, None, 0))
        f.add(b, ell(x+w*.8, y+h*.2, 26, 26, "#fff3c4", None, 0))
    else:
        f.add(b, ell(x+w*.78, y+h*.22, 34, 34, "#ffe066", None, 0))
        for cx, cy in ((.25, .3), (.55, .52)):
            f.add(b, smooth([(x+w*cx-60, y+h*cy+10), (x+w*cx-20, y+h*cy-24), (x+w*cx+24, y+h*cy-14), (x+w*cx+62, y+h*cy+12)], "#ffffff", None, 0))
        f.add(b, smooth([(x, y+h), (x, y+h*.82), (x+w*.3, y+h*.7), (x+w*.62, y+h*.84), (x+w, y+h*.74), (x+w, y+h)], "#72c46b", None, 0))
    f.add(b, line([(x+w/2, y), (x+w/2, y+h)], "#f4efe4", 14), line([(x, y+h/2), (x+w, y+h/2)], "#f4efe4", 14))


def _clock(f, b, x, y):
    f.add(b, ell(x, y, 66, 66, "#ffffff", INK, 9), line([(x, y), (x, y-42)], INK, 8), line([(x, y), (x+28, y+14)], "#e23b3b", 7), ell(x, y, 8, 8, INK, None, 0))


def _poster(f, b, x, y, w, h, bg, title, sub="", icon=None):
    f.add(b, rect(x-w/2, y-h/2, w, h, bg, 8, INK, 7), text(title, 40, INK, x, y-h/2+38, maxw=w-24))
    if icon == "brain":
        f.add(b, smooth([(x-52, y+6), (x-38, y-30), (x, y-24), (x+38, y-32), (x+56, y+4), (x+30, y+34), (x-32, y+34)], "#ff9fbd"),
              line([(x, y-20), (x-10, y), (x+8, y+14), (x, y+32)], "#c2344f", 5))
    elif icon == "star":
        f.add(b, star(x, y+4, 46, 20, 5, "#ffd23f"))
    if sub:
        f.add(b, text(sub, 24, INK, x, y+h/2-28, maxw=w-20))


@lru_cache(maxsize=None)
def kitchen():
    f, b, fr, fb = _frames("kitchen")
    f.add(b, rect(-500, -500, 2100, 2400, "#ffe3b0", 0, None, 0))
    for i in range(-2, 15):
        f.add(b, line([(i*96, 780), (i*96, 1320)], "#f0c98c", 4))
    for j in range(6):
        f.add(b, line([(-300, 780 + j*96), (1400, 780 + j*96)], "#f0c98c", 4))
    for x in (20, 250, 480):
        f.add(b, rect(x, 150, 220, 300, "#4fa3a0", 14), rect(x+22, 174, 176, 252, "#62b8b4", 10, INK, 4), ell(x+185, 330, 11, 11, "#ffd23f"))
    _window(f, b, 750, 200, 270, 330)
    for side, xx in ((-1, 720), (1, 1052)):
        f.add(b, smooth([(xx-42, 170), (xx+42, 170), (xx+side*10, 360), (xx+side*36, 560), (xx-side*34, 540)], "#ff7a70"))
    f.add(b, rect(40, 560, 560, 24, "#a86b42", 6))
    for x, c, lab in ((70, "#ff9d5c", "СОЛЬ"), (190, "#ffffff", "САХАР"), (310, "#8fd6a0", "?????")):
        f.add(b, rect(x, 472, 92, 88, c, 14), rect(x+8, 454, 76, 24, "#7b8290", 6), text(lab, 24, INK, x+46, 516, maxw=80))
    f.add(b, smooth([(440, 558), (432, 500), (466, 474), (520, 474), (556, 500), (548, 558)], "#e5484d"), line([(550, 500), (590, 478)], INK, 14), line(bez_pts([(462, 476), ((468, 430), (520, 430), (526, 476))]), INK, 10))
    _clock(f, b, 660, 540)
    f.add(b, rect(-60, 640, 300, 900, "#e8f4f8", 36), line([(-60, 930), (240, 930)], INK, 7), rect(196, 760, 18, 110, "#9aa3ad", 8), rect(196, 970, 18, 130, "#9aa3ad", 8))
    f.add(b, rect(20, 700, 160, 180, "#fff7a8", 6, INK, 4), text("ВИТЯ,", 34, INK, 100, 732), text("ПЛИТУ", 34, INK, 100, 778), text("НЕ ТРОГАЙ!", 30, "#e23b3b", 100, 826, maxw=140), ell(100, 704, 13, 13, "#e23b3b"))
    f.add(b, star(60, 990, 30, 13, 5, "#ff9d2e", INK, 3), ell(150, 1030, 24, 24, "#57c46b"))
    _floor(f, b, 1560, "#c9785a", "#a85f46")
    # передний план: стол-тумба с плитой
    fr.add(fb, rect(-60, TABLE_Y, 1200, 620, "#4fa3a0", 8), rect(-80, TABLE_Y-6, 1240, 48, "#f4efe4", 12))
    for x in (-20, 350, 720):
        fr.add(fb, rect(x, TABLE_Y+80, 340, 130, "#62b8b4", 14, INK, 5), rect(x+110, TABLE_Y+100, 120, 20, "#ffd23f", 9),
               rect(x, TABLE_Y+240, 340, 330, "#62b8b4", 14, INK, 5), rect(x+290, TABLE_Y+300, 20, 100, "#ffd23f", 9))
    fr.add(fb, rect(400, TABLE_Y-20, 300, 30, "#2b2d36", 8), ell(550, TABLE_Y-20, 112, 13, "#3b3d47"), ell(440, TABLE_Y+12, 13, 13, "#e23b3b"), ell(660, TABLE_Y+12, 13, 13, "#e23b3b"))
    fr.add(fb, smooth([(70, TABLE_Y+40), (210, TABLE_Y+40), (222, TABLE_Y+190), (150, TABLE_Y+170), (80, TABLE_Y+196)], "#ffffff"), line([(84, TABLE_Y+130), (214, TABLE_Y+128)], "#e23b3b", 12))
    return f, fr


@lru_cache(maxsize=None)
def room():
    f, b, fr, fb = _frames("room")
    f.add(b, rect(-500, -500, 2100, 2400, "#54508f", 0, None, 0))
    for i in range(-3, 14):
        f.add(b, rect(i*130, -500, 56, 2000, "#5d599c", 0, None, 0))
    _window(f, b, 80, 250, 320, 360, night=True)
    _poster(f, b, 640, 360, 250, 300, "#ffe066", "ХАКЕР ГОДА", "грамота от бабушки", "star")
    _poster(f, b, 920, 470, 200, 260, "#8fe0ff", "МОЗГ", "не включать", "brain")
    f.add(b, rect(760, 700, 330, 22, "#a86b42", 5), rect(760, 900, 330, 22, "#a86b42", 5), rect(760, 660, 24, 620, "#8a5433", 5), rect(1066, 660, 24, 620, "#8a5433", 5))
    cols = ("#e5484d", "#ffd23f", "#3bb7a5", "#f4efe4", "#ff8a3d", "#8fd6a0")
    x = 800
    for i in range(7):
        w = 26 + (i*7) % 18
        f.add(b, rect(x, 760 + (i*13) % 40, w, 140 - (i*13) % 40, cols[i % 6], 4, INK, 4))
        x += w + 4
    f.add(b, rect(810, 830, 80, 70, "#7b8290", 8), smooth([(930, 900), (945, 820), (975, 795), (1005, 820), (1020, 900)], "#ffd23f"), text("№1", 30, INK, 975, 860))
    f.add(b, line([(40, 1300), (60, 900), (170, 820)], INK, 18), poly([(130, 790), (230, 780), (260, 900), (130, 890)], "#ff8a3d"), ell(196, 900, 54, 14, "#fff3c4", None, 0))
    _floor(f, b, 1560, "#7a5138", "#60402d")
    fr.add(fb, rect(-40, TABLE_Y, 1160, 46, "#c98b55", 10), rect(10, TABLE_Y+44, 44, 500, "#8a5433", 6), rect(1026, TABLE_Y+44, 44, 500, "#8a5433", 6),
           rect(60, TABLE_Y+44, 960, 300, "#a86b42", 6), text("РАБОЧАЯ ЗОНА ГЕНИЯ", 46, "#ffd23f", 540, TABLE_Y+200, INK, 3))
    fr.add(fb, rect(330, TABLE_Y-22, 330, 26, "#dcd8d0", 9))
    for i in range(10):
        fr.add(fb, rect(346 + i*30, TABLE_Y-17, 22, 13, "#9f9a8e", 3, None, 0))
    fr.add(fb, ell(726, TABLE_Y-8, 34, 17, "#dcd8d0"), rect(930, TABLE_Y-100, 76, 100, "#e5484d", 12), line(bez_pts([(1006, TABLE_Y-80), ((1048, TABLE_Y-70), (1040, TABLE_Y-30), (1006, TABLE_Y-30))]), INK, 11), text("Я", 44, "#ffffff", 968, TABLE_Y-50))
    return f, fr


@lru_cache(maxsize=None)
def living():
    f, b, fr, fb = _frames("living")
    f.add(b, rect(-500, -500, 2100, 2400, "#a9dcc4", 0, None, 0))
    for j in range(2, 16):
        for i in range(-1, 10):
            f.add(b, star(i*140 + (j % 2)*70, j*110, 17, 8, 4, "#96cfb4", None, 0))
    _window(f, b, 700, 270, 300, 380)
    _poster(f, b, 250, 400, 300, 240, "#fff7e0", "СДЕЛАЙ САМ", "(а лучше не надо)", "star")
    _clock(f, b, 540, 270)
    f.add(b, rect(40, 1050, 620, 260, "#e5735c", 60), rect(0, 1180, 130, 260, "#c95c48", 50), rect(570, 1180, 130, 260, "#c95c48", 50),
          rect(90, 1270, 520, 160, "#f08a72", 30), line([(350, 1070), (350, 1270)], "#c95c48", 8), rect(130, 1120, 130, 140, "#ffd23f", 30))
    for dx, a in ((-60, -1), (0, 0), (60, 1)):
        f.add(b, smooth([(960+dx*.3, 1350), (930+dx, 1180), (960+dx*1.6, 1050), (1000+dx, 1180)], "#3f9a58"))
    f.add(b, poly([(890, 1340), (1040, 1340), (1010, 1500), (920, 1500)], "#c9785a"))
    _floor(f, b, 1500, "#d9a46c", "#bd8852")
    f.add(b, ell(540, 1690, 560, 130, "#7c6bd1", INK, 6), ell(540, 1690, 440, 95, "#9486de", None, 0))
    return f, fr


@lru_cache(maxsize=None)
def classroom():
    f, b, fr, fb = _frames("classroom")
    f.add(b, rect(-500, -500, 2100, 2400, "#f2cf92", 0, None, 0), rect(-500, 1240, 2100, 340, "#c98b55", 0))
    f.add(b, rect(70, 400, 940, 800, "#8a5433", 16), rect(100, 430, 880, 740, "#2f6b4f", 8))
    f.add(b, rect(100, 1186, 880, 30, "#a86b42", 8), rect(820, 1174, 60, 16, "#ffffff", 5, INK, 3), rect(890, 1174, 40, 16, "#ff9fbd", 5, INK, 3))
    f.add(b, text("КВАРТИРНЫЙ УНИВЕРСИТЕТ", 38, "#cfe9dc", 540, 478), line([(250, 510), (830, 510)], "#cfe9dc", 5))
    _poster(f, b, 180, 230, 190, 230, "#ffffff", "АБВ", "почти всё", "star")
    _poster(f, b, 900, 230, 190, 230, "#ffdbe4", "НАУКА", "это я", "brain")
    f.add(b, rect(400, 320, 280, 20, "#a86b42", 5), ell(480, 250, 62, 62, "#4fa3e0"), smooth([(450, 230), (490, 210), (510, 250), (470, 270)], "#72c46b", None, 0),
          line([(480, 312), (480, 322)], INK, 12), rect(580, 240, 26, 80, "#e5484d", 4), rect(610, 260, 24, 60, "#ffd23f", 4), rect(636, 232, 28, 88, "#3bb7a5", 4))
    _floor(f, b, 1580, "#9a6a45", "#80553a")
    return f, fr


@lru_cache(maxsize=None)
def cafe():
    f, b, fr, fb = _frames("cafe")
    f.add(b, rect(-500, -500, 2100, 2400, "#a8503f", 0, None, 0))
    for j in range(0, 26):
        for i in range(-1, 9):
            f.add(b, rect(i*150 + (j % 2)*75, j*62, 140, 52, "#b65a47" if (i*7 + j) % 3 else "#9c4838", 6, None, 0))
    _window(f, b, 60, 380, 370, 440, night=True)
    f.add(b, rect(610, 360, 400, 480, "#8a5433", 18), rect(630, 380, 360, 440, "#27302c", 8), text("МЕНЮ", 60, "#ffd23f", 810, 440))
    for i, (a, c) in enumerate((("Кофе", "200"), ("Сок", "150"), ("Торт", "300"), ("Понты", "бесценно"))):
        f.add(b, text(a, 40, "#ffffff", 720, 540 + i*75), text(c, 34, "#8fd6a0", 905, 540 + i*75, maxw=150))
    f.add(b, text("кафе «У ГЕНЫ»", 70, "#fff3c4", 540, 240, INK, 5))
    for x in (230, 850):
        f.add(b, line([(x, -200), (x, 90)], INK, 7), poly([(x-70, 150), (x-34, 84), (x+34, 84), (x+70, 150)], "#ffd23f"), ell(x, 154, 34, 16, "#fff8d0", None, 0))
    _floor(f, b, 1560, "#5b3a30", "#4a2e26")
    fr.add(fb, rect(505, TABLE_Y+30, 70, 420, "#6d4a34", 8), ell(540, 1750, 200, 40, "#6d4a34"),
           poly([(20, TABLE_Y), (1060, TABLE_Y), (1030, TABLE_Y+190), (900, TABLE_Y+160), (760, TABLE_Y+206), (600, TABLE_Y+164), (440, TABLE_Y+208), (290, TABLE_Y+166), (150, TABLE_Y+204), (50, TABLE_Y+170)], "#f4f1ea"),
           line([(40, TABLE_Y+60), (1040, TABLE_Y+60)], "#e5484d", 16), line([(44, TABLE_Y+100), (1036, TABLE_Y+100)], "#e5484d", 8))
    fr.add(fb, rect(524, TABLE_Y-96, 32, 96, "#ffffff", 7), smooth([(540, TABLE_Y-150), (558, TABLE_Y-112), (540, TABLE_Y-96), (524, TABLE_Y-116)], "#ffb02e"))
    return f, fr


SETS = {"kitchen": kitchen, "room": room, "living": living, "classroom": classroom, "cafe": cafe}
