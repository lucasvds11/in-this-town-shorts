#!/usr/bin/env python3
"""Renders a 3D history Short.

usage: python3 make3d.py history/hNNN-slug.py --stills DIR        two pictures per shot, look at every one
       python3 make3d.py history/hNNN-slug.py videos/hNNN-slug.mp4 the finished video (30 to 70 minutes, continues where it stopped)
       options: --shot N (only this shot, with --stills)  --work DIR (default work/hNNN-slug)  --jobs 1
Needs: pip install --break-system-packages bpy==5.1.2 kokoro-onnx scipy numpy pillow ; ffmpeg ; the voice files in models/
"""
import argparse, glob, hashlib, importlib.util, json, math, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
W, H, FPS, STEP = 1080, 1920, 24, 2          # every 2nd picture is rendered, the one between is calculated
PCT, SAMPLES = 56, 3                         # render size in percent and light samples
VOICE, SPEED, GAP, TAIL = "am_michael", 1.12, .16, .9


def load(path):
    spec = importlib.util.spec_from_file_location("story", path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def norm(shots):
    return [(s[0], s[1], s[2] if len(s) > 2 else {}) for s in shots]


# ---------------------------------------------------------------- voice
def speak(shots, work, meta):
    import numpy as np
    out = []; K = None
    for i, (text, _, o) in enumerate(shots):
        v = o.get("voice", meta.get("voice", VOICE)); sp = o.get("speed", meta.get("speed", SPEED)); say = o.get("say", text); f = f"{work}/voice_{hashlib.md5(f'{say}{v}{sp}'.encode()).hexdigest()[:12]}.npy"
        if not say: out.append(np.zeros(1, "float32")); continue
        if not os.path.exists(f):
            if K is None:
                from kokoro_onnx import Kokoro
                K = Kokoro(f"{HERE}/models/kokoro-v1.0.int8.onnx", f"{HERE}/models/voices-v1.0.bin")
            a, sr = K.create(say, voice=v, speed=sp, lang="en-gb" if v[0] == "b" else "en-us"); a = a.astype("float32"); on = np.flatnonzero(np.abs(a) > .012); a = a[max(0, on[0] - 480):on[-1] + 1400]
            np.save(f, np.interp(np.arange(0, len(a), sr / 48000), np.arange(len(a)), a).astype("float32"))
        out.append(np.load(f))
    return out


def plan(shots, voices):
    """[(start, duration, voice length)] in seconds, all on full pictures."""
    r, n = [], 0
    for i, ((text, _, o), v) in enumerate(zip(shots, voices)):
        vl = len(v) / 48000; d = o.get("lead", 0) + vl + o.get("hold", 0) + (TAIL if i == len(shots) - 1 else GAP); d = max(d, o.get("min", 0)); f = max(STEP, int(math.ceil(d * FPS / STEP)) * STEP); r.append((n / FPS, f / FPS, vl)); n += f
    return r


# ---------------------------------------------------------------- render worker
def setup(final):
    import bpy
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.samples = SAMPLES if final else 4; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_quality = "BALANCED" if final else "FAST"; c.denoising_prefilter = "FAST" if final else "NONE"
    c.max_bounces = 2; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 4; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.seed = 3
    c.use_fast_gi = True; c.fast_gi_method = "REPLACE"; c.ao_bounces_render = c.ao_bounces = 1; s.world.light_settings.ao_factor = 1.0; s.world.light_settings.distance = 3
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, PCT; r.use_persistent_data = True; r.image_settings.file_format = "PNG"; r.image_settings.compression = 15; r.threads_mode = "FIXED"
    v = s.view_settings; v.view_transform = "AgX"; v.look = "AgX - Medium High Contrast"; v.exposure = .68
    return s


def worker(story, jobs, work, final, threads):
    """jobs: [(shot, [picture numbers])]"""
    import bpy, studio
    m = load(story); shots = norm(m.SHOTS); times = json.load(open(f"{work}/plan.json"))
    for i, frames in jobs:
        frames = [f for f in frames if not os.path.exists(f"{work}/s{i:02d}_{f:04d}.png")]
        if not frames: continue
        studio.reset(); fr = shots[i][1](); s = setup(final); s.render.threads = threads; s.view_settings.exposure += shots[i][2].get("exposure", 0); d = times[i][1]
        for f in frames:
            fr(f / FPS, d); out = f"{work}/s{i:02d}_{f:04d}.png"; s.render.filepath = out + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(out + ".tmp.png", out)


# ---------------------------------------------------------------- captions
def fonts():
    from PIL import ImageFont
    p = next(p for p in ("/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf", "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if os.path.exists(p))
    def get(size):
        f = ImageFont.truetype(p, size)
        if "wght" in p: f.set_variation_by_axes([900])
        return f
    return get


def chunks(text, start, length):
    """Groups of 1 to 3 words with their times: [(t0, t1, [(word, t0)])]. Times follow the length of the words and the pauses."""
    words = text.split(); wt = [len(w.strip(".,!?;:")) + 2.2 + (sum(c.isdigit() for c in w) * 2.6) + (5.5 if w[-1] in ".!?" else 3.2 if w[-1] in ",;:" else 0) for w in words]
    tail = 5.5 if words[-1][-1] in ".!?" else 0; tot = sum(wt) - tail; t, ws = start, []
    for w, k in zip(words, wt): ws.append((w, t)); t += k / tot * length
    out, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) == 3 or sum(len(x[0]) + 1 for x in cur) > 13 or w[0][-1] in ".!?,;:": out.append(cur); cur = []
    if cur: out.append(cur)
    return [(c[0][1], out[i + 1][0][1] if i + 1 < len(out) else start + length + .25, c) for i, c in enumerate(out)]


class Text:
    def __init__(s, shots, times):
        s.get = fonts(); s.c, s.big, s.cache = [], [], {}
        for (text, _, o), (t0, d, vl) in zip(shots, times):
            if text: s.c += [(a, b, w, o.get("cy", 1335)) for a, b, w in chunks(text, t0 + o.get("lead", 0), vl)]
            if o.get("big"): s.big.append((t0 + o.get("big_at", .0), t0 + d, o["big"], o.get("big_y", 300)))

        s.c = [(a, min(b, s.c[i + 1][0]) if i + 1 < len(s.c) else b, w, y) for i, (a, b, w, y) in enumerate(s.c)]      # never two captions at once

    def draw(s, img, t):
        from PIL import Image, ImageDraw
        def put(key, make, cx, cy, k):
            if key not in s.cache:
                if len(s.cache) > 60: s.cache.clear()
                s.cache[key] = make()
            p = s.cache[key]
            if abs(k - 1) > .01: p = p.resize((max(1, int(p.width * k)), max(1, int(p.height * k))), Image.BILINEAR)
            img.paste(p, (int(cx - p.width / 2), int(cy - p.height / 2)), p)
        def line(parts, size, stroke, shadow=True):
            f = s.get(size); full = " ".join(p for p, _ in parts); w = f.getlength(full)
            while w > 940: size -= 4; f = s.get(size); w = f.getlength(full)
            im = Image.new("RGBA", (int(w) + 80, int(size * 1.7))); d = ImageDraw.Draw(im); x = 40; y = size * .25
            if shadow: d.text((x + 3, y + 6), full, font=f, fill=(0, 0, 0, 120), stroke_width=stroke + 2, stroke_fill=(0, 0, 0, 120))
            for p, c in parts: d.text((x, y), p, font=f, fill=c, stroke_width=stroke, stroke_fill=(15, 13, 12)); x += f.getlength(p + " ")
            return im
        for a, b, ws, cy in s.c:
            if a <= t < b:
                n = sum(1 for _, x in ws if x <= t); u = min(1, (t - a) / .1); put((a, n), lambda: line([(w, (255, 214, 64) if i == n - 1 else (255, 255, 255)) for i, (w, _) in enumerate(ws)], 82, 9), W / 2, cy, .82 + .18 * u)
        for a, b, txt, y in s.big:
            if a <= t < b:
                u = min(1, (t - a) / .16)
                for j, l in enumerate(txt.split("\n")): put((a, l, j), lambda: line([(l, (255, 255, 255))], 132, 12), W / 2, y + j * 140, .7 + .3 * u + .08 * math.sin(u * math.pi))


# ---------------------------------------------------------------- sound
def mix(shots, times, voices, meta, path):
    import numpy as np, sound, wave
    total = times[-1][0] + times[-1][1]; n = int(total * 48000); v = np.zeros(n + 48000); fx = np.zeros(n + 48000)
    for (_, _, o), (t0, d, vl), a in zip(shots, times, voices):
        sound.add(v, a, t0 + o.get("lead", 0))
        for e in o.get("sfx", []): name, at, vol = e[0], e[1], e[2] if len(e) > 2 else .5; dur = e[3] if len(e) > 3 else (d - at if name in ("engine", "rumble", "wind", "sea", "fire", "rain", "crowd") else None); sound.add(fx, sound.sfx(name, dur), t0 + at, vol * .42)
    v = v[:n]; fx = fx[:n]; v *= .16 / (np.sqrt(np.mean(v[np.abs(v) > .01] ** 2)) + 1e-9); win = int(.12 * 48000); e = np.convolve(np.abs(v), np.ones(win) / win, "same"); duck = 1 - .45 * np.clip(e / .06, 0, 1)
    mu = sound.music(meta.get("music", "tense"), total) * meta.get("music_volume", .5) * duck; f = int(.9 * 48000); mu[-f:] *= np.linspace(1, 0, f); x = v + fx * (.65 + .35 * duck) + mu; x = np.tanh(x * 1.5) / 1.5; x *= .89 / np.abs(x).max()
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((x * 32767).astype("int16").tobytes())


# ---------------------------------------------------------------- final cut
def between(work, i, n, step):
    """Yields all pictures of one shot at 24 per second. The rendered ones stay as they are, those between come from the motion."""
    import numpy as np
    vf = f"scale={W}:{H}:flags=lanczos,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=epzs:vsbmc=1:scd=none" if n > 3 * step and step > 1 else f"scale={W}:{H}:flags=lanczos,fps={FPS}"
    vf += ",eq=saturation=1.1:gamma=1.16,unsharp=5:5:.5,vignette=PI/10"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-framerate", str(FPS / step), "-pattern_type", "glob", "-i", f"{work}/s{i:02d}_????.png", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); last = None; k = 0
    while k < n:
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = np.frombuffer(b, "uint8").reshape(H, W, 3)
        if last is None: raise SystemExit(f"no pictures for shot {i}")
        yield last; k += 1
    p.stdout.close(); p.wait()


def main():
    p = argparse.ArgumentParser(); p.add_argument("story"); p.add_argument("out", nargs="?"); p.add_argument("--stills"); p.add_argument("--shot", type=int); p.add_argument("--work"); p.add_argument("--jobs", type=int, default=1); p.add_argument("--worker"); a = p.parse_args()
    key = os.path.basename(a.story)[:-3]; work = a.stills or a.work or f"{HERE}/work/{key}"; os.makedirs(work, exist_ok=True)
    if a.worker: return worker(a.story, json.loads(a.worker), work, not a.stills, max(1, (os.cpu_count() or 2) // a.jobs))
    meta = json.load(open(a.story[:-3] + ".json")); shots = norm(load(a.story).SHOTS); voices = speak(shots, work, meta); times = plan(shots, voices); json.dump(times, open(f"{work}/plan.json", "w")); total = times[-1][0] + times[-1][1]; words = sum(len(s[0].split()) for s in shots); print(f"{key}: {len(shots)} shots, {words} words, {total:.1f} seconds", flush=True)
    step_of = lambda i: 1 if shots[i][2].get("full") else STEP
    todo = []
    for i, (t0, d, vl) in enumerate(times):
        n = round(d * FPS)
        if a.shot is not None and i != a.shot: continue
        fr = [int(n * u) // STEP * STEP for u in (.12, .88)] if a.stills else list(range(0, n, step_of(i)))
        if a.stills:
            for f in glob.glob(f"{work}/s{i:02d}_*.png"): os.remove(f)
        todo.append((i, fr))
    # every worker takes whole pieces of a shot, long shots are cut into pieces so that both finish together
    pieces = [(i, fr[k:k + 40]) for i, fr in todo for k in range(0, len(fr), 40)]; pieces.sort(key=lambda x: -len(x[1])); lanes = [[] for _ in range(a.jobs)]
    for x in pieces: min(lanes, key=lambda l: sum(len(y[1]) for y in l)).append(x)
    base = [sys.executable, os.path.abspath(__file__), a.story, "--jobs", str(a.jobs)] + (["--stills", a.stills] if a.stills else ["--work", work]); t = time.time()
    ps = [subprocess.Popen(base + ["--worker", json.dumps(sorted(l))], stdout=open(f"{work}/log{k}.txt", "w"), stderr=subprocess.STDOUT) for k, l in enumerate(lanes) if l]; want = sum(len(f) for _, f in todo); last = 0
    while any(q.poll() is None for q in ps):
        time.sleep(2 if a.stills else 10)
        if time.time() - last > 120 and not a.stills: last = time.time(); print(f"{len(glob.glob(work + '/s??_????.png'))} of {want} pictures, {(time.time() - t) / 60:.0f} min", flush=True)
    if any(q.returncode for q in ps): print("".join(open(f).read()[-1500:] for f in glob.glob(f"{work}/log*.txt"))); sys.exit("RENDER FAILED")
    from PIL import Image; import numpy as np
    tx = Text(shots, times)
    if a.stills:
        for i, fr in todo:
            for f in fr: q = f"{work}/s{i:02d}_{f:04d}.png"; im = Image.open(q).convert("RGB").resize((W, H)); tx.draw(im, times[i][0] + f / FPS); im.resize((540, 960)).save(q)
        fs = sorted(glob.glob(f"{work}/s??_????.png")); c = 6; sheet = Image.new("RGB", (c * 330, math.ceil(len(fs) / c) * 587))
        for k, f in enumerate(fs): sheet.paste(Image.open(f).resize((326, 580)), (k % c * 330, k // c * 587))
        sheet.save(f"{work}/sheet.png"); print("sheet:", f"{work}/sheet.png"); return
    mix(shots, times, voices, meta, f"{work}/sound.wav"); tmp = a.out + ".part.mp4"
    e = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", f"{work}/sound.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", "4M", "-bufsize", "8M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for i, (t0, d, vl) in enumerate(times):
        for k, fr in enumerate(between(work, i, round(d * FPS), step_of(i))): im = Image.fromarray(fr); tx.draw(im, t0 + k / FPS); e.stdin.write(im.tobytes())
    e.stdin.close(); e.wait(); os.replace(tmp, a.out); print(f"done: {a.out}, {total:.1f} seconds, {os.path.getsize(a.out) / 1e6:.1f} MB, {(time.time() - t) / 60:.0f} min")


if __name__ == "__main__": main()
