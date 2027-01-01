"""Music and sound effects made in code, no foreign audio. 48 kHz mono float arrays."""
import numpy as np
SR = 48000
RNG = np.random.default_rng(5)
t_ = lambda d: np.arange(int(d * SR)) / SR
midi = lambda n: 440 * 2 ** ((n - 69) / 12)


def lp(x, fc, order=2):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(order, min(fc, SR * .45), fs=SR, output="sos"), x)


def bp(x, a, b):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)


def noise(d): return RNG.standard_normal(int(d * SR))
def env(n, a=.005, r=.1):
    e = np.ones(n); i, j = min(n, int(a * SR)), min(n, int(r * SR)); e[:i] = np.linspace(0, 1, i); e[n - j:] *= np.linspace(1, 0, j); return e


def add(buf, x, at, vol=1.0):
    i = int(at * SR)
    if i < 0: x, i = x[-i:], 0
    n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n] * vol


# ---------------------------------------------------------------- effects
def sfx(name, d=None):
    if name == "whoosh": x = noise(d or .55); n = len(x); u = np.linspace(0, 1, n); return bp(x, 300, 2600) * np.sin(np.pi * u) ** 2 * .9
    if name == "boom": t = t_(d or 2.2); return (np.sin(2 * np.pi * (38 * t + 22 * (1 - np.exp(-t * 9)) / 9 * 4)) * np.exp(-t * 2.4) + lp(noise(d or 2.2), 420) * np.exp(-t * 3.2) * 1.6) * .9
    if name == "hit": t = t_(.5); return np.sin(2 * np.pi * (60 * t + 5 * (1 - np.exp(-t * 30)))) * np.exp(-t * 9) + lp(noise(.5), 1800) * np.exp(-t * 45) * .7
    if name == "shot": t = t_(.5); return lp(noise(.5), 5200) * np.exp(-t * 24) * 1.2 + np.sin(2 * np.pi * 95 * t) * np.exp(-t * 22)
    if name == "ricochet": t = t_(.7); return np.sin(2 * np.pi * (2600 * t - 1500 * t ** 2)) * np.exp(-t * 6) * .4 + sfx("shot")[:len(t)].sum() * 0
    if name == "splash": t = t_(d or 1.5); return bp(noise(d or 1.5), 350, 5200) * np.minimum(1, t * 14) * np.exp(-t * 3) * .9
    if name == "crack": t = t_(.6); x = np.zeros(len(t)); [add(x, lp(noise(.05), 7000) * np.exp(-t_(.05) * 70), a, v) for a, v in ((0, 1.2), (.05, .7), (.09, 1), (.17, .5), (.26, .4))]; return x
    if name == "pop": t = t_(.12); return np.sin(2 * np.pi * (420 * t + 2600 * t ** 2)) * np.exp(-t * 34) * .8
    if name == "click": t = t_(.05); return lp(noise(.05), 6000) * np.exp(-t * 130) * .8
    if name == "type": x = np.zeros(int((d or 1.0) * SR)); [add(x, sfx("click"), a + RNG.uniform(0, .03), RNG.uniform(.5, 1)) for a in np.arange(0, (d or 1.0) - .06, .09)]; return x
    if name == "bell": t = t_(2.4); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) * v for f, k, v in ((520, 1.6, .5), (1040, 2.4, .3), (1396, 3, .25), (2110, 5, .15)))
    if name == "ding": t = t_(1.0); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 5) * v for f, v in ((1318, .5), (2637, .2)))
    if name == "flap": x = np.zeros(int((d or 1.0) * SR)); [add(x, bp(noise(.09), 180, 1500) * np.hanning(int(.09 * SR)), a, .9) for a in np.arange(0, (d or 1.0) - .1, .13)]; return x
    if name == "steps": x = np.zeros(int((d or 1.0) * SR)); [add(x, lp(noise(.08), 900) * np.exp(-t_(.08) * 45), a, 1.1) for a in np.arange(0, (d or 1.0) - .1, .3)]; return x
    if name == "horn": t = t_(d or 1.8); return lp(sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (87.3, 110.4)), 620) * env(len(t), .12, .3) * .45
    if name == "whistle": t = t_(d or .8); return (np.sin(2 * np.pi * 2350 * t + 9 * np.sin(2 * np.pi * 27 * t)) * .5 + bp(noise(d or .8), 2000, 3200)[:len(t)] * .5) * env(len(t), .03, .12) * .5
    if name == "alarm": t = t_(d or 1.6); return lp(np.sign(np.sin(2 * np.pi * np.cumsum(520 + 260 * np.sin(2 * np.pi * .8 * t)) / SR)), 1800) * env(len(t), .1, .2) * .35
    D = d or 3.0; t = t_(D); n = len(t)
    if name == "engine": return (lp(np.sign(np.sin(2 * np.pi * 92 * t + .4 * np.sin(2 * np.pi * 6 * t))), 420) * .5 + lp(noise(D), 260) * 1.1) * (1 + .3 * np.sin(2 * np.pi * 23 * t)) * env(n, .2, .3) * .6
    if name == "rumble": return lp(noise(D), 130, 4) * 3.2 * env(n, .3, .5)
    if name == "wind": return bp(noise(D), 220, 900) * (.6 + .4 * np.sin(2 * np.pi * .35 * t)) * env(n, .4, .5) * .6
    if name == "sea": return lp(noise(D), 900) * (.5 + .4 * np.sin(2 * np.pi * .22 * t + 1)) * env(n, .4, .5) * .8
    if name == "fire":
        x = lp(noise(D), 500) * .45 * env(n, .2, .3); [add(x, sfx("click"), a, RNG.uniform(.2, .8)) for a in RNG.uniform(0, max(.1, D - .1), int(D * 14))]; return x
    if name == "rain": return bp(noise(D), 1200, 8000) * .3 * env(n, .3, .4)
    if name == "crowd": return bp(noise(D), 250, 1400) * (.6 + .4 * np.abs(np.sin(2 * np.pi * 2.3 * t))) * env(n, .2, .5) * .6
    raise SystemExit(f"unknown sound effect: {name}")


# ---------------------------------------------------------------- music
def pluck(f, d, bright=2600, dec=7.0):
    t = t_(d); x = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * dec * (1 + .5 * k)) / k for k in range(1, 7)); return lp(x, bright) * env(len(t), .003, .03)


def strings(f, d, cut=1500, a=.03, r=.08):
    t = t_(d); x = sum(((f * q * t + p) % 1.0) * 2 - 1 for q, p in ((1, 0), (1.004, .3), (.996, .6))); return lp(x, cut) * env(len(t), a, r) * .3


def drum(f=52, d=.6): t = t_(d); return np.sin(2 * np.pi * (f * t + 3.2 * (1 - np.exp(-t * 28)))) * np.exp(-t * 7) + lp(noise(d), 700) * np.exp(-t * 26) * .5


def music(mood, d):
    """mood: tense (danger, war), epic (big, heroic), quirky (absurd, funny), sad (quiet, serious)."""
    bpm, root, prog, major = {"tense": (112, 38, [0, 0, 8, 7], 0), "epic": (104, 38, [0, 8, 3, 10], 0), "quirky": (118, 43, [0, 5, 7, 0], 1), "sad": (72, 45, [0, 8, 3, 7], 0)}[mood]
    b = 60 / bpm; x = np.zeros(int((d + 3) * SR)); bar = 4 * b; k = 0; third = 4 if major else 3
    while k * bar < d + 1:
        r = root + prog[k % 4]; at = k * bar; q = (4 if (prog[k % 4] in (8, 3, 10) or major) else third); ch = (0, q, 7)
        if mood in ("tense", "epic"):
            for i in range(8): add(x, strings(midi(r + 12 + (0, 0, 7, 0, 12, 0, 7, q)[i]), b * .42, 900 + 90 * min(k, 8)), at + i * b / 2, .34 + .1 * (i % 4 == 0))
            for i in (0, 1.5, 2, 3.5) if k % 2 else (0, 2): add(x, drum(), at + i * b, .75 if k else .5)
            for c in ch: add(x, strings(midi(r + 24 + c), bar * 1.02, 1100, .5, .5), at, .17 if mood == "tense" else .3)
            if mood == "epic" and k > 1:
                for i, c in enumerate((12, 7, 12, 15 if q == 3 else 16)): add(x, strings(midi(r + 24 + c), b * .95, 2200, .04, .2), at + i * b, .24)
        elif mood == "quirky":
            for i in range(4): add(x, pluck(midi(r - 12 + (0, 7)[i % 2]), .5, 900, 5), at + i * b, 1.0)
            for i, c in enumerate((12, 16, 19, 16, 24, 19, 16, 19)): add(x, pluck(midi(r + 12 + c), .3, 3400, 9), at + i * b / 2, .34 if (i + k) % 3 else .5)
            for i in range(4): add(x, lp(noise(.05), 7000) * np.exp(-t_(.05) * 80), at + (i + .5) * b, .16)
        else:
            for i, c in enumerate((0, 7, 12, 12 + q, 19, 12 + q, 12, 7)): add(x, pluck(midi(r + 12 + c), 1.6, 1900, 2.2), at + i * b / 2, .5)
            for c in ch: add(x, strings(midi(r + 12 + c), bar * 1.05, 700, .8, .8), at, .26)
        k += 1
    x = x[:int(d * SR)]; dl = int(.11 * SR); y = x.copy(); y[dl:] += x[:-dl] * .22; y[2 * dl:] += x[:-2 * dl] * .12
    return y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * .1
