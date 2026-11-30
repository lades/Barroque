"""Small synthesised jingles and beeps (no external file, no copyright).

The BUSY Bar plays raw PCM: signed 16-bit, mono, 44.1 kHz (.snd files).
`wav_preview` also builds a real WAV (with a RIFF header) to listen to on a computer.
"""

from __future__ import annotations

import io
import math
import random
import sys
import wave
from array import array
from typing import Callable

RATE = 44100
AMP = 0.33

def _tone(freq: float, dur: float, wave_kind: str = "sine", decay: float = 0.0, vol: float = 1.0) -> list[float]:
    n = int(RATE * dur)
    out = []
    for i in range(n):
        t = i / RATE
        ph = (freq * t) % 1.0
        if wave_kind == "square":
            v = 1.0 if ph < 0.5 else -1.0
            v *= 0.55
        elif wave_kind == "tri":
            v = 4 * abs(ph - 0.5) - 1
        else:
            v = math.sin(2 * math.pi * freq * t)
        env = math.exp(-decay * t) if decay else 1.0
        # tiny fade to avoid clicks
        edge = min(1.0, i / 200, (n - i) / 200)
        out.append(v * env * edge * vol)
    return out


def _silence(dur: float) -> list[float]:
    return [0.0] * int(RATE * dur)


def beep() -> list[float]:
    s: list[float] = []
    for _ in range(3):
        s += _tone(1046, 0.16, "square") + _silence(0.14)
    return s


def bubbles() -> list[float]:
    s: list[float] = []
    for base in (320, 420, 360):
        n = int(RATE * 0.12)
        for i in range(n):
            t = i / RATE
            f = base + 2600 * t
            s.append(math.sin(2 * math.pi * f * t) * math.exp(-18 * t))
        s += _silence(0.06)
    return s


def hush() -> list[float]:
    rnd = random.Random(1)
    n = int(RATE * 0.9)
    s, prev = [], 0.0
    for i in range(n):
        x = rnd.uniform(-1, 1)
        hp = x - prev  # crude high-pass: a "shhh" rather than a breath
        prev = x
        t = i / n
        env = min(1.0, t * 6) * (1 - t) ** 0.6
        s.append(hp * 0.5 * env)
    return s


def fanfare() -> list[float]:
    notes = [(523, 0.11), (659, 0.11), (784, 0.11), (1046, 0.22), (784, 0.11), (1046, 0.38)]
    s: list[float] = []
    for f, d in notes:
        s += _tone(f, d, "square", decay=3.0) + _silence(0.02)
    return s


def ding() -> list[float]:
    a = _tone(1318, 1.0, "sine", decay=4.0)
    b = _tone(2637, 1.0, "sine", decay=7.0, vol=0.35)
    return [x + y for x, y in zip(a, b)]


def siren() -> list[float]:
    s: list[float] = []
    for _ in range(2):
        s += _tone(880, 0.22, "tri") + _tone(660, 0.22, "tri")
    return s


def liftoff() -> list[float]:
    rnd = random.Random(2)
    n = int(RATE * 1.2)
    s = []
    for i in range(n):
        t = i / RATE
        f = 180 + 500 * t
        env = math.sin(math.pi * i / n)
        s.append((0.5 * math.sin(2 * math.pi * f * t) + 0.3 * rnd.uniform(-1, 1)) * env)
    return s


SOUNDS: dict[str, Callable[[], list[float]]] = {
    "beep": beep,
    "bubbles": bubbles,
    "hush": hush,
    "fanfare": fanfare,
    "ding": ding,
    "siren": siren,
    "liftoff": liftoff,
}


# --------------------------------------------------------------------------- gallery beeps
# A silly little beep before each picture, never the same twice in a row
# (drawn from a bag without replacement, see the app).

def _sweep(f0: float, f1: float, dur: float, kind: str = "sine", decay: float = 0.0, vib: float = 0.0,
           vib_hz: float = 0.0, curve: float = 1.0) -> list[float]:
    """Glide from f0 to f1 (curve > 1: slow then fast), optional vibrato."""
    n = int(RATE * dur)
    out, ph = [], 0.0
    for i in range(n):
        t = i / RATE
        u = (i / max(1, n - 1)) ** curve
        f = f0 + (f1 - f0) * u + vib * math.sin(2 * math.pi * vib_hz * t)
        ph += f / RATE
        p = ph % 1.0
        if kind == "square":
            v = 0.55 if p < 0.5 else -0.55
        elif kind == "saw":
            v = (2 * p - 1) * 0.6
        elif kind == "tri":
            v = 4 * abs(p - 0.5) - 1
        else:
            v = math.sin(2 * math.pi * p)
        env = math.exp(-decay * t) if decay else 1.0
        edge = min(1.0, i / 150, (n - i) / 150)
        out.append(v * env * edge)
    return out


def _noise(dur: float, seed: int, hp: bool = False, decay: float = 25.0) -> list[float]:
    rnd = random.Random(seed)
    out, prev = [], 0.0
    for i in range(int(RATE * dur)):
        x = rnd.uniform(-1, 1)
        v = x - prev if hp else (x + prev) / 2
        prev = x
        out.append(v * math.exp(-decay * i / RATE))
    return out


def _mix(*parts: list[float]) -> list[float]:
    n = max(len(p) for p in parts)
    return [sum(p[i] for p in parts if i < len(p)) for i in range(n)]


def _notes(seq: list[tuple[float, float]], kind: str = "sine", decay: float = 6.0, gap: float = 0.01) -> list[float]:
    s: list[float] = []
    for f, d in seq:
        s += (_tone(f, d, kind if kind != "saw" else "square", decay=decay) if f else _silence(d)) + _silence(gap)
    return s


def _surprise(seed: int) -> Callable[[], list[float]]:
    """A little 3- or 4-note motif from a pentatonic scale: never the same."""
    def make() -> list[float]:
        rnd = random.Random(seed)
        scale = [523, 587, 659, 784, 880, 1046, 1175, 1318]
        kind = rnd.choice(["sine", "square", "tri"])
        notes = [(rnd.choice(scale), rnd.choice((0.06, 0.08, 0.12))) for _ in range(rnd.choice((3, 4)))]
        return _notes(notes, kind, decay=rnd.choice((4.0, 8.0, 12.0)))
    return make


BEEPS: dict[str, tuple[str, Callable[[], list[float]]]] = {
    "boing": ("Boing", lambda: _sweep(180, 420, 0.42, decay=4, vib=90, vib_hz=14)),
    "honk": ("Honk", lambda: _mix(_sweep(330, 300, 0.32, "square", decay=3),
                                     _sweep(495, 450, 0.32, "saw", decay=3))),
    "honk_honk": ("Honk honk", lambda: _sweep(340, 320, 0.15, "square") + _silence(0.06)
                    + _sweep(340, 300, 0.2, "square", decay=4)),
    "bloop": ("Bloop", lambda: _sweep(220, 950, 0.13, decay=8, curve=2)),
    "chirp": ("Pew (laser)", lambda: _sweep(1800, 260, 0.26, "square", decay=5, curve=0.5)),
    "cuckoo": ("Cuckoo", lambda: _notes([(784, 0.14), (622, 0.22)], "sine", decay=5, gap=0.05)),
    "tada": ("Ta-da", lambda: _notes([(523, 0.07), (659, 0.07), (784, 0.07), (1046, 0.26)], "square", decay=4)),
    "glissando": ("Slide whistle up", lambda: _sweep(400, 1600, 0.45, vib=12, vib_hz=7)),
    "slide": ("Slide whistle down", lambda: _sweep(1600, 380, 0.45, vib=12, vib_hz=7)),
    "coin": ("Gold coin", lambda: _notes([(988, 0.07), (1319, 0.3)], "square", decay=7, gap=0.0)),
    "robot": ("Robot bleep-bloop", lambda: [v for k in range(6) for v in
                                        _sweep(*random.Random(k).choice([(900, 1600), (2000, 1100), (1300, 1900),
                                                                         (700, 1300)]), 0.055)]),
    "hiccup": ("Hiccup", lambda: _mix(_noise(0.05, 3, hp=True, decay=60), _sweep(600, 900, 0.09, decay=20))),
    "duck": ("Quack", lambda: [v for _ in range(2) for v in
                                     _sweep(260, 230, 0.13, "saw", decay=6, vib=40, vib_hz=35) + _silence(0.05)]),
    "triangle": ("Triangle", lambda: _mix(_tone(2637, 0.7, decay=5), _tone(5274, 0.7, decay=9, vol=0.3))),
    "xylophone": ("Xylophone", lambda: _notes([(1318, 0.09), (1046, 0.09), (784, 0.16)], "sine", decay=14)),
    "ufo": ("UFO", lambda: _sweep(700, 900, 0.55, vib=220, vib_hz=16)),
    "cricket": ("Cricket", lambda: [v for _ in range(3) for v in _tone(4400, 0.035, "sine", decay=30)
                                    + _silence(0.03)]),
    "drop": ("Drop", lambda: _sweep(1100, 2300, 0.08, decay=25, curve=2) + _silence(0.07)
               + _sweep(1100, 2300, 0.06, decay=30, curve=2)),
    "sonar": ("Sonar", lambda: _tone(1050, 0.6, decay=6) + _tone(1050, 0.25, decay=10, vol=0.3)),
    "spring": ("Spring", lambda: _sweep(140, 160, 0.5, "tri", decay=5, vib=70, vib_hz=22)),
    "jump": ("8-bit jump", lambda: _sweep(300, 720, 0.16, "square", curve=0.7)),
    "knock_knock": ("Knock knock", lambda: _noise(0.06, 5, decay=50) + _silence(0.08) + _noise(0.06, 6, decay=50)),
    "chime": ("Little bell", lambda: _mix(_tone(1568, 0.5, decay=6), _tone(3136, 0.5, decay=10, vol=0.4))),
    "kazoo": ("Kazoo", lambda: _sweep(330, 392, 0.38, "saw", vib=18, vib_hz=6)),
    "harp": ("Harp", lambda: _notes([(523, 0.05), (659, 0.05), (784, 0.05), (1046, 0.05), (1318, 0.2)],
                                      "tri", decay=8, gap=0.0)),
    "soap_bubble": ("Soap bubble", lambda: _sweep(1500, 3000, 0.07, decay=30) + _silence(0.03)
                       + _noise(0.05, 9, hp=True, decay=70)),
}
for _k in range(1, 7):
    BEEPS[f"surprise_{_k}"] = (f"Surprise no. {_k}", _surprise(_k * 17))


def beep_payload(name: str) -> bytes:
    """Raw PCM of a gallery beep (a little quieter than the jingles)."""
    return _pcm(BEEPS[name][1](), amp=0.27)


def beep_preview(name: str) -> bytes:
    return _wav(beep_payload(name))


def duration_s(pcm: bytes) -> float:
    return len(pcm) / (2 * RATE)


def _wav(pcm: bytes) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)
    return buf.getvalue()


def _pcm(samples: list[float], amp: float = AMP) -> bytes:
    peak = max(1e-9, max(abs(v) for v in samples))
    scale = amp * 32767 / peak
    pcm = array("h", (int(v * scale) for v in samples))
    if sys.byteorder == "big":
        pcm.byteswap()
    return pcm.tobytes()


def device_payload(name: str) -> bytes:
    """Raw PCM, s16le mono 44.1 kHz, as the BUSY Bar expects."""
    return _pcm(SOUNDS[name]())


def wav_preview(name: str) -> bytes:
    return _wav(_pcm(SOUNDS[name]()))
