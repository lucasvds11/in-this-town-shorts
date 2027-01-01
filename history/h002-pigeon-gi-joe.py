from studio import *

TOMMY = dict(coat="#7d6f47", hat="tommy", belt=True, buttons=True)


def village(x0=0, y0=0, lit=False):
    """Italian hill village with a square in the middle."""
    e = empty(None, (x0, y0, 0)); q = random.Random(11)
    for i, (x, y, w, d, h, r) in enumerate(((-5.2, 3.5, 4, 4, 4.4, .25), (5.2, 4, 4.2, 4, 4.0, -.25), (-3.2, 9.5, 4, 4, 4.6, .1), (3.4, 10, 4, 4, 4.9, -.1), (-9, 8, 4, 4, 3.4, .4), (9, 9, 4.5, 4, 3.6, -.4), (0, 16, 5, 4, 4.2, 0))): house(w, d, h, ("#e3c79a", "#d9b184", "#ecd9b4", "#e0b99a")[i % 4], "#b0573a", (x, y, 0), r, 2, i % 2 == 0, lit).parent = e
    t = empty(e, (.6, 13, 0)); box((2.2, 2.2, 8.5), mat("#e6d3ac", .9, grain=.3, bump=.3), (0, 0, 4.25), parent=t); slab([(-1.35, 0), (1.35, 0), (0, 1.5)], 2.7, mat("#b0573a", .85, grain=.6, scale=5), (0, 0, 8.5), parent=t); box((.8, .1, 1.3), mat("#3a2a1c"), (0, -1.1, 7.2), parent=t); ball(.35, GOLD(), (0, -1.0, 7.0), parent=t)
    return e


def hills(seed=3, trees=34, area=(-60, 60, 30, 120)): ground(mat("#8f9a4a", .95, grain=.6, scale=.12, bump=.5, color2="#74843c"), hills=14, flat=24, seed=seed, size=420); forest(trees, area, seed, size=(4, 7.5), z=height)


def s1():
    sky("golden", side=-70, angle=20); hills(); b = Bird("pigeon", (0, 0, 9), message=True, scale=3.4); cam = Cam(32, 0); village(3, 26)
    pl = [plane(star="us", engines=2, color="#6b7358", scale=.8, loc=(x, y, z)) for x, y, z in ((6.5, 24, 14.5), (-4, 30, 17), (13, 32, 17.5))]
    def f(t, d):
        u = t / d; b.flap(t, 4.2); b.o.rotation_euler = (.03 * sin(t * 3), .1 * sin(t * 2.1), .25); b.head.rotation_euler = (0, 0, -.2 * sin(t * 2)); [spin(p, t) for p in pl]
        for i, p in enumerate(pl): p.location.y = (24, 30, 32)[i] - 5.0 * t; p.rotation_euler = (0, .04 * sin(t + i), 0)
        cam.at(lerp((-2.0, -4.4, 9.1), (1.5, -3.2, 9.6), ease(u)), lerp((.3, 0, 9.25), (.1, 0, 9.15), ease(u)), 30)
    return f


def s2():
    sky("day"); hills(); village(0, 12); GR = dict(coat="#5d646b", hat="helmet", belt=True); G = [Fig(**GR, loc=(x, y, 0), rot=r_, scale=1.15) for x, y, r_ in ((-.9, 11.5, .3), (.5, 12.6, -.2), (1.7, 11.2, -.5))]; gt = truck("#5d646b", (-2.6, 16, 0), .7, "#747a80"); off = Fig(**{**TOMMY, "hat": "officer"}, stache="#7a4a24", loc=(-.75, -.6, 0), rot=pi - .35); rd = Fig(**TOMMY, loc=(.65, -.5, 0), rot=pi + .4); ph = empty(rd.hand[0], (0, -.02, 0)); capsule(.03, (0, 0, -.1), (0, 0, .1), IRON(), ph); crate(.55, (.75, .15, 0), .2, color="#6a6f4a"); tube([(.75, .15, .55), (.75, .15, 2.4)], .012, IRON()); cam = Cam(36)
    for i in range(5): rock(.5, mat("#b39b6a", .95, bump=.6, scale=9), (-1.7 + i * .85, .95, .18), scale=(.95, .55, .5), seed=i, rough=.15, detail=3)
    def f(t, d):
        u = t / d; off.pose("point"); off.arm(0, 1.5, .1, .05); off.idle(t); rd.pose("stand"); rd.arm(0, .9, .3, 2.2, .2); rd.arm(1, .7, .1, 1.0); rd.idle(t, 2); rd.talk(t); [(g.pose("stand"), g.idle(t, i), g.look(.8 * sin(t * .9 + i))) for i, g in enumerate(G)]; cam.at(lerp((-.6, -4.6, 2.3), (.1, -3.9, 2.0), ease(u)), lerp((0, 4, 1.8), (0, 6, 1.95), ease(u)), 34)
    return f


def s3():
    sky("day"); hills(); village(0, 4); tr = truck("#5b6068", (6.2, 14.5, 0), 2.3, "#6f756f"); M = [Fig(**{**TOMMY, "stache": ("#7a4a24", None, None)[i], "hair": ("#3a2618", "#c9a45a", "#7a3a1c")[i]}, loc=(-1.1 + i * 1.05, i % 2 * .8, 0)) for i in range(3)]; du = Puffs((6.2, 13, .3), "dust", 0, 99, 8, .7, 1.8, 1.0); cam = Cam(34); boards = mat("#a99772", .95, grain=.4, scale=1.4); cyl(8.5, .04, boards, (0, 5, .02), seg=48)
    def f(t, d):
        u = t / d; tr.location = (6.2 + 2.6 * t, 14.5 + 3.4 * t, 0); du.loc = Vector((6.2 + 2.6 * t - 1, 14.5 + 3.4 * t - 2, .3)); du.tick(t + 1)
        for i, m in enumerate(M): m.pose("stand"); m.walk(t + i * .27, 1.0); m.root.location.y = 3.2 + i % 2 * .8 - 1.15 * t; m.mood("happy"); m.look(.4 * sin(t * 1.5 + i)); (m.arm(0, .2, 2.4, .1, -.3 + .35 * sin(t * 9)) if i == 1 else None)
        cam.at(lerp((-2.4, -6.4, 1.5), (-1.2, -6.8, 1.9), ease(u)), (0, 3, 1.75), 34)
    return f


def s4():
    sky("grey", light=.9); hills(5, 60, (-50, 50, -5, 90)); P = [plane(star="us", engines=2, color="#6b7358", loc=(x, y, z)) for x, y, z in ((0, 0, 10), (-13, 13, 12), (13, 14, 11), (-24, 27, 13), (25, 28, 12.5))]; cam = Cam(30)
    def f(t, d):
        u = t / d
        for i, p in enumerate(P): spin(p, t); p.rotation_euler = (.02, .05 * sin(t * 1.3 + i), 0); p.location.z = (10, 12, 11, 13, 12.5)[i] + .2 * sin(t * 1.7 + i * 2)
        cam.at(lerp((-15, -19, 6.4), (-7, -23, 8.2), ease(u)), lerp((-1, 1, 11.2), (0, 1, 11), ease(u)), 27)
    return f


def cellar():
    room((5.4, 5, 3.6), "#a08a6b", "#6b4a2e"); area((-1.8, -2.6, 3.2), (0, 0, 1), 130, "#ffdca8", 1.6); lamp((.2, .3, 2.5), 30, "#ffb868", .15); cyl(.02, .8, IRON(), (.2, .3, 3.0)); cyl(.2, .14, IRON(), (.2, .3, 2.62), r2=.05)


def s5():
    cellar(); table(1.7, .8, .78, (.1, .35, 0)); r = empty(None, (.18, .4, .82), scale=.8); box((.95, .5, .6), mat("#5b6142", .6, .2, grain=.3), (0, 0, .3), parent=r, bevel=.03); [cyl(.075, .05, IRON(), (x, -.26, .4), (pi / 2, 0, 0), r) for x in (-.28, -.05, .18)]; L = ball(.04, mat("#ff3a2a", .3, emit=6), (.36, -.25, .45), parent=r); box((.6, .02, .12), IRON(), (-.05, -.25, .16), parent=r); tube([(.4, .1, .6), (.4, .1, 1.7)], .01, IRON(), r)
    wallmap((-.2, 2.42, 2.35), 1.9, 1.15, 5); a = Fig(**TOMMY, loc=(-.68, .1, 0), rot=-.55); b = Fig(**{**TOMMY, "hat": "officer"}, stache="#7a4a24", loc=(.72, 1.15, .12), rot=.25); ph = empty(a.hand[1], (0, -.02, 0)); capsule(.028, (0, 0, -.1), (0, 0, .1), IRON(), ph); sp = Puffs((.35, .1, 1.35), "smoke", .9, 99, 5, .12, 1.0, .12); cam = Cam(40)
    def f(t, d):
        a.pose("stand"); a.mood("scared"); a.arm(1, 1.0, .25, 2.15, .3); a.arm(0, 1.25, .1, .5 + .25 * abs(sin(t * 13))); a.idle(t); a.talk(t); b.pose("armsup" if t > d * .55 else "hipshands"); b.mood("angry"); b.idle(t, 2);  L.hide_render = (t * 5) % 1 > .5; sp.tick(t); cam.at(lerp((.45, -4.4, 1.75), (.15, -3.7, 1.6), ease(t / d)), (.02, .4, 1.28), 38)
    return f


def s6():
    cellar(); table(1.4, .8, .78, (0, -.15, 0)); c = empty(None, (.14, -.1, .82), scale=.82); wallmap((.2, 2.42, 2.35), 1.9, 1.15, 5); W = WOOD("#a87c4a"); box((.86, .6, .05), W, (0, 0, .02), parent=c); box((.86, .6, .05), W, (0, 0, .68), parent=c); [box((.05, .05, .68), W, (x * .4, y * .27, .35), parent=c) for x in (-1, 1) for y in (-1, 1)]; [cyl(.008, .64, STEEL("#c4c8cb"), (-.36 + i * .09, .27, .35), parent=c, seg=8) for i in range(9)]
    door = empty(c, (-.4, -.28, .35)); [cyl(.008, .62, STEEL("#c4c8cb"), (.05 + i * .1, 0, 0), parent=door, seg=8) for i in range(8)]; [box((.8, .03, .03), W, (.4, 0, z), parent=door) for z in (-.31, .31)]
    b = Bird("pigeon", (.14, -.1, .87), message=True, scale=1.35); a = Fig(coat="#6b7046", hat="us", belt=True, buttons=True, loc=(-.52, .55, 0), rot=-.3); text3d("U.S. ARMY", .07, mat("#2a1d12"), (.14, -.36, .835), depth=.003); cam = Cam(45, .1)
    def f(t, d):
        u = t / d; b.sit(t); door.rotation_euler.z = -2.0 * ramp(t, .35, 1.0); b.o.location.y = -.1 - .22 * ramp(t, 1.1, 1.6); b.o.location.z = .88 + .05 * abs(sin(t * 9)) * (1 if 1.1 < t < 1.6 else 0); a.pose("stand"); a.mood("happy"); a.look(0, .15); a.arm(0, .2, .15, .3); a.arm(1, 1.2, .3, .35, -.1); a.look(-.45, .15); a.idle(t); cam.at(lerp((.5, -3.6, 1.7), (.1, -2.5, 1.45), ease(u)), lerp((-.05, .1, 1.3), (-.02, 0, 1.22), ease(u)), 42)
    return f


def s7():
    sky("day", clouds=.7); hills(8); b = Bird("pigeon", (0, 0, 7), message=True, scale=2.2); q = random.Random(4); cam = Cam(24); H = [house(4, 4, 3, "#e3c79a", "#b0573a", (0, 0, 0)), tree(5), pine(6)]; S = []
    for i in range(46): x = q.choice((-1, 1)) * q.uniform(3, 32); S.append((copy(H[(0, 1, 1, 2, 1)[i % 5]], (x, 0, 0), (0, 0, q.uniform(0, 6)), q.uniform(.8, 1.2)), q.uniform(0, 110)))
    [show(o, False) for o in H]; river = box((3, 300, .06), mat("#3f87a5", .08, coat=1), (-1.5, 60, .02), bevel=0); [show(o, True) for o, _ in S]; C = [rock(1.6, mat("#f7f9fb", 1), (x, 0, z), scale=(1.9, 1.3, .6), seed=i, rough=.7, detail=4) for i, (x, z) in enumerate(((-7, 10.5), (8, 9.5), (-11, 13), (12, 12)))]
    def f(t, d):
        u = t / d; b.flap(t, 5.5); b.o.rotation_euler = (-.05, .25 * sin(t * 1.7), .06 * sin(t * 1.7)); b.o.location.x = .5 * sin(t * 1.7)
        for o, y in S: o.location.y = (y + 24 * t) % 110 - 14
        for i, c in enumerate(C): c.location.y = (i * 17 + 30 * t) % 66 - 10
        cam.at(lerp((1.5, -2.8, 7.9), (-1.7, -3.1, 8.6), ease(u)), lerp((.1, 3, 6.5), (0, 3.4, 6.2), ease(u)), 24, roll=.06 * sin(t * 1.7))
    return f


def s8():
    sky("golden", side=-60); ground(mat("#9a9c62", .95, grain=.7, scale=.6, bump=.5, color2="#7f8348"), size=300, hills=9, flat=55); box((15, 120, .05), CONCRETE(), (3, 40, .02), bevel=0); P = [plane(star="us", engines=2, color="#6b7358", loc=(x, y, 1.75), rot=(-.14, 0, .15)) for x, y in ((3.4, 9), (5.6, 27), (7.8, 45))]; hut(5, 8, 2.8, (-7, 16, 0), .3)
    b = Bird("pigeon", (0, 0, 3), message=True, scale=2.0); a = Fig(coat="#6b7046", hat="us", belt=True, loc=(-.7, 0, 0), rot=.15); fd = [Puffs((p.location.x, p.location.y + 6, 1.0), "dust", 0, 99, 4, .8, 1.6, 1.2, seed=i, wind=(0, 2.5, 0)) for i, p in enumerate(P)]; cam = Cam(32); crate(.7, (.55, -.2, 0), .2, "PIGEONS"); tail = (.55, -.2, .74)
    def f(t, d):
        u = t / d; k = ramp(t, 0, d * .55); b.o.location = lerp((2.8, -3.2, 3.9), tail, k); b.o.location.z += .5 * sin(k * pi); (b.flap(t, 6) if k < .98 else b.sit(t)); b.o.rotation_euler.z = -.7 + .4 * k; [spin(p, t) for p in P]; [q.tick(t + 2) for q in fd]; a.pose("stand"); a.look(.55 - .1 * k, -.35 + .5 * k); a.mood("shock"); a.arm(0, .6 * k, .2, .8 * k); a.arm(1, 1.4 * k, .1, .5); a.idle(t); cam.at(lerp((-.4, -4.6, 1.5), (.2, -3.9, 1.7), ease(u)), lerp((.4, 2, 1.9), (.1, 1, 1.25), ease(u)), 34)
    return f


def s9():
    sky("day"); hills(); village(0, 6); cyl(8.5, .04, mat("#a99772", .95, grain=.4, scale=1.4), (0, 5, .02), seg=48); M = [Fig(**{**TOMMY, "stache": ("#7a4a24", None, None, "#3a2618", None)[i], "hair": ("#3a2618", "#c9a45a", "#7a3a1c")[i % 3]}, loc=((-1.15, .0, 1.15, -.6, .65)[i], (0, -.3, .1, 1.1, 1.2)[i], 0)) for i in range(5)]; P = [plane(star="us", engines=2, color="#6b7358", scale=.6, loc=(x, 26, z)) for x, z in ((-5, 17), (5, 19))]; R_ = Rain(70, "confetti", (7, 5, 6), (0, 1, 0), make=lambda i: box((.05, .01, .05), mat(("#ffd640", "#e8503a", "#3f8fd6", "#f7f7f2")[i % 4], .7), bevel=0), speed=1.6); cam = Cam(36)
    def f(t, d):
        R_.tick(t); [setattr(o, "rotation_euler", (t * 5 + i, t * 3, i)) for i, (o, *_) in enumerate(R_.p)]
        for i, m in enumerate(M): m.pose("stand"); j = abs(sin(t * 5.2 + i * .9)); m.root.location.z = .22 * j; m.mood("happy"); [m.arm(s, .2, 2.2 + .35 * j, .1, -.2 - .3 * j) for s in (0, 1)]; m.look(.2 * sin(t * 2 + i), -.12); m.talk(t + i)
        for i, p in enumerate(P): spin(p, t); p.location = ((-5, 5)[i] + 7 * t, 26 + 2 * t, (17, 19)[i]); p.rotation_euler = (0, .35, pi / 2 + .2)
        cam.at(lerp((-.7, -5.4, 1.1), (.6, -4.9, 1.5), ease(t / d)), (0, .5, 1.55), 34)
    return f


def s10():
    room((6, 5, 5), "#7a6a5c", "#5e3d22"); area((-2.4, -3, 3.8), (0, 0, 1), 190, "#ffe2ba", 1.5); area((2.6, -2.2, 3), (0, 0, 1.2), 70, "#ffd0a0", 1.5); pl = lathe([(0, 0), (.42, 0), (.42, .1), (.3, .16), (.27, .85), (.36, .95), (.36, 1.02), (0, 1.02)], mat("#d9d0bd", .5, grain=.4, scale=3, coat=.3), (0, 0, 0)); cyl(.31, .06, mat("#8a1f2b", .9, bump=.4, scale=30), (0, 0, 1.05)); b = Bird("pigeon", (0, 0, 1.12), medal=True, scale=1.9)
    g = Fig(coat="#6a6242", hat="officer", stache="#8f8d86", hair="#8f8d86", belt=True, buttons=True, epaulettes=True, tie="#4a3d22", loc=(-.74, .45, 0), rot=.45); h = Fig(coat="#a3262a", pants="#1d2230", hat="top", beard="#b9b7b0", hair="#b9b7b0", buttons=True, belt="#d9a93a", loc=(.76, .5, 0), rot=-.45); [(box((.75, .04, 2.3), mat("#24407a", .85, bump=.3, scale=14), (x, 2.42, 2.9)), box((.75, .05, .1), GOLD(), (x, 2.41, 1.78)), box((.75, .05, .05), GOLD(), (x, 2.41, 1.98)), box((.95, .07, .07), GOLD(), (x, 2.4, 4.06))) for x in (-1.15, 1.15)]; cam = Cam(42, .06); fl = area((0, -3, 2.4), (0, 0, 1.2), 0, "#ffffff", .8)
    def f(t, d):
        b.sit(t); g.pose("salute"); g.idle(t); g.mood("neutral"); g.look(.2, .1); h.pose("stand"); h.idle(t, 2); h.mood("smug"); h.look(-.3, .1); [h.arm(i, 1.3 + .1 * sin(t * 14 + i * pi), .15, .9, .55 + .22 * sin(t * 14)) for i in (0, 1)]; fl.data.energy = 500 if (t % 1.3) < .09 else 0; cam.at(lerp((.3, -5.0, 1.6), (0, -2.9, 1.5), ease(t / d)), lerp((0, 0, 1.42), (0, 0, 1.36), ease(t / d)), 42)
    return f


SHOTS = [
    ("In 1943, one pigeon had just minutes to save a hundred soldiers.", s1, {"big": "1943", "sfx": [("flap", 0, .8, 4), ("engine", 0, .5), ("hit", 0, .8)], "hold": .1}),
    ("British troops in Italy were waiting for an air strike on a village full of Germans.", s2, {"sfx": [("wind", 0, .4), ("click", .3, .5)]}),
    ("But the Germans pulled out early. So the British just walked in.", s3, {"sfx": [("steps", 0, .7, 3.4), ("engine", 0, .35)]}),
    ("Now their own bombers were about to hit them.", s4, {"sfx": [("engine", 0, .9), ("alarm", .4, .3)]}),
    ("They tried the radio. Again and again. Nothing got through.", s5, {"sfx": [("type", .1, .6, 1.4), ("crack", .9, .4), ("hit", 1.9, .5)]}),
    ("Their last hope was an American pigeon called G.I. Joe.", s6, {"say": "Their last hope was an American pigeon called G I Joe.", "sfx": [("click", .4, .7), ("flap", 1.2, .5, .5)]}),
    ("He flew twenty miles in twenty minutes. That's sixty miles an hour.", s7, {"big": "60 MPH", "big_at": 2.3, "sfx": [("wind", 0, .9), ("flap", 0, .8, 4)]}),
    ("He landed just as the bombers were getting ready to take off.", s8, {"sfx": [("engine", 0, .7), ("flap", 0, .7, 1.9)]}),
    ("The attack was called off. At least a hundred men were saved by a bird.", s9, {"sfx": [("crowd", 0, .9), ("ding", .1, .6)]}),
    ("Joe got a medal for bravery at the Tower of London. He lived to be eighteen.", s10, {"sfx": [("click", 0, .9), ("click", 1.3, .9), ("click", 2.6, .9), ("bell", .2, .35)], "hold": .4}),
]
