"""Profile picture and banner of the channel. usage: python3 brand/brand.py pfp|banner|small"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from studio import *
import make3d

FONT = next(p for p in ("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if os.path.exists(p))


def general(loc=(0, 0, 0), rot=0.0, scale=1.0, medals=True):
    """General Disbelief, the face of the channel: huge white moustache, monocle, medals."""
    g = Fig(coat="#5f6b3c", pants="#c9b586", hat="officer", hatc="#5f6b3c", hair="#e9e6dc", buttons=True, belt="#4a2c17", fat=1.12, loc=loc, rot=rot, scale=scale); h = g.head; M = mat("#f4f1e8", .75, bump=.5, scale=26)
    for x in (-1, 1):
        pts = [(.012, -.232, -.062, .036), (.06, -.236, -.072, .046), (.115, -.222, -.074, .042), (.165, -.196, -.05, .031), (.2, -.172, -.008, .019), (.212, -.165, .03, .008)]
        for a, b in zip(pts, pts[1:]): capsule(a[3], (a[0] * x, a[1], a[2]), (b[0] * x, b[1], b[2]), M, h, b[3], 16)
    for b in g.brows:
        for c in list(b.children): bpy.data.objects.remove(c)
    tube([(.082 + .064 * cos(a * pi / 12), -.238, .045 + .066 * sin(a * pi / 12)) for a in range(25)], .008, GOLD(), h); tube([(.146, -.236, .04), (.19, -.2, -.06), (.17, -.19, -.18)], .004, GOLD(), h)
    g.mouth.location = (0, -.205, -.135)
    for x in (-1, 1): e = empty(g.spine, (.19 * x, -.01, .525), (0, .42 * x, 0)); box((.17, .13, .025), GOLD(), parent=e, bevel=.01); [capsule(.012, (.085 * x, -.06 + k * .03, 0), (.1 * x, -.06 + k * .03, -.06), GOLD(), e, seg=8) for k in range(5)]
    if medals:
        for i, (c, k) in enumerate((("#b7262b", GOLD()), ("#24407a", mat("#c9ccd0", .25, .9)), ("#2f7a4a", GOLD()))): x = .062 + i * .058; slab([(-.022, 0), (.022, 0), (.022, -.05), (0, -.062), (-.022, -.05)], .012, mat(c, .7), (x, -.19 + i * .012, .36), (-.12, 0, .16 + i * .1), g.spine, .002); cyl(.027, .012, k, (x, -.197 + i * .012, .28), (pi / 2 - .1, 0, .16 + i * .1), g.spine, bevel=.002)
    return g


def scene_pfp():
    world("#dfe8f5", "#fff4e2", .75, 0); sun(44, -40, 3.0, "#fff1dc", 5); area((1.9, 2.0, 2.3), (0, 0, 1.45), 210, "#ffe9a8", 1.0); area((-1.9, 1.8, 2.1), (0, 0, 1.45), 150, "#ffe9a8", 1.0)
    g = general(); g.pose("stand"); g.mood("shock"); g.mouth.scale = (.95, 1, 3.0); g.look(.14, -.03, .07); g.arm(0, .1, .25, .2); g.arm(1, .1, .25, .2)
    bpy.context.scene.render.film_transparent = True; c = Cam(78); c.at((-.1, -2.62, 1.5), (.0, 0, 1.385)); return 1024, 1024


def backdrop(path):
    """Yellow background with soft rays behind the general."""
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert("RGBA"); n = im.width; y, x = np.mgrid[0:n, 0:n] / n - .5; a = np.arctan2(y + .05, x); d = np.hypot(x, y); ray = np.clip(np.cos(a * 14) * 6, -1, 1)[..., None] * np.clip(d * 1.6, 0, 1)[..., None]
    c = np.array([255, 200, 44]) + ray * np.array([0, 12, 14]) - np.clip(d - .25, 0, 1)[..., None] * np.array([30, 90, 60]); bg = Image.fromarray(np.clip(c, 0, 255).astype("uint8")).convert("RGBA"); bg.alpha_composite(im); bg.convert("RGB").save(path)


def scene_banner():
    sky("day", side=-38, angle=36, clouds=.5, horizon="#ffe2b4", top="#2f78c8", power=3.8, color="#ffedd0"); sea = Sea(wave=.12, scale=1.4, color="#2b86a8", size=500); sea.tick(2)
    import importlib.util
    sp = importlib.util.spec_from_file_location("ice", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "history", "h001-ice-carrier.py")); ice = importlib.util.module_from_spec(sp); sp.loader.exec_module(ice)
    c = ice.carrier(); c.location = (-23, 25, 0); c.rotation_euler = (0, 0, .62); c.scale = (.62,) * 3
    s = sailship(17, loc=(21, 25, 0), rot=-.75, flag="#f0b429")
    isl = rock(1, mat("#8fa04c", .95, grain=.5, scale=2, bump=.4, color2="#6d8238"), (0, 2.6, -.92), scale=(9.2, 3.6, 1.25), seed=4, rough=.12, detail=4); box((14.5, 4.4, .3), mat("#8fa04c", .95, grain=.5, scale=1), (0, 1.5, .0), bevel=.14); rock(1, SAND(), (0, 1.6, -.95), scale=(10.6, 4.4, 1.05), seed=8, rough=.1, detail=4)
    Z = .15; g = general((-3.0, -.25, Z), .12, 1.3); g.pose("stand"); g.mood("shock"); g.mouth.scale = (.95, 1, 2.8); g.look(.3, 0, .05); g.arm(0, .1, .35, .3); g.arm(1, .25, 1.45, .1, -.35)
    b = Bird("pigeon", (3.3, -.3, Z + .02), -.25, 3.2, medal=True); b.sit(.5)
    t = tank("#7d7a4a", (5.75, 1.0, Z), -.6); t.scale = (.46,) * 3
    p = plane(star="raf", color="#6a7a4c", loc=(5.9, 9, 5.0), rot=(-.05, .22, -.9), scale=.55)
    f = Fig(coat="#6b4526", pants="#8c7a55", hat="flight", scarf="#f1ead8", stache="#7a4a24", belt=True, loc=(-4.45, .5, Z), rot=.3, scale=1.1); f.pose("hipshands"); f.mood("smug"); f.look(.3)
    d = Fig(coat="#a3262a", pants="#efe9dc", hat="tricorn", hatc="#1f2430", stache="#3a2618", buttons=True, belt="#efe9dc", loc=(4.35, .6, Z), rot=-.2, scale=1.12); d.pose("think"); d.mood("happy"); d.look(-.4)
    [tree(2.3, (x, y, Z), i, "#5c8a35") for i, (x, y) in enumerate(((-5.9, 2.4), (6.6, 2.7)))]; [pine(q, False, (x, y, Z), i) for i, (x, y, q) in enumerate(((-3.6, 3.0, 2.2), (-6.7, 1.6, 1.6), (7.1, 1.4, 1.5)))]
    fo = bpy.data.fonts.load(FONT); Y = mat("#f08c00", .5, emit=.12); K = mat("#1d1a16", .5)
    for txt, z in (("GENERAL", 1.83), ("DISBELIEF", .86)):
        for m, dy, off in ((Y, 0, 0), (K, .09, .045)): o = text3d(txt, 1.3, m, (.33, .15 + dy, Z + z), parent=None, depth=.1 if m is Y else .05); o.data.font = fo; o.data.offset = off; o.data.bevel_depth = .014
    o = text3d("TRUE STORIES NOBODY BELIEVES", .345, mat("#ffffff", .5, emit=.5), (.33, -.06, Z + .2), depth=.02); o.data.font = fo; box((4.95, .12, .46), K, (.33, .06, Z + .21), bevel=.05)
    c = Cam(50); c.at((0, -12.6, 2.1), (0, 0, 1.38)); bpy.context.scene.camera.data.sensor_fit = "HORIZONTAL"; bpy.context.scene.camera.data.sensor_width = 36; bpy.context.scene.camera.data.lens = 28; return 2560, 1440


if __name__ == "__main__":
    k = sys.argv[1]; small = "small" in sys.argv; reset(); w, h = globals()["scene_" + k](); s = make3d.setup(True); s.render.threads = 2; r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 40 if small else 100; s.cycles.samples = 12 if small else 26; s.cycles.use_fast_gi = False; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.denoising_quality = "HIGH"; s.cycles.denoising_prefilter = "ACCURATE"; s.view_settings.exposure = .45
    r.filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), k + ("_small" if small else "") + ".png"); bpy.ops.render.render(write_still=True)
    if k == "pfp": backdrop(r.filepath)
