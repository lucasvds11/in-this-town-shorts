from studio import *

CREW = dict(coat="#5a4630", pants="#3d4a60", boots="#2a211b")


def kit(f, chute=False):
    """Yellow life vest and white parachute harness over the jacket."""
    lathe([(.222, .03), (.24, .06), (.238, .3), (.222, .44), (.175, .53), (.12, .56)], mat("#e9b62c", .75, bump=.35, scale=12), parent=f.spine, scale=(1, .84, 1)); w = mat("#d8d2bd", .8)
    for x in (-1, 1): tube([(.11 * x, -.215, .04), (.12 * x, -.222, .28), (.12 * x, -.16, .5), (.12 * x, 0, .565), (.12 * x, .17, .46), (.11 * x, .215, .1)], .017, w, f.spine)
    lathe([(.238, .07), (.25, .075), (.25, .115), (.238, .12)], w, parent=f.spine, scale=(1, .86, 1))
    if chute: f.pack = pack(f.spine, (0, -.3, .24)); return f
    return f


def pack(parent=None, loc=(0, 0, 0)):
    e = empty(parent, loc); box((.36, .18, .25), mat("#9a9468", .9, bump=.4, scale=12, grain=.3), parent=e, bevel=.05); box((.3, .02, .03), mat("#d8d2bd", .8), (0, -.095, .03), parent=e); tube([(.15, -.1, .05), (.2, -.14, 0), (.15, -.1, -.05)], .014, mat("#d6362b", .4), e); return e


def ward(hat="flight", **k): return kit(Fig(**{**CREW, "coat": "#7a4a28"}, hair="#4a2c18", hat=hat, **k))


def night(side=-60, clouds=12, zc=(-14, -7), seed=3, moon=(60, 150, 75), speed=22, spread=34, free=0, power=2.5):
    """Moonlit sky with the sea far below. Returns tick(t), the clouds rush by. (The moon was full on 8 July 1941.)"""
    sky("night", light=1.25, power=power, side=side, angle=42, top="#0d1a3c", horizon="#35558c", cloud="#3a5688"); se = Sea(color="#2b5c86", deep="#12304f", wave=0, size=9000, scale=9); se.o.location.z = -120; q = random.Random(seed); M = mat("#9fb4d6", 1); P, C = [], []
    for i in range(3):
        e = empty(None, (0, 0, 0)); [rock(q.uniform(.3, .55), M, (q.uniform(-.85, .85), q.uniform(-.75, .75), q.uniform(-.05, .35)), e, seed=i * 9 + k, rough=.35, detail=3) for k in range(11)]; o = freeze(e); [setattr(g, "use_smooth", True) for g in o.data.polygons]; o.location.z = -900; P.append(o)
    if moon: ball(7, mat("#fff6da", 1, emit=5), moon)
    for i in range(clouds): x = q.uniform(-spread, spread); x += math.copysign(free, x); C.append((copy(P[i % 3], (x, 0, q.uniform(*zc)), (0, 0, q.uniform(0, 6)), (q.uniform(4, 8), q.uniform(3.5, 7), q.uniform(1.3, 2.3))), q.uniform(0, 150)))
    def tick(t):
        se.tick(t)
        for o, y in C: o.location.y = (y + speed * t) % 150 - 50
    return tick


vl = lambda a, b, k: Vector(a).lerp(Vector(b), clamp(k))
FIRE = (-2.72, .45)          # place of the fire on the right wing, just behind and beside the engine


def prone(a, t, lift=0.0, heading=-pi / 2, neck=-1.05):
    """Lies on the wing with the head towards heading."""
    a.pose("stand"); a.root.rotation_euler.z = heading; a.hip.location.z = .24 + lift; a.hip.rotation_euler.x = 1.42; a.neck.rotation_euler.x = neck
    for i in (0, 1): a.leg(i, .05 * sin(t * 9 + i * 2), .12 + .1 * sin(t * 8 + i * 2), .14)


def s1():
    w = Wellington(); tick = night(); b = Blaze((*FIRE, w.top(*FIRE) + .02), parent=w.o, wind=(.1, 1.7, .4)); torn(w.wing, (*FIRE, 0), .36, seed=5, burnt=True); a = ward(loc=(-1.52, .55, w.top(-1.5, .5) - .04), parent=w.o, scale=1.0); sc = Streamer(); n = Fig(**CREW, hat="flight", loc=(0, .95, .28), rot=-1.3, parent=w.o)
    for y, z in ((.75, .95), (.55, .62), (.95, .42)): torn(w.body, (-.8, y, z), .12, (-1, 0, .35), seed=int(z * 10))
    rope = tube([(0, 0, 0)] * 9, .016, mat("#e3d3a4", .8)); cam = Cam(32)
    def f(t, d):
        u = t / d; tick(t); w.tick(t); w.o.rotation_euler = (.012 * sin(t * 1.3), .03 * sin(t * 1.1), 0); w.o.location.z = .1 * sin(t * 1.7); b.tick(t, 1.1)
        k = .5 + .5 * sin(t * 2.4); prone(a, t, .03 * abs(sin(t * 7))); a.root.location.x = -1.38 - .16 * ease(t / 1.6); a.mood("scared"); a.neck.rotation_euler.z = .25 * sin(t * 1.6); n.pose("stand"); n.mood("shock"); n.look(0, .22); n.idle(t, 1); bpy.context.view_layer.update(); M = w.o.matrix_world
        x = a.root.location.x; a.reach(1, M @ Vector((x - .86, .28, w.top(x - .86, .28) + .06))); a.reach(0, M @ Vector((x - .62, .98, w.top(x - .62, .98) + .06))); p = a.spine.matrix_world @ Vector((0, .2, .1)); q = M @ Vector((-.3, .7, 1.45)); n.reach(0, q); n.reach(1, q + Vector((.12, .3, .08)))
        retube(rope, [tuple(Vector(p).lerp(q, i / 8) + Vector((0, .35 * sin(pi * i / 8), -.1 * sin(pi * i / 8)))) for i in range(9)]); sc.tick(t, a.neck.matrix_world @ Vector((0, .1, .02))); v = ramp(t, 1.7, d)
        cam.at(lerp((-5.5, 2.5, 2.5), (-10.5, 7.6, 6.9), v), lerp((-1.75, .6, .8), (-1.7, .6, .3), v), 33)
    return f


def s2():
    room((6.4, 5.4, 6.4), "#c9b98c", "#8a5f38"); area((-2.6, -3.0, 3.9), (0, 0, 1), 210, "#fff0d2", 2); area((3, -3.4, 2.4), (0, 1, 1), 50, "#cfe2ff", 3); b = empty(None, (.35, 2.6, 2.0)); box((3.1, .08, 1.9), mat("#25382f", .95, grain=.5, scale=2, color2="#34493f"), parent=b); [box((3.3, .1, .1), WOOD(), (0, -.02, z), parent=b) for z in (-.98, .98)]; [box((.1, .1, 2.0), WOOD(), (x, -.02, 0), parent=b) for x in (-1.6, 1.6)]; CH = mat("#eef0ea", .9, emit=.5)
    N_ = [(.42, .78), (.5, .6), (.62, .42), (.8, .36), (.95, .4), (.86, .2), (.72, .1), (.6, -.12), (.5, -.1), (.52, .1), (.34, .14), (.4, .3), (.46, .48), (.36, .76), (.42, .78)]; S_ = [(.42, -.12), (.5, -.22), (.3, -.45), (.12, -.62), (.02, -.8), (-.2, -.82), (-.28, -.72), (-.02, -.46), (.22, -.26), (.42, -.12)]
    for P in (N_, S_): tube([(x + .1, -.06, z) for x, z in P], .017, CH, b)
    text3d("NEW", .26, CH, (-.95, -.06, .5), parent=b, depth=.008); text3d("ZEALAND", .26, CH, (-.82, -.06, .2), parent=b, depth=.008); window((-2.35, 2.63, 2.25), 1.0, 1.5); a = Fig(coat="#7b6a4a", pants="#4a4238", hair="#4a2c18", loc=(-.42, .75, 0), rot=.1); slab([(-.035, .52), (.035, .52), (.042, .2), (0, .13), (-.042, .2)], .02, mat("#9a332c"), (0, -.196, 0), (-.05, 0, 0), a.spine); st = empty(a.hand[1], (0, -.03, -.03)); capsule(.014, (0, 0, .05), (0, 0, -.75), WOOD("#c9a06a"), st)
    kids = [Fig(coat=c, pants="#3b3a3a", hair=h, loc=(x, y, .02), rot=pi, scale=.66) for c, h, x, y in (("#5d7590", "#c9a45a", -.78, -1.35), ("#a8483a", "#3a2618", .1, -1.15), ("#7f8f5a", "#7a3a1c", .92, -1.35))]
    for k in kids: table(.66, .34, .52, (k.root.location.x, k.root.location.y + .42, 0)); box((.3, .28, .28), WOOD(), (k.root.location.x, k.root.location.y, .14)); box((.2, .14, .02), mat("#f2ecd8"), (k.root.location.x - .05, k.root.location.y + .42, .57))
    cam = Cam(36)
    def f(t, d):
        u = t / d; a.pose("stand"); a.mood("happy"); a.look(-.15 + .3 * sin(t * 1.3), .06); a.arm(1, .5, 1.5 + .12 * sin(t * 3), .1, -.5); a.arm(0, .35, .12, .9 + .3 * sin(t * 5), .5); a.idle(t, 1); a.talk(t)
        for i, k in enumerate(kids): k.pose("sit"); k.look(.1 * sin(t + i * 2), -.12); k.idle(t, i); h = ramp(t, .5 + i * .45, .8 + i * .45); i != 1 and k.arm(0 if i else 1, .3, .2 + 2.2 * h, .1, -.2 * h + .12 * sin(t * 12) * h)
        cam.at(lerp((.7, -5.9, 2.25), (.0, -5.15, 2.0), ease(u)), lerp((0, .6, 1.4), (-.08, .8, 1.45), ease(u)), 36)
    return f


def fighter(scale=1.0):
    """Messerschmitt 110: two engines, two fins."""
    p = plane(star="de", engines=2, color="#6f7780", scale=scale)
    for c in list(p.children):
        if c.type == "MESH" and abs(c.rotation_euler.z - pi / 2) < .01 and len(c.children) == 0 and c.location.y > 4: bpy.data.objects.remove(c)
    for x in (-1, 1): slab([(-.7, -.4), (.6, -.4), (.7, .6), (.3, 1.25), (-.3, 1.2)], .1, mat("#6f7780", .55, grain=.3), (2.7 * x, 6.7, .5), (0, 0, pi / 2), p)
    return p


def s3():
    w = Wellington(hatch=False); tick = night(side=-70, moon=(-52, 120, 50), spread=40, zc=(-22, -13), speed=26); g = fighter(.72); b = Blaze((*FIRE, w.top(*FIRE)), parent=w.o, wind=(0, 5, .9), r=.75, power=900); T = GLOW("#ffe08a", 4); tr = [capsule(.05, (0, 0, 0), (0, 0, 1.3), T) for _ in range(12)]; fl = [lamp((0, 0, 0), 0, "#ffd27a", .3, g) for _ in range(2)]; [setattr(o, "location", (x, -8.4, 0)) for o, x in zip(fl, (-.3, .3))]; bo = Puffs((-2.7, .3, .6), "fire", 2.3, .3, 40, 1.5, .55, 1.3, up=2); cam = Cam(28)
    def f(t, d):
        u = t / d; tick(t); w.tick(t); spin(g, t); H = d * .6; hit = t - H; s = shake(t, .05) * math.exp(-3 * hit) if hit > 0 else 0; w.o.location = (0, 0, 3 + .15 * sin(t * 1.4) + s * 4); w.o.rotation_euler = (.02, .03 * sin(t) + (-.12 * ramp(hit, 0, .35) if hit > 0 else 0), 0); g.location = lerp((-1.5, 3, -8.0), (-4.4, -3.5, -5.2), ease(u * 1.1)); g.rotation_euler = (-.3, .15 + .04 * sin(t * 2), -.12)
        bpy.context.view_layer.update(); A = g.matrix_world @ Vector((0, -8.3, .2)); B = w.o.matrix_world @ Vector((*FIRE, .0)); D = (B - A)
        for i, o in enumerate(tr): x = (t * 2.3 - i / 12 * 1.0) % 1.0; on = d * .22 < t - x / 2.3 and t - x / 2.3 < d * .62; o.hide_render = not on; o.location = A + D * x + Vector((.14 * (-1) ** i, 0, 0)); o.rotation_euler = D.to_track_quat("Z", "Y").to_euler()
        for i, l in enumerate(fl): l.data.energy = 900 if d * .22 < t < d * .62 and (t * 14 + i * .5) % 1 < .5 else 0
        bo.t0 = H; bo.loc = B + Vector((0, 0, .4)); bo.tick(t); b.tick(t, ramp(hit, 0, .25) * 1.2 if hit > 0 else 0)
        cam.at(lerp((-15, -29, -.5), (-10.5, -23, 3.8), ease(u)), lerp((-1.2, 0, -1.2), (-2.2, 0, -.6), ease(u)), 27)
    return f


HOLE = (.05, 1.72)


def s4():
    sky("night", light=1.1, top="#0d1a3c", horizon="#35558c"); Y = lambda z: 1.35 - .2 * (z - 1.5) ** 2; n = 48; q = random.Random(6); hr = [.58 * q.uniform(.86, 1.16) for _ in range(n)]; cx, cz = HOLE
    def rim(a, k): c, s = cos(a), sin(a); return min(4 / abs(c) if abs(c) > 1e-6 else 99, (2.3 if s > 0 else 1.9) / abs(s) if abs(s) > 1e-6 else 99)
    R_ = []
    for u in [i / 9 for i in range(10)]:
        R_.append([(lambda r, a: (cx + r * cos(a), Y(cz + r * sin(a)), cz + r * sin(a)))(lerp(hr[i], rim(i * 2 * pi / n, 0), u ** 1.4), i * 2 * pi / n) for i in range(n)])
    loft(R_, mat("#7d7450", .95, grain=.35, scale=2.5, color2="#5e5a3e"), caps=False); rg = mat("#c9bd97", .9); [slab([(-.06, 0), (.06, 0), (.01, -.14)], .012, rg, (cx + hr[i] * 1.0 * cos(i * 2 * pi / n), 1.3, cz + hr[i] * sin(i * 2 * pi / n)), (.4, pi / 2 - i * 2 * pi / n + pi, 0)) for i in range(0, n, 4)]
    L = mat("#a9b08c", .45, .35)
    for s in (-1, 1):
        for k in range(-9, 10):
            run = []
            for j in range(41):
                z = -.1 + j * .1; x = k * .62 + s * (z - 1.5) * .8; ins = math.hypot(x - cx, z - cz) < .66
                if ins or j == 40:
                    if len(run) > 1: tube(run, .026, L)
                    run = []
                else: run.append((x, Y(z) - .035 - (.02 if s > 0 else 0), z))
    boards(7, 5, "#6b5a42", (0, -1.2, 0)); box((7, 5, .1), mat("#14100c"), (0, -1.2, -.16)); [tube([(-4, Y(z) - .09, z), (4, Y(z) - .09, z)], .035, mat(c, .5)) for z, c in ((3.0, "#4a4f45"), (2.9, "#8a3a2a"), (.55, "#4a4f45"))]
    for x in (-1.75, 1.8): tube([(x, Y(z) - .06, z) for z in [i * .2 for i in range(19)]], .06, L)
    b = Blaze((-1.3, 3.6, 1.25), (2.6, .0, .55), .45, 18, 380); K = NIGHTCAMO(.2); box((9, 3.4, .25), K, (0, 3.9, .95)); body([(-4, .05, .05, 0), (-2, .6, .6, 0), (1.6, .8, .8, 0), (2.4, .74, .74, 0)], K, loc=(-1.0, 5.2, 1.35), rot=(0, 0, pi / 2)); area((-1.8, -3.4, 3.4), (0, .4, 1.2), 95, "#ffdca8", 1.6); lamp((1.5, -.4, 2.9), 14, "#ffb868", .15)
    a = kit(Fig(**CREW, hat="flight", stache="#7a4a24", loc=(-.95, .3, .0), rot=1.35)); c = ward(loc=(.95, .3, 0), rot=-1.35); ex = empty(a.hand[1], (0, -.06, -.02), (.0, 0, 0)); cyl(.085, .42, mat("#c0301f", .3, coat=.6), (0, 0, -.05), parent=ex); cyl(.03, .1, GOLD(), (0, 0, .2), parent=ex); fk = empty(c.hand[0], (0, -.06, 0)); cyl(.06, .3, mat("#3f6a4a", .35, .2, coat=.5), parent=fk); cyl(.05, .07, STEEL("#c4c8cb"), (0, 0, .18), parent=fk)
    fo = [ball(.05, mat("#f3f5f2", 1, emit=.25), seg=10) for _ in range(34)]; co = [ball(q.uniform(.03, .06), mat("#5a3014", .15, coat=1), seg=10) for _ in range(22)]; qs = [[q.uniform(-1, 1) for _ in range(3)] for _ in range(40)]; cam = Cam(36)
    def f(t, d):
        u = t / d; T1, T2 = d * .07, d * .36; b.tick(t, 1.0 - .35 * ramp(t, T1, T1 + .8) + .25 * ramp(t, d * .34, d * .4) + .45 * ramp(t, d * .74, d * .82)); sad = t > d * .76
        for o, s_ in ((a, 1), (c, 2)): o.pose("stand"); o.mood("shock" if sad else "angry"); o.idle(t, s_)
        sp = T1 < t < d * .36; tu = ramp(t, d * .74, d * .8); a.look(.35 - 1.5 * tu, .05 - .05 * tu); a.spine.rotation_euler.x = .1; c.look(-.35 + 1.5 * tu, .05 - .05 * tu); th = ramp(t, T2, T2 + .22) - .55 * ramp(t, T2 + .6, T2 + 1.0); bpy.context.view_layer.update(); a.reach(1, (-.44, .55 - (.25 if t > d * .4 else 0), 1.32 + .02 * shake(t) * sp)); a.reach(0, (-.58, .3 - (.25 if t > d * .4 else 0), 1.12)); c.reach(0, (.72 - .28 * th, .25 + .45 * th, 1.12 + .42 * th)); c.reach(1, (.66, .12, .95)); fk.rotation_euler = (1.9 * th, 0, 0); ex.rotation_euler = (-.9, 0, 0)
        for i, o in enumerate(fo): x = (t * 2.1 + i / 34) % 1; o.hide_render = not (T1 < t - x / 2.1 < d * .33); v = qs[i]; o.location = (-.5 + .25 * x + v[0] * .28 * x, .7 + 2.6 * x, 1.45 + .25 * sin(pi * x) - .1 * x + v[1] * .25 * x); o.scale = (1 + 2.6 * x,) * 3
        for i, o in enumerate(co): x = (t - T2 - .14 - i * .012) / .62; o.hide_render = not 0 < x < 1; v = qs[i]; o.location = (.45 - .75 * x + v[0] * .2 * x, .75 + 2.5 * x, 1.6 + .7 * x - .95 * x * x + v[1] * .2 * x); o.scale = (1, 1, 1 + .8 * x)
        cam.at(lerp((.35, -4.6, 1.8), (-.05, -4.0, 1.65), ease(u)), (0, .8, 1.42), 35)
    return f


def s5():
    w = Wellington(); tick = night(side=-35, moon=(-22, 120, 42)); a = ward(loc=(-.3, 1.52, 1.16), rot=.1, parent=w.o); n = Fig(**CREW, hat="flight", stache="#7a4a24", loc=(.02, .93, .12), rot=.25, parent=w.o); P = pack(None); sc = Streamer(wind=(.15, 1, .1)); b = Blaze((*FIRE, w.top(*FIRE)), parent=w.o, wind=(0, 1.9, .45), power=130); cov = rock(.17, mat("#a39a6c", .95, bump=.8, scale=14), parent=a.spine, loc=(.25, -.12, .2), scale=(.7, .8, 1.1), rough=.3, detail=3); cam = Cam(36)
    def f(t, d):
        u = t / d; tick(t); w.tick(t); b.tick(t, 1.0); w.o.rotation_euler = (0, .025 * sin(t * 1.2), 0); k = ramp(t, d * .14, d * .3); a.pose("stand" if k < .5 else "sit"); up_ = ramp(t, -.7, d * .13); a.root.location = (lerp(0, -.6, k), lerp(.9, 1.25, k), lerp(lerp(-.5, .42, up_), .78, k) + .25 * sin(k * pi)); [a.leg(i, 1.25 * k, .95 * k, .2) for i in (0, 1)]; a.hip.location.z = lerp(.62, .3, k); a.root.rotation_euler.z = -.25 * k
        give = ramp(t, d * .44, d * .56); no = 1 if d * .58 < t < d * .76 else 0; ok = ramp(t, d * .8, d * .9); a.mood("neutral" if not no else "smug"); n.pose("stand"); n.root.location = (.1, .93, lerp(-.75, .3, give)); show(n.root, give > .02); n.mood("angry" if t < d * .8 else "happy"); n.look(-.5, -.05); n.talk(t) if give > .5 else None; a.look(.75 * give, .1 * give); a.idle(t, 1); a.neck.rotation_euler.z += .5 * sin(t * 15) * no
        bpy.context.view_layer.update(); M = w.o.matrix_world; push = .08 * abs(sin(t * 9)) * no; pp = Vector((-.2 - .16 * ok - push, .66 + .12 * ok, lerp(.9, 1.6, give))); P.location = M @ pp; P.rotation_euler = (-.1, 0, .2); show(P, give > .1); n.reach(0, M @ (pp + Vector((-.05, .07, -.15)))); n.reach(1, M @ (pp + Vector((.2, .07, .02)))); a.reach(1, M @ vl(vl((.4, .78, 1.32), (-.3, 1.05, 1.28), k), pp + Vector((-.12, .1, .12)), ok)); a.reach(0, M @ vl((-.42, .78, 1.32), (-.93, 1.05, 1.0), k)); sc.tick(t, a.neck.matrix_world @ Vector((.02, .13, .02)))
        cam.at(lerp((-2.3, -3.3, 2.9), (-.95, -2.75, 2.35), ease(u)), lerp((-.25, 1.1, 1.5), (-.25, 1.1, 1.58), ease(u)), 35)
    return f


def s6():
    w = Wellington(); tick = night(side=-75, moon=(70, 60, 40)); a = ward(loc=(-1.12, .9, .5), rot=pi / 2, parent=w.o); HS = [(1.02, 1.04), (1.62, .94), (1.04, .74), (1.62, .6), (1.06, .44)]; H = [torn(w.body, (w.side(y, z), y, z), .14, (-1, 0, z * .35), seed=i + 2) for i, (y, z) in enumerate(HS)]; sc = Streamer(); b = Blaze((-3.0, .3, .35), parent=w.o, wind=(0, 1.7, .4), power=120); n = Fig(**CREW, hat="flight", loc=(0, .95, .2), rot=-1.45, parent=w.o); rope = tube([(0, 0, 0)] * 7, .016, mat("#e3d3a4", .8)); sx = (w.side(.95, 1.05) - .3, w.side(.95, .75) - .24); fx = [slab([(-.05, 0), (.05, .01), (.01, .09)], .008, mat("#b9ad8c" if i % 2 else "#25272c", .9)) for i in range(15)]; q = random.Random(3); fv = [(q.uniform(-1, 0), q.uniform(-.3, .3), q.uniform(0, 6)) for _ in fx]; cam = Cam(36)
    def f(t, d):
        u = t / d; tick(t); w.tick(t); b.tick(t, 1.0); w.o.rotation_euler = (0, .02 * sin(t * 1.3), 0); P = [d * .36, d * .52, d * .68]; done = sum(ramp(t, p + .1, p + .45) for p in P); z0 = 1.4 - .15 * done; a.pose("stand"); a.root.location = (sx[0] + (sx[1] - sx[0]) * done / 3, 1.38 + .05 * sin(t * 2), z0 - .62); a.spine.rotation_euler = (.14, 0, .1 * sin(t * 5)); a.mood("angry"); a.look(-1.4, .1); a.idle(t); n.pose("stand"); n.mood("shock"); n.look(.1, .35); n.idle(t, 2)
        for i, parts in enumerate(H): on = i < 2 or t > P[min(i - 2, 2)]; [show(o, on) for o in parts]
        j = next((i for i, p in enumerate(P) if t < p + .3), 2); pu = clamp(1 - abs(t - P[j]) / .2); wind_ = ramp(t, P[j] - .5, P[j] - .2) * (t < P[j]); bpy.context.view_layer.update(); M = w.o.matrix_world; hz = z0 - .1; hp = Vector((w.side(1.04, min(hz, 1.06)) - .05, 1.04, min(hz, 1.1))); a.reach(0, M @ hp); y, z = HS[j + 2]; tgt = Vector((w.side(y, z) - .04, y, z)); rest = Vector((-1.5, 1.75, z + .4)); a.reach(1, M @ vl(Vector((-1.15, 1.72, z0 + .3)), vl(rest, tgt, pu), max(pu, wind_)))
        a.leg(0, .35 + .25 * sin(t * 4), .7); a.leg(1, .15 - .2 * sin(t * 4), .5)
        for i, o in enumerate(fx): e = t - P[i // 5] - .02; o.hide_render = not 0 < e < .7; yy, zz = HS[i // 5 + 2]; v = fv[i]; o.location = (-.98 + v[0] * e * 1.2, yy + 6 * e * e + .6 * e, zz + v[1] * e * 2); o.rotation_euler = (v[2] + e * 14, e * 9, v[2])
        p = a.spine.matrix_world @ Vector((0, -.05, .1)); r = M @ Vector((-.25, .75, 1.45)); n.reach(0, r); n.reach(1, r + Vector((.15, .25, .1))); retube(rope, [tuple(Vector(r).lerp(p, i / 6) + Vector((-.25, .3, 0)) * sin(pi * i / 6)) for i in range(7)]); sc.tick(t, a.neck.matrix_world @ Vector((0, .12, .02)))
        cam.at(lerp((-4.1, -2.0, 2.6), (-4.5, -1.3, 1.75), ease(u)), lerp((-.9, 1.2, 1.5), (-.95, 1.2, 1.05), ease(u)), 35)
    return f


def s7():
    w = Wellington(); tick = night(side=-20, moon=None, clouds=16, zc=(-34, -18), spread=30, speed=34); a = ward(loc=(-1.85, .95, .3), parent=w.o); sc = Streamer(n=11); b = Blaze((-2.95, .55, w.top(-2.9, .5)), parent=w.o, wind=(-.1, 1.6, .5), power=110); G = [(-2.08, -.28), (-1.62, -.28)]; H = [torn(w.wing, (x, y - .02, 0), .13, seed=i + 3) for i, (x, y) in enumerate(G)]; wl = [box((.007, 1.3, .007), GLOW("#b9cdf2", .9), parent=w.o, bevel=0) for _ in range(16)]; q = random.Random(8); wv = [(q.choice((q.uniform(-3.4, -2.3), q.uniform(-1.4, -.9))), q.uniform(.6, 1.5), q.uniform(0, 1), q.uniform(1.6, 2.6)) for _ in wl]; cam = Cam(30)
    def f(t, d):
        u = t / d; tick(t); w.tick(t); b.tick(t, 1.0); w.o.rotation_euler = (.0, .04 * sin(t * 1.6), 0); k = ramp(t, .15, .55); a.pose("swim"); z = w.top(-1.85, .3); lif = (.5 + .16 * sin(t * 6.3)) * k; a.root.location = (-1.85 + .1 * sin(t * 4.1) * k, .6, z - .05); a.hip.location.z = .24 + lif; a.hip.rotation_euler = (1.5 + .22 * k + .1 * sin(t * 7) * k, .18 * sin(t * 5) * k, .12 * sin(t * 4.1) * k); a.mood("scared"); a.neck.rotation_euler = (-1.45, .1 * sin(t * 9), .22 * sin(t * 5)); [a.leg(i, .35 * sin(t * 13 + i * 2.6) * k, .35 + .3 * sin(t * 13 + i * 2.6 + 1) * k, .2) for i in (0, 1)]
        bpy.context.view_layer.update(); M = w.o.matrix_world; [a.reach(i, M @ Vector((x, y, w.top(x, y) + .07))) for i, (x, y) in enumerate(G)]; sc.tick(t, a.neck.matrix_world @ Vector((0, .1, .0)))
        for o, (x, z_, p, v) in zip(wl, wv): o.location = (x, ((p + t * v) % 1) * 9 - 4.0, z_)
        cam.at(lerp((-1.0, -3.5, 2.5), (-2.4, -2.9, 3.0), ease(u)), lerp((-1.85, .75, .7), (-1.9, .75, .65), ease(u)), 31)
    return f


def s8():
    w = Wellington(); tick = night(side=-80, moon=(75, 20, 22), zc=(-8, -3), spread=26, free=16); F = (-2.55, .55); z = w.top(*F); torn(w.wing, (*F, 0), .34, seed=5, burnt=True); b = Blaze((*F, z), parent=w.o, wind=(-.1, 1.3, .45), r=.26, power=60); a = ward(loc=(-1.52, .6, w.top(-1.5, .5) - .04), parent=w.o); sc = Streamer(); cv = empty(w.o); canvas(1.15, crumple=.7, seed=4, parent=cv); cam = Cam(42)
    def f(t, d):
        u = t / d; tick(t); w.tick(t); w.o.rotation_euler = (0, .015 * sin(t * 1.3), 0); k = ramp(t, d * .12, d * .3); push = .05 * max(0, sin(t * 8)) * k; b.e.location.y = F[1] + .4 * k; b.e.location.z = z - .06 * k; b.tick(t, 1.15 - .75 * k + .06 * sin(t * 9)); prone(a, t, .02, neck=-.95 + .1 * k); a.hip.rotation_euler.x = 1.16; a.mood("angry"); a.neck.rotation_euler.z = .1 * sin(t * 3); cv.location = lerp((F[0] + .12, F[1] - .1, z + .34), (F[0] + .03, F[1], z + .12 - push), k); cv.rotation_euler = (.1 * sin(t * 19), .1 * sin(t * 16), .3); cv.scale = (1 - .15 * k, 1 - .15 * k, 1); bpy.context.view_layer.update(); M = w.o.matrix_world; c = Vector(cv.location); a.reach(1, M @ (c + Vector((.08, -.24, .07)))); a.reach(0, M @ (c + Vector((.08, .24, .07)))); sc.tick(t, a.neck.matrix_world @ Vector((0, .12, .02)))
        cam.at(lerp((-5.1, -.5, 1.75), (-4.75, 1.5, 1.45), ease(u)), lerp((-2.1, .55, .72), (-2.15, .55, .68), ease(u)), 42)
    return f


def s9():
    w = Wellington(); tick = night(side=-130, moon=(-12, -150, 48), clouds=14); z = w.top(*FIRE); torn(w.wing, (*FIRE, 0), .62, seed=9, burnt=True); b = Blaze((*FIRE, z), parent=w.o, wind=(0, 1.9, .5), r=.36, power=130); a = ward(loc=(-1.45, .55, w.top(-1.5, .5) - .04), parent=w.o); sc = Streamer(); cv = empty(w.o); canvas(1.15, crumple=.75, seed=4, parent=cv); sm = Blaze((FIRE[0], FIRE[1] + .1, z + .05), parent=w.o, wind=(0, 1.3, .45), r=.2, n=9, power=0, smoke=True); n = Fig(**CREW, hat="flight", loc=(0, .95, .28), rot=pi + 1.0, parent=w.o); cam = Cam(32)
    def f(t, d):
        u = t / d; tick(t); w.tick(t); w.o.rotation_euler = (0, .02 * sin(t * 1.3), 0); T0 = d * .1; e = max(0, t - T0); cv.location = (FIRE[0] - .15 * e + .25 * sin(e * 6), FIRE[1] + .3 * e + 5.2 * e * e, z + .2 + 1.3 * e + .25 * sin(e * 9)); cv.rotation_euler = (e * 7, e * 4, e * 5); show(cv, e < 1.5); g = .5 + .6 * ramp(t, T0, T0 + .2) - 1.1 * ramp(t, d * .55, d * .9); b.tick(t, max(0, g)); sm.tick(t, .8 * ramp(t, d * .6, d * .8))
        k = ramp(t, d * .84, d * .93); prone(a, t, .02, heading=-pi / 2 - .55 * k, neck=-1.05); a.neck.rotation_euler.z = -.9 * ramp(t, T0, T0 + .3) * (1 - ramp(t, d * .4, d * .5)) - .5 * k; a.mood("shock" if t < d * .45 else "neutral" if k < .3 else "happy"); n.pose("stand"); n.look(0, .2); n.idle(t); n.mood("shock" if k < .3 else "happy"); [n.arm(i, .2, 2.3 * k + .2, .1, -.2 * k) for i in (0, 1)]; bpy.context.view_layer.update(); M = w.o.matrix_world; a.reach(1, M @ Vector((-2.3, .2, w.top(-2.3, .2) + .07))); a.reach(0, M @ vl(Vector((-2.1, 1.0, w.top(-2.1, 1) + .07)), Vector((-2.15, 1.15, z + .75)), k)); sc.tick(t, a.neck.matrix_world @ Vector((0, .12, .02)))
        cam.at(lerp((-4.6, 6.0, 3.5), (-5.4, 4.6, 2.9), ease(u)), lerp((-1.9, .8, .9), (-1.75, .55, .8), ease(u)), 34)
    return f


def medal(size=1.0):
    """Victoria Cross: bronze cross on a crimson ribbon."""
    e = empty(None, scale=size); B = mat("#8a5f3a", .35, .75, grain=.3, scale=9); P = []
    for i in range(4):
        a = i * pi / 2; r = lambda x, z: (x * cos(a) + z * sin(a), -x * sin(a) + z * cos(a)); P += [r(-.07, .07), r(-.2, .42), r(.2, .42)]
    slab(P, .07, B, parent=e, bevel=.02); slab([(x * .86, z * .86) for x, z in P], .09, mat("#a8764a", .3, .8), parent=e, bevel=.02); cyl(.13, .12, B, rot=(pi / 2, 0, 0), parent=e); slab([(-.09, -.16), (0, -.21), (.09, -.16), (.09, -.11), (0, -.15), (-.09, -.11)], .12, B, parent=e); box((.56, .07, .09), B, (0, 0, .58), parent=e, bevel=.03); slab([(-.04, .4), (.04, .4), (.07, .56), (-.07, .56)], .05, B, parent=e); box((.48, .03, .8), mat("#8e1f33", .85, bump=.3, scale=30), (0, 0, 1.02), parent=e, bevel=.005); return e


def s10():
    sky("golden", side=-55, angle=16); ground(mat("#7d9048", .95, grain=.6, scale=.5, bump=.5, color2="#647a38"), hills=5, flat=60, size=420); forest(34, (-60, 60, 62, 110), 3, size=(5, 9), z=height); hut(8, 12, 4.2, (15, 38, 0), -.3); hut(8, 12, 4.2, (-19, 44, 0), .3); w = Wellington(loc=(2.0, 7.2, 2.58), gear=True); w.o.rotation_euler = (-.13, 0, .62); torn(w.wing, (*FIRE, 0), .62, seed=9, burnt=True); torn(w.body, (w.side(.7, .5), .7, .5), .2, (-1, 0, .2), seed=3)
    a = ward(hat=None, loc=(0, -.2, 0)); C = [Fig(**CREW, hat=h, hair=c, stache=s, loc=l, rot=r) for h, c, s, l, r in (("officer", "#3a2618", "#3a2618", (-.72, .55, 0), .2), ("flight", "#3a2618", None, (.72, .5, 0), -.2), (None, "#c9a45a", None, (-1.25, 1.5, 0), .2), ("flight", "#3a2618", "#8a5a2c", (.05, 1.5, 0), 0), (None, "#2a1c14", None, (1.3, 1.45, 0), -.25))]; C[0]._hat = None; [kit(c) for c in C]; m = medal(.78); fp = flagpole(("#5b86b5",) * 3, 6, (-6.5, 20, 0)); cam = Cam(36)
    def f(t, d):
        u = t / d; wave(fp, t); T0 = d * .38
        for i, c in enumerate(C): c.pose("stand"); j = abs(sin(t * 5 + i * 1.1)); c.root.location.z = .12 * j; c.mood("happy"); c.arm(i % 2, .2, 2.25 + .2 * j, .1, -.25); c.arm(1 - i % 2, .5, .2, .6); c.look(-.3 * c.root.location.x, .05); c.idle(t, i); c.talk(t + i)
        a.pose("hipshands" if t < T0 else "stand"); a.mood("happy" if t < T0 else "shock"); a.look(.08 * sin(t * 2), -.38 * ramp(t, T0, T0 + .25)); a.idle(t); k = ramp(t, T0 - .1, T0 + .35); e = t - T0 - .2; m.location = (0, -.75, lerp(5.4, 2.42, k) + (.1 * bounce(e, 2, 4) * (e > 0))); m.rotation_euler = (0, 0, .5 * sin(t * 2.2))
        cam.at(lerp((-.9, -5.9, 1.5), (.0, -5.3, 1.75), ease(u)), lerp((0, 1, 1.85), (0, 0, 1.85), ease(u)), 35)
    return f


def s11():
    room((5.8, 5, 4.4), "#7c3f34", "#6a4426"); area((-2.3, -3.1, 3.7), (0, 0, 1.1), 200, "#ffe2ba", 1.6); area((2.8, -3, 2.4), (0, 0, 1.2), 60, "#ffd0a0", 2); wallmap((-1.35, 2.42, 2.75), 1.7, 1.2, 5); W = WOOD("#4f2e1a"); box((1.9, .5, 1.5), mat("#d9d0bd", .5, grain=.3, scale=3, coat=.2), (1.25, 2.3, .75)); box((1.1, .1, .95), mat("#15100d", 1), (1.25, 2.03, .5)); box((2.15, .62, .12), mat("#e6dfce", .4, coat=.3), (1.25, 2.25, 1.55)); b = Blaze((1.25, 1.95, .18), (0, -.05, .55), .22, 9, 45); cyl(.16, .4, GOLD(), (1.25, 2.15, 1.85), seg=6, bevel=.03); cyl(.11, .02, mat("#fbf7ea", .5), (1.25, 1.98, 1.87), (pi / 2, 0, 0)); [cyl(.03, .3, GOLD(), (x, 2.15, 1.76)) for x in (.55, 1.95)]; [cyl(.02, .2, mat("#f6f0dc", .6), (x, 2.15, 2.0)) for x in (.55, 1.95)]
    fr = empty(None, (1.25, 2.44, 3.0)); box((1.3, .06, .95), GOLD(), parent=fr); box((1.12, .08, .78), mat("#5f7f9a", .7, grain=.6, scale=3, color2="#c9b08a"), parent=fr); box((.16, .1, .4), mat("#3a2a1c"), (.1, 0, -.1), parent=fr); tb = table(1.1, .6, .72, (-1.95, 1.55, 0)); lathe([(.12, 0), (.03, .03), (.03, .35), (.2, .36), (.13, .6)], mat("#3f7a52", .3, emit=.8), (-1.95, 1.55, .76)); lamp((-1.95, 1.3, 1.25), 14, "#ffd08a", .1); cyl(1.7, .02, mat("#8a2f2a", .95, grain=.5, scale=6, color2="#c9a25a"), (0, .3, .012), seg=50)
    RB = "#54698c"; a = Fig(coat=RB, pants=RB, hair="#4a2c18", tie="#1a1c22", buttons=True, belt=RB, loc=(-.66, .2, 0), rot=.5); [slab([(-.075, .03), (0, -.03), (.075, .03), (.075, .055), (0, -.005), (-.075, .055)], .012, mat("#dfe6ee"), (x * .012, -.066, -.09 - .036 * i), (0, 0, x * .25), a.sh[0 if x < 0 else 1]) for i in range(3) for x in (-1, 1)]; cap = loft([[(x * w_, y_, z_) for x, z_ in ((-1, 0), (-.75, .12), (0, .2 + k_), (.75, .12), (1, 0))] for y_, w_, k_ in ((-.235, .05, -.06), (-.17, .15, .02), (0, .2, .03), (.17, .16, .0), (.25, .05, -.08))], mat(RB, .8, grain=.2, scale=14), (.035, 0, .175), (-.06, .22, 0), a.head, smooth=False); ball(.02, GOLD(), (-.05, -.2, .24), parent=a.head, seg=10); md = medal(.13); md.parent = a.spine; md.location = (.1, -.2, .27)
    c = Fig(coat="#23232b", pants="#3a3a44", hair="#cfc8bc", bald=True, fat=1.28, tie=None, loc=(.68, .2, 0), rot=-.5); lathe([(.2, .1), (.214, .2), (.208, .36), (.196, .44)], mat("#2c2c35", .8), parent=c.spine, scale=(1.28, 1.04, 1)); slab([(-.11, .045), (0, .012), (.11, .045), (.11, -.045), (0, -.012), (-.11, -.045)], .03, mat("#28406e", .7), (0, -.175, .545), parent=c.spine); slab([(-.1, .53), (.1, .53), (.05, .33), (-.05, .33)], .02, mat("#f3f1ea"), (0, -.19, 0), (-.12, 0, 0), c.spine); tube([(-.15, -.275, .2), (0, -.305, .17), (.15, -.275, .2)], .01, GOLD(), c.spine)
    HR = mat("#cfc8bc", .7, bump=.5, scale=30); [ball(.1, HR, (.19 * x, .07, .03), parent=c.head, scale=(.45, 1.1, .95)) for x in (-1, 1)]; ball(.17, HR, (0, .12, .0), parent=c.head, scale=(1.15, .7, .8)); cg = empty(c.hand[1], (0, -.07, .02), (pi / 2 - .5, 0, 0)); cyl(.022, .2, mat("#5b371c", .7), parent=cg); cyl(.022, .02, mat("#ff7a2a", 1, emit=5), (0, 0, .105), parent=cg); sw = [ball(.02, mat("#bfe3f2", .1, coat=1), seg=10) for _ in range(5)]; cam = Cam(42)
    def f(t, d):
        u = t / d; b.tick(t, 1); k = ramp(t, d * .6, d * .74); a.pose("stand"); a.mood("scared" if k < .5 else "shock" if k < .9 else "happy"); a.look(.3, .1 - .05 * k); a.idle(t); a.spine.rotation_euler.z = .012 * shake(t) * (1 - k); [a.arm(i, .02, .1, .05) for i in (0, 1)]; a.mouth.scale.z = 1 + (1.2 * abs(sin(t * 13)) if d * .15 < t < d * .5 else 0)
        c.pose("stand"); c.mood("neutral" if k < .3 else "happy"); c.idle(t, 2); c.look(-.35, .05 + .3 * sin(pi * ramp(t, d * .64, d * .86))); c.arm(1, .5, .25, .75); c.arm(0, .15 + .75 * k, .18, .3 + 1.15 * k, .1 + .75 * k); c.spine.rotation_euler.x = .3 * sin(pi * ramp(t, d * .64, d * .9)); c.talk(t) if t > d * .58 else None
        bpy.context.view_layer.update()
        for i, o in enumerate(sw): x = (t * .9 + i / 5) % 1; o.location = a.head.matrix_world @ Vector((.25 * (-1) ** i * (1 + .5 * x), -.12, .22 + .18 * sin(pi * x) - .25 * x)); o.hide_render = k > .6
        cam.at(lerp((.4, -4.9, 1.6), (.02, -4.1, 1.52), ease(u)), (0, .2, 1.3), 42)
    return f


SHOTS = [
    ("In 1941, this man climbed out onto the wing of a flying bomber.", s1, {"full": True, "big": "1941", "sfx": [("engine", 0, .7), ("wind", 0, .9), ("fire", 0, .5), ("hit", 0, .8)], "hold": .1}),
    ("James Ward was twenty-two, a school teacher from New Zealand.", s2, {"sfx": [("bell", 0, .3), ("click", .9, .4)]}),
    ("Thirteen thousand feet over Holland, a German fighter set his plane on fire.", s3, {"full": True, "big": "13,000 FEET", "sfx": [("engine", 0, .8), ("shot", 1.0, .6), ("shot", 1.2, .6), ("shot", 1.4, .6), ("shot", 1.6, .6), ("shot", 1.8, .6), ("boom", 2.6, .9)]}),
    ("The crew tried extinguishers. They even tried their coffee. Nothing worked.", s4, {"full": True, "sfx": [("wind", 0, .5), ("fire", 0, .7), ("splash", .4, .35), ("whoosh", 1.6, .6), ("splash", 2.0, .4), ("hit", 3.3, .6)]}),
    ("So Ward climbed out through the roof. His friends had to talk him into a parachute.", s5, {"full": True, "sfx": [("engine", 0, .5), ("wind", 0, .9), ("pop", 2.0, .5)]}),
    ("The plane was covered in cloth. So he punched holes in it, and climbed down them like a ladder.", s6, {"full": True, "sfx": [("engine", 0, .5), ("wind", 0, .8), ("crack", 1.9, .7), ("crack", 2.8, .7), ("crack", 3.6, .7)]}),
    ("The propeller wind nearly blew him off the wing.", s7, {"full": True, "sfx": [("engine", 0, .6), ("wind", 0, 1.0), ("whoosh", .15, .7)]}),
    ("But he stuffed a canvas cover into the flames. Until then, it was the crew's cushion.", s8, {"full": True, "sfx": [("fire", 0, .8), ("wind", 0, .5), ("hit", 1.1, .6)]}),
    ("The wind ripped it away. But now there was no cloth left to burn. The fire went out.", s9, {"full": True, "sfx": [("whoosh", .4, .8), ("wind", 0, .8), ("engine", 0, .5)]}),
    ("They made it home, and Ward got the Victoria Cross.", s10, {"full": True, "sfx": [("crowd", 0, .8), ("ding", 1.5, .7)]}),
    ("The story goes, he was too nervous to speak to Churchill. Churchill said he felt the same.", s11, {"sfx": [("fire", 0, .2), ("pop", 3.3, .4)], "hold": .4}),
]
