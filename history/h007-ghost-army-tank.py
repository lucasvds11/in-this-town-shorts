from studio import *

GI = dict(coat="#737a4c", pants="#857a52", hat="us", belt="#8a7d55", buttons="#4d4a30")
OLIVE = "#66703f"


def star(r, loc, rot=(0, 0, 0), parent=None, ring=False):
    """White star of the US Army, faces -y."""
    e = empty(parent, loc, rot); W = mat("#eceadf", .75); slab([((r if i % 2 == 0 else r * .39) * sin(i * pi / 5), (r if i % 2 == 0 else r * .39) * cos(i * pi / 5)) for i in range(10)], .014, W, parent=e, bevel=0)
    if ring: tube([(r * 1.14 * cos(a * pi / 18), 0, r * 1.14 * sin(a * pi / 18)) for a in range(37)], .018, W, e)
    return e


def puffy(o, w=.07, n=4):
    m = o.modifiers.new("b", "BEVEL"); m.width = w; m.segments = n; m.limit_method = "ANGLE"; return o


class Sherman:
    """Sherman tank in real size (5.8 m long, 2.6 m wide), front towards -y, origin on the ground. o moves it, s squashes and wobbles it (the balloon), gun(k) lets the barrel hang down (0 straight, 1 limp). copy(tank.o, ...) is cheap."""

    def __init__(s, loc=(0, 0, 0), rot=0.0, color=OLIVE, soft=True):
        C = mat(color, .62 if soft else .7, 0 if soft else .15, grain=.3, scale=2.2, bump=.18, coat=.12 if soft else 0); D = mat("#35342c", .85, grain=.4, scale=6, bump=.4); K = mat("#23231f", .8); e = empty(); w = .09 if soft else .05; Q = (0, 0, pi / 2)
        puffy(slab([(-2.72, 1.05), (-1.72, 1.86), (1.3, 1.86), (2.72, 1.62), (2.62, 1.05)], 2.58, C, rot=Q, parent=e, bevel=0), w); box((1.8, 5.0, .7), C, (0, 0, .76), parent=e, bevel=.08); cyl(.4, 1.8, C, (0, -2.48, .86), (0, pi / 2, 0), e, bevel=.08)
        for x in (-1, 1):
            loop = [(-2.5, .55), (-2.72, .84), (-2.55, 1.13), (-2.2, 1.16), (2.2, 1.04), (2.52, .9), (2.6, .62), (2.4, .36), (1.95, .05), (1.8, 0), (-1.7, 0), (-1.88, .05)]; puffy(slab(loop, .42, D, (x * 1.09, 0, 0), Q, e, bevel=0), .05, 2); pad = []
            for (a, b), (c, d) in zip(loop, loop[1:] + loop[:1]):
                n = max(1, round(math.hypot(c - a, d - b) / .17))
                for i in range(n): u = (i + .5) / n; box((.45, .1, .06), K, (x * 1.09, a + (c - a) * u, b + (d - b) * u), (math.atan2(d - b, c - a), 0, 0), e, .01)
            for y in (-1.55, 0, 1.55):
                box((.1, .34, .5), C, (x * 1.3, y, .62), parent=e, bevel=.04); box((.08, .85, .12), C, (x * 1.32, y, .42), parent=e, bevel=.03)
                for k in (-1, 1): cyl(.27, .1, C, (x * 1.3, y + k * .38, .33), (0, pi / 2, 0), e, bevel=.03); cyl(.19, .12, K, (x * 1.305, y + k * .38, .33), (0, pi / 2, 0), e); cyl(.1, .15, C, (x * 1.305, y + k * .38, .33), (0, pi / 2, 0), e)
            cyl(.33, .1, C, (x * 1.3, -2.32, .84), (0, pi / 2, 0), e, bevel=.03); cyl(.12, .14, K, (x * 1.3, -2.32, .84), (0, pi / 2, 0), e); cyl(.28, .1, C, (x * 1.3, 2.28, .64), (0, pi / 2, 0), e, bevel=.03); cyl(.1, .14, K, (x * 1.3, 2.28, .64), (0, pi / 2, 0), e)
            ball(.3, C, (x * .55, -1.62, 1.84), parent=e, scale=(1, 1.1, .5)); cyl(.1, .07, mat("#f2ead0", .2, coat=1), (x * 1.0, -2.36, 1.5), (pi / 2, 0, 0), e); cyl(.12, .1, C, (x * 1.0, -2.31, 1.5), (pi / 2, 0, 0), e); star(.36, (x * 1.3, .3, 1.48), (0, 0, x * pi / 2), e)
        star(.34, (0, -2.25, 1.475), (-.88, 0, 0), e, True); ball(.13, C, (-.62, -2.2, 1.45), parent=e); cyl(.035, .4, K, (-.62, -2.42, 1.5), (pi / 2 - .1, 0, 0), e)
        for x in (-.5, .5): tube([(x, -2.9, .78), (x, -2.98, .7), (x, -2.9, .62)], .03, K, e)
        cyl(.17, 1.9, mat("#9a9468", .95, bump=.5, scale=8), (0, 2.2, 1.9), (0, pi / 2, 0), e, bevel=.05)
        t = (0, -.15, 1.86); lathe([(0, .74), (.5, .73), (.82, .6), (.99, .3), (.98, .08), (.86, 0), (0, 0)], C, t, parent=e, scale=(1, 1.16, 1), seg=40); box((1.0, .7, .5), C, (0, .95, 2.24), parent=e, bevel=.14); box((.95, .3, .52), C, (0, -1.2, 2.2), parent=e, bevel=.12); ball(.25, C, (0, -1.36, 2.2), parent=e, scale=(1, .8, .9)); cyl(.3, .14, C, (-.42, .2, 2.66), parent=e, bevel=.05); cyl(.24, .05, D, (-.42, .2, 2.74), parent=e); cyl(.04, .9, K, (-.42, -.1, 2.98), (pi / 2, 0, 0), e); box((.09, .32, .12), K, (-.42, .2, 2.98), parent=e); cyl(.03, .28, K, (-.42, .1, 2.85), parent=e)
        for x in (-1, 1): star(.19, (x * .992, -.1, 2.09), (-.13, 0, x * pi / 2), e, True)
        s.o = empty(None, loc, (0, 0, rot)); s.s = empty(s.o); b = freeze(e); b.parent = s.s; s.b = b; s.g = tube([(0, 0, 0)] * 10, .085, C, s.s); s.m = ball(.115, C, parent=s.s, scale=(1, 1.3, 1)); s.gun(0)

    def gun(s, k=0.0, sway=0.0):
        p = [(sway * u * u, -1.45 - 2.0 * u * (1 - .5 * k * u), 2.2 + .05 * u - 1.35 * k * u ** 2) for u in [i / 9 for i in range(10)]]; retube(s.g, p); s.m.location = p[-1]

    def jelly(s, a): s.s.scale = (1 + .05 * a, 1 + .03 * a, 1 - .09 * a); s.s.rotation_euler = (.02 * a, .035 * a, 0)

    def pump(s, k):
        """0 = flat on the grass, 1 = full."""
        s.s.scale = (.88 + .12 * k, .9 + .1 * k, max(.04, k)); s.s.rotation_euler = (0, .1 * (1 - k) * sin(k * 9), 0); s.gun(clamp(1.1 - k) * .9)



def howitzer(color=OLIVE):
    """Field gun (also as a balloon), muzzle towards -y."""
    e = empty(); C = mat(color, .6, grain=.3, scale=3, bump=.15, coat=.1); K = mat("#2a2925", .85, bump=.4, scale=14)
    for x in (-1, 1):
        w = lathe([(.18, -.1), (.44, -.11), (.5, -.05), (.5, .05), (.44, .11), (.18, .1)], K, (x * .78, 0, .5), (0, pi / 2, 0), e); cyl(.27, .16, C, (x * .78, 0, .5), (0, pi / 2, 0), e); tube([(x * .2, .1, .55), (x * .55, 2.6, .12)], .09, C, e); box((.62, .06, .95), C, (x * .48, -.2, .98), (-.15, 0, x * -.15), e, .03)
    cyl(.06, 1.5, C, (0, 0, .5), (0, pi / 2, 0), e); b = empty(e, (0, 0, .95), (-.3, 0, 0)); box((.3, 1.2, .26), C, (0, 0, -.08), parent=b, bevel=.08); cyl(.11, 2.6, C, (0, -1.0, .1), (pi / 2, 0, 0), b); cyl(.15, .22, C, (0, -2.25, .1), (pi / 2, 0, 0), b, bevel=.04); return e


def compressor(loc, rot=0.0):
    e = empty(None, loc, (0, 0, rot)); C = mat("#7a5a34", .5, .2, grain=.3); cyl(.2, .8, STEEL("#6b7350"), (0, 0, .34), (0, pi / 2, 0), e, bevel=.06); box((.4, .3, .26), C, (-.12, 0, .66), parent=e, bevel=.04); cyl(.11, .08, IRON(), (.2, -.12, .68), (pi / 2, 0, 0), e); [cyl(.12, .07, IRON(), (x * .32, y * .2, .12), (pi / 2, 0, 0), e) for x in (-1, 1) for y in (-1, 1)]; tube([(-.2, 0, .8), (-.2, 0, .95), (-.3, 0, 1.0)], .03, IRON(), e); return e


def hedge(a, b, h=1.3, seed=1):
    """Hedge of Normandy from point a to point b."""
    q = random.Random(seed); n = max(2, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 1.0)); L = mat("#55803a", .95, grain=.7, scale=3, bump=1)
    for i in range(n): u = (i + .5) / n; rock(h * q.uniform(.55, .75), L, (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + q.uniform(-.2, .2), h * .4), scale=(1.1, .9, 1), seed=seed * 50 + i)


def tent(loc, rot=0.0, w=2.6, d=3.4, h=2.0):
    e = empty(None, loc, (0, 0, rot)); C = mat("#8f8a5e", .95, grain=.3, scale=2, bump=.3); slab([(-w / 2, 0), (w / 2, 0), (w * .42, h * .35), (0, h), (-w * .42, h * .35)], d, C, parent=e); slab([(-.35, 0), (.35, 0), (0, h * .75)], .05, mat("#3b3a28", .95), (0, -d / 2 - .01, 0), parent=e, bevel=0); cyl(.03, h + .2, WOOD(), (0, -d / 2 - .05, h / 2), parent=e, seg=8); return e


def normandy(seed=3, far=True):
    ground(mat("#6f9440", .95, grain=.7, scale=.8, bump=.5, color2="#55792f"), hills=9, flat=26, seed=seed, size=320); hedge((-16, 15), (16, 17), 1.6, seed); forest(26, (-38, 38, 22, 70), seed, ("tree",), (4, 7), z=height)
    house(5, 5, 3.2, "#c9bfa6", "#5d6470", (-6.2, 12.5, 0), .5, 1); house(4, 7, 2.6, "#bdb196", "#6b5a48", (6.8, 14, 0), -.45, 1)


def beret(f, color="#232a3d"):
    M = mat(color, .9, bump=.3, scale=24); ball(.25, M, (.05, .03, .19), (-.12, .22, 0), f.head, (1.08, 1.05, .36)); cyl(.012, .05, M, (.07, .03, .29), parent=f.head, seg=8); return f


def bicycle(loc=(0, 0, 0), rot=0.0, color="#7d2f2a"):
    """Old bicycle for a toy figure, front towards -y. Returns (empty, [wheels], pedals, fork). Saddle at z .66, grips at GRIP(x)."""
    e = empty(None, loc, (0, 0, rot)); C = mat(color, .35, .2, coat=.4); S = STEEL("#b9bec2"); K = mat("#1d1b1a", .8); ws = []
    for y in (-.5, .5):
        w = empty(e, (0, y, .32)); tube([(0, .3 * cos(a * pi / 16), .3 * sin(a * pi / 16)) for a in range(33)], .024, K, w); tube([(0, .272 * cos(a * pi / 16), .272 * sin(a * pi / 16)) for a in range(33)], .01, S, w); cyl(.03, .07, S, rot=(0, pi / 2, 0), parent=w, seg=10); [tube([(0, .27 * cos(a * pi / 5), .27 * sin(a * pi / 5)), (0, -.27 * cos(a * pi / 5), -.27 * sin(a * pi / 5))], .004, S, w) for a in range(5)]; ws.append(w)
        tube([(0, y + .345 * cos(a), .32 + .345 * sin(a)) for a in [pi * (.1 + .75 * i / 12) for i in range(13)]], .02, C, e)
    for p in ([(0, .1, .3), (0, .2, .62)], [(0, .1, .3), (0, -.34, .68)], [(0, .18, .58), (0, -.34, .7)], [(0, .1, .3), (0, .5, .32)], [(0, .18, .56), (0, .5, .32)], [(0, -.33, .86), (0, -.36, .66), (0, -.5, .32)]): tube(p, .018, C, e)
    tube([(-.27, -.12, .84), (-.25, -.24, .88), (-.1, -.33, .87), (.1, -.33, .87), (.25, -.24, .88), (.27, -.12, .84)], .014, S, e); [capsule(.022, (x * .27, -.14, .845), (x * .27, -.05, .83), K, e) for x in (-1, 1)]; ball(.1, mat("#5a3520", .5, coat=.3), (0, .22, .655), parent=e, scale=(.8, 1.3, .35)); ball(.055, mat("#fff0c0", .2, emit=.6), (0, -.42, .76), parent=e)
    p = empty(e, (0, .1, .3)); cyl(.07, .02, S, rot=(0, pi / 2, 0), parent=p); [(tube([(x * .05, 0, 0), (x * .07, 0, x * .1)], .01, S, p), box((.08, .07, .02), K, (x * .1, 0, x * .1), parent=p)) for x in (-1, 1)]; return e, ws, p


def frenchman(i, old=False, **k):
    h = ("#8d8a84", "#b9b6ae")[i] if old else ("#33241a", "#5a3a20")[i]; return beret(Fig(coat=("#2f5a8c", "#8a7a5c")[i], pants=("#4a4640", "#3d4352")[i], hair=h, stache=h, scarf=("#b5392c", None)[i], buttons=("#d8d2c0", "#3a2a1c")[i], apron=None, **k), ("#232a3d", "#3a2f2a")[i])


def smile(f, w=.062):
    """Broad smile instead of the round mouth."""
    o = tube([(w * k / 5, -.212 + .9 * (w * k / 5) ** 2, -.115 + .03 * (k / 5) ** 2) for k in range(-5, 6)], .0095, mat("#5b1f1c", .5), f.head); show(f.mouth, False); return f


def rifle(parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = empty(parent, loc, rot); W = WOOD("#6b4226"); capsule(.026, (0, 0, -.35), (0, 0, .25), W, e); box((.045, .1, .24), W, (0, .03, -.42), (.12, 0, 0), e, .015); cyl(.013, .5, IRON(), (0, -.01, .45), parent=e, seg=10); return e


# ---------------------------------------------------------------- shots
def s1():
    sky("morning", side=-45, angle=30, clouds=.6); normandy(); tent((-5.5, 5.5, 0), .5); truck("#5d6545", (5.6, 8, 0), -.5); g = empty(); T = Sherman(); T.o.parent = g; P = ((-1.72, -1.75, pi / 2 - .75), (1.72, -1.75, -pi / 2 + .75), (-1.72, 1.55, pi / 2 - .3), (1.72, 1.55, -pi / 2 + .3)); M = [Fig(**GI, hair=("#3a2618", "#c9a45a", "#7a3a1c", "#2a1a10")[i], stache=(None, None, "#7a3a1c", None)[i], loc=(x, y, 0), rot=r, parent=g, scale=1.08) for i, (x, y, r) in enumerate(P)]; [smile(m) for m in M[:3]]; cam = Cam(36)
    def f(t, d):
        u = t / d; g.rotation_euler.z = -.62 + .17 * t; h = .82 + .4 * ramp(t, .05, .5) + .17 * ramp(t, .9, 1.25) + .025 * sin(t * 7); T.o.location = (0, 0, h); T.o.rotation_euler = (.018 * sin(t * 5), .028 * sin(t * 3.6), 0); bpy.context.view_layer.update()
        for i, (m, (x, y, r)) in enumerate(zip(M, P)):
            m.pose("stand"); m.walk(t + i * .31, 1.0, .3, False); m.mood(("happy", "smug", "happy", "neutral")[i]); m.look((.25, -.25, .1, -.1)[i], -.12); m.idle(t, i); s = -1 if x < 0 else 1
            for k in (0, 1): m.reach(k, g.matrix_world @ Vector((s * 1.36, y + (-.2 if (k == 0) == (x > 0) else .2) * 1 - .1, h - .03)))
        cam.at(lerp((-1.6, -11.6, 1.25), (1.2, -10.2, 1.9), ease(u)), lerp((0, 0, 1.95), (0, 0, 2.0), ease(u)), 34)
    return f


def s2():
    sky("day", clouds=.6); normandy(5); box((3.4, 60, .06), mat("#c2a878", .95, grain=.5, scale=1, bump=.4), (-.2, 20, 0), bevel=0); hedge((-3.2, 3), (-4.5, 14), 1.4, 7); hedge((3.4, 3.5), (4.6, 14), 1.4, 8); B = [bicycle(rot=r, color=c) for r, c in ((.42, "#7d2f2a"), (.2, "#2f5d48"))]; M = [frenchman(i, parent=B[i][0], loc=(0, .2, .07)) for i in (0, 1)]; bag = empty(B[1][0], (0, -.56, .72)); [capsule(.035, (-.02 + k * .05, 0, 0), (-.06 + k * .09, -.02, .42), mat("#d9a25a", .7, bump=.3), bag) for k in (-1, 0, 1)]; box((.32, .2, .2), WOOD("#b98a50"), (0, 0, 0), parent=bag)
    G = Fig(**GI, hair="#5a3a20", loc=(1.08, -.35, 0), rot=-.75, scale=1.06); rifle(G.spine, (-.1, .24, .32), (0, .55, 0)); cam = Cam(34); J = .95
    def f(t, d):
        u = t / d; s = ramp(t, -1.2, J + .1)
        for i, (b, m) in enumerate(zip(B, M)):
            e, ws, p = b; k = clamp((t - .1 * i) / J); y = 2.6 * (1 - k) ** 2; r = e.rotation_euler.z; e.location = ((-.98, -.02)[i] - sin(r) * y, (-.25, .25)[i] + cos(r) * y, 0); a = y * 3.2; [setattr(w.rotation_euler, "x", a) for w in ws]; p.rotation_euler.x = a * .6; st = ramp(t, J - .2, J + .1); bpy.context.view_layer.update()
            m.pose("stand"); q = a * .6; [m.leg(j, lerp(.75 + .35 * sin(q + j * pi), .12, st), lerp(1.0 - .3 * sin(q + j * pi), .05, st), lerp(.1, .3, st)) for j in (0, 1)]; m.spine.rotation_euler.x = .12 - .18 * st; o = ramp(t, J, J + .25); m.mood("happy" if o < .5 else "shock"); m.look((.12, .0)[i] + .05 * sin(t * 2), -.12 * o); m.idle(t, i); [m.reach(j, e.matrix_world @ Vector(((-.27, .27)[j], -.1, .87))) for j in (0, 1)]
            if i == 0 and t > 2.3: w = ramp(t, 2.3, 2.6); m.arm(0, .5 * w, 1.0 * w, .3, -1.5 * w)
        G.pose("stand"); G.mood("smug"); G.look(-.35 + .55 * ramp(t, 2.6, 2.9), 0); G.idle(t, 3); G.arm(0, .1, .3, .2); w = back(ramp(t, 3.0, 3.3)); G.arm(1, .1 * w, .12 + 1.38 * w, .15, -2.0 * w - .12 * sin(t * 9) * w); t > 2.0 and G.talk(t)
        cam.at(lerp((-.3, -7.0, 1.55), (.1, -6.0, 1.5), ease(u)), (.05, 0, 1.2), 34)
    return f


def s3():
    sky("golden", side=-50, angle=30); normandy(8); T = Sherman((.55, 2.2, 0), -.62); cp = compressor((-1.9, 1.5, 0), .4); A = Fig(**GI, hair="#c9a45a", loc=(-.62, -1.35, 0), rot=.5, scale=1.06); B = Fig(**GI, hair="#3a2618", loc=(1.95, -.9, 0), rot=-.5, scale=1.06); smile(A); smile(B); tube([(-1.5, 1.5, .5), (-1.1, 1.2, .05), (-.5, 1.6, .03), (-.1, 2.1, .3)], .035, mat("#a3402c", .6)); cam = Cam(36)
    def f(t, d):
        u = t / d; b = t - 1.15; j = math.exp(-2.2 * b) * sin(b * 15) if b > 0 else 0; T.jelly(j * 1.9); w = ramp(t, 1.2, 1.6); up = ramp(t, 3.2, 3.9); T.gun(.62 * w + .1 * j, .12 * j); T.o.rotation_euler.x = 0; T.s.rotation_euler.x += -.2 * up - .012 * sin(t * 6) * up; T.o.location.z = .48 * up; T.o.location.x = .55
        bpy.context.view_layer.update(); nose = T.s.matrix_world @ Vector((-.75, -2.75, .62)); side = T.s.matrix_world @ Vector((1.25, -2.0, 1.25))
        A.pose("stand"); A.mood("smug" if t > 1 else "neutral"); A.look(.35 - .3 * ramp(t, 3.6, 4), 0); A.idle(t); B.pose("stand"); B.mood("happy"); B.look(-.5, 0); B.idle(t, 2); B.arm(0, .2, .6, .3, -.3)
        A.root.location = (nose.x - .28, nose.y - .22, 0); h = T.s.matrix_world @ Vector((-.8, -2.85, .75)); A.arm(0, -.1, .8, .25, 1.7)
        if t < 1.05: k = ramp(t, .6, 1.05); A.arm(1, .6 + 1.2 * k, .5, 1.3 - .9 * k)
        else: A.reach(1, h)
        B.arm(1, .6, .2, 1.3, .7); cam.at(lerp((-2.0, -9.6, 1.6), (-1.0, -8.9, 1.5), ease(u)), lerp((-.05, 0, 1.5), (-.15, 0, 1.55), ease(u)), 33)
    return f


def s4():
    room((10, 9, 9), "#8a6b48", "#7a5a38"); W = WOOD("#5e4128"); [box((.28, .28, 9), W, (x, 4.2, 4.5)) for x in (-3.4, 3.4, 0)]; box((10, .3, .3), W, (0, 4.1, 4.6)); window((-1.7, 4.4, 3.5), 1.3, 1.3); window((1.7, 4.4, 3.5), 1.3, 1.3); area((-3.4, -4.5, 5), (0, 1, 1), 520, "#ffe3bc", 3); area((4, -3, 3.5), (0, 1, 1), 160, "#bcd4ff", 3); lamp((.3, .6, 3.5), 90, "#ffcf90", .2); cyl(.02, 2.6, IRON(), (.3, .6, 5.0)); box((10, .3, .3), W, (0, 4.1, 7.2)); cyl(.3, .2, mat("#3f5a48", .4, coat=.4), (.3, .6, 3.72), r2=.06)
    T = Sherman((1.15, 2.3, 0), -.42); E = empty(None, (-.62, -.65, 0), (0, 0, .62)); [tube(p, .025, WOOD("#b98a50"), E) for p in ([(-.36, 0, 0), (-.05, 0, 1.95)], [(.36, 0, 0), (.05, 0, 1.95)], [(0, .55, 0), (0, 0, 1.8)], [(-.34, -.05, .72), (.34, -.05, .72)])]; cv = empty(E, (0, -.06, 1.16), (-.08, 0, 0)); box((.95, .04, .8), mat("#f3eedd", .9), parent=cv)
    def sh(pts, c, k): slab(pts, .008, mat(c, .8), (0, -.024 - k * .004, 0), parent=cv, bevel=0)
    sh([(-.46, -.38), (.46, -.38), (.46, -.1), (-.46, -.14)], "#7fa04a", 0); sh([(-.46, -.14), (.46, -.1), (.46, .38), (-.46, .38)], "#9cc8e6", 0); sh([(-.34, -.2), (-.28, -.28), (.24, -.28), (.32, -.18), (.24, -.1), (-.3, -.1)], "#35342c", 1); sh([(-.36, -.1), (-.24, .05), (.22, .05), (.3, -.1)], "#66703f", 2); sh([(-.16, .05), (-.13, .2), (.1, .2), (.14, .05)], "#66703f", 2); sh([(-.43, .1), (-.14, .09), (-.14, .14), (-.43, .15)], "#66703f", 3); ball(.055, mat("#f2b632", .8), (.34, -.03, .27), parent=cv, scale=(1, .2, 1))
    A = Fig(**{**GI, "hat": None}, hair="#4a2c1a", stache="#4a2c1a", loc=(-1.3, -.95, 0), rot=1.0, scale=1.06); beret(A, "#8a2f2a"); pal = empty(A.hand[1], (0, -.08, -.02), (.5, 0, 0)); cyl(.17, .018, WOOD("#c99a5c"), parent=pal, scale=(1.2, 1, 1)); [ball(.03, mat(c, .4), (.12 * cos(i * 1.25), .1 * sin(i * 1.25), .015), parent=pal, scale=(1, 1, .5), seg=10) for i, c in enumerate(("#b5392c", "#2f5fa8", "#f2b632", "#f3eedd", "#4f8f3a"))]
    B = Fig(**GI, hair="#c9a45a", loc=(.98, -1.05, 0), rot=pi - .95, scale=1.06); br = [(capsule(.01, (0, .06, 0), (0, -.16, 0), WOOD("#d8b070"), h), capsule(.016, (0, -.16, 0), (0, -.2, 0), mat(c), h)) for h, c in ((A.hand[0], "#b5392c"), (B.hand[1], "#f3f0e4"))]; B.root.rotation_euler.z = pi + .35; cyl(.14, .24, STEEL(), (.45, -1.5, .12)); cyl(.125, .01, mat("#f3f0e4"), (.45, -1.5, .245)); bpy.context.view_layer.update(); cam = Cam(38)
    def f(t, d):
        u = t / d; A.pose("stand"); A.mood("happy"); A.look(-.1, .05); A.idle(t); A.arm(1, .7, .15, 1.1, .2); A.reach(0, E.matrix_world @ Vector((-.2 + .12 * sin(t * 3.4), -.3, 1.2 + .1 * sin(t * 5)))); B.pose("stand"); B.mood("neutral"); B.look(.25 + .3 * ramp(t, 2.6, 3.0) , 0); B.idle(t, 2); B.arm(0, .1, .8, .25, 1.7)
        B.arm(1, 1.75 + .18 * sin(t * 5), .05, .25 + .1 * sin(t * 3.5)); cam.at(lerp((-.5, -6.5, 1.85), (-.1, -5.9, 1.75), ease(u)), lerp((-.05, .5, 1.5), (-.15, .5, 1.5), ease(u)), 34)
    return f


def s5():
    sky("night", light=1.1, power=1.9); ground(mat("#4f7040", .95, grain=.7, scale=.8, bump=.5, color2="#3d5a30"), hills=9, flat=26, seed=4, size=300); forest(24, (-30, 30, 17, 50), 4, ("tree", "pine"), (4, 7), z=height); area((-5, -6, 6), (0, 3, 0), 900, "#ffd9a0", 2); area((6, -2, 6), (0, 4, 0), 380, "#a9c6ff", 3); tent((4.9, 10.5, 0), -.3); lamp((4.6, 8.2, 1.2), 60, "#ffb868", .2)
    T = Sherman((-1.1, 2.4, 0), .5); tr = empty(None, (3.1, 6.6, 0), (0, 0, -.5)); k_ = freeze(truck(OLIVE)); k_.parent = tr; hw = empty(None, (1.75, -.5, 0), (0, 0, -.35)); k2 = freeze(howitzer()); k2.parent = hw; cp = compressor((.1, -2.3, 0), .3); M = [Fig(**GI, hair="#3a2618", loc=(-1.85, -2.2, 0), rot=.5, scale=1.06), Fig(**GI, hair="#c9a45a", loc=(2.75, 1.2, 0), rot=-.5, scale=1.06)]; [smile(m) for m in M]; H = mat("#a3402c", .6); tube([(.0, -2.1, .4), (-.4, -1.4, .04), (-.6, -.6, .03), (-.4, -.2, .2)], .035, H); tube([(.3, -2.1, .4), (.8, -1.5, .04), (1.1, -.6, .1)], .035, H); cam = Cam(33)
    def f(t, d):
        u = t / d; g = lambda a, b: .05 + .95 * (back(ramp(t, a, b)) if t < b + .01 else 1 + .05 * math.exp(-4 * (t - b)) * sin((t - b) * 20)); a = .04 + .96 * ramp(t, .1, 1.5) + (.06 * math.exp(-4 * (t - 1.5)) * sin((t - 1.5) * 20) if t > 1.5 else 0); T.pump(a); b = g(1.3, 2.3); tr.scale = (.9 + .1 * b, .9 + .1 * b, b); c = g(1.9, 3.0); hw.scale = (.9 + .1 * c, .9 + .1 * c, c); cp.location.z = .012 * sin(t * 60)
        for i, m in enumerate(M): m.pose("stand"); m.mood("happy"); m.look((.5, -.5)[i], (-.05, .1)[i]); m.idle(t, i)
        M[0].arm(1, 1.35 + .1 * sin(t * 5), .35, .2); M[0].arm(0, .2, .3, .3); w = .8 * ramp(t, .2, .7); [M[1].arm(s, .3, .5 + 1.7 * w + .15 * sin(t * 6), .1, -.3) for s in (0, 1)]; cam.at(lerp((.6, -10.4, 2.5), (.15, -9.6, 2.9), ease(u)), lerp((.1, 1, 1.5), (0, 1.5, 1.6), ease(u)), 32)
    return f


def halftrack(loc=(0, 0, 0), rot=0.0):
    """American half-track with big loudspeakers that point over the tail (+y). front towards -y."""
    e = empty(None, loc, (0, 0, rot)); C = mat(OLIVE, .6, .1, grain=.35, scale=3); K = mat("#23221f", .85, bump=.4, scale=14); loft([[(-w, y, .75), (w, y, .75), (w, y, z), (-w, y, z)] for y, w, z in ((-2.9, .6, 1.5), (-1.5, .72, 1.68))], C, parent=e, smooth=False); box((1.95, 1.1, 1.0), C, (0, -1.0, 1.25), parent=e, bevel=.05); box((1.8, .05, .55), GLASS(), (0, -1.5, 2.0), (-.15, 0, 0), e); box((1.95, .08, .1), C, (0, -1.45, 2.3), parent=e); box((1.95, 3.0, .9), C, (0, 1.0, 1.35), parent=e, bevel=.04); box((1.8, 2.85, .1), K, (0, 1.0, 1.83), parent=e)
    for x in (-1, 1):
        cyl(.45, .28, K, (x * .85, -2.3, .45), (0, pi / 2, 0), e, bevel=.07); cyl(.25, .3, C, (x * .86, -2.3, .45), (0, pi / 2, 0), e); box((.42, 1.1, .08), C, (x * .85, -2.3, .98), parent=e); ball(.12, mat("#fff3cf", .3, emit=1.0), (x * .5, -2.95, 1.35), parent=e); puffy(slab([(-.95, .5), (-.75, .1), (-.55, 0), (1.0, 0), (1.25, .1), (1.45, .5), (1.25, .8), (-.75, .8)], .36, K, (x * .85, 1.0, 0), (0, 0, pi / 2), e, bevel=0), .06, 2); [cyl(.15, .4, C, (x * .85, .6 + i * .36, .2), (0, pi / 2, 0), e) for i in range(4)]; cyl(.28, .4, C, (x * .85, .25, .45), (0, pi / 2, 0), e); cyl(.25, .4, C, (x * .85, 2.15, .45), (0, pi / 2, 0), e); star(.3, (x * .985, 1.0, 1.4), (0, 0, x * pi / 2), e)
    S = empty(e, (0, 1.75, 1.86)); B = mat("#4a4f38", .5, .2, grain=.3); box((1.9, .8, 1.7), B, (0, -.15, .85), parent=S, bevel=.05); s = []
    for x in (-1, 1):
        for z in (.45, 1.27): h = empty(S, (x * .47, .25, z)); lathe([(.05, -.12), (.1, .0), (.2, .16), (.4, .32), (.43, .32), (.42, .28), (.22, .1), (.14, -.1)], mat("#a9a78f", .35, .5), rot=(-pi / 2, 0, 0), parent=h); ball(.11, mat("#17150f", .4), (0, .03, 0), parent=h); s.append(h)
    return e, S, s


def s6():
    sky("night", light=1.0, power=1.7, clouds=.5); ground(mat("#465f3c", .95, grain=.7, scale=.8, bump=.5, color2="#35502b"), hills=10, flat=22, seed=6, size=320); forest(30, (-34, 34, 14, 60), 9, ("pine", "tree"), (4, 8), z=height); cyl(2.6, .1, mat("#f4efd6", 1, emit=3), (-22, 120, 36), (pi / 2, 0, 0), seg=48, scale=(2.2, 2.2, 1)); area((-4, -7, 4.5), (0, 0, 2), 620, "#ffd2a0", 2); area((6, -4, 5), (0, 0, 2), 300, "#9dbcff", 3)
    e, S, hs = halftrack((-.75, 2.6, 0), pi + .85); G = mat("#ffe9a8", 1, emit=1.1); rings = []
    for i in range(6): o = tube([(cos(a * pi / 24), 0, sin(a * pi / 24)) for a in range(49)], .014, G); rings.append(o)
    A = Fig(**GI, hair="#3a2618", loc=(-1.5, -1.3, 0), rot=.3, scale=1.06); B = Fig(**GI, hair="#7a3a1c", loc=(.3, -1.7, 0), rot=.2, scale=1.06); smile(B); cam = Cam(33)
    def f(t, d):
        u = t / d; k = abs(sin(t * 9)); S.scale = (1 + .012 * k, 1, 1 + .02 * k); [setattr(h, "scale", (1 + .09 * k,) * 3) for h in hs]; bpy.context.view_layer.update(); o0 = S.matrix_world @ Vector((0, .7, .86)); n = (S.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
        for i, o in enumerate(rings): p = (t * .75 + i / 6) % 1; o.location = o0 + n * (.1 + p * 2.6); r = .8 + .75 * p; o.scale = (r, r, r); o.rotation_euler = (0, 0, .85); o.hide_render = p > .96
        for m, s in ((A, 0), (B, 3)): m.pose("stand"); m.mood("scared" if m is A else "happy"); m.look((.2 if s == 0 else -.2), 0); m.idle(t, s)
        for j in (0, 1): A.arm(j, .1, 1.5, .1, -2.15)
        B.arm(0, .9 + .5 * sin(t * 6), .5, .9); B.arm(1, .9 - .5 * sin(t * 6), .5, .9); B.root.location.z = .05 * abs(sin(t * 6)); cam.at(lerp((-.9, -9.4, 1.6), (.1, -8.7, 1.9), ease(u)), lerp((.15, .6, 1.75), (.1, .6, 1.85), ease(u)), 32)
    return f


def patch(f, i, c1="#24407a", c2="#f2c53a"):
    """Made-up shoulder patch on the sleeve."""
    x = -1 if i == 0 else 1; e = empty(f.sh[i], (x * .068, 0, -.07), (0, 0, x * pi / 2)); cyl(.058, .016, mat(c1, .8), rot=(pi / 2, 0, 0), parent=e, seg=24, bevel=0); slab([(0, .045), (.032, -.028), (-.032, -.028)], .022, mat(c2, .8), parent=e, bevel=0)


def sidecap(f, c="#737a4c"): slab([(-.2, 0), (.2, 0), (.17, .1), (0, .135), (-.17, .1)], .2, mat(c, .8), (.03, 0, .2), (0, .12, pi / 2), f.head, .05); return f


def s7():
    room((8, 6.4, 7.5), "#c29a62", "#7a4e2c"); window((-2.0, 3.12, 2.4), 1.3, 1.7); area((-3, -4, 4), (0, 0, 1), 330, "#ffe0b0", 2.5); area((3.5, -3, 3), (0, 0, 1), 90, "#bcd4ff", 3); lamp((.9, 1.6, 3.0), 45, "#ffc27a", .15)
    bar = empty(None, (1.2, 2.1, 0)); box((3.6, .7, 1.05), WOOD("#6b3f22"), (0, 0, .52), parent=bar); box((3.8, .85, .08), WOOD("#8a5a33"), (0, 0, 1.08), parent=bar); [box((2.8, .3, .05), WOOD(), (.1, .85, z), parent=bar) for z in (1.75, 2.35)]; q = random.Random(4)
    for z in (1.78, 2.38):
        for i in range(11): c = q.choice(("#2f5d38", "#7a2a22", "#c9a24a", "#3b4f6b")); lathe([(0, 0), (.055, 0), (.055, .24), (.02, .32), (.02, .4), (0, .4)], mat(c, .15, coat=.8), (-1.15 + i * .25, .85, z), parent=bar, seg=14)
    wt = Fig(coat="#f0ece0", pants="#2a2622", hair="#3a2618", stache="#3a2618", apron="#ffffff", tie="#1c1a20", loc=(-.02, 2.75, .0), rot=.0, scale=1.06); table(1.25, .85, .74, (-.25, -.25, 0), "#8a5a33"); [(lathe([(0, 0), (.05, 0), (.012, .02), (.012, .09), (.055, .13), (.06, .22), (.05, .22), (0, .12)], mat("#b9d3dc", .1, coat=1), (x, y, .78), seg=16), cyl(.045, .06, mat("#7a1f2b", .2), (x, y, .945), bevel=0)) for x, y in ((-.5, -.35), (.05, -.4))]
    A = sidecap(Fig(**{**GI, "hat": None}, tie="#4a4630", hair="#c9a45a", loc=(-.88, .1, 0), rot=.55, scale=1.06)); B = sidecap(Fig(**{**GI, "hat": None}, tie="#4a4630", hair="#3a2618", loc=(.42, .15, 0), rot=-.5, scale=1.06)); smile(B); [patch(m, i) for m in (A, B) for i in (0, 1)]; [box((.45, .45, .08), WOOD(), (x, y, .4)) for x, y in ((-.88, .1), (.42, .15))]
    S = Fig(coat="#3c3a44", pants="#2c2a30", stache="#1c1614", hair="#1c1614", loc=(1.28, -.55, 0), rot=-.25, scale=1.06); beret(S, "#2a2630"); box((.45, .45, .08), WOOD(), (1.28, -.55, .4)); np_ = empty(None, (1.2, -1.05, 1.0), (.25, 0, -.25)); [box((.3, .012, .44), mat("#e6e0cc", .9, grain=.15, scale=30), (x * .15, 0, 0), (0, 0, x * .2), np_, .002) for x in (-1, 1)]; boxes([((.22, .004, .018), (x * .15, -.012 - .005, .1 - k * .055)) for x in (-1, 1) for k in range(5)], mat("#6b665a", .9), np_); [text3d(w, .075, mat("#1c1a18"), (x, -.034, .165), (pi / 2, 0, x / .15 * .2), np_, .002) for w, x in (("JOUR", -.15), ("NAL", .15))]; cam = Cam(40)
    def f(t, d):
        u = t / d; lean = ramp(t, .9, 1.5)
        for m, s in ((A, 0), (B, 2)): m.pose("sit"); m.mood("happy"); m.idle(t, s)
        A.look(.35, 0); A.talk(t); A.arm(0, .9 + .35 * sin(t * 5), .35, 1.1); A.arm(1, .8, .1, .9); B.look(-.45, 0, .08 * sin(t * 7)); B.arm(0, .8, .1, .8); B.arm(1, .9, .15, 1.0 + .5 * ramp(t, 2, 2.4))
        S.pose("sit"); S.mood("shock" if t > 1.4 else "neutral"); S.spine.rotation_euler = (.05, -.22 * lean, 0); S.look(-.75 * lean, .05, -.12 * lean); S.idle(t, 1); np_.location = (1.2 - .07 * lean, -1.05, .96 - .05 * lean); bpy.context.view_layer.update(); [S.reach(i, np_.matrix_world @ Vector(((-.3, .3)[i], .03, -.08))) for i in (0, 1)]
        wt.pose("stand"); wt.mood("neutral"); wt.look(.3, .1); wt.idle(t, 4); wt.arm(0, .9, .1, 1.0, .4); wt.arm(1, 1.0, .1, 1.0 + .2 * sin(t * 9), .4); cam.at(lerp((-.2, -6.6, 1.75), (.45, -5.5, 1.55), ease(u)), lerp((.22, 0, 1.3), (.3, 0, 1.25), ease(u)), 36)
    return f


def rhine(y=46, w=34): box((500, w, .1), mat("#5590aa", .45, grain=.5, scale=.12, color2="#3f7896"), (0, y + w / 2, .05), bevel=0); [box((500, .8, .25), mat("#b7a67a", .95, grain=.5, scale=.5), (0, yy, .05), bevel=.05) for yy in (y, y + w)]


def s8():
    sky("morning", side=-50, angle=32, clouds=.7); ground(mat("#7d9a48", .95, grain=.6, scale=.35, bump=.3, color2="#64853a"), hills=12, flat=75, seed=2, size=460); rhine(50, 26); P = Sherman().o; K = freeze(truck(OLIVE)); H = freeze(howitzer()); q = random.Random(3)
    for j in range(6):
        for i in range(7): o = copy(P if (i + j) % 5 else K, ((i - 3) * 5.2 + q.uniform(-.5, .5), 8 + j * 7.2, 0), (0, 0, pi + q.uniform(-.12, .12)))
    [copy(H, (-9 + i * 3.4, 2.2, 0), (0, 0, pi + q.uniform(-.1, .1))) for i in range(7)]; tp = tent((-14, 1, 0), .2); [copy(tp, (x, y, 0), (0, 0, r)) for x, y, r in ((15, 3, -.3), (-20, 12, .1), (21, 14, -.2), (-20, 24, .2), (21, 28, 0))]; show(P, False); show(H, False); show(K, False); tp2 = tree(1, (0, 0, -500), 2); [copy(tp2, (q.uniform(-60, 60), 80 + q.uniform(0, 30), 0), (0, 0, i), q.uniform(5, 9)) for i in range(34)]; [house(5, 5, 3, "#e0d2b4", "#9c4a38", (x, 84 + abs(x) * .1, 0), .1 * i, 1) for i, x in enumerate((-16, -7, 4, 15))]
    g = empty(); T = Sherman((0, 0, 1.15)); T.o.parent = g; PP = ((-1.72, -1.6, 0), (1.72, -1.6, 0), (-1.72, 1.6, 0), (1.72, 1.6, 0)); M = [Fig(**GI, loc=p, parent=g, scale=1.08) for p in PP]; cam = Cam(34)
    def f(t, d):
        u = t / d; g.location = (-4.6 + 1.15 * t, -7.5, 0); g.rotation_euler.z = pi / 2; T.o.location.z = 1.15 + .04 * sin(t * 7); T.o.rotation_euler.y = .02 * sin(t * 4); bpy.context.view_layer.update()
        for i, (m, (x, y, z)) in enumerate(zip(M, PP)): m.pose("stand"); m.walk(t + i * .3, 1, .5, False); m.idle(t, i); s = -1 if x < 0 else 1; k = 1 if x < 0 else 0; m.reach(k, g.matrix_world @ Vector((s * 1.36, y - .05, T.o.location.z - .03))); m.arm(1 - k, .3 * sin(t * 6), .2, .3)
        cam.at(lerp((-5.5, -21, 5.5), (1.5, -28, 13.5), ease(u)), lerp((-2.5, -5, .7), (0, -1, -.6), ease(u)), 34)
    return f


def s9():
    sky("grey", light=1.05, power=2.2); ground(mat("#6d8245", .95, grain=.6, scale=.6, bump=.5, color2="#566c36"), hills=10, flat=90, seed=7, size=420); rhine(9, 24); P = Sherman().o; q = random.Random(5); W = []
    for j in range(3):
        for i in range(8): W.append(copy(P, ((i - 3.5) * 5.4 + j * 2, 38 + j * 9, .3 + j * .9), (0, 0, q.uniform(-.25, .25)), 1.25))
    box((200, 40, 1.9), mat("#7d9a48", .95, grain=.6, scale=.35, color2="#64853a"), (0, 73, .2)); show(P, False); [tent((x, 66, 0), .1, 4, 5, 3) for x in (-9, 0, 10)]; fp = tree(1, (0, 0, -500), 3); [copy(fp, (q.uniform(-46, 46), 70 + q.uniform(0, 30), 0), (0, 0, i), q.uniform(8, 13)) for i in range(30)]
    G = dict(coat="#6b7278", pants="#5f666c", belt=True, buttons="#a9adb0"); A = Fig(**G, hat="officer", hatc="#6b7278", stache="#8a7a5c", hair="#8a7a5c", longcoat=True, loc=(-.72, .2, 0), rot=pi - .95, scale=1.06); B = Fig(**G, hat="helmet", loc=(.78, .45, 0), rot=pi + .75, scale=1.06); bi = empty(B.head, (0, -.27, .045)); [capsule(.045, (x * .06, .02, 0), (x * .065, -.16, 0), IRON(), bi, .055) for x in (-1, 1)]; [rock(.42, mat("#b39b6a", .95, bump=.6, scale=9), (-1.9 + i * .76, 1.25, .18 + .32 * j + .0), scale=(1, .6, .5), seed=i + 9 * j, rough=.15, detail=3) for j in range(2) for i in range(6)]; h = howitzer("#6b7278"); h.location = (2.9, 4.0, 0); h.rotation_euler.z = pi + .1; cam = Cam(36)
    def f(t, d):
        u = t / d; A.pose("stand"); A.mood("angry" if t < 1.2 else "shock"); v = ramp(t, 1.3, 1.75); A.root.rotation_euler.z = lerp(pi - .95, .3, v); A.look(.25 * (1 - v), 0); A.idle(t); A.talk(t); A.arm(1, lerp(1.55, .3, v) + .06 * sin(t * 9), lerp(.5, 1.5, v), .1); A.arm(0, .1 + .5 * v, .25, .4 + .6 * v); B.pose("stand"); B.mood("neutral"); B.look(-.25 - .2 * sin(t * 1.3), -.02); bpy.context.view_layer.update(); B.idle(t, 0); [B.reach(i, bi.matrix_world @ Vector(((-.1, .1)[i], -.06, -.05))) for i in (0, 1)]
        for i, w in enumerate(W): a = sin(t * 5 + i * 1.7); w.scale = (1.25, 1.25, 1.25 + .05 * a); w.rotation_euler.y = .03 * a
        cam.at(lerp((-.9, -5.2, 2.15), (.2, -4.3, 2.0), ease(u)), lerp((0, 4, 1.5), (0, 6, 1.75), ease(u)), 34)
    return f


def s10():
    sky("golden", side=-40, angle=24, light=.95); ground(mat("#7d9a48", .95, grain=.6, scale=.35, bump=.4, color2="#64853a"), hills=0, size=500).location.z = -.9; w = Sea(wave=.1, scale=1.6, color="#3f7f9c", deep="#2a5f7c"); q = random.Random(8); far = box((900, 400, 1.6), mat("#7d9a48", .95, grain=.6, scale=.35, color2="#64853a"), (0, 248, .1), bevel=.3); fp = tree(1, (0, 0, -500), 3); [copy(fp, (q.uniform(-40, 40), 54 + q.uniform(0, 30), .8), (0, 0, i), q.uniform(5, 9)) for i in range(34)]; [house(5, 5, 3, "#e0d2b4", "#9c4a38", (x, 52 + abs(x) * .1, .9), .1 * i, 1) for i, x in enumerate((-13, 9, 16))]
    R_ = mat("#8d8a78", .6, grain=.25, scale=2); F = []; fl = empty(); body([(-2.6, .1, .1, .35), (-2.3, .42, .34, .2), (-1.6, .5, .4, .1), (1.6, .5, .4, .1), (2.3, .42, .34, .2), (2.6, .1, .1, .35)], R_, fl, rot=(0, 0, pi / 2)); fz = freeze(fl); fz.location = (0, 0, -50)
    for i in range(26): F.append(copy(fz, (0, -21.6 + i * 2.6, 0)))
    for x in (-.95, .95): box((.85, 72, .16), STEEL("#8a8f86"), (x, 12, .62)); boxes([((.85, .06, .05), (x, -23 + i * .6, .72)) for i in range(118)], STEEL("#6a6f68"))
    T = Sherman(soft=False, color="#5d6639"); tr = [truck("#5d6545"), truck("#5d6545")]; C = Fig(**{**GI, "hat": "flight"}, loc=(-.42, .2, 2.35), parent=T.o, scale=1.06)
    def boat(seed):
        e = empty(); body([(-2.3, .1, .12, .55), (-1.9, .6, .35, .35), (0, .85, .42, .25), (2.0, .8, .4, .25), (2.2, .6, .3, .3)], mat("#6a7048", .7, grain=.3, scale=2), e); box((1.3, 3.2, .1), mat("#4a4a34"), (0, .1, .62), parent=e); m = [Fig(**GI, hair=("#3a2618", "#c9a45a")[i % 2], loc=(x, y, .25), parent=e) for i, (x, y) in enumerate(((-.38, -1.0), (.38, -.9), (-.38, 0.1), (.38, .2), (0, 1.1)))]; return e, m
    B = [boat(0), boat(1)]; sp = [Puffs((0, 0, .1), "splash", 0, 99, 7, .35, .6, .5, seed=k, up=1.3) for k in range(2)]; cam = Cam(34)
    def f(t, d):
        u = t / d; w.tick(t); T.o.location = (0, 7.5 - 2.1 * t, .7); T.o.rotation_euler.x = .006 * sin(t * 5); C.pose("stand"); C.mood("happy"); C.arm(0, .3, 2.3, .1, -.2 + .35 * sin(t * 9)); C.look(-.2); C.idle(t); [setattr(x, "location", (0, 17 + i * 9 - 2.1 * t, .7)) for i, x in enumerate(tr)]
        for i, o in enumerate(F): o.location.z = .04 * sin(t * 2 + i) - .1 * max(0, 1 - abs(o.location.y - T.o.location.y) / 3)
        for k, (b, m) in enumerate(B):
            x = (-3.9, 3.7)[k]; b.location = (x, (3.5, 8)[k] - 2.4 * t, .05 * sin(t * 2 + k)); b.rotation_euler = (.03 * sin(t * 2.4), .03 * sin(t * 1.7 + k), 0); sp[k].loc = Vector((x, b.location.y - 2.1, .1)); sp[k].tick(t + 1)
            for i, p in enumerate(m): p.pose("stand" if i == 4 else "kneel"); p.mood("neutral"); s = (-1) ** i; p.arm(0, .9 + .4 * sin(t * 4), .1, .5); p.arm(1, .9 + .4 * sin(t * 4), .1, .5); p.look(.2 * sin(t + i)); p.idle(t, i)
        cam.at(lerp((-3.2, -10.5, 4.6), (-1.2, -13, 5.6), ease(u)), lerp((.2, 4, 1.5), (0, 1, 1.5), ease(u)), 33)
    return f


def s11():
    sky("golden", side=-55, angle=26, light=.95); ground(mat("#7f9a4a", .95, grain=.6, scale=.8, bump=.4, color2="#66823a"), hills=8, flat=30, seed=3, size=300); cyl(11, .05, STONE("#b9ac92"), (0, 3, .02), seg=60); [house(4.6, 4.6, 4.2 + .5 * (i % 2), ("#d9ceb4", "#cbb994", "#e3d8c0", "#c9bfa6")[i % 4], ("#5d6470", "#8c4a36")[i % 2], (x, y, 0), r, 2) for i, (x, y, r) in enumerate(((-8, 11, .35), (-2.8, 15, .1), (2.8, 15.5, -.1), (8, 11.5, -.35)))]; forest(16, (-34, 34, 24, 50), 5, ("tree",), (5, 8), z=height)
    pl = box((3.6, 6.4, .35), CONCRETE(), (.1, 2.6, .17), (0, 0, -.5), bevel=.05); T = Sherman((.1, 2.6, .35), -.5, soft=False, color="#5d6639"); [cyl(.3, .4, STONE("#9a8f7c"), (x, y, .2), r2=.34) for x, y in ((-2.3, 1.2), (2.6, .2))]; [rock(.3, mat(c, .9, grain=.8, scale=16, color2="#4f8f3a", bump=1), (x, y, .52), seed=i) for i, (x, y, c) in enumerate(((-2.3, 1.2, "#d2453a"), (2.6, .2, "#e7b93a")))]; fp = flagpole(("#24407a", "#f2f0e8", "#b7262b"), 6.5, (-3.4, 5, 0), True)
    A = frenchman(0, True, loc=(-1.15, -1.0, 0), scale=1.02); B = frenchman(1, True, loc=(.55, -1.35, 0), scale=1.02); b, ws, p = bicycle((.78, -2.0, 0), -.9); b.rotation_euler = (0, .14, -1.0); cam = Cam(36); cr = [(-1.45, -.55, 0), (-.02, -1.05, 0)]
    def f(t, d):
        u = t / d; wave(fp, t); q = ramp(t, 3.5, 3.95)
        for i, (m, s) in enumerate(((A, 1), (B, -1))):
            bpy.context.view_layer.update(); L = [T.o.matrix_world @ Vector(v) for v in (((-1.15, -2.72, .6), (-.8, -2.85, .6)) if i == 0 else ((.75, -2.85, .6), (1.1, -2.72, .6)))]; c = (L[0] + L[1]) / 2; n = T.o.matrix_world.to_3x3() @ Vector((0, -1, 0)); m.root.location = (c.x + n.x * lerp(.45, .85, q), c.y + n.y * lerp(.45, .85, q), 0); m.root.rotation_euler.z = lerp(2.1, .2, q) if i == 0 else lerp(3.6, 2 * pi - .25, q)
            m.pose("stand"); e = (1 - q) * (.5 + .5 * sin(t * 8 + i)); m.hip.location.z = .55 - .05 * e * (1 - q) + .07 * q; [m.leg(k, .3 * (1 - q), .5 * (1 - q), .15) for k in (0, 1)]; m.spine.rotation_euler.x = .2 * (1 - q); m.mood("angry" if q < .5 else "sad"); m.look((-.5, .6)[i] * (1 - q), 0); m.idle(t, i); m.neck.rotation_euler.y = .04 * sin(t * 30) * (1 - q)
            if q < .5: [m.reach(k, L[k] if i == 0 else L[k]) for k in (0, 1)]
            else: w = back((q - .5) * 2); [m.arm(k, .5 * w, .12 + .45 * w, .2 + 1.0 * w, -.75 * w) for k in (0, 1)]
        cam.at(lerp((-1.6, -8.8, 1.55), (-1.0, -7.9, 1.5), ease(u)), lerp((-.62, 0, 1.6), (-.62, 0, 1.5), ease(u)), 34)
    return f


SHOTS = [
    ("In 1944, four American soldiers picked up a tank with their bare hands.", s1, {"full": True, "big": "1944", "sfx": [("hit", 0, .8), ("steps", .3, .5, 3.4), ("whoosh", .9, .4)], "hold": .1}),
    ("Two Frenchmen on bicycles saw it. The guard just said: the Americans are very strong.", s2, {"sfx": [("ding", .3, .35), ("pop", 1.0, .4), ("wind", 0, .3)]}),
    ("The truth? The tank was a balloon. Rubber and canvas, only ninety-three pounds.", s3, {"big": "93 POUNDS", "big_at": 3.2, "sfx": [("pop", 1.15, .8), ("wind", 0, .3)]}),
    ("It belonged to a secret unit. Eleven hundred men, many of them from art schools.", s4, {"sfx": [("click", 1.0, .3)]}),
    ("They pumped up everything: tanks, trucks, even cannons.", s5, {"full": True, "sfx": [("engine", 0, .45), ("pop", 1.5, .5), ("pop", 2.3, .5), ("pop", 3.0, .5)]}),
    ("Giant speakers played the sound of an army. You could hear it fifteen miles away.", s6, {"big": "15 MILES", "big_at": 2.9, "sfx": [("rumble", 0, .9), ("engine", 0, .6)]}),
    ("In town, they wore fake patches and told fake secrets in the cafes.", s7, {"say": "In town, they wore fake patches, and told fake secrets in the caf\u00e9s.", "sfx": [("crowd", 0, .4), ("click", .5, .3)]}),
    ("March 1945, the river Rhine. Eleven hundred men pretend to be thirty thousand.", s8, {"big": "30,000", "big_at": 3.4, "sfx": [("wind", 0, .5), ("hit", 3.4, .5)]}),
    ("Six hundred balloons drew the Germans to the wrong place.", s9, {"sfx": [("wind", 0, .4), ("rumble", 0, .5)]}),
    ("Miles away, the real army crossed the river, with little resistance.", s10, {"sfx": [("engine", 0, .6), ("splash", .2, .4), ("sea", 0, .4)]}),
    ("Officially, it stayed secret until 1996. Just imagine being those two Frenchmen.", s11, {"big": "1996", "big_at": 2.3, "sfx": [("wind", 0, .3), ("crack", .6, .3), ("pop", 3.6, .4)], "hold": .5}),
]
