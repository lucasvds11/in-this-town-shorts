#!/usr/bin/env python3
"""Render a Weird Town Tales short (1080x1920, 30 fps) from a story JSON.

usage: python3 render.py story.json out.mp4
Needs: pip install kokoro-onnx numpy pillow ; ffmpeg ; model files in ./models
"""
import json, math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "models", "kokoro-v1.0.int8.onnx")
VOICES = os.path.join(HERE, "models", "voices-v1.0.bin")
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
FONT = next(p for p in FONT_CANDIDATES if os.path.exists(p))


def font(size):
    return ImageFont.truetype(FONT, size)


SKY = {
    "day": ((110, 185, 255), (205, 232, 255)),
    "dusk": ((255, 140, 90), (105, 65, 150)),
    "night": ((14, 12, 48), (86, 48, 124)),
}
GROUND = {"day": (84, 88, 112), "dusk": (58, 50, 84), "night": (34, 30, 58)}
HORIZON = 1100
FOOT = 1270

_base_cache = {}


def base_image(bg, seed=3):
    key = (bg, seed)
    if key in _base_cache:
        return _base_cache[key]
    rnd = random.Random(seed)
    a, b = SKY[bg]
    ys = np.linspace(0, 1, HORIZON)[:, None, None]
    sky = (np.array(a)[None, None, :] * (1 - ys) + np.array(b)[None, None, :] * ys)
    arr = np.zeros((H, W, 3), dtype=np.uint8)
    arr[:HORIZON] = np.broadcast_to(sky, (HORIZON, W, 3)).astype(np.uint8)
    arr[HORIZON:] = GROUND[bg]
    img = Image.fromarray(arr)
    d = ImageDraw.Draw(img)
    if bg == "night":
        for _ in range(70):
            x, y = rnd.randint(0, W), rnd.randint(260, 700)
            d.rectangle([x, y, x + 4, y + 4], fill=(255, 245, 205))
    # houses
    x = -20
    pal = [(74, 66, 140), (92, 80, 168), (64, 58, 120), (100, 86, 176)]
    if bg == "day":
        pal = [(210, 120, 110), (240, 190, 110), (120, 170, 200), (170, 140, 200)]
    elif bg == "dusk":
        pal = [(120, 80, 140), (150, 90, 130), (96, 70, 130), (170, 100, 120)]
    lit_p = {"night": 0.6, "dusk": 0.4, "day": 0.15}[bg]
    while x < W:
        w = rnd.randint(170, 250)
        h = rnd.randint(300, 520)
        col = rnd.choice(pal)
        top = HORIZON - h
        d.rectangle([x, top, x + w, HORIZON], fill=col)
        d.rectangle([x - 10, top - 26, x + w + 10, top], fill=tuple(max(0, c - 30) for c in col))
        for wy in range(top + 40, HORIZON - 60, 80):
            for wx in range(x + 28, x + w - 44, 58):
                lit = rnd.random() < lit_p
                c = (255, 214, 90) if lit else ((60, 70, 110) if bg == "day" else (36, 30, 70))
                d.rectangle([wx, wy, wx + 30, wy + 42], fill=c)
        x += w + rnd.randint(8, 30)
    # sidewalk and road marks
    d.rectangle([0, HORIZON, W, HORIZON + 34], fill=tuple(min(255, c + 26) for c in GROUND[bg]))
    for rx in range(0, W, 220):
        d.rectangle([rx, 1560, rx + 110, 1576], fill=tuple(min(255, c + 40) for c in GROUND[bg]))
    _base_cache[key] = img
    return img


def lamp(d, x, t, ears=False, flicker=False):
    on = not (flicker and int(t * 12) % 3 == 0)
    d.rectangle([x - 10, 800, x + 10, FOOT], fill=(96, 96, 128))
    d.rectangle([x - 48, 720, x + 48, 804], fill=(255, 226, 120) if on else (150, 140, 90))
    d.rectangle([x - 58, 700, x + 58, 722], fill=(96, 96, 128))
    if ears:
        for sx in (-1, 1):
            d.rectangle([x + sx * 48 if sx > 0 else x - 48 - 34, 740, (x + 48 + 34) if sx > 0 else x - 48, 790],
                        fill=(96, 96, 128))
        d.rectangle([x - 22, 748, x - 8, 770], fill=(40, 30, 60))
        d.rectangle([x + 8, 748, x + 22, 770], fill=(40, 30, 60))


def moon(d):
    d.rectangle([800, 330, 920, 450], fill=(255, 236, 160))
    d.rectangle([830, 360, 855, 385], fill=(230, 208, 130))


def clock(d, cx, cy, time_str):
    d.rectangle([cx - 120, cy - 120, cx + 120, cy + 120], fill=(250, 250, 250), outline=(40, 40, 60), width=10)
    hh, mm = [int(v) for v in time_str.split(":")]
    ah = math.radians((hh % 12 + mm / 60) * 30 - 90)
    am = math.radians(mm * 6 - 90)
    d.line([cx, cy, cx + 62 * math.cos(ah), cy + 62 * math.sin(ah)], fill=(30, 30, 50), width=14)
    d.line([cx, cy, cx + 95 * math.cos(am), cy + 95 * math.sin(am)], fill=(30, 30, 50), width=9)
    d.rectangle([cx - 9, cy - 9, cx + 9, cy + 9], fill=(200, 50, 50))


def sign(d, x, text, cross=False):
    d.rectangle([x - 9, 820, x + 9, FOOT], fill=(96, 96, 128))
    d.rectangle([x - 200, 640, x + 200, 800], fill=(240, 240, 240), outline=(40, 40, 60), width=10)
    f = font(66)
    tw = d.textlength(text, font=f)
    d.text((x - tw / 2, 686), text, font=f, fill=(40, 40, 60))
    if cross:
        d.line([x - 220, 620, x + 220, 820], fill=(220, 40, 40), width=26)
        d.line([x - 220, 820, x + 220, 620], fill=(220, 40, 40), width=26)


def pizza(d, x, y, r, t):
    y = y + math.sin(t * 5 + x) * 4
    d.ellipse([x - r, y - r * 0.5, x + r, y + r * 0.5], fill=(224, 160, 64))
    d.ellipse([x - r * 0.86, y - r * 0.4, x + r * 0.86, y + r * 0.4], fill=(252, 208, 96))
    for dx, dy in [(-0.4, -0.1), (0.2, -0.2), (0.45, 0.1), (-0.1, 0.15), (0.0, -0.02)]:
        d.ellipse([x + dx * r - 9, y + dy * r - 6, x + dx * r + 9, y + dy * r + 6], fill=(200, 50, 50))


def pony(d, x, t):
    b = math.sin(t * 5) * 4
    brown, dark = (150, 100, 60), (60, 40, 30)
    for lx in (-95, -60, 40, 75):
        d.rectangle([x + lx, 1190, x + lx + 22, FOOT], fill=brown)
    d.rectangle([x - 110, 1090 + b, x + 90, 1195 + b], fill=brown)
    d.rectangle([x - 128, 1100 + b, x - 108, 1195 + b], fill=dark)
    d.rectangle([x + 60, 1030 + b, x + 105, 1130 + b], fill=brown)
    d.rectangle([x + 60, 1000 + b, x + 155, 1058 + b], fill=brown)
    d.rectangle([x + 38, 1020 + b, x + 60, 1130 + b], fill=dark)
    d.rectangle([x + 125, 1015 + b, x + 137, 1027 + b], fill=(30, 30, 50))


def goat(d, x, t):
    b = abs(math.sin(t * 7 + x)) * 10
    w, g = (240, 240, 240), (160, 160, 170)
    for lx in (-55, -30, 20, 45):
        d.rectangle([x + lx, 1215 - b, x + lx + 14, FOOT - b], fill=w)
    d.rectangle([x - 65, 1140 - b, x + 60, 1220 - b], fill=w)
    d.rectangle([x + 40, 1100 - b, x + 95, 1160 - b], fill=w)
    d.rectangle([x + 48, 1080 - b, x + 56, 1102 - b], fill=g)
    d.rectangle([x + 78, 1080 - b, x + 86, 1102 - b], fill=g)
    d.rectangle([x + 80, 1160 - b, x + 90, 1185 - b], fill=g)
    d.rectangle([x + 72, 1118 - b, x + 82, 1128 - b], fill=(30, 30, 50))


def boat(d, x, t):
    b = math.sin(t * 3) * 6
    d.polygon([(x - 130, 1190 + b), (x + 130, 1190 + b), (x + 85, 1270 + b), (x - 85, 1270 + b)], fill=(140, 90, 50))
    d.rectangle([x - 5, 1010 + b, x + 5, 1190 + b], fill=(90, 60, 40))
    d.polygon([(x + 10, 1020 + b), (x + 10, 1170 + b), (x + 100, 1170 + b)], fill=(245, 245, 245))


def tent(d, x):
    for i in range(8):
        col = (220, 60, 60) if i % 2 == 0 else (245, 245, 245)
        d.rectangle([x - 180 + i * 45, 920, x - 135 + i * 45, 1100], fill=col)
    d.polygon([(x - 210, 920), (x, 760), (x + 210, 920)], fill=(220, 60, 60))
    d.rectangle([x - 4, 700, x + 4, 765], fill=(96, 96, 128))
    d.polygon([(x + 4, 700), (x + 4, 735), (x + 60, 718)], fill=(255, 220, 70))
    d.rectangle([x - 40, 1000, x + 40, 1100], fill=(60, 40, 90))


def bubble(d, x, y, text):
    f = font(46)
    tw = d.textlength(text, font=f)
    x0, x1 = x - tw / 2 - 28, x + tw / 2 + 28
    d.rounded_rectangle([x0, y - 100, x1, y], radius=30, fill=(255, 255, 255), outline=(40, 40, 60), width=6)
    d.polygon([(x - 16, y - 2), (x + 16, y - 2), (x, y + 34)], fill=(255, 255, 255), outline=(40, 40, 60))
    d.text((x - tw / 2, y - 84), text, font=f, fill=(40, 40, 60))


def character(d, x, color, t, emote="idle", scale=1.5, bub=None):
    s = scale
    bob = math.sin(t * 6 + x * 0.01) * 6 * s / 1.5
    foot = FOOT + bob
    lw, lh = 38 * s, 80 * s
    bw, bh = 96 * s, 130 * s
    hw = 92 * s
    top_body = foot - lh - bh
    d.rectangle([x - lw - 2, foot - lh, x - 2, foot], fill=(74, 82, 150))
    d.rectangle([x + 2, foot - lh, x + lw + 2, foot], fill=(74, 82, 150))
    d.rectangle([x - bw / 2, top_body, x + bw / 2, top_body + bh], fill=tuple(color))
    ah = 30 * s
    arm_len = 100 * s
    if emote == "shush":
        d.rectangle([x - bw / 2 - ah, top_body, x - bw / 2, top_body + arm_len], fill=tuple(color))
        d.rectangle([x + bw / 2, top_body - arm_len * 0.7, x + bw / 2 + ah, top_body + 10], fill=tuple(color))
    elif emote == "shock":
        up = 20 * math.sin(t * 14)
        d.rectangle([x - bw / 2 - ah, top_body - 60 + up, x - bw / 2, top_body + 30], fill=tuple(color))
        d.rectangle([x + bw / 2, top_body - 60 - up, x + bw / 2 + ah, top_body + 30], fill=tuple(color))
    else:
        d.rectangle([x - bw / 2 - ah, top_body, x - bw / 2, top_body + arm_len], fill=tuple(color))
        d.rectangle([x + bw / 2, top_body, x + bw / 2 + ah, top_body + arm_len], fill=tuple(color))
    ht = top_body - hw
    d.rectangle([x - hw / 2, ht, x + hw / 2, top_body], fill=(255, 214, 170))
    d.rectangle([x - hw / 2, ht, x + hw / 2, ht + 22 * s / 1.5], fill=(70, 50, 40))
    ey = ht + hw * 0.42
    for ex in (-0.22, 0.12):
        d.rectangle([x + ex * hw, ey, x + ex * hw + 12 * s / 1.5, ey + 16 * s / 1.5], fill=(30, 30, 50))
    my = ht + hw * 0.72
    if emote == "talk":
        o = 6 + 10 * abs(math.sin(t * 12))
        d.rectangle([x - 14 * s / 1.5, my, x + 14 * s / 1.5, my + o * s / 1.5], fill=(120, 30, 40))
    elif emote == "shock":
        d.ellipse([x - 13 * s / 1.5, my - 4, x + 13 * s / 1.5, my + 24 * s / 1.5], fill=(120, 30, 40))
    else:
        d.rectangle([x - 14 * s / 1.5, my + 4, x + 14 * s / 1.5, my + 10], fill=(120, 30, 40))
    if bub:
        bubble(d, x, ht - 40, bub)


def draw_scene(spec, t, local_t, dur):
    bg = spec.get("bg", "night")
    img = base_image(bg).copy()
    d = ImageDraw.Draw(img)
    # fixed brand header
    hf = font(44)
    head = "WEIRD TOWN TALES"
    d.text(((W - d.textlength(head, font=hf)) / 2 + 3, 233), head, font=hf, fill=(20, 12, 40))
    d.text(((W - d.textlength(head, font=hf)) / 2, 230), head, font=hf, fill=(255, 236, 160))
    if bg == "night" and any(p["t"] == "moon" for p in spec.get("props", [])):
        moon(d)
    for p in spec.get("props", []):
        px = int(p.get("x", 0.5) * W)
        k = p["t"]
        if k == "lamp":
            lamp(d, px, t, p.get("ears", False), p.get("flicker", False))
        elif k == "clock":
            clock(d, px, p.get("y", 420), p.get("time", "8:00"))
        elif k == "sign":
            sign(d, px, p.get("text", ""), p.get("cross", False))
        elif k == "pony":
            pony(d, px, t)
        elif k == "goat":
            goat(d, px, t)
        elif k == "boat":
            boat(d, px, t)
        elif k == "tent":
            tent(d, px)
        elif k == "pizza":
            pizza(d, px, p.get("y", 1190), p.get("r", 90), t)
    for c in spec.get("chars", []):
        character(d, int(c.get("x", 0.5) * W), c.get("color", [200, 80, 80]), t, c.get("emote", "idle"),
                  c.get("scale", 1.5), c.get("bubble"))
    if spec.get("card"):
        tf, sf = font(104), font(58)
        for i, line in enumerate(spec["card"].get("lines", [])):
            tw = d.textlength(line, font=tf)
            d.text(((W - tw) / 2 + 5, 560 + i * 130 + 5), line, font=tf, fill=(20, 12, 40))
            d.text(((W - tw) / 2, 560 + i * 130), line, font=tf, fill=(255, 236, 160))
    # camera: pop-in then slow push
    frame_in = local_t * FPS
    z = 1.0 + 0.04 * (local_t / max(dur, 0.1)) + 0.06 * max(0.0, 1 - frame_in / 6)
    if z > 1.0001:
        cw, ch = W / z, H / z
        x0, y0 = (W - cw) / 2, (H - ch) / 2
        img = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    return img


def wrap(words, f, maxw, d):
    lines, cur = [], []
    for w in words:
        test = " ".join(cur + [w])
        if d.textlength(test, font=f) > maxw and cur:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def draw_caption(img, text, local_t, voice_dur):
    d = ImageDraw.Draw(img)
    f = font(84)
    words = text.split()
    weights = [len(w) + 2 for w in words]
    total = sum(weights)
    # word timing across the voiced part of the scene
    cum, acc = [], 0.0
    for wgt in weights:
        cum.append(acc / total * voice_dur)
        acc += wgt
    active = max(i for i, c in enumerate(cum) if c <= local_t + 0.02) if local_t >= 0 else 0
    lines = wrap(words, f, 880, d)
    line_h = 112
    y = 1440 - (len(lines) * line_h) / 2
    idx = 0
    for line in lines:
        lw = d.textlength(" ".join(line), font=f)
        x = (W - lw) / 2
        for w in line:
            col = (255, 220, 70) if idx == active else (255, 255, 255)
            d.text((x, y), w, font=f, fill=col, stroke_width=9, stroke_fill=(20, 12, 40))
            x += d.textlength(w + " ", font=f)
            idx += 1
        y += line_h


def synth(scenes, voice, speed):
    from kokoro_onnx import Kokoro
    k = Kokoro(MODEL, VOICES)
    out = []
    for s in scenes:
        samples, sr = k.create(s["text"], voice=voice, speed=speed, lang="en-us")
        out.append(samples.astype(np.float32))
    return out, sr


def build_audio(voices, sr, starts, total):
    n = int(total * sr) + sr
    mix = np.zeros(n, dtype=np.float32)
    for v, st in zip(voices, starts):
        v = v / (np.max(np.abs(v)) + 1e-6) * 0.85
        i = int(st * sr)
        mix[i:i + len(v)] += v
    # soft pad music (Am - F - C - G), low level
    t = np.arange(n) / sr
    chords = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (261.6, 329.6, 392.0), (196.0, 246.9, 293.7)]
    pad = np.zeros(n, dtype=np.float32)
    seg = 2.0
    for ci in range(int(total / seg) + 2):
        a, b = int(ci * seg * sr), min(n, int((ci + 1) * seg * sr))
        if a >= n:
            break
        tt = t[a:b]
        env = np.minimum(1, np.minimum((tt - tt[0]) / 0.4, (tt[-1] - tt) / 0.4 + 0.0))
        for f0 in chords[ci % 4]:
            pad[a:b] += (np.sin(2 * np.pi * f0 * tt) + 0.5 * np.sin(2 * np.pi * f0 * 2.003 * tt)) * env.astype(np.float32)
    pad *= 0.035 / (np.max(np.abs(pad)) + 1e-6) * 3
    mix += pad
    # pop sfx at every scene cut
    for st in starts:
        i = int(st * sr)
        m = int(0.07 * sr)
        tt = np.arange(m) / sr
        pop = np.sin(2 * np.pi * (500 + 4000 * tt) * tt) * np.exp(-tt * 45) * 0.12
        mix[i:i + m] += pop.astype(np.float32)
    mix = np.clip(mix, -0.98, 0.98)
    return mix


def main():
    story = json.load(open(sys.argv[1]))
    out_path = sys.argv[2]
    scenes = story["scenes"]
    voices, sr = synth(scenes, story.get("voice", "am_adam"), story.get("speed", 1.05))
    gap = story.get("gap", 0.35)
    starts, durs, voice_durs, t = [], [], [], 0.0
    for i, v in enumerate(voices):
        vd = len(v) / sr
        extra = 0.9 if i == len(voices) - 1 else gap
        starts.append(t)
        voice_durs.append(vd)
        durs.append(vd + extra)
        t += vd + extra
    total = t
    mix = build_audio(voices, sr, starts, total)
    wav_path = out_path + ".wav"
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((mix[: int(total * sr)] * 32767).astype(np.int16).tobytes())
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", wav_path, "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart",
           "-shortest", out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nframes = int(total * FPS)
    si = 0
    for fi in range(nframes):
        t = fi / FPS
        while si + 1 < len(starts) and t >= starts[si + 1]:
            si += 1
        local = t - starts[si]
        img = draw_scene(scenes[si], t, local, durs[si])
        if not scenes[si].get("card"):
            draw_caption(img, scenes[si]["text"], local, voice_durs[si])
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    proc.wait()
    os.remove(wav_path)
    print(f"done {out_path} {total:.1f}s")


if __name__ == "__main__":
    main()
