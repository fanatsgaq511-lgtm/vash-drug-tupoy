"""Быстрый векторный рендер кадров (Skia) в H.264 и сборка манифеста серии.

python3 studio/render.py sheet egg        — контактный лист для проверки
python3 studio/render.py video egg        — мастер-видео, манифест, обложка
"""
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import skia

from anim import LEAD
from characters import CHARS
from core import FPS, H, ROOT, W
from episodes import ALL

FFMPEG = shutil.which("ffmpeg") or os.path.join(ROOT, "node_modules", "ffmpeg-static", "ffmpeg")
ASSETS = os.path.join(ROOT, "assets", "episodes")


def _color(hex_, alpha=1.0):
    h = hex_.lstrip("#")
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255 * alpha))


_paints = {}


def _paint(color, alpha, width=None):
    key = (color, alpha, width)
    p = _paints.get(key)
    if p is None:
        p = skia.Paint(AntiAlias=True, Color=_color(color, alpha))
        if width is not None:
            p.setStyle(skia.Paint.kStroke_Style)
            p.setStrokeWidth(width)
            p.setStrokeJoin(skia.Paint.kRound_Join)
            p.setStrokeCap(skia.Paint.kRound_Cap)
        _paints[key] = p
    return p


def draw(canvas, frame, cam, scale=1.0):
    cx, cy, z = cam
    canvas.clear(skia.ColorBLACK)
    canvas.save()
    canvas.scale(scale, scale)
    canvas.translate(W / 2, H / 2)
    canvas.scale(z, z)
    canvas.translate(-cx, -cy)
    for _, sh, _, m in frame.items:
        canvas.save()
        canvas.concat(skia.Matrix.MakeAll(m[0], m[2], m[4], m[1], m[3], m[5], 0, 0, 1))
        path = sh.path()
        if sh.fill:
            canvas.drawPath(path, _paint(sh.fill, sh.alpha))
        if sh.stroke and sh.width:
            canvas.drawPath(path, _paint(sh.stroke, sh.alpha, sh.width))
        canvas.restore()
    canvas.restore()


class Encoder:
    def __init__(self, path, crf=26):
        self.p = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                                   "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p",
                                   "-g", "48", "-threads", "2", "-movflags", "+faststart", path], stdin=subprocess.PIPE)

    def write(self, data):
        self.p.stdin.write(data)

    def close(self):
        self.p.stdin.close()
        if self.p.wait():
            raise RuntimeError("ffmpeg failed")


def manifest(ep):
    segs, q = [], 0
    for i, s in enumerate(ep.shots):
        seg = {"index": i, "start": round(s["t0"] * FPS), "frames": s["n"], "action": s["action"], "face": s["face"], "line": None,
               "sfx": [{"name": n, "at": round(u * s["dur"], 3)} for u, n in s["sfx"]]}
        if s["line"]:
            who, text, emo = s["line"]
            seg["line"] = {"speaker": who, "text": text, "emotion": emo, "lead": LEAD, "speech": s["speech"], "quietStart": q}
            q += s["n"]
        segs.append(seg)
    frames = sum(s["n"] for s in ep.shots)
    return {"id": ep.id, "number": ep.number, "title": ep.title, "description": ep.desc, "fps": FPS, "width": W, "height": H,
            "duration": round(frames / FPS, 2), "cast": [{"id": c, **{k: CHARS[c][k] for k in ("name", "role", "voice", "voiceName", "color")}} for c in ep.cast_names],
            "segments": segs}


def render_video(ep):
    out = os.path.join(ASSETS, ep.id)
    os.makedirs(out, exist_ok=True)
    surface = skia.Surface(W, H)
    canvas = surface.getCanvas()
    talk = Encoder(os.path.join(out, "talk.mp4"))
    quiet = Encoder(os.path.join(out, "quiet.mp4"))
    for si, s in enumerate(ep.shots):
        for i in range(s["n"]):
            fr, cam = ep.frame(si, i, True)
            draw(canvas, fr, cam)
            data = surface.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()
            talk.write(data)
            if s["line"]:
                t = i / FPS
                if LEAD <= t <= LEAD + s["speech"]:
                    fr, cam = ep.frame(si, i, False)
                    draw(canvas, fr, cam)
                    data = surface.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()
                quiet.write(data)
    talk.close()
    quiet.close()
    man = manifest(ep)
    with open(os.path.join(out, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(man, fh, ensure_ascii=False, indent=1)
    cover(ep)
    print(ep.id, man["duration"], "s", len(ep.shots), "shots", flush=True)


def cover(ep):
    si, u = ep.cover_at
    fr, cam = ep.frame(si, int(u * (ep.shots[si]["n"] - 1)), True)
    surface = skia.Surface(540, 960)
    draw(surface.getCanvas(), fr, cam, 0.5)
    os.makedirs(os.path.join(ROOT, "public", "episodes", ep.id), exist_ok=True)
    surface.makeImageSnapshot().save(os.path.join(ROOT, "public", "episodes", ep.id, "cover.jpg"), skia.kJPEG, 90)


def sheet(ep, path, us=(0.6,), cols=7):
    tiles = [(si, u) for si in range(len(ep.shots)) for u in us]
    tw, th = 270, 480
    rows = (len(tiles) + cols - 1) // cols
    big = skia.Surface(tw * cols, th * rows)
    bc = big.getCanvas()
    small = skia.Surface(tw, th)
    font = skia.Font(skia.Typeface(), 22)
    for k, (si, u) in enumerate(tiles):
        fr, cam = ep.frame(si, int(u * (ep.shots[si]["n"] - 1)), True)
        draw(small.getCanvas(), fr, cam, tw / W)
        x, y = (k % cols) * tw, (k // cols) * th
        bc.drawImage(small.makeImageSnapshot(), x, y)
        bc.drawRect(skia.Rect.MakeXYWH(x, y, 40, 26), skia.Paint(Color=skia.ColorWHITE))
        bc.drawString(str(si), x + 6, y + 21, font, skia.Paint(Color=skia.ColorBLACK))
    big.makeImageSnapshot().save(path, skia.kPNG)


if __name__ == "__main__":
    mode = sys.argv[1]
    for make in ALL:
        ep = make()
        if len(sys.argv) > 2 and ep.id not in sys.argv[2:]:
            continue
        if mode == "sheet":
            sheet(ep, f"/tmp/sheet_{ep.id}.png")
            print(ep.id, sum(s["dur"] for s in ep.shots))
        else:
            render_video(ep)
