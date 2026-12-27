"""Локальный синтез звуковых эффектов (numpy). Никаких внешних сервисов."""
import os
import wave

import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sfx")
rng = np.random.default_rng(7)


def t(d):
    return np.linspace(0, d, int(SR * d), endpoint=False)


def tone(f0, f1, d, decay=6.0, harm=0.0):
    x = t(d)
    phase = 2 * np.pi * np.cumsum(np.linspace(f0, f1, len(x))) / SR
    y = np.sin(phase) + harm * np.sin(2 * phase) + harm * 0.5 * np.sin(3 * phase)
    return y * np.exp(-decay * x)


def noise(d, decay, smooth=1):
    y = rng.uniform(-1, 1, int(SR * d))
    if smooth > 1:
        y = np.convolve(y, np.ones(smooth) / smooth, mode="same") * np.sqrt(smooth)
    return y * np.exp(-decay * t(d))


def mix(*parts):
    """parts: (смещение_сек, сигнал)."""
    n = max(int(o * SR) + len(s) for o, s in parts)
    y = np.zeros(n)
    for o, s in parts:
        i = int(o * SR)
        y[i:i + len(s)] += s
    return y


def make():
    return {
        "pop": tone(320, 900, 0.12, 18),
        "ding": mix((0, tone(1320, 1320, 0.8, 5)), (0, 0.5 * tone(1980, 1980, 0.6, 7))),
        "bell": mix((0, tone(990, 990, 0.9, 4, 0.3)), (0.22, tone(1180, 1180, 0.8, 4, 0.3))),
        "click": mix((0, noise(0.03, 120)), (0.06, noise(0.03, 120))),
        "splat": mix((0, noise(0.35, 14, 12)), (0, tone(220, 60, 0.25, 12))),
        "crack": mix((0, noise(0.06, 60)), (0.05, noise(0.12, 35, 3)), (0.02, tone(900, 300, 0.08, 40))),
        "whoosh": noise(0.6, 0.5, 18) * np.sin(np.pi * t(0.6) / 0.6),
        "sizzle": noise(1.3, 1.6) * (0.6 + 0.4 * (rng.uniform(0, 1, int(SR * 1.3)) > 0.97)) * 0.5,
        "boom": mix((0, 1.4 * noise(1.1, 3.5, 40)), (0, tone(110, 30, 1.0, 3.5)), (0, 0.6 * noise(0.3, 10))),
        "crash": mix((0, noise(0.5, 7, 3)), (0.05, tone(2400, 1800, 0.3, 14)), (0.12, tone(3100, 2500, 0.25, 16)), (0.1, tone(160, 70, 0.4, 8))),
        "knock": mix((0, tone(190, 120, 0.12, 30, 0.4)), (0.18, tone(190, 120, 0.12, 30, 0.4))),
        "squeak": tone(700, 1300, 0.35, 3, 0.3) * (0.6 + 0.4 * np.sin(2 * np.pi * 28 * t(0.35))),
        "creak": tone(180, 320, 0.8, 1.5, 0.8) * (np.sin(2 * np.pi * 17 * t(0.8)) > 0),
        "scribble": noise(0.55, 1.0, 4) * (np.sin(2 * np.pi * 9 * t(0.55)) > -0.2) * 0.5,
        "zap": tone(1800, 120, 0.3, 6, 0.6) * (rng.uniform(0, 1, int(SR * 0.3)) > 0.2),
        "slurp": noise(0.9, 0.8, 9) * (0.5 + 0.5 * np.sin(2 * np.pi * np.linspace(9, 20, int(SR * 0.9)) * t(0.9))),
        "shutter": mix((0, noise(0.04, 90)), (0.09, noise(0.07, 60, 3))),
        "meow": tone(520, 820, 0.25, 0.5, 0.5).tolist() and mix((0, tone(520, 830, 0.22, 1.0, 0.5)), (0.22, tone(830, 430, 0.45, 3.0, 0.5))),
        "trombone": mix(*[(i * 0.3, tone(f, f * 0.97, 0.3 if i < 3 else 0.75, 1.5, 0.7)) for i, f in enumerate((233, 220, 207, 185))]),
    }


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, y in make().items():
        y = y / max(1e-6, np.max(np.abs(y))) * (0.32 if name in ("sizzle", "scribble", "whoosh", "slurp") else 0.5)
        fade = min(400, len(y))
        y[-fade:] *= np.linspace(1, 0, fade)
        with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((y * 32767).astype("<i2").tobytes())
    print("sfx ok")


if __name__ == "__main__":
    main()
