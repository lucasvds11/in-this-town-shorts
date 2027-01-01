from studio import *

DIRT = lambda: mat("#7d654a", .95, grain=.6, scale=.5, bump=.8, color2="#5f4a33")
SHIRTS = ("#c9b48a", "#8fa3ad", "#b5614a", "#7f8f5a", "#d8cfbd", "#5d7590")
BRICK = ("#a5523c", "#b98a5a", "#8d5a48", "#c2a57a", "#9c4634")


def worker(i, **k):
    return Fig(coat=SHIRTS[i % 6], pants=("#4a4038", "#3c4656", "#5a4a34")[i % 3], hat=("flatcap", "flatcap", "straw")[i % 3], hatc=("#4a4438", "#6a4a34", None)[i % 3], stache=(None, "#3a2618", "#8a5a2c", None)[i % 4], beard=("#5a3a22" if i % 5 == 4 else None), hair=("#3a2618", "#7a4a24", "#1f1712")[i % 3], belt=True, **k)


def push(w, t, lift, i=0):
    """Worker turns the bar of a jackscrew in front of him."""
    w.pose("stand"); s = sin(t * 5 + i * .0); w.spine.rotation_euler = (.16 + .05 * s, 0, .22 * s); w.arm(0, 1.05 + lift + .1 * s, .1, .35 - .15 * s, .15); w.arm(1, 1.05 + lift - .1 * s, .1, .35 + .15 * s, .15); w.leg(0, .35, .25); w.leg(1, -.3, .1)


def atwindow(f):
    """Only the upper body is shown, the rest is behind the window sill."""
    [show(l, False) for l in f.th]; box((.92, .5, .1), mat("#dccfb4", .8), (f.root.location.x, f.root.location.y - .02, f.root.location.z + .5), parent=f.root.parent); return f


def hotel(loc=(0, 0, 0), people=True):
    """The Tremont House as a toy: six floors of brick. Returns (empty, guests), underside at z = 0."""
    h = masonry(9, 9, 6, "#a5523c", cols=6, sign="TREMONT HOUSE", lit=.3, seed=4); g = []
    boxes([((.3, 9.4, .3), (-4.3 + i * 1.433, 0, -.45)) for i in range(7)] + [((9.6, .34, .3), (0, y, -.15)) for y in (-4.5, -2.2, 0, 2.2, 4.5)], WOOD("#b98a52"), h)
    if people:
        for i, (c, k) in enumerate(((0, 2), (4, 2), (2, 3), (5, 4), (1, 4))):
            p = (lady if i % 2 else Fig)(**(dict(skirt=False, dress=("#7a3f5c", "#3f6a7a")[i // 2 % 2]) if i % 2 else dict(coat=("#2c3446", "#4a3a2c", "#56323a")[i // 2], hat="top" if i == 0 else None, stache="#3a2618", tie="#8a2f2a")), loc=((c + .5) * 1.5 - 4.5, -4.5, k * 1.9 - .15), parent=h, scale=.95); g.append(atwindow(p))
    h.location = loc; return h, g


def town(y=12, seed=3, n=5, gap=8.2, back=True):
    """Row of brick houses in the background."""
    for i in range(n): masonry(7, 6, (4, 3, 5, 4, 3, 4, 5)[(i + seed) % 7], BRICK[(i + seed) % 5], loc=((i - (n - 1) / 2) * gap, y, 0), cols=4, shop=("#3f6a4a", "#8a2f2a", "#2f4f7a")[i % 3], seed=i + seed, lit=.15)


def s1():
    sky("golden", side=-50, angle=24); ground(DIRT(), size=300); h, g = hotel(); J = []; W = []
    for i in range(7):
        for y in (-4.5, 0):
            e, s = jackscrew(.45, (-4.3 + i * 1.433, y, 0), (-pi / 2 if y < -1 else .3)); J.append((e, s))
    for k in range(3): e, s = jackscrew(.45, (4.3, -3 + k * 2.2, 0), 0); J.append((e, s))
    for i in range(7): W.append(worker(i, loc=(-4.3 + i * 1.433 + .32, -5.35, 0), rot=pi + .25))
    for i, x in enumerate((-12, 12.5)): masonry(8, 9, 4 + i, BRICK[i + 1], loc=(x, 4, 0), cols=4, seed=i, shop="#3f6a4a")
    town(24, 1, 4); cr = [Fig(coat="#2c3446", hat="top", tie="#8a2f2a", loc=(5.9, -6.8, 0), rot=pi - .5), Fig(coat="#3f6a7a", pants="#3c3228", hat="top", beard="#5a3a22", loc=(-5.5, -7.3, 0), rot=1.9), worker(3, loc=(-6.5, -6.4, 0), rot=2.3)]; lamp((0, -2.5, .6), 60, "#ffb868", .4); cam = Cam(30)
    def f(t, d):
        u = t / d; v = t / .9 + .35; i_ = int(v); L = min(.5, .02 + .075 * (i_ + ramp(v - i_, .25, .8))); h.location.z = 1.8 + L; h.rotation_euler.y = .004 * sin(t * 9)
        for e, s in J: s.location.z = L; s.rotation_euler.z = .45 * sin(t * 5)
        for i, w in enumerate(W): push(w, t, L * .6, i); w.look(.1 * sin(t + i), -.05)
        for i, p in enumerate(g): p.pose("stand"); p.mood("happy" if i % 2 else "shock"); p.arm(0, .3, 2.3, .1, -.25 + .35 * sin(t * 8 + i)); p.arm(1, 1.0, .25, .4); p.look(.2 * sin(t + i), .25); p.idle(t, i)
        for i, p in enumerate(cr): p.pose("point" if i == 0 else "stand"); p.look(0, -.4); p.idle(t, i)
        cam.at(lerp((-5.6, -14.5, 1.5), (-7.0, -18.6, 2.3), ramp(u, .25, 1)), lerp((-.9, -4.4, 4.5), (-.2, -2, 5.1), ramp(u, .25, 1)), 30)
    return f


def s2():
    sky("grey", light=.9, top="#9a9a90", horizon="#d5cdb8"); ground(mat("#5d4630", .55, grain=.7, scale=.5, bump=1, color2="#3f2d1d", coat=.25), size=300); q = random.Random(4)
    boxes([((.3, 1.1, .07), (-2.6 + i * .33, -1.35 + .05 * (i % 3), .06)) for i in range(5)] + [((.3, 1.1, .07), (.5 + i * .33, -1.55 + .04 * (i % 2), .06)) for i in range(7)], WOOD('#9a7a52')); town(32, 3, 5)
    for i in range(9): cyl(q.uniform(.4, 1.1), .03, mat("#6f6a55", .06, coat=1), (q.uniform(-3, 3), q.uniform(-2, 8), .012), scale=(1, q.uniform(.5, .9), 1), seg=30, bevel=0)
    for i in range(5): house(4.2, 4, 2.9, ("#b8a888", "#8f7a5c", "#a9b0a4", "#c4b28c", "#8a7460")[i], ("#5a4636", "#6b4a3a")[i % 2], ((-7, 4.5, -6, 6.5, .3)[i], (5, 9.5, 12, 16, 20)[i], 0), (.5, -.4, .3, -.3, 0)[i])
    hs = Horse(loc=(-1.25, 2.3, -.42), rot=.35); ca = empty(None, (-2.3, 5.0, -.42), (.1, .12, .35)); box((1.5, 2.3, .5), WOOD("#8a5a33"), (0, 0, 1.0), parent=ca); boxes([((.08, 1.9, .07), (x * .45, -1.9, .95)) for x in (-1, 1)], WOOD(), ca); [barrel(.3, .75, (x * .35, y, 1.25)).__setattr__("parent", ca) for x in (-1, 1) for y in (-.5, .5)]
    for x in (-1, 1): w = empty(ca, (x * .88, .1, .72), (0, pi / 2, 0)); lathe([(.62, -.05), (.72, -.05), (.72, .05), (.62, .05), (.62, -.05)], WOOD("#4f3421"), parent=w); [box((.07, 1.3, .05), WOOD("#4f3421"), rot=(0, 0, a * pi / 4), parent=w) for a in range(4)]; cyl(.12, .2, IRON(), parent=w)
    pu = empty(None, (1.35, .5, 0)); box((.3, .3, 1.35), WOOD("#6f7a5a"), (0, 0, .67), parent=pu); box((.38, .38, .08), WOOD("#6f7a5a"), (0, 0, 1.38), parent=pu); capsule(.045, (-.1, 0, .98), (-.34, 0, .9), IRON(), pu); hd = empty(pu, (.16, 0, 1.2)); capsule(.03, (0, 0, 0), (.3, 0, -.6), IRON(), hd); box((.7, .6, .25), WOOD(), (-.35, 0, .12), parent=pu); box((.6, .5, .02), mat("#7c7a3c", .1, coat=1), (-.35, 0, .25), parent=pu)
    m = Fig(coat="#4a5a6a", pants="#3c3228", hat="top", tie="#8a2f2a", stache="#3a2618", loc=(.42, -.5, -.1), rot=-.1); gl = empty(m.hand[0], (-.02, -.08, .02)); cyl(.06, .17, mat("#6e5a24", .1, coat=1), parent=gl, r2=.07); cyl(.073, .05, mat("#dfe8e6", .1, coat=1), (0, 0, .1), parent=gl); dv = worker(1, loc=(-.35, 3.4, -.3), rot=.5); fl = [ball(.018, mat("#15120f"), seg=8) for _ in range(7)]; cam = Cam(36)
    def f(t, d):
        u = t / d; hs.walk(t, .8, .25); hs.b.rotation_euler.x = -.08 + .05 * sin(t * 4); hs.b.location.z += .05 * sin(t * 4); ca.rotation_euler.x = .1 + .02 * sin(t * 4); hd.rotation_euler.y = .2 * sin(t * 2)
        m.pose("stand"); k = ramp(t, d * .45, d * .65); m.arm(0, .75 + .1 * k, .12, 1.0, .1); m.arm(1, .1 + .5 * k, .15 + .5 * k, .3 + k); gl.rotation_euler.x = 1.8; m.look(-.25 * (1 - k) - .1, .22 - .1 * k); m.idle(t); m.mood("neutral" if k < .3 else "sad"); dv.pose("stand"); dv.arm(1, 1.4, .1, .2 + .3 * sin(t * 6)); dv.arm(0, 1.4, .1, .2 - .3 * sin(t * 6)); dv.idle(t, 2); dv.mood("angry")
        for i, o in enumerate(fl): a = t * (3 + i * .4) + i; o.location = (.25 + .35 * sin(a), -.55 + .2 * cos(a * 1.3), 1.25 + .3 * sin(a * .7 + i) + .2)
        cam.at(lerp((-1.5, -6.2, 2.5), (.15, -4.4, 1.6), ease(u)), lerp((-.4, 2, 1.0), (.2, 0, 1.15), ease(u)), 36)
    return f


def s3():
    sky("day", side=-25, angle=50, clouds=.6); E_ = mat("#6b4f36", .95, grain=.7, scale=.9, bump=.6, color2="#4d3724"); box((60, 40, 14), E_, (0, 20, -7.0)); qq = random.Random(8); [rock(qq.uniform(.12, .34), STONE('#a79a86'), (qq.uniform(-4, 4), .02, qq.uniform(-4.5, -.5)), scale=(1.3, .5, .8), seed=i, rough=.2) for i in range(26)]; boxes([((60, .04, .16), (0, 0, z)) for z in (-.9, -2.3, -2.6)], mat('#8f6e4c', .95, grain=.6, scale=1)); boxes([((60, .06, .07), (0, 0, -.03))], STONE('#a89a86')); H = [masonry(5, 7, 4, c, loc=(x, 4.2, 0), rot=-r, cols=3, shop=None, seed=i + 2, door=False) for i, (x, r, c) in enumerate(((-5.9, 0, "#a5523c"), (5.9, 0, "#b98a5a")))]
    for x in (-1, 1): box((.14, 1.15, 1.72), mat("#dccfb4", .8), (x * 3.4, 1.9, .86)); box((.18, .9, 1.58), WOOD("#4f2f1c"), (x * 3.4, 1.9, .8)); boxes([((.16, .95, 1.1), (x * 3.4, y, 1.0)) for y in (3.6, 5.4)], GLASS()); [box((1.0, 5 / 6, .05), mat("#8a2f2a" if i % 2 else "#f1e9d6", .85), (x * 2.95, 1.0 + i * 5 / 6, 1.95), (0, .35 * x, 0), bevel=.005) for i in range(6)]
    town(22, 2, 5); RB = BRICKS("#b8654a", size=5); n = 24; ring = []
    for a in range(n): c, s, c2, s2 = cos(a * 2 * pi / n), sin(a * 2 * pi / n), 0, 0; ring.append((c, s))
    pipe = empty(None, (0, 0, 0)); P = []
    for i in range(6):
        p = empty(pipe, (0, .74 + i * 1.8, .74)); cyl(.53, .1, mat('#15100c', .9), (0, -.75, 0), (pi / 2, 0, 0), p) if i == 0 else None; lathe([(.52, -.88), (.72, -.88), (.72, .88), (.52, .88), (.52, -.88)], RB, rot=(pi / 2, 0, 0), parent=p, seg=28, smooth=False); P.append(p)
    wa = slab([(.5 * cos(pi + k * pi / 10 * 1.0), .5 * sin(pi + k * pi / 10) ) for k in range(11)], .06, mat('#6f8f55', .15, coat=1), (0, -.09, .68)); fi = box((3.6, 12, 1.0), E_, (0, 6.02, .5), bevel=.02); pv = box((3.8, 12, .14), mat("#a89a86", .9, grain=.6, scale=2, bump=.5), (0, 6.0, 1.9), bevel=.02); kb = boxes([((.2, 12.05, .26), (x * 1.85, 6.0, 0)) for x in (-1, 1)], STONE("#c4b9a4"))
    m = Fig(coat="#2c3446", hat="top", tie="#8a2f2a", beard="#5a3a22", loc=(.9, 1.1, 1.98), rot=.2); l = lady("#7a3f5c", loc=(-.8, 1.5, 1.98), rot=-.25); sk = Fig(coat="#e6ddc8", pants="#4a4038", apron="#8fa08a", stache="#3a2618", loc=(-2.55, .55, 0), rot=.6); sk2 = Fig(coat="#8fa3ad", pants="#4a4038", apron="#d9d2c0", loc=(2.55, .55, 0), rot=-.6); cam = Cam(33)
    def f(t, d):
        a, b = d * .36, d * .6; 
        for i, p in enumerate(P): k = back(ramp(t, .1 + i * .1, .5 + i * .1)); p.location.z = .74 + 5 * (1 - k)
        k = ramp(t, a, b); wa.hide_render = t < 1.0; fi.scale.z = max(.01, 1.84 * k); fi.location.z = .92 * k; fi.hide_render = k < .01
        for o, z in ((pv, 1.9), (kb, 1.94)): o.location.z = z * k - .2 * (1 - k); o.hide_render = k < .03
        for p, s in ((m, 0), (l, 1)): p.pose("stand"); p.root.location.z = 1.98 * k; show(p.root, True); p.idle(t, s); j = ramp(t, b, b + .4); p.look((.9 if s == 0 else -.9) * j, .45 * j); p.mood("neutral" if j < .3 else "shock"); p.root.location.x = (.9, -.8)[s] + (.25, -.25)[s] * j
        m.root.location.y = l.root.location.y = 1.2
        for p, s in ((sk, 0), (sk2, 1)): p.pose("stand"); j = ramp(t, b, b + .3); p.look((.5, -.5)[s] * j, -.55 * j); p.mood("neutral" if j < .3 else "sad"); p.idle(t, s + 3); (p.arm(s, .5 * j, .5 * j, 1.0 * j, -.6 * j), p.arm(1 - s, .5 * j, .5 * j, 1.0 * j, -.6 * j))
        cam.at(lerp((1.4, -14.6, 4.5), (-.5, -12.4, 3.8), ease(t / d)), (0, 2, 2.15), 30)
    return f


def s4():
    room((6, 5, 4.4), "#7d8f7a", "#7a5433"); window((1.45, 2.43, 2.3), 1.0, 1.5); wallmap((-.75, 2.42, 2.35), 1.7, 1.1, 3); area((-2.4, -3.0, 3.7), (0, 0, 1), 200, "#ffe2ba", 2); area((3, -3.5, 2.4), (0, 0, 1.2), 60, "#bcd4ff", 2.5); table(2.1, 1.0, .78, (0, -.1, 0)); box((1.3, .8, .015), mat("#e9dfc6", .9), (.05, -.15, .825), (0, 0, .1))
    b = masonry(9, 7, 4, "#a5523c", cols=5, sign=None, seed=3); b.scale = (.068,) * 3; b.location = (0, -.1, .9); J = []
    for x in (-1, 1):
        for y in (-1, 1): e, s = jackscrew(.15, (x * .25, -.1 + y * .17, .82)); e.scale = (.27,) * 3; J.append(s)
    a = Fig(coat="#4a5a6a", pants="#3c3a40", beard="#5a3a22", tie="#8a2f2a", loc=(-.78, .5, 0), rot=.5); ham = empty(a.hand[0], (0, -.03, 0)); capsule(.022, (0, .1, 0), (0, -.42, 0), WOOD(), ham); box((.13, .13, .26), IRON(), (0, -.45, 0), parent=ham, bevel=.02); p = Fig(coat="#3a2c2a", pants="#4a4038", hat="top", stache="#2a1c12", tie="#d9a93a", buttons=True, loc=(.8, .5, 0), rot=-.45); cam = Cam(42, .05)
    def f(t, d):
        u = t / d; n = d * .36; k = ramp(t, n + .15, d * .95); hit = ramp(t, 0, .35); a.pose("stand"); dn = ramp(t, n + .5, n + 1.0); a.arm(0, .35, 2.3 * (1 - dn) + .2, .2 + .2 * sin(t * 6) * (1 - dn), -.15 * (1 - dn)); a.arm(1, .7, .15, 1.0); ham.rotation_euler = (0, 0, 0); a.mood("angry" if t < n else "shock"); a.look(.25, .2); a.idle(t)
        p.pose("stand"); p.arm(1, .2, .2, .3); w = ramp(t, n - .5, n - .2) * (1 - ramp(t, n + .5, n + .8)); p.arm(0, .6 + .9 * (1 - w), .25 + .15 * w, .35 + 1.4 * w + .15 * sin(t * 12) * (1 - w) * (t > n), .15); p.mood("neutral" if t < n else "smug"); p.look(-.3, .2 - .1 * w); p.idle(t, 2); (p.talk(t) if w > .3 else None)
        L = .1 + .55 * k; b.location.z = .82 + (.9 + L) * .27 + .003; b.rotation_euler.z = .1
        for s in J: s.location.z = L; s.rotation_euler.z = t * 9 * (0 < k < 1)
        cam.at(lerp((.35, -5.0, 1.8), (0, -4.0, 1.62), ease(u)), lerp((-.08, .1, 1.35), (0, .1, 1.28), ease(u)), 41)
    return f


def cellar(rows=7, cols=(-3.0, -1.02, 1.02, 3.0)):
    """Under the hotel: timber ceiling on rows of jackscrews. Returns (ceiling, screws)."""
    world("#3a2f26", "#5a4634", .9, 0); ground(DIRT(), size=80); c = empty(None, (0, 0, 0)); W = WOOD("#b98a52"); boxes([((.3, rows * 1.5 + 1, .3), (x, rows * .75 - .2, .15)) for x in cols], W, c); boxes([((.3, .3, .29), (x, r * 1.5, -.15)) for r in range(rows) for x in cols], WOOD("#a87c4a"), c); boxes([((9, .3, .28), (0, y * 1.5, .44)) for y in range(-6, rows + 1)], WOOD("#9a6f40"), c); box((9, rows * 1.5 + 12, .1), WOOD("#6f4c2c"), (0, rows * .75 - 5, .66), parent=c); S = []
    for r in range(rows):
        for x in cols: S.append(jackscrew(.2, (x, r * 1.5, 0), 0 if x in (-3.0, -1.02) else pi)[1])
    for x in (-4.4, 4.4): box((.3, rows * 1.5 + 6, 3), STONE("#8f8068"), (x, rows * .75, 1))
    box((9, .3, 3), STONE("#8f8068"), (0, rows * 1.5 + 1.2, 1))
    for y in (.9, 3.8, 6.8, 9.8): lamp((0, y, 1.5), 42, "#ffb35c", .12); cyl(.07, .16, mat("#ffcf7a", .4, emit=8), (0, y, 1.55)); cyl(.01, .35, IRON(), (0, y, 1.8)); cyl(.1, .04, IRON(), (0, y, 1.65)); cyl(.1, .04, IRON(), (0, y, 1.46))
    return c, S


def s5():
    c, S = cellar(); c.location.z = 1.5; W = [worker(i, loc=(0, 0, 0), scale=.97) for i in range(12)]; P = []
    for i in range(6): w = worker(i, scale=.97); push(w, i * .4, -.1, i); P.append(freeze(w.root))
    for r in range(7):
        for k, (x, a) in enumerate(((-2.5, .5), (-1.6, -.5), (1.6, .5), (2.5, -.5))): copy(P[(r * 3 + k) % 6], (x, r * 1.5 + .45, 0), (0, 0, a))
    [show(o, False) for o in P]; [show(o, True) for o in bpy.context.scene.collection.objects if o.name.startswith("frozen") and o.location.y > .1]
    area((0, -7.4, 1.25), (0, 1, 1.0), 420, "#ffd9a6", 2); cam = Cam(28)
    def f(t, d):
        u = t / d
        for s in S: s.location.z = .25
        for i, w in enumerate(W):
            sd = 1 if i % 2 else -1; y = i // 2 * 1.5 + .28; a = .1 + i // 2 * .2; k = ramp(t, a, a + 1.1); w.pose("stand"); w.root.location = (sd * (.3 + .17 * k), y + 2.4 * (1 - k), 0); w.root.rotation_euler.z = sd * .45 * k
            if k < .97: w.walk(t + i * .2, 1.2)
            w.idle(t, i); w.look(.12 * sin(t + i), -.03); w.mood("neutral" if i % 3 else "happy")
            if k >= .97: q = ramp(t, a + 1.1, a + 1.35); w.reach(1 if sd > 0 else 0, lerp((sd * .8, y - .1, .7), (sd * .8, y - .28, 1.0), q)); w.reach(0 if sd > 0 else 1, lerp((sd * .2, y - .1, .7), (sd * .5, y - .28, 1.0), q))
        cam.at(lerp((0, -6.0, 1.45), (0, -4.5, 1.5), ease(u)), lerp((0, 3, 1.15), (0, 3, 1.12), ease(u)), 27)
    return f


def s6():
    c, S = cellar(5, (-2.6, 3.0)); J = [jackscrew(.2, (x, y, 0), 0)[1] for x, y in ((.55, -.9), (-1.35, 1.9), (.5, 2.2))]; area((-1.5, -4.2, 2.0), (.2, 0, 1), 130, "#ffd9a6", 1.5); area((2.6, -3.2, 1.4), (.6, -.9, .9), 40, "#a9c6ff", 1); [box((.34, 9, .3), WOOD("#b98a52"), (x, 3.3, .15), parent=c) for x in (.55, -1.35)]; [box((.3, .3, .29), WOOD("#a87c4a"), (x, y, -.15), parent=c) for x, y in ((.55, -.9), (-1.35, 1.9), (.5, 2.2))]
    a = Fig(coat="#3a2c2a", pants="#4a4038", hat="top", hatc="#3a3230", stache="#2a1c12", tie="#d9a93a", buttons=True, loc=(-.7, -.1, 0), rot=.3, scale=.9); wh = empty(a.head, (0, -.27, -.1)); cyl(.018, .09, GOLD(), (0, 0, 0), (pi / 2, 0, 0), wh); ball(.032, GOLD(), (0, -.05, -.015), parent=wh)
    W = [worker(0, loc=(1.32, -.82, 0), rot=-1.15, scale=.97), worker(4, loc=(-.6, 2.25, 0), rot=-1.0, scale=.97), worker(2, loc=(1.25, 2.5, 0), rot=-1.0, scale=.97)]; JP = ((.55, -.9), (-1.35, 1.9), (.5, 2.2)); pf = Puffs((.55, -.9, 1.5), "dust", 0, .5, 9, .05, .7, .15, seed=3, up=-.3); cam = Cam(40)
    def f(t, d):
        T = d * .34; k = ramp(t, T, d * .82); b = 1 - ramp(t, .8, 1.15); L = .2 + .12 * k; c.location.z = 1.25 + L; an = -.75 + pi / 2 * k
        for s in S + J: s.location.z = L; s.rotation_euler.z = an
        a.pose("stand"); a.look(.1 + .3 * (1 - b), .03); a.mood("neutral" if b > .5 else "smug"); a.idle(t); a.arm(0, .2, .15, .3); wh.hide_render = False; show(wh, b > .3); bpy.context.view_layer.update()
        a.reach(1, a.root.matrix_world @ Vector(lerp((.27, -.12, .72), (.03, -.34, 1.26), b)), (1, 0, -.6))
        for i, q in enumerate(W):
            q.pose("stand"); q.spine.rotation_euler = (.14 + .1 * k, 0, .1 - .3 * k); q.leg(0, .25, .2); q.leg(1, -.2, .1); q.mood("angry" if 0 < k < 1 else "neutral"); q.look(-.3 if t < T else 0, .05); x, y = JP[i]; y_ = .76
            q.reach(0, (x + .62 * cos(an), y + .62 * sin(an), y_ + L)); q.reach(1, (x + .42 * cos(an), y + .42 * sin(an), y_ + L))
        pf.t0 = T + .3; pf.tick(t); v = ease((t - T * .6) / (d * .5)); cam.at(lerp((-.35, -3.9, 1.35), (.45, -4.2, 1.45), v), lerp((-.5, 0, 1.2), (.78, -.8, 1.12), v), 40)
    return f


def s7():
    sky("day", clouds=.5); ground(DIRT(), size=200); h = masonry(9, 9, 6, "#a5523c", cols=6, sign="TREMONT HOUSE", lit=.3, seed=4); h.location = (0, 6.5, 0); boxes([((9.4, .34, .3), (0, -4.5, -.15))], WOOD("#b98a52"), h); J = [jackscrew(.15, (x, 2.0, 0), -.4) for x in (-4.2, -2.8, -1.4, 1.4, 2.8, 4.2)]; masonry(8, 9, 4, BRICK[3], loc=(-10.2, 9, 0), cols=4, shop="#2f4f7a", seed=5); masonry(8, 9, 5, BRICK[1], loc=(10.2, 9, 0), cols=4, shop="#8a2f2a", seed=6)
    n = 7; st = [box((1.7, .27, 1), mat("#cbbfa6", .85, grain=.3, scale=2), (0, 1.75 - (n - 1 - i) * .235, 0), bevel=.01) for i in range(n)]; rl = [empty() for _ in range(2)]; [capsule(.03, (0, 0, 0), (0, 0, 1), IRON(), r, seg=10) for r in rl]; po = [capsule(.035, (0, 0, 0), (0, 0, .8), IRON(), None) for _ in range(4)]
    g = Fig(coat="#4a3a5a", pants="#3a3440", hat="top", stache="#6b3f20", tie="#d9a93a", fat=1.15, loc=(-.35, -.75, 0), rot=pi - .9); ba = empty(g.hand[1], (0, 0, -.2)); box((.16, .46, .34), mat("#7a4a2a", .6, grain=.3), parent=ba, bevel=.03); box((.17, .05, .345), GOLD(), (0, .13, 0), parent=ba); box((.17, .05, .345), GOLD(), (0, -.13, 0), parent=ba); dm = Fig(coat="#7a2530", pants="#23283a", hat="officer", hatc="#7a2530", buttons=True, epaulettes=True, loc=(.5, 1.6, 0), rot=.15); s = bpy.data.objects["sun"]; cam = Cam(36)
    def f(t, d):
        u = t / d; days = 3; v = clamp(u * 1.05) * days; i_ = min(int(v), days - 1); j = (i_ + ramp(v - i_, .0, .45)) / days; L = .7 + .9 * j; h.location.z = L; hh = L + .02; s.rotation_euler.z = -1.1 + 1.9 * (v % 1)
        for e, sc in J: e.scale.z = (L - .3) / .9; sc.rotation_euler.z = 9 * j
        for i, o in enumerate(st): z = hh * (i + 1) / n; o.scale.z = z; o.location.z = z / 2
        y0, y1 = 1.75 - (n - 1) * .235, 1.75
        for x, r in zip((-.8, .8), rl): r.location = (x, y0, hh / n + .8); dv = Vector((0, y1 - y0, hh - hh / n)); r.rotation_euler = dv.to_track_quat("Z", "Y").to_euler(); r.scale.z = dv.length
        for k, o in enumerate(po): o.location = ((-.8, .8)[k % 2], (y0, y1)[k // 2], (hh / n, hh)[k // 2])
        dm.root.location.z = hh; dm.pose("stand"); dm.arm(0, .3, .9, .2, -.2 + .3 * sin(t * 5)); dm.mood("smug"); dm.look(-.15, .3); dm.idle(t, 2)
        g.pose("stand"); g.look(.35, -.3 - .25 * j); g.mood("neutral" if j < .4 else "shock"); g.idle(t); g.arm(1, .0, .22, .05); (g.arm(0, .25, 1.55 * ramp(u, .5, .62), .2 + .5 * ramp(u, .5, .62), -1.5 * ramp(u, .5, .62)) if u > .5 else None)
        cam.at(lerp((-4.5, -5.4, 1.5), (-5.0, -4.9, 2.0), ease(u)), lerp((-.35, .5, 1.5), (-.4, .7, 1.8), ease(u)), 33)
    return f


def s8():
    sky("morning", side=-40, angle=32); ground(DIRT(), size=500); row = empty(); x = -19.0; q = random.Random(6)
    for i, (w, fl) in enumerate(((6.4, 4), (5.4, 5), (7, 4), (5.6, 5), (6.4, 4), (7.2, 5))): b = masonry(w, 9, fl, BRICK[i % 5], loc=(x + w / 2, 0, 0), cols=round(w / 1.5), shop=("#3f6a4a", "#8a2f2a", "#2f4f7a", "#b07a2a")[i % 4], seed=i, lit=.2); b.parent = row; x += w
    boxes([((38.4, .34, .35), (0, y, -.18)) for y in (-4.5, 0, 4.5)], WOOD("#b98a52"), row); boxes([((38.6, 1.5, .14), (0, -5.4, -.08))], WOOD("#a07848"), row); e, s = jackscrew(.45, (0, 0, -60), .0); J = freeze(e); js = [copy(J, (-18.6 + i * 1.28, yy, 60), (0, 0, 0)) for i in range(30) for yy in (-4.5, -5.9)]; J.hide_render = True
    for o in js: o["r"] = q.uniform(0, 6)
    P = []
    for i in range(6): w = worker(i, loc=(0, 0, 0)); push(w, i * .4, .2, i); P.append(freeze(w.root))
    C = []
    for i in range(6): p = lady(("#7a3f5c", "#3f6a7a", "#b07a3a")[i // 2], ("#d2b878", "#c98f8a", "#8fa8a0")[i // 2]) if i % 2 else Fig(coat=("#2c3446", "#4a3a2c", "#3f5a46")[i // 2], hat="top", beard="#5a3a22" if i else None); p.pose("armsup" if i == 2 else "point" if i == 4 else "stand"); p.look(0, -.3); C.append(freeze(p.root))
    wk = [copy(P[i % 6], (-18.3 + i * 2.15, -6.75, 0), (0, 0, pi + .2)) for i in range(18)]; cr = [copy(C[(i * 5 + i // 11) % 6], (-20 + (i % 11) * 3.7 + i // 11 * 1.3 + q.uniform(-.7, .7), -10.6 - i // 11 * 2.1 - q.uniform(0, .7), 0), (0, 0, pi + q.uniform(-.5, .5))) for i in range(33)]; [setattr(o, "hide_render", True) for o in P + C]; [show(o, True) for o in wk + cr]
    B = [freeze(masonry(7, 7, (3, 4, 5, 3)[i], BRICK[(i + 2) % 5], loc=(0, 0, 0), cols=4, seed=i + 9, lit=.1)) for i in range(4)]; [copy(B[(i * 3 + r) % 4], (-52 + i * 9.5 + r * 3, 20 + r * 17, 0), None, q.uniform(.9, 1.15)) for r in range(6) for i in range(13)]; [show(o, False) for o in B]; [show(o, True) for o in bpy.context.scene.collection.objects if o.name.startswith('frozen') and o.location.y > 15]
    for i in range(4): masonry(8, 8, 4, BRICK[i], loc=((-31, -42, 31, 42)[i], 2, 0), cols=4, seed=i + 20, shop="#3f6a4a")
    sh = [copy(C[i % 6], (-14 + i * 7.2, -5.3, 0), (0, 0, .4 * i), parent=row) for i in range(5)]; [show(o, True) for o in sh]; cam = Cam(32)
    def f(t, d):
        u = t / d; L = .9 + .55 * ramp(u, 0, .95); row.location.z = L + .0
        for o in js: o.scale = (1, 1, (L - .33) / .75); o.location.z = 60 * (L - .33) / .75; o.rotation_euler.z = o["r"] + .5 * sin(t * 5)
        for i, o in enumerate(wk): o.rotation_euler.z = pi + .2 + .25 * sin(t * 5)
        for i, o in enumerate(cr): o.location.z = .1 * abs(sin(t * 4 + i * 1.7)) * (i % 3 == 0)
        cam.at(lerp((-21, -24, 7), (-19, -36, 19), ease(u)), lerp((-7, -3, 4.5), (-2, 0, 3.0), ease(u)), 31)
    return f


def s9():
    sky("golden", side=-35, angle=30); ground(DIRT(), size=300); M = []
    def roller(loc, wall, roof, sc=1.0, rot=0.0):
        e = empty(None, loc, (0, 0, rot), sc); hs = house(3.6, 4, 2.7, wall, roof); hs.parent = e; hs.location.z = .62; boxes([((.28, 5.2, .28), (x, 0, .48)) for x in (-1.2, 1.2)], WOOD("#9a6f40"), e); lg = [cyl(.17, 4.2, WOOD("#8a5f34"), (0, -2 + i * 1.0, .17), (0, pi / 2, 0), e) for i in range(5)]
        for i in range(8): box((3.64, .03, .03), mat("#7d6f55", .9), (0, -2.0, .9 + i * .3), parent=e, bevel=0)
        return e, lg
    a, la = roller((-.9, 4.6, 0), "#d9c79c", "#6b4a3a"); b, lb = roller((4.2, 17, 0), "#9fb3a6", "#8c3f2e", 1, -.15); c, lc = roller((-6.2, 21, 0), "#c98f6a", "#5a4636", 1, .2); sm = Puffs((0, 0, 0), "smoke", 0, 99, 4, .45, 2.2, .2)
    p = Fig(coat="#e8e2d2", pants="#4a4038", hat="beanie", hatc="#e8e2d2", stache="#8a5a2c", loc=(-1.15, -1.98, .62 + .42), parent=a); [show(l, False) for l in p.th]; box((.9, .4, .09), WOOD(), (-1.15, -2.08, 1.62), parent=a); cu = empty(p.hand[0], (0, -.07, .02)); cyl(.05, .1, mat("#f4f1e8", .2, coat=.6), parent=cu); cyl(.042, .01, mat("#3a2114", .2), (0, 0, .05), parent=cu)
    H = [Horse(col, loc=(-.9 + x, 0, 0)) for x, col in ((-.55, "#6b4226"), (.55, "#8f8578"))]; rp = [boxes([((.035, 1, .035), (0, 0, 0))], WOOD("#c9a45a")) for _ in range(4)]; dr = worker(2, loc=(-2.3, 0, 0), rot=0)
    v = Fig(coat="#3f5a46", pants="#4a4038", hat="top", beard="#b0622c", hair="#b0622c", tie="#8a2f2a", loc=(.86, -3.2, 0), rot=-.1); nb = empty(v.hand[1], (0, -.08, .03), (1.1, 0, 0)); box((.2, .02, .26), mat("#f1ead6", .8), parent=nb); pe = empty(v.hand[0], (0, -.06, .0)); capsule(.01, (0, .02, .05), (0, -.06, -.05), mat("#d9a93a"), pe)
    for s_ in (-1, 1):
        for i in range(5): (house(4, 4, 3.0 + i % 2 * .7, ("#b8a888", "#a9b0a4", "#c4b28c")[i % 3], "#5a4636", (s_ * (7.2 + i % 2), 3 + i * 7, 0), -s_ * .9) if i % 2 == 0 else masonry(5, 5, 3, BRICK[i], loc=(s_ * 9, 3 + i * 7, 0), rot=-s_ * .5, cols=3, seed=i))
    town(44, 2, 5); cam = Cam(33)
    def f(t, d):
        u = t / d; y = 5.2 - .55 * t
        for (o, l, y0, sp) in ((a, la, 5.2, .55), (b, lb, 17, .6), (c, lc, 22, .6)): o.location.y = y0 - sp * t; [setattr(k, "rotation_euler", (-t * 1.6, pi / 2, 0)) for k in l]
        a.rotation_euler.y = .012 * sin(t * 3); sm.loc = Vector((0, y + .8, 5.4)); sm.tick(t + 3)
        for i, h in enumerate(H): h.o.location.y = y - 4.0; h.walk(t + i * .35, .75, .32)
        for i, r in enumerate(rp): x = -.9 + (-.85, -.25, .25, .85)[i]; r.scale = (1, 1.9, 1); r.location = (x, y - 2.85, .85); r.rotation_euler.x = .2
        dr.root.location = (-2.25, y - 3.4, 0); dr.walk(t, .7, .4); dr.arm(1, .9, .3, .5)
        p.pose("stand"); p.arm(0, .9, .15, 1.2 + .55 * ramp(sin(t * 1.5), .2, .8), .25); p.arm(1, .8, .25, .8); p.mood("happy"); p.idle(t); p.look(.35, .1)
        v.pose("stand"); j = ramp(t, d * .4, d * .55); v.arm(1, .95, .1, 1.0, .25); v.arm(0, 1.0, .1, 1.05 + .2 * sin(t * 14) * (1 - j), .45); v.look(-.55 * (1 - j), .05 + .2 * (1 - j) * 0 - .0); v.mood("shock" if j < .5 else "happy"); v.idle(t, 1)
        cam.at(lerp((1.5, -8.0, 1.9), (.9, -7.4, 1.75), ease(u)), lerp((-.45, 1, 1.9), (-.3, 1, 1.8), ease(u)), 34)
    return f


def lie(f, x, y, z, tilt=.6):
    """Figure on its back, head to the left of the picture, face a little towards the camera."""
    up = Vector((-1, 0, 0)); fw = Vector((0, -sin(tilt), cos(tilt))); m = Matrix((Vector(-fw).cross(up), -fw, up)).transposed(); f.root.rotation_euler = m.to_euler(); f.root.location = (x, y, z)


def s10():
    sky("night", light=1.5); ground(mat("#3f5638", .95, grain=.6, scale=.6, bump=.5, color2="#2c4030"), size=300); G = mat("#2f5140", .45, grain=.15, scale=2, coat=.4); WO = mat("#8a5230", .5, grain=.3, scale=1.1, coat=.2); car = empty(); X = 2.6
    boxes([((2 * X + .4, 2.6, .22), (0, 1.0, 1.0))], G, car); boxes([((2 * X + .3, .06, .07), (0, -.33, 1.0)), ((2 * X + .3, .08, .08), (0, -.3, 3.72))], GOLD(), car); boxes([((2 * X + .5, 2.9, .16), (0, 1.0, 3.82)), ((2 * X + .2, 1.5, .4), (0, 1.0, 4.05))], mat("#3a3230", .7), car)
    yb = 2.25; xs = (-1.45, .0, 1.45); boxes([((2 * X + .2, .1, .95), (0, yb, 1.55)), ((2 * X + .2, .1, .75), (0, yb, 3.4))] + [((w, .1, 1.05), (x, yb, 2.5)) for x, w in ((-2.33, .74), (-.725, .55), (.725, .55), (2.33, .74))], WO, car); boxes([((.07, .14, 1.05), (x + k * .45, yb, 2.5)) for x in xs for k in (-1, 1)], GOLD(), car); [boxes([((.1, 2.5, 2.7), (x, 1.0, 2.42))], WO, car) for x in (-X - .05, X + .05)]
    WH = []
    for x in (-2.0, -.85, 1.0, 2.1): w = empty(None, (x, -.25, .48)); lathe([(.36, -.06), (.48, -.06), (.48, .06), (.36, .06), (.36, -.06)], STEEL("#8a9096"), rot=(pi / 2, 0, 0), parent=w); [box((.07, .06, .8), IRON(), rot=(0, a * pi / 3, 0), parent=w) for a in range(3)]; cyl(.1, .16, GOLD(), rot=(pi / 2, 0, 0), parent=w); WH.append(w)
    boxes([((60, .08, .1), (0, y, .0 + .03)) for y in (-.25, 2.2)], STEEL("#a9b0b6")); ti = boxes([((.26, 3.6, .08), (-30 + i * .75, 1, .0)) for i in range(80)], WOOD("#5a3c25"))
    SL = []
    for k, z in enumerate((1.55, 2.62)):
        box((2.5, 1.0, .14), WO, (-1.15, 1.3, z - .12), parent=car); box((2.5, .05, .2), GOLD() if k else WO, (-1.15, .8, z - .08), parent=car); box((2.4, .9, .14), mat("#efe9dc", .9), (-1.15, 1.3, z), parent=car, bevel=.05); box((.5, .75, .16), mat("#ffffff", .9), (-2.05, 1.3, z + .13), (0, -.15, 0), car, .07)
        s = Fig(coat="#e9e2cf", hat="beanie", hatc=("#a33a34", "#e9e2cf")[k], stache=("#6b3f20", None)[k], beard=(None, "#8a8478")[k], parent=car, scale=.95); lie(s, -.62, 1.2, z + .24); s.pose("stand"); s.mood("happy" if k else "neutral"); s.blink(True); bl = loft([[(x, 1.28 + .46 * cos(a * pi / 8) * w_, z + .05 + h_ * sin(a * pi / 8)) for a in range(9)] for x, w_, h_ in ((-1.38, 1, .36), (-.9, 1, .42), (-.2, 1, .36), (.02, .95, .2))], mat(("#3f5f8a", "#8a3a3f")[k], .9, bump=.4, scale=12), parent=car); SL.append((s, bl, z))
    cur = [box((.1, .07, 2.2), mat("#7a2530", .9, bump=.3), (x, .72, 2.5), parent=car, bevel=.03) for x in (-2.48, -2.38, .18, .28)]; L = lamp((1.3, .2, 3.3), 45, "#ffc27a", .15, car); cyl(.09, .18, mat("#ffcf7a", .4, emit=6), (1.3, .6, 3.4), parent=car); cyl(.015, .25, GOLD(), (1.3, .6, 3.6), parent=car); lamp((-1.1, -.9, 3.0), 28, "#ffc27a", .3, car)
    p = Fig(coat="#3a2c2a", pants="#4a4038", beard="#3a2618", hair="#3a2618", tie="#d9a93a", buttons=True, fat=1.12, loc=(.98, .3, 1.12), rot=-.25, scale=1.12, parent=car); ball(1.9, mat('#f3ecd2', .9, emit=1.1, grain=.25, scale=.6), (4.5, 60, 24)); sk = Puffs((6, 1.4, 4.9), 'steam', 0, 99, 6, .6, 2.6, .3, wind=(-4.5, 0, .2)); T = [pine(1, False, (0, 0, -50), i, "#24432f") for i in range(3)]; tr = [(copy(T[i % 3], (0, 7 + (i * 37 % 11) * 1.1, 0), None, 3.5 + i % 4), i * 2.3) for i in range(18)]; area((-3, -6, 4), (0, 1, 2.2), 260, "#a9c6ff", 3); cam = Cam(34)
    def f(t, d):
        u = t / d; car.location.z = .012 * sin(t * 15) + .01 * sin(t * 6.3); car.rotation_euler.y = .006 * sin(t * 4); ti.location.x = (-t * 7) % .75
        sk.tick(t + 4)
        for w in WH: w.rotation_euler.y = -t * 7 / .48 * .45
        for o, x in tr: o.location.x = (x - t * 7) % 41.4 - 20.7
        for i, (s, b, z) in enumerate(SL): b.scale.z = 1 + .02 * sin(t * 2.2 + i * 2); b.location.z = -(z) * .02 * sin(t * 2.2 + i * 2); s.head.rotation_euler.z = .06 * sin(t * 1.5 + i); s.mouth.scale.z = 1 + .8 * abs(sin(t * 1.1 + i))
        p.pose("stand"); k = ramp(t, d * .35, d * .45); p.arm(0, .35 + .55 * k, .2 + .7 * k, .3, 0); p.arm(1, -.15, .85, .25, 1.75); p.look(-.35 * k, .0); p.mood("smug"); p.idle(t, 1); cam.at(lerp((.9, -8.4, 2.5), (-.35, -6.3, 2.5), ease(u)), lerp((-.2, .8, 2.5), (-.42, .8, 2.45), ease(u)), 34)
    return f


SHOTS = [
    ("In 1861, Chicago lifted an entire hotel six feet. With the guests still inside.", s1, {"big": "1861", "sfx": [("hit", 0, .8), ("rumble", 0, .6), ("crack", .5, .35), ("crowd", .2, .35)], "hold": .1}),
    ("The city was built on a swamp. The streets were mud, and the water made people sick.", s2, {"sfx": [("wind", 0, .4), ("splash", .3, .3), ("splash", 1.6, .25)]}),
    ("So they laid sewers on top of the old streets, and buried them. Now the front doors were too low.", s3, {"sfx": [("whoosh", 0, .5), ("hit", .45, .6), ("rumble", 1.9, .6, 1.4), ("pop", 3.9, .4)]}),
    ("Tear it all down? No. They jacked the buildings up.", s4, {"sfx": [("whoosh", 0, .4), ("click", 1.5, .6), ("click", 1.8, .6), ("click", 2.1, .6), ("click", 2.4, .6)]}),
    ("Under the hotel, five hundred men took their places at giant screws.", s5, {"big": "500 MEN", "big_at": 1.0, "sfx": [("steps", 0, .8, 2.6), ("rumble", 0, .3)], "exposure": .5}),
    ("Then a whistle. Everyone turned at the same moment. One quarter turn.", s6, {"full": True, "sfx": [("whistle", .1, .7), ("crack", 1.6, .6), ("rumble", 1.5, .7, 2)], "exposure": .7}),
    ("The story goes, one guest wondered why the front steps got steeper every day.", s7, {"sfx": [("crack", .4, .35), ("crack", 1.9, .35), ("crack", 3.3, .35)]}),
    ("Half a city block went up too. Thirty five thousand tons, with the shops still open.", s8, {"big": "35,000\nTONS", "big_at": 1.9, "sfx": [("rumble", 0, .6), ("crowd", 0, .6), ("boom", 1.9, .5)]}),
    ("Wooden houses just went for a ride. One visitor met nine in a single day.", s9, {"sfx": [("steps", 0, .7, 4), ("rumble", 0, .35), ("ding", 2.6, .4)]}),
    ("One of the lifters was George Pullman. Later, he got famous for moving people in their sleep. On trains.", s10, {"sfx": [("engine", 0, .3), ("rumble", 0, .5), ("horn", 4.9, .35)], "hold": .4, "exposure": .35}),
]
