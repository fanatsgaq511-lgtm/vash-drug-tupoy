"""Сценарии всех серий «Ваш друг тупой»: реплики, действия, эмоции, камера, звуки."""
import math

from anim import Episode
from characters import grip_target

FULL = (540, 960, 1.0)
WIDE = (540, 1050, 1.12)


def G(x, y, a=0, s=1.3):
    """Позиция запястья, при которой кисть берёт предмет точно в точке (x, y)."""
    return grip_target(x, y, a, s)


def cu(x, y=850, z=1.75):
    return (x, y, z)


def hold_r(gx, gy, a=0, **kw):
    return dict(hr=G(gx, gy, a), hra=a, hrs="grip", **kw)


def hold_l(gx, gy, a=180, **kw):
    return dict(hl=G(gx, gy, a), hla=a, hls="grip", **kw)


FREE_L = dict(hl=None, hla=None, hls="fist")
FREE_R = dict(hr=None, hra=None, hrs="fist")


# ────────────────────────────── 1. ЯИЧНИЦА ──────────────────────────────
def egg():
    e = Episode("egg", 1, "Яичница от гения", "Витя готовит завтрак по науке. Наука не выдерживает.", "kitchen", ["vitya", "lyoha", "zina"])
    e.actor("vitya", 390)
    e.actor("lyoha", 850)
    e.actor("zina", 800, visible=False)
    e.prop("cat", "cat", x=110, y=470, s=0.85, layer="back")
    e.prop("pan", "pan", x=560, y=1250, s=1.2)
    e.prop("carton", "carton", x=170, y=1262)
    e.prop("egg", "egg", x=170, y=1225, s=1.25)
    e.prop("splat", "yolk_splat", x=390, y=672, s=1.0, layer="top", visible=False)
    e.prop("fire", "fire", x=550, y=1302, p=0.0, visible=False, layer="front")
    e.prop("smoke", "smoke", x=560, y=1180, v="", visible=False, layer="top")
    e.prop("boom", "burst", x=545, y=1010, v="БАБАХ!", layer="top", visible=False)

    e.shot(("vitya", "Лёха, садись. Сейчас будет завтрак уровня мишлен!", "proud"), cam=[(0, (540, 1000, 1.25)), (1, FULL)],
           do={"vitya": [(0, dict(hr=(690, 880), hrs="thumb", hra=0))]}, sfx=[(0.02, "ding")],
           action="Витя за плитой гордо показывает большой палец. Лёха рядом.", face="гордая улыбка с щербинкой, брови вверх")
    e.shot(("lyoha", "Ты же в прошлый раз сжёг воду.", "sarcastic"), cam=cu(850, 760, 1.6),
           do={"vitya": [(0, FREE_R)]}, action="Крупный план Лёхи.", face="прикрытые веки, ухмылка")
    e.shot(("vitya", "Не сжёг, а выпарил. Это высокая кухня!", "smug"), cam=cu(390, 870, 1.6),
           do={"vitya": [(0, dict(tilt=-6))]}, action="Витя задирает подбородок.", face="самодовольный прищур")
    e.shot(dur=1.5, cam=WIDE, do={"vitya": [(0.3, dict(tilt=0, hl=G(170, 1225, 150), hla=150, hls="open", expr="happy", gaze=(-1, 0.8))),
                                        (0.5, dict(hls="grip")), (0.95, hold_l(250, 900, 180))], "egg": [(0.5, dict(holder="vitya.l"))]},
           sfx=[(0.5, "pop")], action="Витя берёт яйцо из лотка пальцами и торжественно поднимает.", face="восторг")
    e.shot(("vitya", "Смотри, как разбивают яйцо настоящие шефы!", "excited"), cam=cu(360, 850, 1.55),
           do={"vitya": [(0.5, hold_l(250, 870)), (0.93, hold_l(330, 690, 0))]}, action="Витя замахивается яйцом.", face="азарт")
    e.put("egg", visible=False, holder=None)
    e.put("splat", visible=True)
    e.shot(dur=1.4, cam=cu(390, 800, 1.8), do={"vitya": [(0, dict(expr="surprised", hls="open", gaze=(0, -1))), (0.9, FREE_L)]},
           sfx=[(0.0, "splat")], fx=[("stars", "vitya", 0.0, 1.0)], action="Яйцо разбивается о лоб. Желток стекает.", face="шок, глаза вверх на желток")
    e.shot(("lyoha", "Они разбивают о миску, Витя.", "flat"), cam=WIDE, do={"vitya": [(0, dict(expr="confused"))]},
           action="Лёха невозмутимо комментирует.", face="каменное лицо")
    e.shot(("vitya", "Миска для слабаков. Мой лоб — профессиональный инструмент!", "proud"), cam=cu(390, 820, 1.7),
           do={"vitya": [(0, dict(hr=(520, 700), hrs="point", hra=-150))]}, action="Витя стучит пальцем по лбу.", face="полная уверенность")
    e.put("splat", visible=False)
    e.shot(("vitya", "Второе яйцо пойдёт целиком. Скорлупа — это кальций!", "smug"), cam=WIDE,
           do={"vitya": [(0, FREE_R)], "pan": [(0.55, dict(v="shell"))]}, sfx=[(0.55, "crack")],
           fx=[("idea", "vitya", 0.0, 0.5)], action="В сковороду летит яйцо прямо в скорлупе.", face="озарение")
    e.shot(("vitya", "А теперь огонь на максимум. Чем горячее, тем быстрее. Физика!", "excited"), cam=cu(470, 1000, 1.4),
           do={"vitya": [(0.4, dict(hr=G(660, 1322, 40), hra=40, hrs="pinch")), (0.9, dict(hr=G(660, 1322, 100), hra=100))],
               "fire": [(0.62, dict(visible=True, p=1.0))]}, sfx=[(0.6, "whoosh")],
           action="Витя пальцами выкручивает ручку плиты до упора. Вспыхивает пламя.", face="восторг")
    e.put("smoke", visible=True)
    e.shot(("lyoha", "Витя… она горит.", "scared"), cam=cu(850, 720, 1.6), do={"vitya": [(0, FREE_R)]},
           sfx=[(0.1, "sizzle")], fx=[("sweat", "lyoha", 0.0, 1.0)], action="Дым. Лёха в тревоге.", face="расширенные глаза")
    e.shot(("vitya", "Это не горит. Это карамелизуется!", "smug"), cam=WIDE, do={"smoke": [(0, dict(v="dark"))], "fire": [(1, dict(p=1.5))]},
           sfx=[(0.0, "sizzle")], action="Огонь растёт, а Витя доволен.", face="спокойствие среди катастрофы")
    e.put("pan", v="burnt")
    e.put("boom", visible=True, s=0.3)
    e.shot(dur=1.6, cam=FULL, do={"boom": [(0.15, dict(s=1.5))], "vitya": [(0, dict(expr="scared", lean=-12, hl=(120, 850), hr=(660, 820), hls="open", hrs="open"))],
                             "lyoha": [(0, dict(expr="scared", lean=10, x=900))]}, sfx=[(0.0, "boom")],
           action="Взрыв на плите. Оба отшатываются.", face="ужас")
    e.put("boom", visible=False)
    e.put("fire", visible=False)
    e.put("smoke", v="", s=0.6)
    e.shot(("vitya", "Идеально! Яичница хорошей прожарки.", "proud"), cam=[(0, cu(540, 1000, 1.35)), (1, cu(540, 1000, 1.5))],
           do={"vitya": [(0, dict(lean=0, hl=None, hls="fist", **hold_r(733, 1250, 0))), (0.55, hold_r(660, 1090, -8))],
               "pan": [(0.05, dict(holder=None)), (0.55, dict(x=488, y=1114, rot=-8))], "lyoha": [(0, dict(lean=0, x=870))]},
           action="Витя берёт сковороду за ручку и поднимает чёрный комок.", face="гордость")
    e.shot(("lyoha", "Это уголь.", "flat"), cam=cu(870, 720, 1.8), action="Крупный план.", face="усталость")
    e.shot(("vitya", "Вот именно! Я изобрёл топливо. Я миллионер!", "excited"), cam=WIDE, fx=[("idea", "vitya", 0.0, 1.0)], sfx=[(0.0, "ding")],
           action="Витя сияет со сковородой.", face="восторг гения")
    e.put("zina", visible=True, x=830)
    e.put("lyoha", x=950)
    e.shot(("zina", "Миллионер! Ты мне весь потолок закоптил!", "angry"), cam=(640, 1000, 1.2), do={"vitya": [(0.3, dict(expr="scared", x=300))],
           "pan": [(0.3, dict(x=398, y=1114))], "zina": [(0.5, dict(hl=(640, 900), hls="point", hla=200))]}, sfx=[(0.0, "knock")],
           fx=[("anger", "zina", 0.0, 1.0)], action="Появляется закопчённая тётя Зина и тычет пальцем.", face="ярость")
    e.shot(("vitya", "Тётя Зина… это не копоть. Это дизайн.", "embarrassed"), cam=cu(330, 880, 1.6),
           do={"vitya": [(0, dict(blush=True, gaze=(1, 0)))]}, fx=[("sweat", "vitya", 0.0, 1.0)], sfx=[(0.9, "trombone")],
           action="Финальная шутка: Витя краснеет.", face="смущённая улыбка")
    e.shot(dur=1.0, cam=cu(330, 880, 1.8), do={"vitya": [(0, dict(expr="happy", hr=None))]})
    e.cover_at = (11, 0.5)
    return e


# ────────────────────────────── 2. КОМПЬЮТЕР ──────────────────────────────
def pc():
    e = Episode("pc", 2, "Системный администратор от бога", "Браузер завис. Витя знает, как это лечить: молотком.", "room", ["vitya", "lyoha"])
    e.actor("vitya", 280)
    e.actor("lyoha", 890)
    e.prop("mon", "monitor", x=610, y=1163, s=0.86, v="cat", layer="front")
    e.prop("driver", "screwdriver", x=200, y=1295, rot=90, s=1.0)
    e.prop("hammer", "hammer", x=380, y=1295, rot=-90, s=1.1)
    e.prop("tape", "tape", x=900, y=1275, s=0.8)
    e.prop("boom", "burst", x=610, y=1080, v="ДЗЫНЬ!", layer="top", visible=False)
    e.prop("smoke", "smoke", x=620, y=1020, visible=False, layer="top", s=0.7)

    e.shot(("lyoha", "Вить, браузер завис. Глянешь?", "sad"), cam=[(0, FULL), (1, (560, 990, 1.12))], fx=[("question", "lyoha", 0.0, 1.0)],
           do={"lyoha": [(0, dict(hl=(720, 1090), hls="point", hla=190))]}, action="Лёха показывает на монитор с двумя тысячами вкладок.", face="растерянность")
    e.shot(("vitya", "Отойди. Перед тобой системный администратор от бога.", "proud"), cam=cu(280, 870, 1.6),
           do={"lyoha": [(0, FREE_L)], "vitya": [(0, dict(hr=(400, 1130), hrs="thumb", hra=0))]}, sfx=[(0.0, "ding")],
           action="Витя тычет в себя большим пальцем.", face="величие")
    e.shot(("lyoha", "Просто перезагрузи.", "neutral"), cam=cu(890, 740, 1.6), do={"vitya": [(0, FREE_R)]}, action="Лёха даёт разумный совет.", face="спокойствие")
    e.shot(("vitya", "Перезагрузка — для тех, кто боится разобраться.", "smug"), cam=WIDE,
           do={"vitya": [(0, dict(tilt=-7))]}, action="Витя отмахивается.", face="снисхождение")
    e.shot(dur=1.3, cam=(450, 1100, 1.5), do={"vitya": [(0, dict(tilt=0, expr="think", gaze=(-0.6, 1))), (0.4, hold_l(200, 1295, 120)), (0.95, hold_l(330, 1080, 20))],
                                          "driver": [(0.45, dict(holder="vitya.l")), (0.95, dict(rot=50))]}, sfx=[(0.45, "click")],
           action="Витя берёт отвёртку со стола.", face="сосредоточенность")
    e.shot(("vitya", "Сначала выкрутим из него вирус. Вручную!", "excited"), cam=(500, 1070, 1.4),
           do={"vitya": [(0.25, hold_l(450, 1110, 10)), (0.45, hold_l(462, 1090, -20)), (0.65, hold_l(450, 1110, 20)), (0.85, hold_l(462, 1090, -20))],
               "driver": [(0.25, dict(rot=112))], "mon": [(0.8, dict(v="error"))]}, sfx=[(0.3, "click"), (0.6, "click"), (0.8, "zap")],
           action="Витя крутит отвёрткой в корпусе монитора. Экран падает в ошибку.", face="азарт хирурга")
    e.shot(("lyoha", "Там написано: мозг не найден.", "surprised"), cam=(610, 1130, 1.9), do={"vitya": [(0, dict(expr="confused"))]},
           action="Крупно: синий экран.", face="удивление")
    e.shot(("vitya", "Это он про тебя. Не принимай близко к сердцу.", "smug"), cam=cu(300, 880, 1.6), action="Витя невозмутим.", face="сарказм")
    e.shot(dur=1.5, cam=WIDE, do={"vitya": [(0.2, hold_l(200, 1295, 120)), (0.3, dict(hls="open")), (0.55, hold_r(380, 1295, 25)), (0.95, hold_r(440, 930, -35))],
                              "driver": [(0.25, dict(holder=None, x=200, y=1295, rot=90))], "hammer": [(0.6, dict(holder="vitya.r")), (0.95, dict(rot=-25))]},
           sfx=[(0.6, "pop")], action="Кладёт отвёртку, берёт молоток.", face="хитрый прищур")
    e.shot(("vitya", "Вирус сидит внутри. Его надо напугать!", "angry"), cam=(470, 960, 1.35),
           do={"vitya": [(0, FREE_L), (0.6, hold_r(470, 860, -45))], "hammer": [(0.6, dict(rot=-40))]}, action="Молоток над головой.", face="боевая злость")
    e.shot(("lyoha", "Только не молотком!", "scared"), cam=cu(890, 730, 1.7), do={"lyoha": [(0, dict(hl=(720, 930), hr=(1040, 930), hls="open", hrs="open"))]},
           fx=[("exclaim", "lyoha", 0.0, 1.0)], action="Лёха машет руками.", face="паника")
    e.shot(dur=0.9, cam=(540, 1050, 1.3), do={"vitya": [(0.45, hold_r(520, 1010, 30, lean=10))], "hammer": [(0.45, dict(rot=62))], "lyoha": [(0, FREE_L), (0, FREE_R)],
                                          "mon": [(0.45, dict(v="broken"))], "boom": [(0.5, dict(visible=True))]}, sfx=[(0.45, "crash")],
           action="Удар молотком точно в экран. Трещины.", face="восторг")
    e.put("boom", visible=False)
    e.put("smoke", visible=True)
    e.shot(("vitya", "Всё! Браузер больше не зависает.", "proud"), cam=WIDE, do={"vitya": [(0, dict(lean=0, **hold_r(440, 1150, 20)))], "hammer": [(0.3, dict(rot=30))]},
           sfx=[(0.0, "ding")], action="Монитор дымится. Витя доволен.", face="триумф")
    e.shot(("lyoha", "Он больше не существует.", "flat"), cam=cu(890, 740, 1.6), do={"lyoha": [(0, dict(tilt=6))]}, action="Лёха смотрит на обломки.", face="пустой взгляд")
    e.shot(("vitya", "Нет компьютера — нет проблем. Это оптимизация.", "smug"), cam=cu(300, 870, 1.5), do={"lyoha": [(0, dict(tilt=0))]},
           action="Витя объясняет теорию.", face="мудрость")
    e.shot(("vitya", "Замотаю скотчем, и будет как новый!", "happy"), cam=(600, 1080, 1.35),
           do={"vitya": [(0.1, hold_r(380, 1295, 60)), (0.2, dict(hrs="open")), (0.5, hold_l(600, 1100, 0))], "hammer": [(0.15, dict(holder=None, x=380, y=1295, rot=-90))],
               "tape": [(0.5, dict(holder="vitya.l"))]}, sfx=[(0.55, "scribble")], action="Откладывает молоток и прикладывает скотч к экрану.", face="радость")
    e.shot(("lyoha", "Кстати, Вить. Это твой компьютер. Мой дома.", "smug"), cam=[(0, cu(890, 750, 1.5)), (1, cu(890, 730, 1.85))],
           do={"vitya": [(0.4, dict(expr="surprised", gaze=(1, 0)))]}, action="Неожиданный поворот.", face="довольная ухмылка")
    e.shot(dur=1.3, cam=cu(300, 830, 2.0), do={"vitya": [(0, dict(expr="scared", gaze=(0, 0)))], "tape": [(0, dict(holder=None, x=900, y=1275, visible=False))]},
           sfx=[(0.1, "trombone")], fx=[("sweat", "vitya", 0.0, 1.0)], action="До Вити доходит.", face="ужас осознания")
    e.shot(("vitya", "ЛЁХА! Срочно перезагрузи его!", "scared"), cam=(440, 960, 1.3),
           do={"vitya": [(0, dict(hl=(60, 800), hr=(500, 800), hls="open", hrs="open", hla=-100, hra=-80))]}, fx=[("exclaim", "vitya", 0.0, 1.0)],
           action="Витя хватается за голову.", face="паника")
    e.shot(dur=1.1, cam=FULL, do={"lyoha": [(0, dict(expr="happy"))]}, sfx=[(0.0, "ding")])
    e.cover_at = (10, 0.8)
    return e


# ────────────────────────────── 3. МЕБЕЛЬ ──────────────────────────────
def shelf():
    e = Episode("shelf", 3, "Инструкция для слабаков", "Стул из сорока восьми деталей, ноль инструкций и один гений.", "living", ["vitya", "lyoha", "zina"])
    e.actor("vitya", 270)
    e.actor("lyoha", 740)
    e.actor("zina", 915, visible=False, z=-1, s=1.15)
    e.prop("door", "door", x=900, y=1600, p=0.0, layer="back")
    e.prop("box", "box", x=530, y=1700, s=1.0)
    e.prop("manual", "manual", x=600, y=1150, s=0.95, holder="lyoha.l")
    e.prop("heap", "heap", x=470, y=1700, visible=False)
    e.prop("stool", "stool", x=480, y=1700, visible=False, p=0.0)
    e.prop("hammer", "hammer", x=110, y=1640, rot=-80, s=1.0)
    e.prop("boom", "burst", x=480, y=1420, v="ХРЯСЬ!", layer="top", visible=False)
    e.put("lyoha", **hold_l(640, 1170, 180))
    W2 = (540, 1150, 1.08)

    e.shot(("lyoha", "Тут сорок восемь деталей. Давай по инструкции.", "neutral"), cam=W2, sfx=[(0.0, "pop")],
           action="Лёха держит инструкцию, на полу коробка с мебелью.", face="деловитость")
    e.shot(("vitya", "Инструкция — это просто чьё-то мнение.", "smug"), cam=cu(270, 880, 1.6), do={"vitya": [(0, dict(hr=(420, 930), hrs="open", hra=-30))]},
           action="Витя философски разводит рукой.", face="мудрец")
    e.shot(dur=1.7, cam=W2, do={"vitya": [(0.25, hold_r(590, 1170, 10, lean=8, x=330)), (0.6, hold_r(480, 880, -50, lean=-6)), (0.75, dict(hrs="open", hr=(600, 760)))],
                             "manual": [(0.28, dict(holder="vitya.r")), (0.62, dict(holder=None, x=600, y=880, rot=20)), (0.99, dict(x=1200, y=300, rot=400))],
                             "lyoha": [(0.35, dict(expr="surprised", **FREE_L))]},
           sfx=[(0.6, "whoosh")], action="Витя выхватывает инструкцию и выбрасывает за кадр.", face="дерзость")
    e.shot(("vitya", "Настоящий мастер чувствует дерево руками!", "proud"), cam=cu(300, 900, 1.5),
           do={"vitya": [(0, dict(lean=0, hl=(140, 1100), hr=(460, 1100), hls="open", hrs="open", hla=-80, hra=-100, x=270))], "manual": [(0, dict(visible=False))]},
           action="Витя шевелит пальцами перед лицом.", face="вдохновение")
    e.put("box", visible=False)
    e.put("heap", visible=True)
    e.shot(dur=2.2, cam=(440, 1300, 1.35), do={"vitya": [(0, dict(expr="angry", crouch=80, lean=12, x=250, **FREE_L)), (0.2, hold_r(380, 1330, -40)), (0.38, hold_r(430, 1520, 40)), (0.54, hold_r(380, 1330, -40)),
                                                     (0.7, hold_r(430, 1520, 40)), (0.84, hold_r(380, 1330, -40)), (0.98, hold_r(430, 1520, 40))]},
           sfx=[(0.38, "knock"), (0.7, "knock"), (0.98, "knock")], action="Витя присел и яростно колотит молотком по доскам.", face="свирепая сосредоточенность")
    e.put("hammer", visible=False)
    e.put("heap", visible=False)
    e.put("stool", visible=True)
    e.put("vitya", crouch=0, lean=0, hr=None, hra=None, hrs="fist", x=200)
    e.put("lyoha", x=820)
    e.shot(("vitya", "Готово! Дизайнерский стул. Швеция плачет!", "excited"), cam=W2, sfx=[(0.0, "ding")],
           do={"vitya": [(0, dict(hr=(440, 1180), hrs="open", hra=20))]}, fx=[("idea", "vitya", 0.0, 0.7)], action="Посреди комнаты — кривое нечто.", face="триумф")
    e.shot(("lyoha", "Она плачет по другой причине.", "sarcastic"), cam=cu(820, 740, 1.6), do={"vitya": [(0, FREE_R)]}, action="Крупный план Лёхи.", face="скепсис")
    e.shot(("lyoha", "И куда делись двадцать шурупов?", "confused"), cam=(600, 1150, 1.2), fx=[("question", "lyoha", 0.0, 1.0)],
           do={"lyoha": [(0, dict(hr=(1000, 950), hrs="open"))]}, action="Лёха разводит рукой.", face="недоумение")
    e.shot(("vitya", "Это бонус от производителя. За мой талант!", "smug"), cam=cu(250, 880, 1.6), do={"lyoha": [(0, FREE_R)]}, action="Витя объясняет.", face="самодовольство")
    e.shot(("vitya", "Смотри, выдержит даже гения!", "happy"), cam=(500, 1200, 1.15),
           do={"vitya": [(0.75, dict(x=430, crouch=92, fl=(350, 1680), fr=(540, 1680)))], "stool": [(0.9, dict(p=0.4))]},
           sfx=[(0.75, "squeak")], action="Витя осторожно садится на творение.", face="блаженство")
    e.shot(dur=1.3, cam=(500, 1250, 1.2), do={"stool": [(0, dict(p=1.0))], "vitya": [(0, dict(expr="scared", hl=(200, 1000), hr=(660, 1000), hls="open", hrs="open"))]},
           sfx=[(0.1, "squeak"), (0.6, "squeak")], action="Стул опасно шатается.", face="страх")
    e.put("stool", visible=False)
    e.put("heap", visible=True)
    e.put("boom", visible=True, s=0.3)
    e.shot(dur=1.3, cam=(500, 1230, 1.15), do={"boom": [(0.2, dict(s=1.2))], "vitya": [(0, dict(y=1850, lean=-32, crouch=100, fl=(200, 1620), fr=(720, 1640), hl=(130, 1280), hr=(750, 1300)))]},
           sfx=[(0.0, "crash")], action="Стул разваливается, Витя падает в кучу досок.", face="ужас")
    e.put("boom", visible=False)
    e.shot(("vitya", "Он не сломался. Он перешёл в режим ковра.", "smug"), cam=(440, 1290, 1.45),
           do={"vitya": [(0, dict(hr=(620, 1270), hrs="point", hra=-60, hl=None, hls="fist"))]}, fx=[("stars", "vitya", 0.0, 1.0)],
           action="Лёжа в обломках, Витя поднимает палец.", face="невозмутимость")
    e.shot(dur=1.8, cam=W2, do={"vitya": [(0, dict(expr="surprised", gaze=(1, 0), hr=None, hrs="fist", hra=None))],
                             "lyoha": [(0.45, dict(x=780, hr=G(1008, 1210, 0), hra=0, hrs="grip", gaze=(1, 0))), (0.95, dict(hr=G(825, 1210, 0)))],
                             "door": [(0.5, dict(p=0.0)), (0.95, dict(p=0.92))]}, sfx=[(0.02, "knock"), (0.2, "knock"), (0.55, "creak")],
           action="Стук в дверь. Лёха берётся за ручку и открывает.", face="настороженность")
    e.put("zina", visible=True)
    e.put("lyoha", x=580, hr=None, hra=None, hrs="fist", gaze=(0, 0))
    e.shot(("zina", "Витя, у меня с балкона стул пропал. Это не он?", "angry"), cam=(700, 1100, 1.3), fx=[("anger", "zina", 0.0, 1.0)],
           action="В дверях тётя Зина в бигуди.", face="подозрение и гнев")
    e.shot(("vitya", "Это уже не стул. Это конструктор. Забирайте бесплатно!", "embarrassed"), cam=(380, 1290, 1.45),
           do={"vitya": [(0, dict(blush=True, hr=(640, 1330), hrs="open"))]}, fx=[("sweat", "vitya", 0.0, 1.0)], sfx=[(0.92, "trombone")],
           action="Финальная шутка из-под обломков.", face="жалкая улыбка")
    e.shot(dur=1.2, cam=(700, 1100, 1.35), do={"zina": [(0, dict(expr="flat"))]}, fx=[("anger", "zina", 0.0, 1.0)])
    e.cover_at = (5, 0.6)
    return e


# ────────────────────────────── 4. УРОК МАТЕМАТИКИ ──────────────────────────────
GLYPHS = {
    "2": [[(0, .2), (.3, 0), (.75, 0), (1, .25), (.75, .5), (0, 1), (1, 1)]],
    "+": [[(0, .55), (1, .55)], [(.5, .2), (.5, .9)]],
    "=": [[(0, .4), (1, .4)], [(0, .72), (1, .72)]],
    "5": [[(1, 0), (.1, 0), (.05, .45), (.7, .42), (1, .65), (.85, .95), (.45, 1), (0, .9)]],
}


def board_strokes(text="2+2=5", x=455, y=885, w=42, h=105, gap=22):
    out = []
    for i, ch in enumerate(text):
        for st in GLYPHS[ch]:
            ox = x + i * (w + gap)
            pts = []
            for a, b in zip(st, st[1:]):  # дробим отрезки, чтобы след рос плавно
                for k in range(4):
                    pts.append((ox + (a[0] + (b[0]-a[0])*k/4)*w, y + (a[1] + (b[1]-a[1])*k/4)*h))
            pts.append((ox + st[-1][0]*w, y + st[-1][1]*h))
            out.append(pts)
    return out


def math_class():
    e = Episode("math", 4, "Профессор Витя", "Два плюс два равно пять, и у Вити есть доказательство.", "classroom", ["vitya", "lyoha", "zina"])
    e.actor("vitya", 255)
    e.actor("lyoha", 880)
    e.actor("zina", 790, visible=False)
    strokes = board_strokes()
    for i, pts in enumerate(strokes):
        e.prop(f"w{i}", "stroke", pts=pts, p=0.0, layer="back", x=0.0, y=0.0)
    e.prop("chalk", "chalk", x=450, y=1180, rot=20, layer="front")
    e.prop("cat", "cat", x=660, y=1680, visible=False, s=1.2)
    lengths = [sum(math.dist(a, b) for a, b in zip(p, p[1:])) for p in strokes]
    total = sum(lengths)
    T0, T1 = 0.16, 0.92

    def progress(u, i):
        done = max(0.0, min(1.0, (u - T0) / (T1 - T0))) * total
        return max(0.0, min(1.0, (done - sum(lengths[:i])) / lengths[i]))

    def pen(u):
        done = max(0.0, min(0.999999, (u - T0) / (T1 - T0))) * total
        for pts, ln in zip(strokes, lengths):
            if done <= ln:
                n = int(done / ln * (len(pts) - 1))
                return pts[min(len(pts)-1, n + 1)]
            done -= ln
        return strokes[-1][-1]

    def grip(u):
        x, y = pen(u)
        return G(x - 9, y + 24, 0)

    chalk_at = lambda x, y: hold_r(x, y, 0)

    e.shot(("vitya", "Внимание, класс! Сегодня я научу вас математике.", "proud"), cam=WIDE, sfx=[(0.0, "bell")],
           do={"vitya": [(0, dict(hr=(470, 850), hrs="point", hra=-60))]}, action="Витя у доски, палец вверх.", face="профессорская важность")
    e.shot(("lyoha", "Класс — это я один.", "flat"), cam=cu(880, 740, 1.6), do={"vitya": [(0, FREE_R)]}, action="Единственный ученик.", face="скука")
    e.shot(dur=1.2, cam=(450, 1050, 1.35), do={"vitya": [(0, dict(expr="think", gaze=(1, 0.7))), (0.55, chalk_at(450, 1180))], "chalk": [(0.6, dict(holder="vitya.r"))]},
           sfx=[(0.6, "click")], action="Витя берёт мел пальцами.", face="задумчивость")
    do = {"vitya": [(0, dict(expr="think", hrs="pinch", hra=0, gaze=(1, 0.3))), (T0, dict(hr=grip(T0))), (T0 + 0.001, dict(hr=grip))]}
    for i in range(len(strokes)):
        do[f"w{i}"] = [(0.0, dict(p=(lambda i: lambda u: progress(u, i))(i)))]
    e.shot(("vitya", "Записываем крупно: два плюс два равно… пять!", "think"), dur=5.2, cam=(470, 990, 1.3), do=do,
           sfx=[(0.18, "scribble"), (0.36, "scribble"), (0.55, "scribble"), (0.74, "scribble")], action="Витя пишет мелом: 2+2=5. Мел касается доски и оставляет след.", face="язык мысли, взгляд на мел")
    for i in range(len(strokes)):
        e.put(f"w{i}", p=1.0)
    e.shot(("lyoha", "Четыре, Витя. Там четыре.", "confused"), cam=(620, 960, 1.15), do={"lyoha": [(0, dict(hl=(720, 930), hls="point", hla=185))],
           "vitya": [(0.25, dict(expr="smug", gaze=(1, 0), **hold_r(440, 1150, 0)))]}, action="Лёха указывает на доску.", face="недоумение")
    e.shot(("vitya", "Четыре — это для обычных людей. У меня есть доказательство.", "smug"), cam=cu(270, 860, 1.6), do={"lyoha": [(0, FREE_L)]},
           action="Витя прищуривается.", face="заговорщик")
    e.shot(("vitya", "Берём двух котов и ещё двух котов. Считай!", "excited"), cam=WIDE, do={"vitya": [(0, dict(hl=(110, 880), hls="open", hla=-120))]},
           action="Витя начинает опыт.", face="азарт учёного")
    e.shot(("lyoha", "Будет четыре кота.", "flat"), cam=cu(880, 740, 1.6), do={"vitya": [(0, FREE_L)]}, action="Лёха считает.", face="терпение на исходе")
    e.put("cat", visible=True, x=1250)
    e.shot(dur=1.6, cam=FULL, do={"cat": [(0.8, dict(x=600))], "vitya": [(0.6, dict(expr="surprised", gaze=(1, 1)))], "lyoha": [(0.6, dict(expr="surprised", gaze=(-1, 1)))]},
           sfx=[(0.3, "meow")], action="В класс въезжает кот.", face="изумление")
    e.shot(("vitya", "А вот и пятый! Наука доказана!", "excited"), cam=(480, 1100, 1.15), do={"vitya": [(0, dict(hl=(520, 1300), hls="point", hla=50, lean=6))]},
           sfx=[(0.0, "ding")], fx=[("idea", "vitya", 0.0, 1.0)], action="Витя торжественно показывает на кота.", face="ликование")
    e.shot(("lyoha", "Первых четырёх ты тоже не принёс.", "sarcastic"), cam=cu(880, 740, 1.6), do={"vitya": [(0, dict(lean=0, **FREE_L))]},
           action="Разумное замечание.", face="сарказм")
    e.shot(("vitya", "Они в уме. Ум — это тоже помещение!", "smug"), cam=cu(270, 850, 1.7), action="Витя стучит себя по лбу.", face="гений",
           sfx=[(0.3, "knock")])
    e.put("zina", visible=True, x=1300)
    e.shot(dur=1.2, cam=FULL, do={"zina": [(0.9, dict(x=640, expr="angry", s=1.1))], "lyoha": [(0.9, dict(x=950, s=1.15))], "cat": [(0.5, dict(v="shock", x=470))]},
           sfx=[(0.0, "knock")], action="Врывается хозяйка кота.", face="гнев")
    e.shot(("zina", "Это не пятый. Это мой Барсик. И он вам не цифра!", "angry"), cam=(600, 1080, 1.25), fx=[("anger", "zina", 0.0, 1.0)],
           do={"zina": [(0, dict(hl=(480, 1020), hls="point", hla=180))]}, action="Тётя Зина защищает кота.", face="ярость")
    e.shot(("vitya", "Тогда два плюс два равно четыре… и один Барсик.", "confused"), cam=cu(300, 870, 1.55), do={"zina": [(0, FREE_L)]},
           fx=[("sweat", "vitya", 0.0, 1.0)], action="Теория трещит.", face="растерянность")
    e.shot(("lyoha", "Нобелевская премия уже близко.", "smug"), cam=WIDE, action="Ирония.", face="ухмылка")
    e.shot(("vitya", "Знаю. Уже глажу кепку!", "proud"), cam=cu(270, 830, 1.8), do={"vitya": [(0.6, dict(hl=(170, 640), hls="open", hla=-20))]},
           sfx=[(0.95, "trombone")], action="Финальная шутка: Витя поглаживает кепку.", face="абсолютное счастье")
    e.shot(dur=1.1, cam=FULL, do={"cat": [(0, dict(v=""))]}, sfx=[(0.2, "meow")])
    e.cover_at = (3, 0.99)
    return e


# ────────────────────────────── 5. СВИДАНИЕ ──────────────────────────────
def date():
    e = Episode("date", 5, "Свидание с умным телефоном", "Витя производит впечатление на Машу. Впечатление остаётся надолго.", "cafe", ["vitya", "masha", "gena"])
    e.actor("vitya", 265)
    e.actor("masha", 815, s=1.25)
    e.actor("gena", 545, visible=False, z=-1, s=1.2)
    e.prop("cactus", "flowers", x=420, y=1140, v="cactus", holder="vitya.r")
    e.prop("glass", "glass", x=560, y=1252, p=0.85, v="")
    e.prop("plate", "plate", x=400, y=1302, v="cake", s=0.8)
    e.prop("shot", "polaroid", x=650, y=800, rot=5, s=0.1, visible=False, layer="top")
    e.prop("phone", "phone", x=150, y=1280, rot=90, v="dark", s=0.9)
    e.put("vitya", **hold_r(440, 1140, 0))

    e.shot(("vitya", "Маша, это тебе. Цветы, которые не вянут!", "happy"), cam=[(0, (480, 1040, 1.35)), (1, FULL)],
           do={"vitya": [(0.8, hold_r(550, 1080, 0, lean=7))]}, sfx=[(0.0, "ding")], fx=[("hearts", "vitya", 0.0, 1.0)],
           action="Витя протягивает букет — это кактус.", face="влюблённая улыбка")
    e.shot(dur=0.9, cam=(540, 1050, 1.25), do={"masha": [(0.55, hold_l(555, 1085, 180, lean=-6))], "cactus": [(0.65, dict(holder="masha.l"))]},
           sfx=[(0.65, "pop")], action="Маша берёт горшочек из его руки.", face="любопытство")
    e.shot(("masha", "Это кактус.", "flat"), cam=cu(760, 900, 1.6), do={"vitya": [(0, dict(lean=0, **FREE_R))], "masha": [(0.5, hold_l(680, 1100, 180, lean=0))]},
           action="Маша разглядывает подарок.", face="ровный взгляд")
    e.shot(("vitya", "Как и мои чувства. Колючие, зато навсегда!", "proud"), cam=cu(270, 870, 1.6), do={"vitya": [(0, dict(hl=(290, 1140), hls="open", hla=-30))]},
           action="Рука на сердце.", face="пафос")
    e.shot(("masha", "Ладно. А чем ты вообще занимаешься?", "think"), cam=WIDE,
           do={"vitya": [(0, FREE_L)], "masha": [(0.3, hold_l(690, 1200, 180))], "cactus": [(0.45, dict(holder=None, x=690, y=1250))]},
           action="Маша ставит кактус на стол.", face="вежливый интерес")
    e.shot(dur=1.3, cam=(420, 1100, 1.35), do={"masha": [(0, FREE_L)], "vitya": [(0, dict(expr="smug")), (0.45, hold_l(150, 1280, 140)), (0.95, hold_l(130, 900, 180))],
                                          "phone": [(0.5, dict(holder="vitya.l")), (0.95, dict(rot=-6, v="camera"))]}, sfx=[(0.5, "click")],
           action="Витя берёт телефон и поднимает для селфи.", face="хитрость")
    e.shot(("vitya", "Я эксперт по смартфонам. Селфи на память, улыбаемся!", "excited"), cam=(400, 940, 1.35),
           do={"vitya": [(0, dict(gaze=(-1, 0)))]}, action="Витя целится телефоном.", face="широкая улыбка")
    e.put("phone", v="photo")
    e.put("shot", visible=True)
    e.shot(("masha", "Ты сфоткал только свой лоб.", "sarcastic"), cam=FULL, do={"shot": [(0.3, dict(s=1.0))]}, sfx=[(0.0, "shutter")],
           action="Крупно всплывает снимок: только лоб и кепка.", face="сарказм")
    e.put("shot", visible=False)
    e.shot(("vitya", "Это лучшая часть кадра. Там мозг!", "smug"), cam=cu(290, 860, 1.6), do={"vitya": [(0, dict(gaze=(0, 0)))]}, action="Витя объясняет композицию.", face="гордость")
    e.shot(("vitya", "А ещё я знаток этикета. Смотри и учись.", "proud"), cam=WIDE,
           do={"vitya": [(0.25, hold_l(150, 1280, 140)), (0.4, dict(hls="open")), (0.85, hold_r(560, 1252, 0))], "phone": [(0.3, dict(holder=None, x=150, y=1280, rot=90, v="dark"))],
               "glass": [(0.9, dict(holder="vitya.r"))]}, action="Кладёт телефон, берёт стакан.", face="аристократ")
    e.shot(dur=2.0, cam=cu(330, 900, 1.7), do={"vitya": [(0, dict(expr="happy", **FREE_L)), (0.35, hold_r(360, 935, -15, tilt=-10)), (0.8, hold_r(350, 920, -35, tilt=-18)), ],
                                          "glass": [(0.35, dict(rot=-35)), (0.8, dict(rot=-60, p=0.02))]}, sfx=[(0.38, "slurp")],
           action="Подносит стакан ко рту и выпивает до дна.", face="блаженство")
    e.shot(("masha", "Это был мой сок.", "angry"), cam=cu(810, 880, 1.6), do={"vitya": [(0.3, dict(tilt=0, **hold_r(560, 1252, 0)))], "glass": [(0.35, dict(rot=0))]},
           fx=[("anger", "masha", 0.0, 1.0)], action="Маша недовольна.", face="злость")
    e.shot(("vitya", "Я проверял, не отравлен ли. Не благодари!", "smug"), cam=(380, 1000, 1.35),
           do={"glass": [(0.15, dict(holder=None, x=560, y=1252))], "vitya": [(0.3, dict(hr=(470, 900), hrs="thumb", hra=0))]}, action="Ставит пустой стакан, показывает большой палец.", face="рыцарь")
    e.put("gena", visible=True)
    e.put("masha", x=865)
    e.put("cactus", x=740)
    e.shot(dur=0.9, cam=FULL, do={"vitya": [(0, dict(**FREE_R)), (0.5, dict(expr="surprised", x=225))], "gena": [(0, dict(expr="neutral"))]}, sfx=[(0.0, "bell")],
           action="Появляется официант Гена.", face="ожидание")
    e.shot(("gena", "С вас три тысячи рублей.", "flat"), cam=cu(545, 790, 1.6), action="Гена предъявляет счёт.", face="усы и равнодушие")
    e.shot(("vitya", "Легко! Телефон, оплати!", "excited"), cam=(400, 1000, 1.3),
           do={"vitya": [(0.35, hold_l(150, 1280, 140)), (0.75, hold_l(150, 920, 180))], "phone": [(0.4, dict(holder="vitya.l")), (0.75, dict(rot=0)), (0.9, dict(v="torch"))]},
           sfx=[(0.9, "click")], action="Витя командует телефону.", face="щедрость")
    e.shot(("vitya", "…Он включил фонарик.", "embarrassed"), cam=(180, 920, 2.1), do={"vitya": [(0, dict(blush=True))]}, sfx=[(0.0, "trombone")],
           action="Крупно: телефон светит фонариком.", face="конфуз")
    e.shot(("gena", "Фонариками не берём.", "flat"), cam=cu(545, 790, 1.7), action="Гена непреклонен.", face="невозмутимость")
    e.shot(("masha", "Ладно, я сама заплачу.", "sad"), cam=cu(810, 880, 1.55), action="Маша вздыхает.", face="усталость")
    e.shot(("vitya", "Видал, Гена? Мой план сработал!", "smug"), cam=WIDE, fx=[("idea", "vitya", 0.0, 1.0)], sfx=[(0.0, "ding")],
           do={"vitya": [(0, dict(hr=(480, 950), hrs="point", hra=-20))]}, action="Витя подмигивает официанту.", face="победитель")
    e.shot(("gena", "Посуду будете мыть вы. Стратег.", "smug"), cam=(480, 900, 1.35), do={"vitya": [(0.6, dict(expr="surprised", **FREE_R))]},
           action="Неожиданная финальная шутка.", face="довольный Гена")
    e.shot(dur=1.3, cam=cu(260, 830, 1.9), do={"vitya": [(0, dict(expr="scared", gaze=(1, 0)))]}, fx=[("sweat", "vitya", 0.0, 1.0)], sfx=[(0.1, "trombone")])
    e.cover_at = (0, 0.85)
    return e


ALL = [egg, pc, shelf, math_class, date]
