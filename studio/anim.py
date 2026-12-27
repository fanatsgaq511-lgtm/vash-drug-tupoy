"""Таймлайн эпизода: сцены, ключевые позы, предметы в руках, камера, губы."""
import math

from characters import CHARS, draw_character
from core import FPS, H, W, Frame, xf
from props import draw_fx, draw_prop
from sets import SETS, TABLE_Y

LEAD, TAIL, MOVE = 0.18, 0.3, 0.42
CHAR_DEFAULT = dict(y=1640.0, s=1.3, turn=0.0, lean=0.0, tilt=0.0, expr="neutral", hl=None, hr=None, hla=None, hra=None,
                    hls="fist", hrs="fist", fl=None, fr=None, gaze=(0.0, 0.0), view="front", blush=False,
                    visible=True, crouch=0.0, z=0, armz="auto")
PROP_DEFAULT = dict(x=540.0, y=1000.0, rot=0.0, s=1.0, v="", p=0.0, holder=None, layer="front", visible=True)


def speech_estimate(text):
    letters = sum(ch.isalnum() for ch in text)
    pauses = sum(text.count(c) for c in ".!?…") * 0.16 + text.count(",") * 0.09 + text.count("—") * 0.12
    return round(max(0.7, letters / 13.0 + pauses), 3)


def rest_hand(c, st, side):
    w, leg, s = CHARS[c]["w"], CHARS[c]["leg"], st["s"]
    hip = -240 * leg * 0.95 - 16
    return (st["x"] + side * 140 * w * s, st["y"] + (hip - 248 + 38 + 236) * s)


def _ease(q):
    q = max(0.0, min(1.0, q))
    return q * q * (3 - 2 * q)


def _lerp(a, b, q):
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * q for x, y in zip(a, b))
    return a + (b - a) * q


class Episode:
    def __init__(self, eid, number, title, desc, setting, cast_names):
        self.id, self.number, self.title, self.desc, self.setting = eid, number, title, desc, setting
        self.cast_names = cast_names
        self.state, self.kinds, self.shots = {}, {}, []
        self.cover_at = (0, 0.6)

    def actor(self, name, x, **kw):
        self.state[name] = {**CHAR_DEFAULT, "x": float(x), **kw}
        self.kinds[name] = ("char", name)

    def prop(self, name, kind, **kw):
        self.state[name] = {**PROP_DEFAULT, **kw}
        self.kinds[name] = ("prop", kind)

    def put(self, name, **kw):
        """Мгновенная перестановка между сценами (на монтажной склейке)."""
        self.state[name].update(kw)

    def shot(self, line=None, dur=None, cam=(540, 960, 1.0), do=None, sfx=(), fx=(), action="", face=""):
        """line=(кто, текст, эмоция). do={имя: [(u, {параметры}), ...]}, u — доля сцены (момент прибытия в позу)."""
        do = dict(do or {})
        speaker = None
        if line:
            speaker, text, emo = line
            keys = list(do.get(speaker, []))
            if not any(u == 0 and "expr" in p for u, p in keys):
                keys.insert(0, (0.0, {"expr": emo}))
            do[speaker] = keys
            speech = speech_estimate(text)
            d = max(LEAD + speech + TAIL, dur or 0)
        else:
            speech, d = 0, dur or 1.5
        n = int(round(d * FPS))
        d = n / FPS
        start = {k: dict(v) for k, v in self.state.items()}
        for name, keys in do.items():
            for u, params in sorted(keys, key=lambda k: k[0]):
                for p, val in params.items():
                    self.state[name][p] = val(1.0) if callable(val) else val
        self.shots.append(dict(line=line, dur=d, n=n, speech=speech, cam=cam, do=do, start=start, sfx=list(sfx), fx=list(fx),
                               action=action, face=face, t0=sum(s["dur"] for s in self.shots)))

    # ---------- вычисление состояния ----------
    def value(self, shot, name, u):
        base = shot["start"][name]
        keys = sorted(shot["do"].get(name, []), key=lambda k: k[0])
        st = dict(base)
        if not keys:
            return st
        T = MOVE / shot["dur"]
        params = []
        for _, p in keys:
            params += [k for k in p if k not in params]
        kind = self.kinds[name]
        for p in params:
            prev_u, prev_v = 0.0, base[p]
            for ku, kp in keys:
                if p not in kp:
                    continue
                val = kp[p]
                if callable(val):
                    if u >= ku:
                        st[p] = val(u)
                        prev_u, prev_v = ku, val(u)
                        continue
                    val = val(ku)
                arrive = ku if ku > 0 else T
                begin = max(prev_u, arrive - T)
                numeric = isinstance(val, (int, float, tuple, list)) and not isinstance(val, bool)
                if p in ("hl", "hr") and kind[0] == "char" and (val is None) != (prev_v is None):
                    rest = rest_hand(kind[1], st, -1 if p == "hl" else 1)
                    a, b, numeric = (prev_v or rest), (val or rest), True
                else:
                    a, b = prev_v, val
                    numeric = numeric and isinstance(a, (int, float, tuple, list))
                if u >= arrive:
                    st[p] = val
                elif u >= begin and numeric:
                    st[p] = _lerp(a, b, _ease((u - begin) / max(1e-6, arrive - begin)))
                    break
                elif not numeric and (u >= (arrive - (T * 0.5 if kind[0] == "char" else 1e-6)) or ku == 0):
                    st[p] = val
                else:
                    break
                prev_u, prev_v = arrive, val
        return st

    def camera(self, shot, u):
        cam = shot["cam"]
        if isinstance(cam, list):
            a, b = cam[0], cam[-1]
            q = _ease((u - a[0]) / max(1e-6, b[0] - a[0]))
            cx, cy, z = _lerp(a[1], b[1], q)
        else:
            cx, cy, z = cam
            z *= 1.0 + 0.025 * u
        cx = max(W / 2 / z, min(W - W / 2 / z, cx))
        cy = max(H / 2 / z, min(H - H / 2 / z, cy))
        return (cx, cy, z)

    # ---------- кадр ----------
    def frame(self, si, i, talk=True):
        shot = self.shots[si]
        u = i / max(1, shot["n"] - 1)
        t_local = i / FPS
        t = shot["t0"] + t_local
        states = {name: self.value(shot, name, u) for name in self.state}
        back, front = SETS[self.setting]()
        out = Frame()
        out.extend(back)
        props = {n: s for n, s in states.items() if self.kinds[n][0] == "prop" and s["visible"]}

        def put(layer):
            for n, s in props.items():
                if s["holder"] is None and s["layer"] == layer:
                    draw_prop(out, n, self.kinds[n][1], s, t)

        put("back")
        chars = sorted((n for n in states if self.kinds[n][0] == "char" and states[n]["visible"]), key=lambda n: states[n]["z"])
        arms_front, heads = [], {}
        speaker = shot["line"][0] if shot["line"] else None
        for name in chars:
            st = states[name]
            mouth = None
            if name == speaker:
                a, b = LEAD, LEAD + shot["speech"]
                if a <= t_local <= b:
                    st["tilt"] += math.sin(t_local * 6.5) * 1.6
                    if talk:
                        mouth = viseme(shot["line"][1], (t_local - a) / (b - a), i)
                    else:
                        mouth = "M" if st["expr"] in ("surprised", "scared") else None
            elif speaker and st.get("gaze") == (0.0, 0.0):
                # слушатели переводят взгляд на говорящего
                dx = states[speaker]["x"] - st["x"]
                st["gaze"] = (max(-1.0, min(1.0, dx / 300.0)), 0.0)
            d = draw_character(name, name, st, t, mouth)
            out.extend(d["body"])
            heads[name] = (st["x"], st["y"] + (-240 * CHARS[name]["leg"] * 0.95 - 16 - 248 - 300) * st["s"])
            for tag, side in (("l", "hl"), ("r", "hr")):
                arm = d["arm_" + tag]
                for pn, ps in props.items():
                    if ps["holder"] == f"{name}.{tag}":
                        gx, gy = d["grip"][tag]
                        draw_prop(arm, pn, self.kinds[pn][1], {**ps, "x": gx + ps.get("dx", 0), "y": gy + ps.get("dy", 0)}, t)
                hand_bone, fingers = d["front_" + tag]
                arm.add(hand_bone, *fingers)
                grip_y = d["grip"][tag][1]
                is_front = st["armz"] == "front" or (st["armz"] == "auto" and grip_y < TABLE_Y + 12)
                if is_front:
                    arms_front.append(arm)
                else:
                    out.extend(arm)
        out.extend(front)
        put("front")
        for arm in arms_front:
            out.extend(arm)
        put("top")
        for kind, target, u0, u1 in shot["fx"]:
            if u0 <= u <= u1:
                if isinstance(target, str):
                    hx, hy = heads[target]
                    off = {"sweat": (135, 130), "anger": (110, 70), "question": (120, 40), "exclaim": (120, 30), "idea": (0, -20),
                           "stars": (0, 40), "hearts": (0, 40)}[kind]
                    px, py = hx + off[0], hy + off[1]
                else:
                    px, py = target
                draw_fx(out, f"{si}", kind, px, py, 1.0, t)
        return out, self.camera(shot, u)


def viseme(text, q, i):
    letters = [c for c in text.lower() if c.isalpha() or c in ".,!?…"]
    if not letters:
        return "A"
    step = max(0.0, min(0.999, q))
    c = letters[int(step * len(letters))]
    if c in "ая":
        return "A"
    if c in "оуёю":
        return "O"
    if c in "эе":
        return "E"
    if c in "иый":
        return "I"
    if c in "мпб.,!?…":
        return "M"
    return ("E", "I", "A", "M")[(i // 2) % 4] if c not in "фв" else "I"
