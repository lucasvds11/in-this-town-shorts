from studio import *

CREAM = ("#dcc9a0", "#d2bd94", "#e3d4b2", "#cdb68c")
ROAD = lambda: mat("#b59a72", .95, grain=.6, scale=.8, bump=.5, color2="#957a55")


def atir(**k): return turban(robe(Fig(coat="#efe8d6", pants="#e0d6c0", skin="#70482f", hair="#17100c", **k)))


def prof(hat="top", **k): return Fig(coat="#2f4a5c", pants="#8a7a5c", hat=hat, hatc="#2a2622", hair="#c4c0b6", tie="#f1ece0", longcoat=True, buttons=True, **k)


def bicorne(f, c="#1d2433"):
    slab([(-.36, .1), (.36, .1), (.27, .2), (.12, .34), (0, .38), (-.12, .34), (-.27, .2)], .12, mat(c, .7), (0, -.02, .05), (-.1, 0, 0), f.head, .03); cyl(.045, .03, mat("#f4f1e8", .7), (0, -.1, .3), (pi / 2, 0, 0), f.head); return f


def rope(): return tube([(0, 0, i) for i in range(9)], .014, WOOD("#8a5a33"))


def hang(r, a, b, sag=.25):
    a, b = Vector(a), Vector(b); retube(r, [a.lerp(b, i / 8) - Vector((0, 0, sag * 4 * (i / 8) * (1 - i / 8))) for i in range(9)])


def hand(f, i): bpy.context.view_layer.update(); return f.hand[i].matrix_world.translation.copy()


def grandhouse(w, d, fl, c, loc, rot=0, cols=4, seed=1, shop=None):
    """Cream French town house with a steep slate roof."""
    e = masonry(w, d, fl, CREAM[c % 4], "#f1e7cf", loc, rot, cols, seed=seed, lit=.1, shop=shop); H = fl * 1.9 + .3
    loft([[(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)] for x, y, z in ((w / 2 + .1, d / 2 + .1, H + .1), (w / 2 - .6, d / 2 - .6, H + 1.5), (w / 2 - 1.6, d / 2 - 1.6, H + 2.0))], mat("#5d6a7a", .7, grain=.4, scale=3), parent=e, smooth=False); return e


def umbrella(f, i=1):
    u = empty(); capsule(.014, (0, 0, -.12), (0, 0, 1.2), WOOD(), u); lathe([(.6, .87), (.54, .95), (.35, 1.09), (.0, 1.2), (0, 1.18), (.34, 1.06), (.58, .87)], mat("#31456b", .5, coat=.2), parent=u, seg=10, smooth=False); return u


def s1():
    sky("morning", side=-35, angle=30, clouds=.7); ground(hills=7, flat=16, seed=4, size=300); box((4.6, 120, .06), ROAD(), (0, 20, .0), bevel=0); q = random.Random(3)
    for i in range(7): s = (-1) ** i; house(4.2, 4.4, 3.0 + .8 * (i % 3), CREAM[i % 4], ("#b0573a", "#8c4a36")[i % 2], (s * (6.2 + i % 3 * .8), 7 + i * 4.2, 0), -s * .6, 2)
    t = empty(None, (1.8, 42, 0)); box((3, 3, 10), mat("#d8c8a6", .9, grain=.3, scale=1), (0, 0, 5), parent=t); cyl(2.2, 5, mat("#5d6a7a", .7), (0, 0, 12.5), (0, 0, pi / 4), t, .05, 4, 0); forest(26, (-34, 34, 20, 70), 5, free=9, size=(4, 7), z=height)
    for i in range(7): cyl(q.uniform(.3, .6), .02, mat("#a9bccb", .04, coat=1), (q.uniform(-1.7, 1.7), -7 + i * 1.7, .03), scale=(1, .6, 1), bevel=0)
    g = Giraffe(coat=True, boots=True); a = atir(loc=(-1.0, -1.5, 0)); p = prof(loc=(1.0, -1.35, 0)); um = umbrella(p, 1); c = Cow("#a5663a", (-1.55, 2.2, 0)); r = rope(); rn = Rain(130, "rain", (7, 8, 8), (0, -2, 0)); cam = Cam(36)
    def f(t, d):
        u = t / d; y = -1.0 * t; g.o.location = (.05, y, 0); g.walk(t + .2, .95); g.neck((.05 * sin(t * 2), -.95 + .07 * sin(t * 3.7), 3.42), .5 + .05 * sin(t * 3.7), .28 * sin(t * 1.1 + .6)); rn.c = (0, y - 2, 0); rn.tick(t)
        a.root.location = (-1.0, y - 1.5, 0); a.pose("stand"); a.walk(t, 1, .42); a.arm(1, 1.1, .1, .9); a.mood("happy"); a.look(.15); p.root.location = (.86, y - 1.35, 0); p.pose("stand"); p.walk(t + .25, 1, .42); p.arm(1, .7, .12, 1.0); p.mood("happy"); p.look(-.15); um.location = Vector(hand(p, 1)) + Vector((0, -.04, 0)); um.rotation_euler = (.05 * sin(t * 6), -.14, 0); c.o.location = (-1.6, y + 2.4, 0); c.walk(t, .95); hang(r, g.halter(), hand(a, 1), .12)
        cam.at(lerp((-1.9, y - 7.0, 1.1), (1.0, y - 7.4, 1.7), ease(u)), (0, y, 2.15), 36)
    return f


def s2():
    sky("golden", side=-40, angle=32, top="#4f86c6", horizon="#ffe0ac", light=.95); ground(SAND(), size=300); box((400, 200, .05), mat("#2f86a5", .12, coat=1, grain=.4, scale=.3, color2="#1f6a8c"), (0, 120, .03), bevel=0); W = mat("#f0e6d0", .9, grain=.2, scale=1, bump=.2)
    for x, y, w, h, dm in ((-6.5, 13, 5, 4, 1), (-1.5, 17, 4.4, 5.4, 1), (4.8, 15, 5, 3.6, 0), (9, 18, 5, 5, 1)):
        box((w, 4, h), W, (x, y, h / 2)); boxes([((.7, .1, 1.1), (x + k * w * .28, y - 2.02, h * .6)) for k in (-1, 0, 1)], mat("#3a4f5c")); boxes([((1.0, .12, 1.9), (x, y - 2.03, .95))], WOOD("#4f7a7a")); dm and lathe([(w * .3, 0), (w * .32, .5), (w * .22, 1.3), (0, 1.9)], mat("#e9d3a0", .6), (x, y, h))
    for i, (x, y) in enumerate(((-4.2, 8), (3.4, 9), (-2.6, 10.5), (6, 7.5), (-7.5, 7))): palm(5.2 + i % 3, (x, y, 0), i * 1.7)
    for i in range(3): sailship(14, loc=(-14 + i * 15, 44 + i * 6, 0), rot=.9 + .3 * i, masts=2, ports=0, flag="#a32b2b")
    box((3.4, 4.6, .03), mat("#8a2f2a", .95, grain=.5, scale=5, color2="#c9a25a"), (-.1, .3, .03)); g = Giraffe((.75, 1.0, 0), -.75); pa = Fig(coat="#8a2a30", pants="#6a2026", beard="#e8e4da", hair="#e8e4da", fat=1.1, buttons=True, loc=(-.85, -.35, 0), rot=.55); turban(robe(pa, "#8a2a30", "#d9a93a", "#e2b23c", .5), "#f4efe2", "#a32b2b"); a = atir(loc=(.95, -.7, 0), rot=-.55); r = rope(); cam = Cam(36)
    for x in (-1, 1): tube([(x * .2, -.12, .52), (x * .1, -.2, .2), (x * .12, -.24, -.3)], .018, GOLD(), pa.spine)
    sc = empty(pa.hand[0], (0, -.06, .02), (0, .3, 0)); cyl(.035, .36, mat("#f1e6c8", .8), rot=(0, pi / 2, 0), parent=sc); cyl(.037, .05, mat("#b7262b"), rot=(0, pi / 2, 0), parent=sc)
    def f(t, d):
        u = t / d; g.stand(t); k = ramp(t, d * .3, d * .55); g.neck(lerp((-.1, -1.05, 3.4), (-.3, -1.5, 2.65), k), .45 + .35 * k, -.1 - .25 * k + .06 * sin(t * 2)); pa.pose("stand"); pa.mood("happy"); pa.arm(1, .5 + .9 * ramp(t, .1, .6), .35, .3); pa.arm(0, .75, .15, .9); pa.look(.35, -.35 + .2 * k); pa.idle(t); pa.talk(t)
        a.pose("stand"); a.arm(0, 1.0, .1, 1.0); a.look(-.5, -.3); a.mood("happy"); a.idle(t, 2); hang(r, g.halter(), hand(a, 0), .1); cam.at(lerp((1.0, -7.4, 1.3), (-.2, -6.3, 1.7), ease(u)), lerp((.05, .5, 1.95), (-.05, .5, 1.72), ease(u)), 36)
    return f


def s3():
    sky("day", side=-50, angle=42, clouds=.7); sea = Sea(wave=.35, scale=2.0, color="#226f92"); sea.o.location.z = -2.4; boards(6.2, 17, "#a87c4a", (0, 3, 0), .26); W = WOOD("#6d4426")
    for x in (-1, 1): box((.16, 17, .9), W, (x * 3.1, 3, .45)); box((.3, 17, .1), WOOD("#a37a4a"), (x * 3.1, 3, .95)); [box((.1, .22, .9), WOOD("#a37a4a"), (x * 3.0, -4 + i * 1.5, .45)) for i in range(10)]; [tube([(x * 3.1, 4 + k * .55, .9), (x * .15, 5.2, 9)], .025, mat("#3a2a1c"), None) for k in range(4)]; [tube([(x * (3.1 - h * .364), 4 + h * .15, .9 + h), (x * (3.1 - h * .364), 5.65 - h * .05, .9 + h)], .014, mat("#3a2a1c")) for h in (.6, 1.2, 1.8, 2.4, 3.0, 3.6)]
    box((6.2, .16, .9), W, (0, 11.4, .45)); cyl(.2, 12, W, (0, 5.2, 6)); cyl(.09, 7.5, W, (0, 4.95, 7.6), (0, pi / 2, 0)); cyl(.08, 6.5, W, (0, 4.95, 3.5), (0, pi / 2, 0))
    sl = loft([[(-w, 4.9 - b, z), (0, 4.9 - b * 1.6, z), (w, 4.9 - b, z), (0, 4.94 - b * 1.6, z)] for z, w, b in ((7.55, 3.3, 0), (6.5, 3.4, .5), (5, 3.3, .6), (3.6, 3.0, .1))], mat("#f0e6cc", .9, grain=.1, scale=2, emit=.25), smooth=True); barrel(.34, .9, (-2.3, 2.6, 0)); crate(.7, (2.3, 3.4, 0), .2); barrel(.34, .9, (2.35, 2.3, 0))
    HO = [cyl(.62, .02, mat("#0c0806", 1), (0, -.1, .011), bevel=0, seg=40)]; ln = tube([(.62 * cos(i * pi / 20), -.1 + .62 * sin(i * pi / 20), .005) for i in range(-10, 31)], .014, mat("#1a0f08", 1)); q = random.Random(2); ST = mat("#e0bb5c", .9); sw = boxes([((.02, q.uniform(.15, .3), .02), (0, 0, 0)) for _ in range(1)], ST); sw.hide_render = True
    for i in range(70): an = q.uniform(0, 2 * pi); k = q.uniform(.56, .74); HO.append(capsule(.011, (k * cos(an), -.1 + k * sin(an), q.uniform(.02, .1)), (k * cos(an) + q.uniform(-.17, .17), -.1 + k * sin(an) + q.uniform(-.17, .17), q.uniform(.03, .13)), ST, seg=5))
    HO.append(lathe([(.62, 0), (.74, 0), (.72, .07), (.64, .07), (.62, 0)], ST, (0, -.1, 0), seg=40))
    g = Giraffe((0, .5, -2.5)); S = [Fig(coat="#e9e2d0", pants="#3a4660", hat="beanie", hatc="#a8352a", scarf="#a8352a", stache="#4a2e1a", loc=(-1.15, .15, 0), rot=1.1), Fig(coat="#3f5f86", pants="#d8cfb8", hat="straw", hair="#a5622c", loc=(1.15, .35, 0), rot=-1.1), bicorne(Fig(coat="#26324e", pants="#d8cfb8", beard="#8a8378", hair="#8a8378", buttons=True, longcoat=True, loc=(-.95, 2.1, 0), rot=.45))]
    saw = empty(S[0].hand[0], (0, -.05, 0)); slab([(0, -.05), (.55, -.03), (.55, .01), (0, .06)], .012, STEEL("#c4ccd2"), parent=saw, rot=(0, .9, -pi / 2)); box((.05, .06, .16), WOOD(), parent=saw); gu = [Bird("gull", scale=1.6) for _ in range(2)]; cam = Cam(36)
    def f(t, d):
        u = t / d; T = d * .56; k = ramp(t, T, T + .3); k2 = back(clamp((t - T) / .4)); sea.tick(t); sea.o.location.y = (t * 1.5); g.o.location.z = -4.4 + 2.02 * k2; g.stand(t); g.neck((.0, -.86, 3.55), .45, .75 * sin(max(0, t - T - .3) * 2.1)); show(g.o, t > T - .02); [show(o, t > T - .25) for o in HO]; ln.data.bevel_factor_end = clamp(t / (T - .25), .05, 1); [show(l, t > 9) for l in g.lids]
        for i, s in enumerate(S):
            s.pose("stand"); s.idle(t, i); s.mood("neutral" if t < T + .1 else ("shock", "happy", "shock")[i]); s.look((.25, -.3, .25)[i] * 1, .35 * (1 - k)); j = ramp(t, T + .05, T + .2)
            if i == 0: s.spine.rotation_euler.x = .5 * (1 - k); s.arm(0, .8 + .35 * sin(t * 11) * (1 - k) - .5 * k, .1, .25); s.arm(1, .5, .15 + .5 * k, .4)
            if i == 1: s.spine.rotation_euler.x = .3 * (1 - k); s.arm(0, .4 + .2 * k, .15 + 2.1 * j, .5 - .4 * j, -.3 * j); s.arm(1, .5, .2, .6)
            if i == 2: s.arm(0, 1.1 - .4 * k, .1, .25 + 1.0 * k); s.arm(1, .1, .15, .3)
            s.root.location.x = (-1.0, 1.0, -.95)[i]
        show(saw, t < T); [(b.flap(t + i, 2.6, .4), setattr(b.o, "location", (-3 + i * 3.5 + 1.2 * t, 7 + i * 3, 4.4 + i * .8 + .3 * sin(t * 2 + i))), setattr(b.o, "rotation_euler", (0, 0, 1.3))) for i, b in enumerate(gu)]
        w = .02 * sin(t * 1.5); cam.at(lerp((1.5, -5.0, 2.7), (.3, -4.7, 2.15), ease(u)), lerp((0, .4, .75), (0, .5, .82), ease(u)), 37, roll=w)
    return f


def s4():
    room((6.4, 6, 4.1), "#8a5d38", "#7a5433"); W = WOOD("#5f3c22"); boxes([((.24, .3, 4.1), (-3.0 + i * 1.2, 2.85, 2.05)) for i in range(6)] + [((6.4, .1, .12), (0, 2.88, z)) for z in (.9, 1.8, 2.7, 3.5)] + [((6.4, .3, .28), (0, -2.4 + i * 1.3, 3.75)) for i in range(5)], W); box((6.4, 9, .1), WOOD("#8a6038"), (0, -1, 3.95)); box((1.2, 1.2, .1), mat("#dff0ff", 1, emit=5), (1.0, .5, 3.89)); area((1.0, .4, 3.7), (.4, 0, 0), 150, "#dcecff", 1.0); area((-2.4, -4.2, 3.2), (0, 0, 1.1), 200, "#ffd9a0", 2); area((2.6, -3.6, 1.6), (0, 0, 1.2), 50, "#ffc890", 2)
    L = empty(None, (-.9, .9, 3.6)); cyl(.012, .7, IRON(), (0, 0, -.35), parent=L); lathe([(.1, 0), (.12, .03), (.12, .24), (.05, .3), (0, .3)], mat("#ffcf7a", .3, emit=5), (0, 0, -1.0), parent=L); cyl(.13, .03, IRON(), (0, 0, -1.0), parent=L); lamp((-.9, .7, 2.5), 45, "#ffb868", .15)
    g = Giraffe((1.24, .55, 0), -.95); C = [Cow("#a5663a", (-1.95, 1.3, 0), .35), Cow("#e9dfcc", (-.55, 1.95, 0), .15, spots="#4a2f20"), Cow("#6b4028", (.5, 2.1, 0), -.05)]; a = atir(loc=(-.7, -.85, 0), rot=.95); ST = mat("#d9b455", .95, bump=.6, scale=18); [rock(.3, ST, (x, y, .02), scale=(1.5, 1, .35), seed=i, detail=3) for i, (x, y) in enumerate(((-1.8, -.2), (.7, 1.9), (2.0, -.6), (-.2, 1.2), (1.9, 1.9)))]
    def pail(loc): e = empty(None, loc); lathe([(0, 0), (.15, 0), (.2, .3), (.185, .3), (.14, .02)], WOOD("#a87c4a"), parent=e); [lathe([(r, z), (r + .01, z), (r + .012, z + .03), (r, z + .03)], IRON(), parent=e) for r, z in ((.16, .05), (.187, .22))]; m = cyl(.18, .01, mat("#fdfbf3", .3, coat=.5), (0, 0, .25), parent=e, bevel=0); return e, m
    b, mk = pail((0, 0, 0)); [pail((x, y, 0)) for x, y in ((.35, -1.25), (.85, -1.35), (.62, -.95))]; cam = Cam(36)
    def f(t, d):
        u = t / d; L.rotation_euler = (0, .1 * sin(t * 1.6), 0); g.stand(t); P = Vector((-.02, -.45, 1.02)); b.location = P; mk.location.z = .25 - .1 * u; mk.scale = (1 - .1 * u,) * 2 + (1,); g.mouth(P + Vector((.03, .03, .2 - .07 * u + .02 * sin(t * 9))), 1.05, 0.0); [c.stand(t + i * 1.3) for i, c in enumerate(C)]
        a.pose("stand"); a.mood("happy"); a.look(-.45, .1); a.idle(t); a.arm(0, 1.25, .05, .3, .05); a.reach(1, P + Vector((-.1, .17, .14))); cam.at(lerp((-.9, -6.0, 1.9), (.1, -5.1, 1.75), ease(u)), lerp((-.1, 0, 1.75), (.0, 0, 1.5), ease(u)), 37, roll=.025 * sin(t * 1.3))
    return f


def s5():
    sky("morning", side=-45, angle=36, clouds=.6); ground(mat("#c9b18a", .95, grain=.5, scale=.6, bump=.4, color2="#b0966c"), size=300); box((400, 200, .05), mat("#2878a0", .1, coat=1, grain=.4, scale=.3, color2="#1b5c80"), (0, 112, .03), bevel=0); boxes([((60, .8, .35), (0, 11.8, .17))], STONE("#c9bda4"))
    for i in range(3): sailship(13, loc=(-7.5 + i * 8.5, 20 + i * 5, 0), rot=(1.2, -1.0, 1.4)[i], masts=(2, 3, 2)[i], ports=0, sails=i != 1)
    for i in range(4): s = (-1) ** i; grandhouse(5, 5, 3 + i % 2, i, (s * 7.8, 5 + i * 2.6, 0), -s * .7, 3, i + 2)
    for i in range(7): rock(1, mat("#b7a98a", .95, grain=.5, scale=1), (-70 + i * 24, 150, -1), scale=(20, 8, 13 + i % 3 * 5), seed=i, detail=3)
    barrel(.34, .9, (2.1, 3.4, 0)); crate(.7, (-2.4, 3.8, 0), .3); crate(.55, (-2.35, 3.8, .7), .7)
    po = empty(None, (-1.05, 1.1, 0)); cyl(.06, 3.0, WOOD("#7a5433"), (0, 0, 1.5), parent=po); sg = empty(po, (.25, -.08, 2.72), (0, -.04, 0)); slab([(-.55, -.17), (.5, -.17), (.74, 0), (.5, .17), (-.55, .17)], .06, WOOD("#c9a06a"), parent=sg); text3d("PARIS", .25, mat("#2a1a10"), (.0, -.045, 0), parent=sg, depth=.008)
    g = Giraffe((1.15, 1.5, 0), -.7); p = prof(loc=(-.5, -.5, 0), rot=.25); mp = empty(None, (0, 0, 0)); box((.66, .012, .44), mat("#efe2bd", .85, grain=.25, scale=4), parent=mp, bevel=.003); tube([(-.24, -.012, -.15), (-.1, -.012, -.06), (-.02, -.012, .04), (.14, -.012, .07), (.2, -.012, .15)], .008, mat("#b7262b"), mp); [ball(.018, mat("#b7262b"), (x, -.014, z), parent=mp, seg=8) for x, z in ((-.24, -.15), (.2, .15))]; a = atir(loc=(1.1, -.25, 0), rot=-.3); r = rope(); cam = Cam(36)
    def f(t, d):
        u = t / d; T = d * .56; k = ramp(t, T, T + .35); g.stand(t); g.neck(lerp((-.25, -1.25, 3.25), (-.1, -1.05, 3.4), k), .6, lerp(-.5, .1, k) + .1 * sin(t * 1.5)); p.pose("stand"); p.idle(t); p.look(lerp(-.25, .3, k), lerp(.3 - .75 * ramp(t, .5, .9) * 1, -.25, k)); p.mood("shock" if .7 < t < T else "smug" if t > T else "neutral"); M = Vector((-.33, -.98, .86 - .03 * k)); mp.location = M; mp.rotation_euler = (-.55, 0, .25)
        bpy.context.view_layer.update(); p.reach(0, mp.matrix_world @ Vector((-.31, .0, -.05))); p.reach(1, mp.matrix_world @ Vector((.31, .0, -.05))) if k < .02 else p.arm(1, .6 + .9 * k, .2 + .5 * k, .9 - .8 * k); sg.rotation_euler.y = -.04 + .03 * sin(t * 2.2)
        a.pose("stand"); a.idle(t, 2); a.arm(0, .8, .12, .9); a.mood("happy" if t > T else "neutral"); a.look(-.35, -.05); hang(r, g.halter(), hand(a, 0), .1); cam.at(lerp((.9, -7.2, 1.6), (-.1, -6.4, 1.75), ease(u)), (.0, .5, 1.85), 36)
    return f


def s6():
    room((7, 6, 8), "#a8895f", "#8a6a42"); W = WOOD("#6b4426"); boxes([((.22, .2, 8), (-3.3 + i * 1.65, 2.9, 4)) for i in range(5)] + [((7, .22, .24), (0, 2.88, z)) for z in (2.4, 4.6, 6.4)] + [((7, .24, .26), (0, y, 5.6)) for y in (-.2, 1.4)], W); window((-.85, 2.9, 3.5), 1.1, 1.5); area((-2.6, -4, 4.4), (0, 0, 1.6), 380, "#ffe6bd", 2.4); area((3.0, -4, 3), (0, 0, 2), 110, "#cfe0ff", 2.5); ST = mat("#d9b455", .95, bump=.6, scale=18); [rock(.35, ST, (x, y, .02), scale=(1.6, 1, .5), seed=i, detail=3) for i, (x, y) in enumerate(((-2.2, 2.0), (2.3, 1.9), (1.2, 2.3)))]
    table(1.2, .7, .75, (-1.95, 1.9, 0)); [cyl(.09, 1.0, mat(c, .6, coat=.2), (-1.95, 1.75 + i * .2, .9), (0, pi / 2, 0)) for i, c in enumerate(("#f0a300", "#31456b", "#a8352a"))]; g = Giraffe((.55, 1.0, 0), -.7, coat=True, boots=True)
    ld = empty(None, (-.98, .1, 0)); [capsule(.035, (x * .26, 0, 0), (x * .22, .0, 1.72), WOOD("#a87c4a"), ld) for x in (-1, 1)]; [capsule(.035, (x * .26, .75, 0), (x * .22, .1, 1.72), WOOD("#a87c4a"), ld) for x in (-1, 1)]; [box((.5, .1, .04), WOOD("#a87c4a"), (0, 0, .3 + i * .33), parent=ld) for i in range(4)]; box((.56, .36, .05), WOOD("#a87c4a"), (0, .08, 1.5), parent=ld)
    ta = Fig(coat="#f2ecdc", pants="#4a4038", apron="#7a8f9a", stache="#5a3018", hair="#5a3018", glasses=True, loc=(-.98, .15, 1.53), rot=.95); tp = tube([(0, 0, i) for i in range(17)], .017, mat("#f6e27a", .6, emit=.2)); p = prof(None, loc=(.98, -.6, 0), rot=-.45)
    bt = empty()
    for i, (x, y, w_) in enumerate(((-.62, -1.7, .2), (-.3, -1.85, -.2), (.02, -1.65, .1), (.34, -1.8, .3))): lathe([(.062, .48), (.085, .48), (.088, .43), (.075, .4), (.08, .18), (.11, .1), (.118, .01), (0, .01)], mat("#6b3d20", .45, coat=.4), (x, y, 0), (0, 0, w_), bt, 18); lathe([(.076, .4), (.083, .4), (.084, .37), (.077, .37)], GOLD(), (x, y, 0), parent=bt, seg=18); cyl(.06, .01, mat("#1a0f08", 1), (x, y, .46), parent=bt, bevel=0); cam = Cam(36)
    def f(t, d):
        u = t / d; T1, T2 = d * .5, d * .74; g.stand(t); k = ramp(t, T1 - .1, T1 + .2); g.neck(lerp((-.05, -1.0, 3.42), (-.1, -1.15, 3.35), k), .55 + .5 * k * (t > T1), .1 * sin(t * 2) - .3 * ramp(t, T1 + .2, T1 + .5)); [show(o, t >= T1) for o in g.coat]; [show(o, t >= T2) for o in g.boots]
        ta.pose("stand"); ta.idle(t); ta.mood("neutral" if t < T1 else "happy"); ta.look(.15, -.1); n = .36 + .1 * u; c = g.b.matrix_world @ g.at(n); c1 = g.b.matrix_world @ g.at(n + .03); ax = (c1 - c).normalized(); x = ax.orthogonal().normalized(); y = ax.cross(x); R_ = (.235 * (1 - n) ** 1.5 + .13) * 1.08; retube(tp, [c + (x * cos(i * pi / 8) + y * sin(i * pi / 8)) * R_ for i in range(17)]); tp.hide_render = t >= T1
        v = Vector((-1, -.55, 0)).normalized()
        if t < T1: ta.reach(0, c + v * R_ + Vector((.1, -.12, 0))); ta.reach(1, c + v * R_ + Vector((-.02, .14, .04)))
        else: [ta.arm(i, .2, 2.0, .2, -.3) for i in (0, 1)]
        p.pose("stand"); p.idle(t, 1); p.look(-.5, -.3); p.mood("neutral" if t < T1 else "happy"); p.arm(0, .8 + .5 * k, .15, 1.3 - .9 * k, .2); p.arm(1, .2, .2, .7); show(bt, t < T2)
        cam.at(lerp((-.7, -6.6, 1.7), (-.1, -6.0, 2.1), ease(u)), lerp((-.1, .3, 2.1), (.1, .3, 1.95), ease(u)), 35)
    return f


def s7():
    sky("day", side=-40, angle=40, clouds=.5); ground(mat("#cbb48c", .95, grain=.45, scale=.5, bump=.4, color2="#b59c72"), size=300); q = random.Random(7)
    for i in range(6): grandhouse(8, 7, 4 + i % 2, i, (-20 + i * 8.1, 30, 0), 0, 5, i + 3, ("#3f6a4a", "#8a2f2a", "#2f4f7a")[i % 3])
    for s in (-1, 1): [grandhouse(8, 7, 4, i + 1, (s * 17, 8 + i * 9, 0), -s * pi / 2, 5, i + 20) for i in range(2)]
    BZ = "#4a6a5c"; h = Horse(BZ, BZ, scale=1.5, collar=False); h.walk(.3); box((1.9, 4.2, 3.0), STONE("#d8ccb2"), (0, 0, -1.5), parent=h.o); rd = Fig(coat=BZ, pants=BZ, skin=BZ, hair=BZ, boots=BZ, parent=h.o, loc=(0, 0, .98)); rd.pose("sit"); [rd.leg(i, .9, .9, .45) for i in (0, 1)]; rd.arm(0, 1.3, .1, .1); h.o.location = (-.5, 20, 3.0 * 1.5)
    P = []
    for i in range(10):
        if i % 2: f_ = lady(("#7a3f5c", "#3f6a7a", "#b07a3a", "#8a4a3a", "#5a7a4a")[i // 2], ("#e8dcc0", "#d2b878", "#f1e7cf")[i % 3])
        else: f_ = Fig(coat=("#2c3446", "#6a4a34", "#56323a", "#4a5f46", "#8a7a5c")[i // 2], pants="#4a4038", hat=("top", "flatcap", "top", "straw", "top")[i // 2], stache="#3a2618" if i % 4 == 0 else None, tie="#f1ece0")
        f_.pose(("stand", "armsup", "point", "stand", "armsup")[i % 5]); f_.mood(("shock", "happy", "shock")[i % 3]); f_.look(.2 * (i % 3 - 1), -.25); P.append(freeze(f_.root))
    cr = []
    for i in range(170):
        sd = -1 if i % 2 else 1; row = i // 2 % 4; y = -3.5 + (i // 8) * .95 + q.uniform(-.25, .25); x = sd * (2.9 + .12 * max(0, y) + row * .85 + q.uniform(-.2, .2)); cr.append((copy(P[q.randrange(10)], (x, y, 0), (0, 0, -sd * (pi / 2 - .35 + q.uniform(-.3, .3))), q.uniform(.93, 1.05)), q.uniform(0, 6)))
    for i in range(36): x = -7.5 + (i % 18) * .88; cr.append((copy(P[q.randrange(10)], (x, 16 + i // 18 * .9 + q.uniform(-.2, .2), 0), (0, 0, q.uniform(-.3, .3))), q.uniform(0, 6)))
    [setattr(o, "hide_render", True) for o in P]; [show(o, True) for o, _ in cr]
    g = Giraffe((0, 8, 0), 0); a = atir(loc=(0, 0, 0)); b = Fig(coat="#3f5f86", pants="#8a7a5c", hat="straw", stache="#4a2e1a", belt=True); p = prof(None); th = empty(None); lathe([(.33, .0), (.34, .01), (.215, .025), (.2, .06), (.215, .37), (0, .38)], mat("#2a2622", .35, coat=.3), parent=th); R1, R2 = rope(), rope(); cam = Cam(34)
    def f(t, d):
        u = t / d; T = d * .6; k = ramp(t, T, T + .5); s = max(0, t - T); y = 7.5 - .9 * min(t, T) - 3.6 * max(0, s - .15); g.o.location = (.25 + .25 * sin(s * 2), y, 0)
        if t < T: g.walk(t, .8); g.neck((0, -.95, 3.42), .5, .6 * sin(t * 2.2))
        else: g.gallop(s, 1.0); g.neck((.0, -1.15 + .12 * sin(s * 9), 3.3), .3 + .1 * sin(s * 9), 0)
        a.root.location = (-.95, y - 1.3 + 1.0 * k, 0); b.root.location = (1.1, y - .9 + 2.6 * k, .0)
        for i, (w, r) in enumerate(((a, R1), (b, R2))):
            w.pose("stand"); w.mood("happy" if t < T else "scared"); (w.walk(t + i * .3, .85, .4) if t < T else w.run(t, 1.9)); w.spine.rotation_euler.x = .05 - .45 * k; [w.arm(j, 1.3 + .4 * k, .05, .6 - .5 * k, .15) for j in (0, 1)]; hang(r, g.halter(), hand(w, 1 - i), .15 * (1 - k))
        j = ramp(s, .1, .5); p.root.location = lerp((1.35, 1.5, 0), (1.72, .7, .0), j); p.root.rotation_euler.z = pi * .0 + .35 * (1 - j) - .25; p.pose("stand" if j < .5 else "sit"); p.mood("smug" if t < T else "shock"); p.idle(t)
        if j >= .5: p.hip.location.z = .17; p.spine.rotation_euler.x = -.3; [p.leg(i, 1.35, .15, .25) for i in (0, 1)]; [p.arm(i, -.7, .4, .1) for i in (0, 1)]
        else: p.arm(0, .6, 1.2, .2); p.look(.2, -.2)
        th.location = (p.root.location.x - .9 * j, p.root.location.y - .5 * j, lerp(1.56, .02, j) + 1.6 * j * (1 - j)); th.rotation_euler = (0, -2.9 * j if j < 1 else -2.9, 0); th.location.z += .25 * (j > .9);
        for o, ph in cr: o.location.z = .09 * abs(sin(t * 5 + ph))
        cam.at(lerp((.3, -4.6, 4.0), (-.1, -7.4, 2.4), ease(u)), lerp((.1, 6, 1.5), (.15, 3.0, 1.75), ease(u)), 34)
    return f


def s8():
    sky("golden", side=-50, angle=30, top="#5b8fc8", horizon="#ffe3b8", light=.95); ground(mat("#6f9a45", .95, grain=.5, scale=.8, bump=.5, color2="#55803a"), size=300); box((5.5, 60, .05), mat("#dcc9a0", .95, grain=.4, scale=.7), (0, 18, .02), bevel=0); m = masonry(30, 8, 3, "#e3d3ae", "#f6ecd6", (0, 34, 0), cols=14, lit=.1, door=False); loft([[(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)] for x, y, z in ((15.2, 4.2, 6.1), (14, 3, 8.6), (13, 2, 9))], mat("#5d6a7a", .7, grain=.4, scale=2), (0, 34, 0), smooth=False)
    for s in (-1, 1): masonry(8, 14, 4, "#e3d3ae", "#f6ecd6", (s * 15, 27, 0), cols=4, lit=.1, door=False, seed=3); loft([[(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)] for x, y, z in ((4.2, 7.2, 8), (3, 6, 10.6), (2, 5, 11))], mat("#5d6a7a", .7, grain=.4, scale=2), (s * 15, 27, 0), smooth=False)
    for s in (-1, 1):
        for i in range(6): lathe([(0, 2.6), (.3, 1.7), (.62, .4), (.55, .25), (0, .25)], mat("#3f6a35", .95, grain=.6, scale=6, bump=.9), (s * 3.5, 3 + i * 3.6, 0), smooth=False, seg=14); boxes([((.5, 2.2, .55), (s * 3.5, 4.8 + i * 3.6, .27))], mat("#4a7a3c", .95, grain=.6, scale=6, bump=.9)); [rock(.13, mat(("#d8485a", "#f2a0b0", "#f4efe2")[(i + j) % 3], .8), (s * 3.25, 4.1 + i * 3.6 + j * .5, .6), seed=j) for j in range(4)]
    lathe([(0, 0), (2.0, 0), (2.1, .5), (1.9, .5), (1.85, .3), (.25, .3), (.2, 1.3), (.8, 1.5), (.75, 1.58), (0, 1.5)], STONE("#d8ccb2"), (0, 15, 0))
    k_ = Fig(coat="#22356b", pants="#f1ece0", hair="#efece4", bald=False, buttons=True, epaulettes=True, tie="#f1ece0", loc=(-.66, -.25, 0), rot=.5); tube([(-.19, -.1, .5), (-.05, -.205, .33), (.12, -.215, .14), (.2, -.14, .04)], .028, mat("#7fb0e0", .5), k_.spine); cyl(.055, .02, GOLD(), (.1, -.19, .37), (pi / 2, 0, 0), k_.spine, seg=8); [ball(.055, mat("#efece4", .8, bump=.5, scale=30), (.2 * x, -.06, -.05), parent=k_.head, scale=(.5, .9, 1.5)) for x in (-1, 1)]; [lathe([(.28, -.3), (.29, -.3), (.24, .1), (.2, .1)], mat("#22356b", .8), (0, .05, 0), parent=k_.spine, scale=(1, .8, 1)) for _ in (0,)]
    g = Giraffe((.85, 1.35, 0), -.75); cw = [rock(.05, mat(("#e0586a", "#f4b0bc", "#f4efe2", "#e9b84a")[i % 4], .7), (.13 * cos(i * pi / 5), .05 + .13 * sin(i * pi / 5), .165), g.head, seed=i) for i in range(10)]; a = atir(loc=(.98, -.5, 0), rot=-.5); pr = prof(loc=(-1.75, 2.2, 0), rot=.35); r = rope()
    L = [lady(c, b, loc=(x, y, 0), rot=ro) for c, b, x, y, ro in (("#b06a86", "#f1e7cf", -2.3, 4.6, .4), ("#5a86a5", "#f1e7cf", -1.2, 5.2, .1), ("#c9a04a", "#f6ecd6", 2.4, 5.0, -.4))]; PT = mat("#e8506a", .6); q = random.Random(1); pe = [ball(.042, PT, scale=(1, .8, .35), seg=8) for _ in range(9)]; fl = Rain(16, "petal", (2.4, 1.6, 3), (-.2, -.2, .1), make=lambda i: ball(.03, PT, scale=(1, .7, .25), seg=8), speed=.7); cam = Cam(36)
    def f(t, d):
        u = t / d; T = d * .5; k = ramp(t, T - .5, T + .25); H = Vector((-.17, -.46, 1.04)); g.stand(t); fl.tick(t); bpy.context.view_layer.update(); w = H + Vector((.05, .05, .1 + .015 * sin(t * 10)))
        pt = .95; lo = g.b.matrix_world.inverted() @ w - Euler((pt, 0, 0)).to_matrix() @ Vector((0, -.56, -.07)); p0 = Vector(g.HEAD); g.neck(p0.lerp(lo, k) + Vector((0, -.25 * 4 * k * (1 - k), 0)), .5 + (pt - .5) * k, .25 * (1 - k) * sin(t * 2)); g.jaw.rotation_euler.x = .18 * abs(sin(t * 8)) * (k > .95)
        k_.pose("stand"); k_.idle(t); k_.mood("happy" if k > .5 else "smug"); k_.look(.3, -.35 * (1 - k) + .0); j = ramp(t, T - 1.1, T - .5); k_.arm(0, .1, .15, .3); k_.reach(1, lerp((-.35, -.3, .75), H, j)); hh = hand(k_, 1)
        for i, o in enumerate(pe): o.location = hh + Vector((.05 * cos(i * 2.4), .05 * sin(i * 2.4) - .02, .07 + .012 * (i % 3))); o.hide_render = k > .97 and i < (t - T) * 6
        a.pose("stand"); a.idle(t, 3); a.arm(0, .8, .1, .9); a.mood("happy"); a.look(-.45, -.1); hang(r, g.halter(), hand(a, 0), .15); pr.pose("stand"); pr.mood("smug"); pr.idle(t, 1); pr.look(.2); pr.arm(0, .3, .2, 1.3, .8)
        for i, l in enumerate(L): l.pose("stand"); l.idle(t, i); l.mood("happy"); [l.arm(s, 1.1, .1, 1.1 + .2 * sin(t * 13 + i), .45 * (1 if s else 1)) for s in (0, 1)]; l.look(.1 * i)
        cam.at(lerp((-1.3, -7.0, 1.5), (-.1, -5.4, 1.7), ease(u)), lerp((.0, .6, 2.15), (.02, .3, 1.65), ease(u)), 36)
    return f


def tower(f, hair, h=.62):
    """Hair piled up like the neck and horns of a giraffe."""
    H = mat(hair, .55, bump=.5, scale=22, coat=.15); e = empty(f.head, (0, .05, .16), (-.06, 0, 0)); lathe([(.2, -.06), (.215, .02), (.17, .12), (.185, .2), (.145, .3), (.155, .38), (.115, .48), (.12, h - .06), (.07, h), (0, h + .01)], H, parent=e); [ball(.06, H, (x * .225, -.02, -.1 + .07 * j), parent=f.head, scale=(.8, .9, .8), seg=12) for x in (-1, 1) for j in range(3)]
    for x in (-1, 1): capsule(.026, (x * .05, 0, h - .04), (x * .09, 0, h + .18), H, e); ball(.05, H, (x * .093, 0, h + .2), parent=e, seg=14)
    for z, r in ((.12, .18), (.3, .155), (.48, .125)): lathe([(r - .01, z - .022), (r + .012, z - .018), (r + .012, z + .018), (r - .01, z + .022)], mat("#c2413f", .5, coat=.2), parent=e)
    b = empty(e, (0, -.135, .48)); [ball(.055, mat("#c2413f", .5), (x * .055, 0, 0), (0, x * .4, 0), b, (1.1, .4, .7), 12) for x in (-1, 1)]; return e


def s9():
    room((6.4, 5, 7), "#8fae9e", "#8a5f3a"); area((-2.5, -3.6, 4.0), (0, 0, 1.4), 260, "#ffe8c8", 2); area((3, -3.6, 2.6), (0, 0, 1.4), 90, "#ffd9c0", 2); [box((.05, .03, 7), mat("#e9dfc2", .7), (-3.0 + i * .6, 2.43, 3.5), bevel=0) for i in range(11)]
    mg = Giraffe(); mg.neck((0, -.95, 3.42), .5, 0); mg.o.rotation_euler = (0, 0, -pi / 2); z = freeze(mg.o); z.scale = (.42, .012, .42); z.location = (.3, 2.33, 1.72); z.data.update()
    fr = empty(None, (.1, 2.4, 2.55)); box((1.75, .06, 2.15), GOLD(), parent=fr); box((1.5, .08, 1.9), mat("#bcd6e2", .8, grain=.3, scale=1.5, color2="#e9dcb8"), parent=fr); box((1.5, .09, .42), mat("#7a9a52", .8), (0, 0, -.74), parent=fr, bevel=0)
    window((-2.05, 2.43, 2.6), 1.1, 1.9); [box((.28, .1, 2.5), mat("#a8433f", .9, bump=.3), (-2.05 + x * .75, 2.36, 2.55), bevel=.04) for x in (-1, 1)]; cyl(2.1, .02, mat("#a8433f", .95, grain=.5, scale=5, color2="#d9b06a"), (0, .3, .012), seg=50)
    ch = empty(None, (0, .9, 4.5)); cyl(.02, 2.4, GOLD(), (0, 0, .7), parent=ch); tube([(.55 * cos(i * pi / 10), .55 * sin(i * pi / 10), -.5) for i in range(21)], .025, GOLD(), ch); [(cyl(.025, .16, mat("#f6f0dc", .6), (.55 * cos(i * pi / 4), .55 * sin(i * pi / 4), -.4), parent=ch), ball(.03, mat("#ffcf7a", 1, emit=6), (.55 * cos(i * pi / 4), .55 * sin(i * pi / 4), -.29), parent=ch, scale=(.7, .7, 1.3), seg=8)) for i in range(8)]
    def dress(f, tint):
        o = lathe([(.215, .1), (.27, .0), (.42, -.24), (.54, -.52), (.57, -.61), (.53, -.61), (.2, 0)], HIDE(tint, "#f4e3b8", 7.5, .1, -5), parent=f.spine); rest(o); [ball(.115, mat(tint, .8), (0, 0, -.06), parent=f.sh[i], scale=(1.1, 1, 1), seg=18) for i in (0, 1)]; lathe([(.19, .44), (.25, .47), (.2, .53), (.12, .55)], mat("#f6efdc", .8), parent=f.spine)
    A = Fig(coat="#c98a3c", pants="#c98a3c", hair="#6a3a1c", loc=(-.55, -.1, 0), rot=.35); dress(A, "#b5692c"); ta_ = tower(A, "#6a3a1c", .78); B = Fig(coat="#d9b45a", pants="#d9b45a", hair="#d9a94a", loc=(.62, .0, 0), rot=-.35); dress(B, "#8a4a24"); tb_ = tower(B, "#d9a94a", .6)
    st = empty(None, (1.24, .55, 0)); cyl(.26, .06, WOOD("#8a4f2c"), (0, 0, .7), parent=st); [capsule(.03, (.1 * x, .1 * y, .7), (.22 * x, .22 * y, 0), WOOD("#8a4f2c"), st) for x in (-1, 1) for y in (-1, 1)]; hd = Fig(coat="#5a3f6a", pants="#3a3440", stache="#2a1c12", hair="#2a1c12", tie="#f1ece0", apron="#f1ece0", loc=(1.24, .55, .73), rot=-.9); cb = empty(hd.hand[0], (0, -.06, .02)); box((.17, .02, .05), mat("#3a2114", .4), parent=cb); boxes([((.008, .015, .07), (-.07 + i * .02, 0, -.05)) for i in range(8)], mat("#3a2114", .4), cb); fan = empty(A.hand[1], (0, -.05, .03), (1.5, 0, 0)); slab([(0, 0)] + [(.25 * cos(pi * i / 8), .25 * sin(pi * i / 8)) for i in range(9)], .008, mat("#f1e0c0", .7), parent=fan); cam = Cam(38)
    def f(t, d):
        u = t / d; ch.rotation_euler = (.03 * sin(t * 1.7), .03 * sin(t * 1.3), 0)
        for i, l in enumerate((A, B)): l.pose("stand"); l.idle(t, i); l.mood("happy"); l.look((.35, -.3)[i] * (.6 + .4 * sin(t * 1.4)), 0, (.06, -.06)[i] * sin(t * 2.6 + i)); l.root.rotation_euler.z = (.3, -.35)[i] + .12 * sin(t * 1.5 + i)
        A.arm(0, -.1, .75, .3, 1.5); A.arm(1, .55, .2, .95 + .1 * sin(t * 8), .1); [B.arm(s, .35, .55 + .1 * sin(t * 2), .5, .3) for s in (0, 1)]; tb_.scale = (1, 1, .55 + .45 * back(ramp(t, .0, d * .35))); tb_.rotation_euler.y = .05 * sin(t * 3)
        hd.pose("stand"); hd.idle(t, 2); hd.mood("happy"); hd.look(-.25 + .15 * sin(t * 2), .12); [hd.arm(i, -.15, .85, .25, 1.75) for i in (0, 1)]; hd.spine.location.z = .02 * abs(sin(t * 5))
        cam.at(lerp((.5, -4.9, 1.35), (-.1, -5.3, 1.75), ease(u)), lerp((.05, .2, 1.6), (.05, .2, 1.75), ease(u)), 37)
    return f


def lie(f, x, y, z, tilt=.6):
    """Figure on its back, head to the right of the picture, face a little towards the camera."""
    up = Vector((1, 0, 0)); fw = Vector((0, -sin(tilt), cos(tilt))); m = Matrix((Vector(-fw).cross(up), -fw, up)).transposed(); f.root.rotation_euler = m.to_euler(); f.root.location = (x, y, z)


def s10():
    room((7, 6, 8), "#8f7350", "#7a5a38"); world("#232b42", "#2a3350", .75, 0); W = WOOD("#7a5230"); boxes([((.22, .2, 8), (-3.3 + i * 1.65, 2.9, 4)) for i in range(5)] + [((7, .22, .24), (0, 2.88, z)) for z in (1.6, 4.9, 6.6)], W); window((.83, 2.9, 4.0), 1.15, 1.6, "#4a6aa8", 1.2); cyl(.25, .02, mat("#fdf6da", 1, emit=5), (.58, 2.86, 4.42), (pi / 2, 0, 0))
    F = 2.2; boxes([((2.9, 2.3, .12), (-1.95, 1.2, F - .06)), ((2.9, .12, .22), (-1.95, .06, F - .12))], WOOD("#9a6f40")); boxes([((.16, .16, F - .1), (x, y, F / 2 - .05)) for x in (-3.2, -.62) for y in (.15, 2.2)], W); ld = empty(None, (-2.35, -.28, 0), (-.13, 0, 0)); [capsule(.035, (x * .24, 0, 0), (x * .24, 0, F + .45), W, ld) for x in (-1, 1)]; [capsule(.024, (-.24, 0, .3 + i * .33), (.24, 0, .3 + i * .33), W, ld) for i in range(7)]
    ST = mat("#d9b455", .95, bump=.6, scale=18); [rock(.45, ST, (x, y, .03), scale=(1.7, 1.1, .4), seed=i, detail=3) for i, (x, y) in enumerate(((-1.8, 1.2), (2.3, 2.1), (-.3, 2.3), (2.5, -.3)))]; box((1.95, .85, .2), mat("#e9dfc8", .9, bump=.3), (-1.6, .75, F + .12), bevel=.07); box((.42, .7, .17), mat("#ffffff", .9), (-.84, .75, F + .29), (0, -.12, 0), bevel=.07)
    a = Fig(coat="#efe8d6", skin="#70482f", hair="#17100c", scale=.95); BL = loft([[(x, .72 + .46 * cos(i * pi / 8) * w, F + .2 + h * sin(i * pi / 8)) for i in range(9)] for x, w, h in ((-2.62, .95, .2), (-2.45, 1, .36), (-2.0, 1, .4), (-1.74, .95, .36))], mat("#a8433f", .9, bump=.4, scale=12)); g = Giraffe((1.12, 1.1, 0), -1.15); C = Cow("#a5663a", (-1.3, 1.45, 0), .6)
    cyl(.1, .2, mat("#ffcf7a", .4, emit=6), (-2.55, .3, F + .15)); cyl(.12, .03, IRON(), (-2.55, .3, F + .27)); lamp((-1.5, -.75, F + 1.35), 60, "#ffbd6a", .3); lamp((.3, -2.0, 1.7), 45, "#ffb868", .5); area((3, -4.2, 4.6), (.4, .6, 2.4), 210, "#9db8ff", 2.2); area((-2.5, -5, 3.4), (-.3, .6, 2.6), 110, "#ffcf94", 2); cam = Cam(37)
    def f(t, d):
        u = t / d; T = d * .48; k = ramp(t, T - .2, T + .7); g.stand(t); m = Vector((-.6, .45, F + .64 + .01 * sin(t * 3))); bpy.context.view_layer.update(); pt = .62; lo = g.b.matrix_world.inverted() @ m - Euler((pt, 0, 0)).to_matrix() @ Vector((0, -.56, -.07)); g.neck(Vector((.05 * sin(t), -.9, 3.45)).lerp(lo, k), .45 + (pt - .45) * k, .2 * (1 - k)); C.stand(t); [setattr(l, "scale", (.95, 1.05, 1.15)) for l in g.lids] if t > d * .82 else None
        lie(a, -2.1, .7, F + .34, .85); a.pose("stand"); a.idle(t); a.mood("happy"); a.look(.1 * k, 0); a.blink(t < T or t > d * .85); a.reach(0, lerp((-1.72, .3, F + .5), (-.7, .22, F + .76 + .03 * sin(t * 7)), k), (-.3, -1, .2)); cam.at(lerp((.5, -7.0, 2.3), (-.5, -4.9, 2.9), ease(u)), lerp((-.15, .6, 2.35), (-.42, .6, 2.6), ease(u)), 37)
    return f


SHOTS = [
    ("In 1827, a giraffe walked across France. In a raincoat.", s1, {"full": True, "exposure": -.4, "big": "1827", "sfx": [("rain", 0, .5), ("steps", 0, .5, 3.6), ("hit", 0, .8)], "hold": .15}),
    ("She was a gift, from the ruler of Egypt to the king of France.", s2, {"sfx": [("sea", 0, .3), ("ding", .2, .4)]}),
    ("But she didn't fit in the ship. So they cut a hole in the deck, just for her neck.", s3, {"full": True, "sfx": [("sea", 0, .6), ("type", 0, .5, 1.9), ("pop", 2.5, .9)]}),
    ("Three cows came along, because she drank about six gallons of milk a day.", s4, {"big": "6 GALLONS\nA DAY", "big_at": 2.0, "sfx": [("splash", .6, .2), ("bell", .1, .15)]}),
    ("Paris was still five hundred and fifty miles away. So a fifty-five-year-old professor walked her there.", s5, {"big": "550 MILES", "big_at": .8, "sfx": [("sea", 0, .3), ("hit", .8, .5), ("pop", 3.1, .4)]}),
    ("He had a raincoat made for her. And even boots.", s6, {"min": 3.4, "sfx": [("type", 0, .3, 1.2), ("pop", 1.6, .9), ("pop", 2.4, .9)]}),
    ("In Lyon, thirty thousand people came to see her. She panicked, and ran.", s7, {"full": True, "big": "30,000", "big_at": .6, "sfx": [("crowd", 0, .9), ("steps", 2.8, .9, 1.4), ("hit", 3.1, .6)]}),
    ("After forty-one days, she reached Paris. And the king fed her rose petals, from his own hand.", s8, {"full": True, "big": "41 DAYS", "sfx": [("crowd", 0, .3), ("bell", .1, .3), ("ding", 3.0, .4)]}),
    ("The city went giraffe crazy. Women piled up their hair to look like her.", s9, {"sfx": [("pop", .6, .5), ("crowd", 0, .25)]}),
    ("She lived in Paris for eighteen more years. And at night, her keeper slept right beside her.", s10, {"exposure": .3, "sfx": [("fire", 0, .1), ("ding", 3.2, .3)], "hold": .5}),
]
