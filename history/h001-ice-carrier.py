from studio import *


def carrier(L=60, planes=True):
    """The planned ship: flat deck of ice, 40 foot walls, bow towards -y."""
    e = empty(); W = L * .13; H = L * .075; I = ICE()
    st = [(-L * .5, W * .35, H, -1), (-L * .46, W * .75, H, -2), (-L * .36, W, H, -2), (L * .46, W, H, -2), (L * .5, W * .85, H, -1)]
    loft([[(-w * .97, y, h), (-w, y, h * .8), (-w * .93, y, 0), (-w * .8, y, k), (w * .8, y, k), (w * .93, y, 0), (w, y, h * .8), (w * .97, y, h)] for y, w, h, k in st], I, parent=e, smooth=False)
    box((W * 1.86, L * .93, .12), mat("#d9ecf4", .6, grain=.4, scale=.4, color2="#b9d6e4"), (0, L * .01, H + .04), parent=e)
    for i in range(13): box((.28, 2.1, .04), mat("#f0b429", .6), (0, -L * .42 + i * L * .07, H + .12), parent=e, bevel=0)
    for x in (-1, 1): box((.14, L * .9, .04), mat("#f7f7f2", .6), (x * W * .82, 0, H + .12), parent=e, bevel=0)
    q = random.Random(2)
    for x in (-1, 1):
        for i in range(26): h = q.uniform(.5, 1.7); cyl(.02, h, I, (x * W * .985, -L * .35 + i * L * .032 + q.uniform(-.4, .4), H * .82 - h / 2), parent=e, r2=.17, seg=7, bevel=0)
        for i in range(8): box((.2, 1.5, .9), mat("#22333d", .6), (x * W * .985, -L * .3 + i * L * .09, H * .55), parent=e, bevel=.05)
    t = empty(e, (W * .7, L * .1, H + .1)); box((1.7, 5, 2.2), STEEL("#8f9ba3"), (0, 0, 1.1), parent=t); box((1.5, 2.6, 1.4), STEEL("#8f9ba3"), (0, -.5, 2.8), parent=t); box((1.6, 2.7, .4), GLASS(), (0, -.52, 2.95), parent=t); cyl(.06, 3.6, IRON(), (0, .4, 5), parent=t)
    if planes:
        p = plane(star="raf", engines=2, scale=.2, loc=(0, -L * .32, H + .55), color="#5b6a4a"); p.parent = e
        for i in range(7): copy(p, ((-1) ** i * W * .42, -L * .2 + i * L * .085, H + .55), (0, 0, .25 * (-1) ** i), parent=e)
    return e


def s1():
    sky("golden", side=-115, angle=17, power=4.6); sea = Sea(wave=.35, scale=2.2, color="#2a6a86"); c = carrier(); sh = ship(12, loc=(-17, -20, 0), rot=.2); cam = Cam(30)
    sp = [Puffs((x, -31, .2), "splash", 0, 99, 9, .9, 1.0, .8, seed=k, up=3.2) for k, x in enumerate((-1.5, 1.5))]
    def f(t, d):
        u = t / d; sea.tick(t); c.location = (0, 3 - 2.2 * t, .1 * sin(t)); sea.float(sh, t, amp=.7); cam.at(lerp((-9.5, -47, 7.6), (-21, -40, 15), ease(u)), lerp((.6, -17, 4.4), (0, -5, 2), ease(u)), 30)
        for p in sp: p.loc = Vector((p.loc.x, c.location.y - 31, .2)); p.tick(t)
    return f


def s2():
    sky("storm"); sea = Sea(wave=.5, scale=1.5, color="#27485a", deep="#0d1f2c"); C = mat("#4a5358", .5, .4, grain=.6, scale=2); u_ = empty(None, (0, 0, 0), (0, 0, .5))
    body([(-9, .1, .1, 0), (-8, .8, .7, 0), (-3, 1.35, 1.2, 0), (5, 1.3, 1.1, 0), (9, .15, .3, 0)], C, u_); box((1.5, 13, .2), C, (0, -.5, 1.15), parent=u_); lathe([(0, 1.5), (.85, 1.5), (.95, 1.35), (.95, 0)], C, (0, 0, 1.2), parent=u_, scale=(.85, 1.9, 1), smooth=False); cyl(.05, 1.9, IRON(), (0, -.3, 3.5), parent=u_); cyl(.04, 1.5, IRON(), (.25, .5, 3.3), parent=u_); tube([(0, -7.5, 1.2), (0, -.5, 3.4), (0, 7, 1)], .02, IRON(), u_)
    a = Fig(coat="#3b444c", hat="officer", hatc="#e9e7df", beard="#5b4630", loc=(0, -.5, 2.35), parent=u_, scale=1.05); a.arm(0, 1.35, .1, 1.2, .25); a.arm(1, 1.35, .1, 1.2, .25)
    for x in (-1, 1): cyl(.055, .22, IRON(), (x * .07, -.33, .06), (pi / 2, 0, 0), a.head)
    v = ship(20, loc=(13, 40, 0), rot=1.2, guns=0, color="#6d5b50"); fi = Puffs((13, 40, 2.6), "fire", 0, 99, 9, 1.5, 1.2, 1.3); sm = Puffs((13, 40, 4.5), "smoke", 0, 99, 5, 2.4, 4.5, .8, wind=(-1.1, 0, .5)); r = Rain(70, "rain", (16, 16, 11), (0, -3, 0)); lamp((13, 37, 5), 3000, "#ff8a3a", 1); cam = Cam(38)
    def f(t, d):
        u = t / d; sea.tick(t); u_.location = (0, 0, -1.7 + 1.9 * ramp(t, -.4, 1.3) + .1 * sin(t * 1.4)); u_.rotation_euler.x = -.05 + .04 * sin(t); fi.tick(t + 2); sm.tick(t + 5); r.tick(t); v.rotation_euler.y = .18; v.location.z = -.6 - .3 * u; a.look(-.55 + .25 * u)
        cam.at(lerp((-5.0, -8.2, 2.7), (-3.2, -6.0, 3.6), ease(u)), lerp((.7, 0, 2.9), (.9, 0, 3.55), ease(u)), 36)
    return f


def study():
    room((6.4, 5, 4.4), "#8a9a80", "#7a5433"); area((-2.4, -3.2, 3.6), (0, 0, 1), 190, "#ffe2ba", 2); area((3, -4, 2.2), (0, 1, 1), 60, "#bcd4ff", 3)
    b = empty(None, (0, 2.38, 1.75)); box((3.5, .08, 1.9), mat("#25382f", .95, grain=.5, scale=2, color2="#34493f"), parent=b); box((3.7, .1, .1), WOOD(), (0, -.02, -.98), parent=b); box((3.7, .1, .1), WOOD(), (0, -.02, .98), parent=b)
    return b


def s3():
    b = study(); CH = mat("#eef0ea", .9, emit=.5); parts = [tube(p, .018, CH, b, (0, -.06, 0)) for p in ([(-1.4, 0, .1), (-1.25, 0, -.35), (1.2, 0, -.35), (1.4, 0, .1), (-1.4, 0, .1)], [(.5, 0, .1), (.5, 0, .5), (.9, 0, .5), (.9, 0, .1)], [(-1.55, 0, -.45), (-1.1, 0, -.52), (-.6, 0, -.45), (0, 0, -.52), (.6, 0, -.45), (1.1, 0, -.52), (1.55, 0, -.45)])]
    text3d("ICE!", .42, CH, (-.4, -.06, .52), parent=b, depth=.01); p = Fig(coat="#6b5236", pants="#4a4038", beard="#5a4632", hair="#4a3826", glasses=True, tie="#7d2f2a", loc=(-.72, .7, 0), rot=.12); m = Fig(coat="#1f2a44", hat="officer", hatc="#f1f0ea", buttons=True, epaulettes=True, loc=(.75, .35, 0), rot=-.4); cam = Cam(42)
    def f(t, d):
        u = t / d; p.pose("stand"); p.mood("happy"); k = back(ramp(t, .1, .45)); p.arm(0, .5 * k, .35 + 1.75 * k, .1, -.25 - .15 * sin(t * 9)); p.arm(1, .9, .2, .9 + .3 * sin(t * 7), .2); p.look(.25); p.idle(t, 1); p.talk(t); m.pose("stand"); m.mood("neutral" if t < d * .5 else "shock"); m.look(-.45, -.05 - .1 * ramp(t, d * .5, d * .5 + .2)); m.idle(t, 2)
        if t > d * .5: m.arm(1, 1.0 * ramp(t, d * .5, d * .5 + .3), .2, 2.0, .35)
        cam.at(lerp((.5, -4.3, 1.45), (.12, -3.3, 1.55), ease(u)), (0, .8, 1.42), 40)
    return f


def s4():
    study(); table(2.6, 1.3, .85, (0, -.1, 0)); tub = empty(None, (0, -.1, .89)); lathe([(0, .02), (.4, .02), (.46, .3), (.5, .3), (.5, .27), (.43, 0), (0, 0)], STEEL("#a9b2b8"), parent=tub); w = cyl(.43, .02, mat("#a7d3e4", .08, coat=1), (0, 0, .22), parent=tub)
    p = Fig(coat="#6b5236", pants="#4a4038", beard="#5a4632", hair="#4a3826", glasses=True, tie="#7d2f2a", apron="#d9d2c0", loc=(-.3, .85, .16)); sack = empty(None, (.72, .0, 1.95)); rock(.25, mat("#b79a6a", .95, bump=.7, scale=14), parent=sack, scale=(.8, .7, 1.2), rough=.15, detail=3); q = random.Random(4); chips = []
    for i in range(70): chips.append((box((q.uniform(.03, .08), .02, .02), WOOD("#c59a5c"), bevel=0), q.uniform(-.2, .2), q.uniform(-.2, .2), q.uniform(0, 1), q.uniform(0, 6)))
    bl = box((.46, .4, .3), ICE(), (0, -.1, 1.1), bevel=.04); cam = Cam(45, .12)
    def f(t, d):
        u = t / d; c = ramp(t, d * .52, d * .6); p.pose("stand"); p.mood("smug"); p.arm(1, 1.75 - .5 * c, .12, .55, .05); p.arm(0, 1.0, .1, .7 + .2 * sin(t * 8), .1); p.look(.1, .2); p.idle(t); sack.rotation_euler = (0, -2.0 * ramp(t, 0, .35), .2); sack.location.x = .66 + 1.5 * c; sack.location.z = 1.95 + .8 * c
        for o, x, y, ph, r in chips:
            z = (ph + t * 1.5) % 1; o.location = (.3 - z * .22 + x * (1 - z * .3), -.12 + y, 1.9 - z * .78); o.rotation_euler = (r + t * 6, r * 2 + t * 5, r); o.hide_render = c > .3 or t < .15
        bl.hide_render = c < .02; bl.scale = (back(c),) * 3; bl.location.z = 1.05 + .17 * c; bl.rotation_euler.z = .3 + t * .55; tub.scale = (1, 1, 1); cam.at(lerp((.7, -3.2, 2.0), (.25, -2.75, 1.75), ease(u)), (.02, .1, 1.4), 42, focus=2.95)
    return f


def s5():
    room((7, 6, 4.6), "#94816a", "#7a5433"); window((-1.75, 2.93, 2.35)); wallmap((.3, 2.92, 2.3)); lamp((-1.0, -1.2, 2.6), 40, "#ffe2b8", .4); area((-2.6, -3.4, 3.9), (0, 0, 1), 240, "#ffe5c4", 2); box((.7, .6, .62), WOOD(), (-.85, .1, .3)); ic = box((.62, .5, .62), ICE(), (-.85, .1, .93), bevel=.05); hole = Puffs((-.55, -.05, 1.05), "snow", .62, .25, 40, .1, .5, .5, up=1.2)
    m = Fig(coat="#1f2a44", hat="officer", hatc="#f1f0ea", buttons=True, epaulettes=True, loc=(.92, -.5, 0), rot=-1.25); g = empty(m.hand[0], (0, -.04, -.05)); box((.045, .055, .22), IRON(), (0, 0, -.09), parent=g); box((.045, .15, .06), WOOD("#4a2e1a"), (0, .06, .02), parent=g)
    k = Fig(coat="#20242e", hat="officer", hatc="#1c202a", buttons=True, epaulettes=True, hair="#9a9a96", fat=1.12, loc=(.2, 1.35, 0), rot=.1); a2 = Fig(coat="#6a6242", hat="officer", stache="#77756f", belt=True, buttons=True, loc=(1.2, 1.6, 0), rot=-.2); tr = [ball(.028, mat("#ffd45e", 1, emit=14), seg=10) for _ in range(9)]; fl = lamp((.35, -.4, 1.35), 0, "#ffcf80", .1)
    path = [(.3, -.35, 1.15), (-.55, -.05, 1.05), (.1, 1.0, .5), (1.5, 2.6, 1.7), (2.8, 1.0, 2.5)]; cam = Cam(36)
    T = (1.25, 3.95)                      # two shots, the second one nearly hits the admiral
    def pos(s): s = clamp(s, 0, .999) * (len(path) - 1); i = int(s); return lerp(path[i], path[i + 1], s - i)
    def f(t, d):
        n = 1 if t >= T[1] - .3 else 0; b = t - T[n]; m.pose("stand"); m.mood("shock" if t > T[1] + .3 else "angry"); m.arm(0, 1.5 * ramp(t, .1, .6) + (bounce(b, 2, 6) * .5 if b > 0 else 0), .02, .02); m.look(0); m.idle(t); fl.data.energy = 260 if 0 <= b < .1 else 0
        for i, o in enumerate(tr): s = (b - .02) / .75 - i * .025; o.hide_render = not (0 < s < 1); o.location = pos(s)
        for q_, h_ in ((k, .5), (a2, .3)):
            j = clamp((t - T[1] - .33) / .55); q_.pose("stand"); q_.root.location.z = h_ * 4 * j * (1 - j); q_.mood("scared" if t > T[1] + .3 else "shock" if t > T[0] else "neutral"); q_.idle(t, h_ * 9); q_.look(-.5 * (1 - j) if q_ is k else -.7 * (1 - j))
            if t > T[1] + .3: w = ramp(t, T[1] + .3, T[1] + .42); q_.arm(0, .4 * w, 1.9 * w, .2, -.5 * w); q_.arm(1, .4 * w, 1.9 * w, .2, -.5 * w); [q_.leg(i, .5 * (1 if 0 < j < 1 else 0), .9 * (1 if 0 < j < 1 else 0), .2) for i in (0, 1)]
        hole.t0 = T[n]; hole.tick(t); ic.rotation_euler.z = .03 * (bounce(b - .05, 6, 6) if b > .05 else 0); s = shake(t, .02) * math.exp(-4 * b) if b > 0 else 0; cam.at((-.05 + s, -5.0 + .7 * ease(t / d), 1.65 + s), (.16, .4, 1.2), 36)
    return f


def s6():
    sky("day", clouds=.5); sea = Sea(wave=.25, scale=2.6, color="#256c8c"); c = carrier(); n = ship(15, loc=(-15.5, -6, 0), color="#7d8890"); n2 = ship(9, loc=(-13.5, -23, 0), color="#9a6a4a", guns=0); cam = Cam(32); pl = [plane(star="raf", engines=2, scale=.22, loc=(0, 0, 0)) for _ in range(3)]
    def f(t, d):
        u = t / d; sea.tick(t); [sea.float(x, t, amp=.6) for x in (n, n2)]; cam.orbit(-1.0 + .55 * ease(u), 62 - 6 * u, 25 + 7 * u, (-2, -2, 0), 30)
        for i, p in enumerate(pl): p.location = (-6 + i * 5, -52 + 24 * t + i * 3, 11 + i); p.rotation_euler = (0, 0, pi); spin(p, t)
    return f


def lake(summer=False):
    sky("day" if summer else "winter", side=-40); ground(GRASS() if summer else SNOW(), hills=0, size=300); q = random.Random(5)
    for i in range(9): x = -72 + i * 18; h = q.uniform(20, 36); rock(1, STONE("#77808a"), (x, 95 + q.uniform(-8, 10), -2), scale=(q.uniform(14, 20), 14, h), seed=i, rough=.6, detail=3); rock(1, SNOW(), (x, 94 + q.uniform(-6, 6), h * .48), scale=(9, 8, h * .55), seed=i, rough=.6, detail=3)
    protos = [pine(6.5, not summer, (0, 0, -90), s) for s in range(3)]
    for i in range(46): x = q.uniform(-34, 34); copy(protos[i % 3], (x, q.uniform(24, 40), 0), (0, 0, q.uniform(0, 6)), q.uniform(.75, 1.35))
    for i, x in enumerate((-10.5, -13, 11, 13.5, -9.5, 10)): copy(protos[i % 3], (x, (5, 11, 4, 12, 16, 17)[i], 0), None, 1.1)


def block(roof=True):
    e = empty(None, (0, 8, 0)); box((6, 9, 2.2), ICE(), (0, 0, .75), parent=e, bevel=.12)
    if roof:
        slab([(-3.4, 0), (3.4, 0), (0, 1.7)], 9.4, mat("#80583a", .8, grain=.25, scale=.8), (0, 0, 2.9), parent=e); [box((.06, 9.5, .06), WOOD("#5c3e27"), (x * .55, 0, 2.93 + 1.7 * (1 - abs(x) * .55 / 3.4)), parent=e) for x in range(-5, 6)]
        for x in (-1, 1):
            for y in (-4.2, 0, 4.2): box((.22, .22, 1.2), WOOD(), (x * 2.7, y, 2.4), parent=e)
    return e


def s7():
    lake(); cyl(11, .06, mat("#a9cfe0", .1, coat=1, grain=.5, scale=.5, color2="#dff0f6"), (0, 9, .02), seg=60); block(); mo = empty(None, (-2.0, 2.7, .05)); box((.9, .7, .6), mat("#b5392c", .4, .3), (0, 0, .35), parent=mo, bevel=.08); w = empty(mo, (0, -.42, .4)); cyl(.26, .08, IRON(), rot=(pi / 2, 0, 0), parent=w); box((.44, .1, .07), GOLD(), parent=w); tube([(.4, 0, .5), (1.0, .3, 1.0), (1.4, .9, 1.4)], .06, STEEL("#c98a4a"), mo); st = Puffs((-2.2, 2.7, .75), "steam", 0, 99, 5, .3, 1.3, .15)
    A = [Fig(coat=c, pants="#3b3a3a", hat=h, hatc=hc, scarf=s, loc=l, rot=r) for c, h, hc, s, l, r in (("#8a4a34", "beanie", "#c23b2a", "#e0c070", (1.7, 2.6, 0), pi), ("#4a6a54", "fur", None, "#b5392c", (.55, 2.8, 0), pi - .3))]; ham = []
    for a in A: h = empty(a.hand[0], (0, -.03, 0)); capsule(.018, (0, .1, 0), (0, -.32, 0), WOOD(), h); box((.09, .09, .2), IRON(), (0, -.34, 0), parent=h); ham.append(h)
    sn = Rain(110, "snow", (15, 15, 8), (0, 1, 0)); cam = Cam(34)
    def f(t, d):
        u = t / d; w.rotation_euler.y = t * 16; mo.location.z = .05 + .012 * sin(t * 70); st.tick(t + 2); sn.tick(t)
        for i, a in enumerate(A): a.pose("stand"); k = abs(sin(t * 5.5 + i * 1.3)); a.arm(0, 1.0 + 1.3 * k, .1, .5); a.arm(1, 1.2, .1, .4); a.look(0, -.05); a.idle(t, i)
        cam.at(lerp((-5.2, -6.5, 5.2), (-2.6, -4.6, 2.0), ease(u)), lerp((0, 8, 1.6), (-.2, 5, 1.3), ease(u)), 32)
    return f


def s8():
    lake(); cyl(11, .06, mat("#a9cfe0", .1, coat=1, grain=.5, scale=.5, color2="#dff0f6"), (0, 13, .02), seg=60); b = block(); b.location.y = 12; a = Fig(coat="#8a4a34", pants="#3b3a3a", hat="beanie", hatc="#c23b2a", scarf="#e0c070", loc=(-.55, 0, 0), rot=.35); c = Fig(coat="#4a6a54", pants="#3b3a3a", hat="fur", scarf="#b5392c", stache="#5a3a22", loc=(.55, 0, 0), rot=-.35); sn = Rain(120, "snow", (9, 12, 7), (0, 0, 0)); cam = Cam(45)
    def f(t, d):
        u = t / d; sn.tick(t); k = back(ramp(t, d * .38, d * .38 + .3)) * (1 - ramp(t, d * .85, d))
        for i, p in enumerate((a, c)): p.pose("stand"); p.look((.75, -.75)[i] * ramp(t, .15 + .2 * i, .5 + .2 * i), 0, (.12, -.12)[i] * k); p.idle(t, i); p.mood("neutral" if k < .2 else "sad"); [p.arm(s, .5 * k, .12 + .45 * k, .2 + 1.0 * k, -.75 * k) for s in (0, 1)]; p.spine.location.z = .035 * k
        cam.at(lerp((0, -4.4, 1.5), (0, -3.5, 1.45), ease(u)), (0, 0, 1.18), 44)
    return f


def s9():
    sky("day", clouds=.75, cloud_scale=1.7); sea = Sea(wave=.2, scale=3, color="#1f6288"); p = plane(star="us", engines=4, color="#7b8791", loc=(0, 0, 14)); sb = ship(16, loc=(9, 26, 0), rot=.6, guns=0); cam = Cam(32); cl = [rock(q, mat("#f7f9fb", 1), (x, y, z), scale=(1.8, 1.2, .5), seed=i, rough=.7, detail=4) for i, (q, x, y, z) in enumerate(((3, 16, 20, 6), (4, 24, 44, 9), (2.5, 9, 12, 4)))]
    def f(t, d):
        u = t / d; sea.tick(t); spin(p, t); p.rotation_euler = (-.03, .1 * sin(t * 1.1), .12); p.location = (.4 * sin(t * .8), 0, 14 + .25 * sin(t * 1.3)); [setattr(c.location, "y", c.location.y) or setattr(c, "delta_location", (0, t * 7, 0)) for c in cl]; sb.location.y = 26 + 3 * t; cam.at(lerp((-14, -23, 21), (-20, -14, 17), ease(u)), (.3, 0, 13.4), 30)
    return f


def s10():
    lake(True); cyl(11, .06, mat("#3f87a5", .06, coat=1, grain=.5, scale=.7, color2="#2b6d8e"), (0, 9, .02), seg=60); b = box((5, 7, 2.4), ICE(), (0, 8.5, .8), bevel=.3); a = Fig(coat="#c9a44a", pants="#4a5a78", hat="straw", stache="#6b3f20", loc=(-.75, .2, .28), rot=.35); a.pose("sit"); ch = box((.62, .55, .3), WOOD(), (-.72, .32, .27)); ice_ = empty(a.hand[0], (0, -.06, .0)); cyl(.012, .16, WOOD("#d8b070"), (0, 0, 0), (pi / 2, 0, 0), ice_); lo = capsule(.045, (0, -.1, 0), (0, -.24, 0), mat("#5fc3e4", .3, coat=1), ice_); s = bpy.data.objects["sun"]; cam = Cam(36); dr = Rain(24, "rain", (4.6, .3, 1.8), (0, 5, 0), make=lambda i: ball(.035, mat("#bfe3f2", .1), seg=8), speed=3)
    def f(t, d):
        u = t / d; k = ramp(u, .05, .8); b.scale = (1 - .55 * k, 1 - .55 * k, 1 - .72 * k); b.location.z = .8 - .55 * k; s.rotation_euler.z = -1.2 + (u * 3 % 1) * 2.2; dr.tick(t); a.pose("sit"); a.hip.location.z = .42; a.arm(0, .9 + .55 * (sin(t * 2.2) > .3), .1, 1.45, .3); a.arm(1, .7, .1, .7); a.look(.3 - .5 * ramp(u, .55, .7), 0); a.mood("happy"); a.idle(t); cam.at(lerp((.5, -4.6, 2.0), (.15, -4.0, 1.6), ease(u)), (-.05, 3, 1.15), 36)
    return f


SHOTS = [
    ("In 1942, Britain had an insane plan. An aircraft carrier made of ice.", s1, {"big": "1942", "sfx": [("sea", 0, .7), ("horn", .3, .5), ("hit", 0, .8)], "hold": .1}),
    ("German submarines were sinking ship after ship, far out where no plane could reach.", s2, {"sfx": [("sea", 0, .8), ("splash", .2, .6), ("boom", 1.6, .7), ("rain", 0, .4)]}),
    ("So an inventor named Geoffrey Pyke said: build an airfield that can't sink.", s3, {"sfx": [("pop", .1, .4)]}),
    ("The recipe? Ice, mixed with fourteen percent wood pulp. They called it pykrete.", s4, {"sfx": [("whoosh", 0, .5), ("ding", 2.4, .5)]}),
    ("It was so tough that bullets bounced off. The story goes, one shot nearly hit an admiral.", s5, {"sfx": [("shot", 1.25, .9), ("ricochet", 1.37, .9), ("shot", 3.95, .9), ("ricochet", 4.07, .9), ("pop", 4.3, .5)]}),
    ("The real ship would be two thousand feet long, with walls forty feet thick.", s6, {"big": "2,000 FEET", "big_at": .9, "sfx": [("sea", 0, .5), ("engine", .2, .4)]}),
    ("On a lake in Canada, they secretly built a model. One thousand tons, kept frozen by a tiny motor.", s7, {"sfx": [("wind", 0, .5), ("engine", 0, .25), ("click", .3, .6), ("click", .85, .6), ("click", 1.4, .6)]}),
    ("The workers were never told what they were building.", s8, {"sfx": [("wind", 0, .5), ("pop", 1.1, .4)]}),
    ("But the costs exploded, and long range planes solved the problem instead.", s9, {"sfx": [("engine", 0, .6), ("wind", 0, .4)]}),
    ("The ice ship was cancelled. But the model? It survived the whole summer before it melted.", s10, {"sfx": [("splash", .3, .25)], "hold": .5}),
]
