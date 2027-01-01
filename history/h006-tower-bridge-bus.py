from studio import *

RED, CREAM = "#a8141a", "#e9d8a6"
NAVY = dict(coat="#27304a", pants="#232a3e", boots="#17120f")
GREY = lambda: mat("#8693a0", .45, .25, grain=.25, scale=1.2)            # the bridge was grey until 1977
STN = lambda: mat("#b3a68c", .9, grain=.45, scale=.9, bump=.35, color2="#8d8270")
TAR = lambda: mat("#3b3f48", .42, grain=.5, scale=1.1, color2="#2b2e36")
LIT = lambda: GLOW("#ffc468", 1.5)
LP, LEAF = 20.0, 19.5                                                    # pivot of a bascule from the middle, its length


# ---------------------------------------------------------------- the bus (AEC Regent III RT)
def skin(P, rows, bands, parent, special=None, inset=0.0):
    """Wall around the outline P = [(x, y)], rows = [(z, shrink)], bands = material per row, a band ending in '*' has windows where a piece is longer than .5."""
    bm = bmesh.new(); ms = []; n = len(P); R_ = []
    for z, k in rows: R_.append([bm.verts.new(((x * (1 - k) * (1 - inset)), .1 + (y - .1) * (1 - k * .32) * (1 - inset * .35) + (.06 * max(0, z - 2.5) if y < -3 else 0), z)) for x, y in P])
    for j, b in enumerate(bands):
        glass = b.endswith("*"); b = b.rstrip("*")
        if b not in ms: ms.append(b)
        for i in range(n):
            a, c = P[i], P[(i + 1) % n]; L = math.hypot(a[0] - c[0], a[1] - c[1]); m = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2); s = special(m, j) if special else None
            if s == "open" or (glass and L > .5 and s != "solid"): continue
            f = bm.faces.new((R_[j][i], R_[j][(i + 1) % n], R_[j + 1][(i + 1) % n], R_[j + 1][i])); f.material_index = ms.index(b); f.smooth = L < .2 or rows[j + 1][1] > 0
    me = bpy.data.meshes.new("skin"); bm.to_mesh(me); bm.free(); [me.materials.append(mat(b, .28, coat=.5) if inset == 0 else mat(b, .7)) for b in ms]; return link(bpy.data.objects.new("skin", me), parent)


def outline(w, yf, yb, ys, rf=.28, rb=.28, mid=.05, back=(.55,)):
    half = [(mid, yf), (w - rf, yf)] + [(w - rf + rf * sin(a), yf + rf - rf * cos(a)) for a in [pi / 8 * i for i in (1, 2, 3)]] + [(w, yf + rf)] + [(w, y) for y in ys] + [(w - rb + rb * cos(a), yb - rb + rb * sin(a)) for a in [pi / 8 * i for i in (0, 1, 2, 3, 4)]] + [(x, yb) for x in back]
    return half + [(-x, y) for x, y in half[::-1]]


def wheel(parent, x, y, r=.5, dual=False):
    w = empty(parent, (x, y, r)); k = .3 if dual else .17
    lathe([(.2, -k), (r - .05, -k), (r, -k + .05), (r, k - .05), (r - .05, k), (.2, k)], mat("#1b1a1b", .85, bump=.4, scale=20), rot=(0, pi / 2, 0), parent=w, seg=28); cyl(.27, k * 2 + .03, mat(RED, .4, coat=.3), rot=(0, pi / 2, 0), parent=w); cyl(.1, k * 2 + .12, STEEL("#c4c8cb"), rot=(0, pi / 2, 0), parent=w)
    for i in range(6): a = i * pi / 3; cyl(.025, k * 2 + .07, IRON(), (0, .18 * cos(a), .18 * sin(a)), (0, pi / 2, 0), w, seg=8, bevel=0)
    return w


def people(n=4, mood="neutral", seed=0):
    """Baked passengers who sit, origin on the floor below them."""
    C = [("#6b4a35", "#3a2618", "flatcap", "#4e4438"), ("#43606b", "#7a3a1c", "beanie", "#a8483a"), ("#5d6545", "#2a1c14", "flatcap", "#3c4250"), ("#8a5060", "#c9a45a", "beanie", "#d8c48c"), ("#54545e", "#8a8580", None, None)]; r = []
    for i in range(n):
        c, h, hat, hc = C[(i + seed) % 5]; f = Fig(coat=c, pants="#33323a", hair=h, hat=hat, hatc=hc, scarf=("#c9b46a", "#8f3f3a", "#7f97a8", None, "#a9a294")[(i + seed) % 5], stache="#4a3a2a" if i == 2 else None, scale=.8); f.pose("sit"); f.mood(mood)
        if mood != "neutral": [f.arm(k, .5, (2.3, 1.9)[(i + k) % 2], .2, -.3) for k in (0, 1)]; f.look(.2 * (-1) ** i, -.05)
        else: f.look(.25 * (-1) ** i, .05)
        o = freeze(f.root); o.location.z = -500; r.append(o)
    return r


class RT:
    """London double-decker of 1950, 7.95 m, front towards -y, platform at the left rear (+x). put(y, z, pitch, dist): pitch > 0 = nose down."""

    def __init__(s, x=2.2, crew=True, riders=("neutral",), front=True, light=1.0):
        s.e = empty(None, (x, 0, 0)); s.b = b = empty(s.e); s.x = x; C = mat(RED, .28, coat=.5); K = mat("#17171a", .5, coat=.3); CH = mat("#cfd3d6", .18, .85); IN = CREAM
        lo = outline(1.14, -2.62, 3.97, [-2.24, -1.15, -1.03, .06, .18, 1.27, 1.39, 2.48, 2.56, 3.66], .1, .3, .05, (.2,)); up = outline(1.14, -3.84, 3.97, [-3.46, -2.3, -2.18, -1.02, -.9, .26, .38, 1.54, 1.66, 2.82, 2.94, 3.66], .3, .3, .05, (.42,))
        def sp(m, j):
            if m[1] > 2.5 and m[0] > .05: return "open"
            if m[1] > 2.5: return "solid"
        rl = [(.34, .02), (.55, 0), (1.46, 0), (2.14, 0), (2.3, 0)]; ru = [(2.3, 0), (2.42, 0), (2.95, 0), (3.6, 0), (3.85, .015), (4.05, .05), (4.2, .13), (4.31, .28), (4.37, .55), (4.39, .999)]
        for i, k in ((0, 0.0), (1, .05)):
            skin(lo, rl, [RED, RED, RED + "*", RED] if i == 0 else [IN, "#5c3a26", IN + "*", IN], b, sp, k); skin(up, ru if i == 0 else [(z - .06 if z > 3.7 else z, q) for z, q in ru], [CREAM, RED, RED + "*"] + [RED] * 6 if i == 0 else ["#5c3a26"] * 2 + [IN + "*"] + [IN] * 6, b, None, k)
        s.front = b.children[0]; box((2.16, 5.2, .1), mat("#4a3a30"), (0, -.05, .66), parent=b); box((2.16, 1.45, .1), mat("#6a6058", .8), (0, 3.2, .42), parent=b); box((2.2, 7.6, .07), mat("#8d7a58"), (0, .05, 2.33), parent=b); box((2.1, 6.4, .25), K, (0, .3, .42), parent=b)
        # window frames, rails, platform
        boxes([((.05, 6.2 if z < 2.3 else 7.3, .05), (x_ * 1.15, -.1 if z < 2.3 else 0, z)) for x_ in (-1, 1) for z in (1.46, 2.14, 2.95, 3.6) if not (z < 2.3 and x_ > 0)] + [((.05, 4.9, .05), (1.15, -.1, z)) for z in (1.46, 2.14)], C, b); tube([(1.06, 3.7, .45), (1.06, 3.7, 2.3)], .025, mat("#f2f0ea", .3, coat=.5), b); tube([(1.06, 2.6, 1.2), (1.06, 2.6, 2.3)], .02, mat("#f2f0ea", .3, coat=.5), b); box((.05, .9, 1.7), C, (-.1, 3.5, 1.3), parent=b)
        for i in range(6): box((.72, .24, .05), mat("#6a6058"), (-.58, 3.75 - i * .2, .65 + i * .27), parent=b)
        # seats
        S = mat("#4f6a55", .9, grain=.5, scale=14, color2="#8a4a3a"); s.pos = [(x_ * .6, -1.95 + i * 1.02, .71) for i in range(4) for x_ in (-1, 1)] + [(x_ * .6, -3.0 + i * 1.02, 2.37) for i in range(6) for x_ in (-1, 1)]
        boxes([((.86, .42, .1), (x_, y + .02, z + .24)) for x_, y, z in s.pos] + [((.86, .09, .62), (x_, y + .3, z + .46)) for x_, y, z in s.pos], S, b); s.sit = {m: empty(b) for m in riders}; q = random.Random(5)
        for m in riders:
            P = people(5, m)
            for i, (x_, y, z) in enumerate(s.pos): copy(P[(i * 3 + i // 5) % 5], (x_ + .1 * (-1) ** i, y, z - .03), (0, 0, q.uniform(-.2, .2)), None, s.sit[m])
        # cab, bonnet, radiator
        if front:
            bx = lambda z0, z1, y=-3.74: box((1.02, .06, z1 - z0), C, (-.61, y, (z0 + z1) / 2), parent=b, bevel=.02)
            bx(.95, 1.62); box((1.06, .12, .16), C, (-.61, -3.74, 2.27), parent=b); [box((.06, .07, .72), C, (x_, -3.74, 1.93), parent=b) for x_ in (-1.1, -.1)]; box((.05, 1.1, .7), C, (-1.12, -3.18, 1.28), parent=b); [box((.06, .07, .72), C, (-1.12, y, 1.93), parent=b) for y in (-2.68,)]; box((.05, 1.12, .8), mat("#d8c9a0", .7), (-.06, -3.18, 1.4), parent=b)
            box((.74, 1.12, .8), C, (.33, -3.2, 1.28), parent=b, bevel=.14); rad = [(-.31, 0), (.31, 0), (.33, .9), (.25, 1.02), (0, 1.08), (-.25, 1.02), (-.33, .9)]; slab(rad, .14, CH, (.33, -3.8, .66), parent=b, bevel=.03); slab([(x_ * .84, .06 + z * .86) for x_, z in rad], .15, K, (.33, -3.805, .66), parent=b); boxes([((.022, .03, .84), (.33 - .24 + i * .06, -3.885, 1.15)) for i in range(9)], CH, b); cyl(.085, .03, mat("#2a4f8f", .3, coat=.5), (.33, -3.9, 1.62), (pi / 2, 0, 0), b)
            box((1.0, .12, .7), C, (.62, -2.66, 1.5), parent=b); box((1.5, .08, .34), mat("#2a2b30", .5, .3), (0, -3.66, .62), parent=b); [capsule(.05, (x_ * .42, -3.5, .5), (x_ * .42, -3.9, .46), IRON(), b) for x_ in (-1, 1)]
        for x_ in (-1, 1):
            for y, r0 in ((-3.15, .62), (1.83, .62)): slab([(r0 * cos(a), r0 * sin(a)) for a in [pi * i / 14 for i in range(15)]], .06 if y > 0 or not front else .46, K if y > 0 else C, (x_ * (1.14 if y > 0 else .93), y, .5), (0, 0, pi / 2), b, bevel=.01); slab([(.55 * cos(a), .55 * sin(a)) for a in [pi * i / 14 for i in range(15)]], .09 if y > 0 or not front else .49, mat("#0d0d0f", 1), (x_ * (1.14 if y > 0 else .93), y, .5), (0, 0, pi / 2), b, bevel=0)
            if front: cyl(.15, .14, CH, (x_ * .88, -3.84, 1.02), (pi / 2, 0, 0), b); cyl(.125, .16, GLOW("#fff0c4", 2.6), (x_ * .88, -3.85, 1.02), (pi / 2, 0, 0), b)
        s.w = [wheel(s.e, .98 * x_, y, .5, y > 0) for x_ in (-1, 1) for y in (-3.15, 1.83)]
        # blinds and lettering
        W_ = GLOW("#f6f2e2", 1.2); box((1.72, .05, .44), mat("#0e0e10", .4), (0, -3.86, 2.68), parent=b); box((1.8, .04, .52), CH, (0, -3.845, 2.68), parent=b); text3d("78", .42, W_, (-.56, -3.9, 2.68), parent=b, depth=.004); text3d("DULWICH", .215, W_, (.27, -3.9, 2.68), parent=b, depth=.004)
        for x_ in (-1, 1): text3d("LONDON TRANSPORT", .2, GOLD(), (x_ * 1.146, -.35, 1.2), (pi / 2, 0, x_ * pi / 2), b, .004); box((.02, 3.3, .42), mat("#ecd9a0", .6), (x_ * 1.15, -.3, 2.69), parent=b, bevel=.004); text3d("A NICE HOT CUP OF TEA", .2, mat("#1f4a3a", .6), (x_ * 1.165, -.3, 2.69), (pi / 2, 0, x_ * pi / 2), b, .003)
        box((.5, .04, .3), mat("#0e0e10"), (-.55, 3.99, 1.75), parent=b); text3d("78", .26, W_, (-.55, 4.02, 1.75), (pi / 2, 0, pi), b, .003); [ball(.05, GLOW("#ff2a1a", 2.5), (x_, 4.0, .75), parent=b, seg=12) for x_ in (-.95,)]
        L = GLOW("#ffdf9c", 2.2); [box((.12, .5, .03), L, (x_ * .5, y, z), parent=b, bevel=0) for x_ in (-1, 1) for y in (-1.6, .2, 1.9) for z in (2.27, 4.1)]; [lamp((0, y, z), 30 * light, "#ffca7c", .25, b) for y, z in ((-1.3, 2.05), (1.3, 2.05), (-2.4, 3.95), (0, 3.95), (2.3, 3.95), (.3, 2.1))]; lamp((0, -3.66, 3.9), 26 * light, "#ffe0b0", .25, b); [lamp((0, y, 3.05), 9 * light, "#ffe0b0", .3, b) for y in (-1.6, .6, 2.4)]; lamp((.5, 3.3, 2.1), 14 * light, "#ffca7c", .15, b)
        s.hl = []
        if front:
            l = bpy.data.lights.new("s", "SPOT"); l.energy = 900; l.color = srgb("#ffe6b0")[:3]; l.spot_size = 1.1; l.spot_blend = .7; l.shadow_soft_size = .2; s.hl.append(link(bpy.data.objects.new("s", l), b, (0, -4.1, 1.0), (pi / 2 - .12, 0, pi)))
        if crew:
            a = s.driver = albert(parent=b, loc=(-.6, -2.98, .88), scale=.92); s.wheel = steer(b, (-.6, -3.36, 1.62)); s.cab = lamp((-.55, -3.66, 2.0), 9, "#ffd9a0", .1, b); box((.6, .1, .7), K, (-.6, -2.72, 1.5), parent=b)
            c = s.con = conductor(parent=b, loc=(.66, 3.3, .47), scale=.9)

    def put(s, y, z=0.0, pitch=0.0, dist=None, bump=0.0, roll=0.0, x=None):
        s.e.location = (s.x if x is None else x, y, z); s.e.rotation_euler = (pitch, 0, 0); s.b.location.z = bump; s.b.rotation_euler = (0, roll, 0)
        for w in s.w: w.rotation_euler.x = (-y if dist is None else dist) / .5

    def drive(s, t, mood="neutral", turn=0.0):
        a = s.driver; a.pose("sit"); a.mood(mood); a.idle(t, 1); s.wheel.rotation_euler = (.55, 0, turn); bpy.context.view_layer.update(); [a.reach(i, s.wheel.matrix_world @ Vector((.2 * (-1 if i == 0 else 1), .02, .03))) for i in (0, 1)]

    def hold(s, t, mood="neutral", fly=0.0):
        c = s.con; c.pose("stand"); c.mood(mood); c.idle(t, 2); c.hip.location.z = .62 + .22 * fly; [c.leg(i, -.7 * fly * (1.2 if i else .6), .9 * fly, .1 + .2 * fly) for i in (0, 1)]; bpy.context.view_layer.update(); c.reach(1, s.b.matrix_world @ Vector((1.06, 3.68, 1.5))); c.arm(0, .4 + .6 * fly, .3 + 1.4 * fly, .7)

    def scare(s, name):
        for m, e in s.sit.items(): show(e, m == name)


def cap(f, color="#27304a"):
    """Busman's cap, sits higher than hat='officer' so that the eyes stay free."""
    C = mat(color, .75, grain=.2, scale=16); h = f.head; lathe([(.2, .1), (.243, .1), (.243, .165), (.3, .235), (.27, .275), (0, .29)], C, (0, .025, .05), (-.2, 0, 0), h); lathe([(.244, .105), (.249, .11), (.249, .15), (.244, .155)], mat("#14151a", .5), (0, .025, .05), (-.2, 0, 0), h)
    ball(.17, mat("#14110f", .15, coat=1), (0, -.165, .2), (.1, 0, 0), h, (1.1, .8, .1)); cyl(.032, .02, GOLD(), (0, -.262, .262), (pi / 2 - .2, 0, 0), h); return f


def smile(f, w=.062):
    """Broad smile instead of the round mouth. Returns it, show() switches it."""
    o = tube([(w * k / 5, -.212 + .10 * (w * k / 5) ** 2 * 9, -.115 + .03 * (k / 5) ** 2) for k in range(-5, 6)], .0095, mat("#5b1f1c", .5), f.head); show(f.mouth, False); return o


def albert(**k):
    f = cap(Fig(**NAVY, hair="#4a3424", buttons=True, scarf="#8c8f98", **k)); cyl(.03, .02, mat("#e9ecef", .3), (.1, -.195, .36), (pi / 2, 0, 0), f.spine); return f


def conductor(**k):
    f = cap(Fig(**NAVY, hair="#8a4a22", stache="#8a4a22", buttons=True, tie="#16181f", **k)); box((.17, .1, .17), mat("#b9bec2", .3, .7), (0, -.25, .1), parent=f.spine, bevel=.03); tube([(-.07, -.24, .18), (-.15, -.12, .5), (0, .12, .55), (.15, -.12, .5), (.07, -.24, .18)], .014, mat("#5a3820"), f.spine); return f


def steer(parent, loc, r=.25):
    e = empty(parent, loc, (.55, 0, 0)); K = mat("#17171a", .35, coat=.4); tube([(r * cos(i * pi / 14), r * sin(i * pi / 14), 0) for i in range(29)], .02, K, e); [capsule(.012, (0, 0, -.02), (r * cos(a), r * sin(a), 0), K, e, seg=8) for a in (.5, 2.64, 4.71)]; cyl(.05, .05, K, (0, 0, -.02), parent=e); capsule(.025, (0, 0, -.03), (0, 0, -.6), K, e, seg=10); return e


# ---------------------------------------------------------------- the bridge
def leaf(north=True):
    """One bascule. Turn it with lift(). Its road is at z 0 and it reaches from the pivot to the middle."""
    e = empty(None, (0, LP if north else -LP, 0), (0, 0, 0 if north else pi)); G = GREY(); L = LEAF
    box((9.9, L, .5), G, (0, -L / 2, -.27), parent=e, bevel=.02); box((6.9, L - .02, .06), TAR(), (0, -L / 2, 0), parent=e, bevel=0); [box((1.45, L - .02, .2), mat("#8c8f90", .8, grain=.4, scale=1.5), (x * 4.2, -L / 2, .05), parent=e) for x in (-1, 1)]
    boxes([((.14, 1.1, .02), (0, -1.2 - i * 2.2, .035)) for i in range(9)], mat("#e9e6da", .7), e); box((9.9, .22, .62), mat("#c9ced2", .35, .5), (0, -L + .1, -.25), parent=e, bevel=.02)
    for x in (-1, 1):
        slab([(0, -.1), (0, -3.0), (-L * .25, -2.3), (-L * .5, -1.6), (-L * .75, -1.15), (-L, -.95), (-L, -.1)], .3, G, (x * 4.85, 0, 0), (0, 0, pi / 2), e); slab([(0, -.3), (0, -2.6), (-L * .5, -1.4), (-L * .98, -.75), (-L * .98, -.3)], .2, G, (x * 2.4, 0, 0), (0, 0, pi / 2), e)
        boxes([((.16, .12, 1.15), (x * 5.0, -.3 - i * 1.45, .6)) for i in range(14)] + [((.12, L - .1, .1), (x * 5.0, -L / 2, 1.15)), ((.08, L - .1, .07), (x * 5.0, -L / 2, .35))] + [((.035, .035, .8), (x * 5.0, -.3 - i * .24, .75)) for i in range(80)] + [((.1, .1, 1.0 + 1.6 * (1 - i / 13) ** 1.3), (x * 5.02, -.3 - i * 1.45, -.6 - .8 * (1 - i / 13) ** 1.3)) for i in range(14)], mat("#98a5b0", .45, .25), e)
    boxes([((9.6, .2, .5), (0, -1 - i * 2.05, -.7)) for i in range(10)], mat("#6d7984", .5, .2), e); return e


def lift(e, a, north=True): e.rotation_euler = (-a if north else 0, 0, 0) if north else (0, 0, pi); e.rotation_euler = Euler((-a, 0, 0 if north else pi), "XYZ")


def on(s, a): """Place on the north leaf, s metres from its pivot: (y, z)."""; return LP - s * cos(a), s * sin(a)


def tower(y, lit=.6, seed=1, lod=0):
    """Gothic tower with the road through it."""
    e = empty(None, (0, y, 0)); S = STN(); T = mat("#cdc2a8", .85, grain=.3, scale=1.2); H = 24; q = random.Random(seed); D = 7.6
    arch = [(4.3 * cos(a), 5.4 + 4.0 * sin(a)) for a in [pi * i / 14 for i in range(15)]]; slab([(-6.6, -.3), (-6.6, H), (6.6, H), (6.6, -.3), (4.3, -.3)] + arch + [(-4.3, -.3)], D, S, parent=e, bevel=.02)
    for s in (-1, 1):
        for k, c in ((1.0, T), (1.09, S)): tube([(4.3 * k * cos(a), s * (D / 2 + .05), 5.4 + 4.0 * k * sin(a)) for a in [pi * i / 14 for i in range(15)]], .16, c, e)
    boxes([((13.5, D + .35, .35), (0, 0, z)) for z in (10.6, 15.6, 20.4)] + [((13.9, D + .7, .6), (0, 0, H))] + [((.5, D + .9, .8), (-6 + i * 1.33, 0, H + .55)) for i in range(10)], T, e); W, F, N_ = [], [], []
    for s in (-1, 1):
        for z, h in ((13.1, 2.9), (18.0, 2.7), (22.3, 1.8)):
            for x in (-3.3, -2.2, 0 - .55, .55, 2.2, 3.3): F.append(((.95, .2, h + .35), (x, s * D / 2, z))); (W if q.random() < lit else N_).append(((.66, .3, h), (x, s * D / 2, z)))
            for v in (-1.7, 0, 1.7): F.append(((.2, .95, h + .35), (s * 6.6, v, z))); (W if q.random() < lit else N_).append(((.3, .66, h), (s * 6.6, v, z)))
    boxes(F, T, e); W and boxes(W, LIT(), e); N_ and boxes(N_, mat("#3a4552", .2, coat=.5), e); R_ = mat("#4b5a6a", .6, grain=.5, scale=1.2, color2="#38434f")
    for x in (-1, 1):
        for v in (-1, 1): cyl(1.25, H + 3.4, S, (x * 6.5, v * D / 2, H / 2 + 1.4), parent=e, seg=8, bevel=0); boxes([((.5, 2.62, 2.0), (x * 6.5, v * D / 2, H + 1.6)), ((2.62, .5, 2.0), (x * 6.5, v * D / 2, H + 1.6))], mat("#3a4552", .3), e); cyl(1.45, .35, T, (x * 6.5, v * D / 2, H + 3.1), parent=e, seg=8, bevel=0); cyl(1.35, 5.2, R_, (x * 6.5, v * D / 2, H + 5.8), parent=e, r2=.03, seg=8, bevel=0); ball(.2, GOLD(), (x * 6.5, v * D / 2, H + 8.5), parent=e, seg=10)
    loft([[(-5.6, -D / 2 + .5, H + .4), (5.6, -D / 2 + .5, H + .4), (5.6, D / 2 - .5, H + .4), (-5.6, D / 2 - .5, H + .4)], [(-1.9, -.7, H + 9.5), (1.9, -.7, H + 9.5), (1.9, .7, H + 9.5), (-1.9, .7, H + 9.5)]], R_, parent=e, smooth=False); cyl(.16, 3.4, GOLD(), (0, 0, H + 11), parent=e, r2=.02, seg=8, bevel=0)
    box((19, 13.2, 9.2), STN(), (0, 0, -5.2), parent=e, bevel=.2); [cyl(5.2, 9.2, STN(), (x * 9.3, 0, -5.2), parent=e, seg=6, bevel=.1) for x in (-1, 1)]; boxes([((20, 13.5, .4), (0, 0, -1.0))], T, e); return e


def spans(walk=True, seeds=(1, 2), lamps=True):
    """Everything that stands still: towers, walkways, side spans with chains, lamps. The leaves come from leaf()."""
    G = GREY(); [tower(s * 25, seed=seeds[(s + 1) // 2]) for s in (-1, 1)]
    for s in (-1, 1):
        box((9.9, 62, .5), G, (0, s * 51, -.27), bevel=.02); box((6.9, 62, .06), TAR(), (0, s * 51, 0), bevel=0); [box((1.45, 62, .2), mat("#8c8f90", .8, grain=.4, scale=1.5), (x * 4.2, s * 51, .05)) for x in (-1, 1)]; boxes([((.14, 1.1, .02), (0, s * (21.5 + i * 2.2), .035)) for i in range(26)], mat("#e9e6da", .7))
        for x in (-1, 1):
            P = [(x * 5.3, s * (29 + 41 * u), 17 - 46 * u + 38 * u * u * 1.0) for u in [i / 16 for i in range(17)]]; P2 = [(a, b_, c - 2.6 * sin(pi * clamp((i / 16) * 1.1)) - .3) for i, (a, b_, c) in enumerate(P)]; [tube(p, .24, G) for p in (P, P2)]; [tube([P[i], P2[i + 1]], .09, G) for i in range(0, 15)]; boxes([((.12, .12, max(.2, c)), (a, b_, c / 2)) for a, b_, c in P2[1:-1]] + [((.12, 41, .12), (x * 5.0, s * 50, 1.15))] + [((.04, .04, 1.1), (x * 5.0, s * (29.5 + i * .5), .6)) for i in range(80)], G)
    if walk:
        for x in (-1, 1): boxes([((2.6, 41, .3), (x * 4.4, 0, z)) for z in (19.0, 22.2)] + [((.14, .2, 3.2), (x * 4.4 + v, -20 + i * 2, 20.6)) for v in (-1.25, 1.25) for i in range(21)], G); [tube([(x * 4.4 + v, -20 + i * 4 + (0 if k else 4), 19.1), (x * 4.4 + v, -20 + i * 4 + (4 if k else 0), 22.1)], .07, G) for i in range(10) for k in (0, 1) for v in (-1.25, 1.25)]; box((1.9, 40.5, 2.6), mat("#39434f", .5), (x * 4.4, 0, 20.6))
    if lamps: [post(x * 3.75, s * y) for s in (-1, 1) for x in (-1, 1) for y in (31.5, 43)]


def post(x, y, power=170, h=4.2, parent=None):
    """Street lamp."""
    e = empty(parent, (x, y, 0)); cyl(.16, .5, IRON(), (0, 0, .3), parent=e, seg=8); cyl(.065, h, IRON(), (0, 0, h / 2), parent=e, seg=10); lathe([(0, 0), (.12, 0), (.22, .42), (.0, .44)], GLOW("#ffe2a0", 3), (0, 0, h), parent=e, seg=6, smooth=False); lathe([(.27, .42), (.05, .62), (0, .75)], IRON(), (0, 0, h), parent=e, seg=6, smooth=False); power and lamp((0, 0, h - .25), power, "#ffbf70", .2, e); return e


def london(seed=3, lit=.5, river=-9.0, n=46, boat=True, dusk=False):
    """The Thames and both banks. Returns the sea."""
    se = Sea(color="#2f5f86" if not dusk else "#4d7c92", deep="#122c48" if not dusk else "#234a60", wave=.12, size=1200, scale=2.4); se.o.location.z = river; q = random.Random(seed); P = []
    for i, (w, f, c) in enumerate(((9, 5, "#7d4a38"), (7, 4, "#8d7a60"), (11, 4, "#6b4436"), (8, 6, "#77706a"))): o = freeze(masonry(w, 8, f, c, cols=w // 2, lit=lit, seed=i + 2)); o.location.z = -900; P.append(o)
    for s in (-1, 1):
        box((1100, 90, 7), mat("#6f6a62", .95, grain=.4, scale=.3), (0, s * 112, river + 3.4), bevel=0)
        for i in range(n): x = -230 + i * 460 / n + q.uniform(-2, 2); r = q.random(); abs(x) > 16 and copy(q.choice(P), (x, s * (76 + 9 * r + 14 * (i % 2)), river + 6.5), (0, 0, 0 if s > 0 else pi), q.uniform(1.15, 1.9))
    D = mat("#8f99a6", .7, grain=.3, scale=.2); d = empty(None, (-200, 130, 0)); cyl(13, 26, D, (0, 0, 18), parent=d); lathe([(14, 0), (13.5, 5), (10.5, 11), (5, 15), (2, 16.5), (2, 20), (0, 24)], D, (0, 0, 31), parent=d); box((50, 26, 24), D, (-6, 0, 6), parent=d)
    for x in (-95, -70, -48, 60, 90): k = empty(None, (x, -69, river + 6), (0, 0, .3 * (x % 3 - 1))); M = mat("#4d5a66", .6); [tube(p, .45, M, k) for p in ([(-2, 0, 0), (0, 0, 18)], [(2, 0, 0), (0, 0, 18)], [(0, -3, 15), (0, 20, 30)], [(0, -3, 15), (0, 0, 22), (0, 20, 30)])]
    if boat: copy_ship = ship(38, color="#3d4650", loc=(-62, 34, river + .3), rot=pi / 2 + .05, guns=0); boxes([((1, 1, .8), (-62 + i * 3.2, 31.4, river + 4.4)) for i in range(-3, 4)], LIT())
    return se


def night(**k):
    """Moonlight, the moon was almost full on 30 December 1952."""
    sky("night", **{**dict(light=1.3, power=2.4, side=-50, angle=42, top="#0d1a3c", horizon="#3a5a92", cloud="#3f5b8e"), **k})


A0 = .095            # the leaf when the bus jumps: its end is six feet up
T_FLY, GO = 1.45, 9.3        # seconds in the air, metres in the air


def jump(t, t0, run=2.2, stop=6.0, fly=T_FLY):
    """Position of the bus (y, z, pitch, height of the hop 0..1). It leaves the north leaf at t0."""
    s0 = LEAF - 3.1; v = GO / fly
    if t < t0: y, z = on(s0 - v * (t0 - t), A0); return y, z, -A0, 0
    y0, z0 = on(s0, A0); u = (t - t0) / fly
    if u < 1: return y0 - GO * u, z0 * (1 - u) + 1.3 * 4 * u * (1 - u), -A0 * (1 - ease(u * 1.3)) + .075 * ease((u - .35) / .65), sin(pi * u)
    w = t - t0 - fly; y = y0 - GO - stop * (1 - math.exp(-v * .8 * w / stop)); b = .075 * (1 - ramp(w, 0, .14)) - .03 * math.exp(-5 * w) * sin(w * 16); return y, .0 + .16 * abs(sin(w * 11)) * math.exp(-5 * w), b, 0


def land(t, t0, fly=T_FLY): w = t - t0 - fly; return -.13 * math.exp(-4.5 * w) * cos(w * 15) if w > 0 else 0


class Sparks:
    def __init__(s, n=26, seed=2): q = random.Random(seed); s.p = [(ball(.035, GLOW("#ffc35a", 4), seg=6), Vector((q.uniform(-1.6, 1.6), q.uniform(-4, 1.5), q.uniform(1.0, 3.6))), q.uniform(.3, .7), q.choice((-.95, .95))) for _ in range(n)]
    def tick(s, t, p):
        for o, v, L, x in s.p: o.hide_render = not 0 < t < L; o.location = Vector(p) + Vector((x, 0, .05)) + v * t + Vector((0, 0, -4.9 * t * t)); o.scale = (1, 1, 1) if t < L * .6 else (.6, .6, .6)


# ---------------------------------------------------------------- the shots
def s0():
    night(side=-20); se = london(); spans(); n, s_ = leaf(), leaf(False); lift(s_, 0, False); b = RT(riders=("shock",)); sp = Sparks(); cam = Cam(28); lamp((9, -6, 7), 900, "#bcd2ff", 2)
    def f(t, d):
        T, fl = .3, 3.1; L = T + fl; se.tick(t); lift(n, A0 + .004 * (t - 1)); y, z, p, h = jump(t, T, fly=fl, stop=4.5); k = land(t, T, fl); b.put(y, z, p, bump=k); b.drive(t, "shock", .1 * sin(t * 9)); b.hold(t, "scared", h); b.sit["shock"].location.z = .1 * h; sp.tick(t - L, (2.2, jump(L, T, fly=fl)[0] - 3, 0)); v = ease(t / (L + .8)); w = ease((t - L) / (d - L)); q = shake(t, .1) * math.exp(-4 * (t - L)) if t > L else 0
        cam.at((10.6 - 1.6 * v + q, lerp(-8.6, -17.0, v) - 3.2 * w, lerp(2.4, 3.7, v) + q), (2.0 + .3 * v, y - 1.0 - .6 * v + .9 * w, lerp(3.6, 2.3, v) + .2 * w), 27 + 9 * w)
    return f


def street(n=7, gap=6.6, lit=.5):
    q = random.Random(4); P = [freeze(masonry(w, 7, f, c, cols=3 if w < 7 else 4, shop=s, lit=lit, seed=i)) for i, (w, f, c, s) in enumerate(((6.4, 3, "#8a4a38", "#2f5a4a"), (6.4, 4, "#8d7a60", None), (6.4, 3, "#74413a", "#8a2f2a"), (6.4, 4, "#6b625a", None)))]; [setattr(o.location, "z", -900) for o in P]
    for s in (-1, 1):
        for i in range(n): copy(P[(i * 3 + (s > 0)) % 4], (s * (6.1 + 3.5), i * gap * .99, 0), (0, 0, -s * pi / 2))


def s1():
    night(side=-35, light=1.5); street(12); box((7, 120, .1), TAR(), (0, 30, -.05), bevel=0); [box((2.7, 120, .2), mat("#8c8f90", .8, grain=.4, scale=1.5), (x * 4.85, 30, .02)) for x in (-1, 1)]; boxes([((.14, 1.2, .02), (0, i * 2.4, .01)) for i in range(-8, 32)], mat("#e9e6da", .7)); [post(x * 3.9, 2 + i * 13 + (6 if x > 0 else 0), 260) for i in range(5) for x in (-1, 1)]
    b = RT(x=1.7); smile(b.driver); cam = Cam(30); q = lamp((0, 0, 0), 420, "#ffd6a0", 1.2)
    def f(t, d):
        u = t / d; y = 34 - 4.6 * t; b.put(y, bump=.012 * sin(t * 15)); b.drive(t, "happy", .12 * sin(t * 2)); b.driver.look(.12 * sin(t * 1.5), .02); b.hold(t); q.location = (.2, y - 7.6, 3.5); k = ease(u)
        cam.at(lerp((-.9, y - 11.5, 1.5), (.55, y - 7.6, 2.05), k), lerp((1.5, y - 3.8, 2.3), (1.3, y - 3.5, 2.12), k), 30)
    return f


def s2():
    sky("golden", side=-50, angle=17); se = london(lit=.12, dusk=True, boat=False); spans(lamps=False); n, s_ = leaf(), leaf(False); S = ship(44, color="#3c4a55", deck="#a98a5e", loc=(0, 0, -8.7), rot=-pi / 2, guns=0); cam = Cam(30); g = [Bird("gull", scale=3.2) for _ in range(4)]
    def f(t, d):
        u = t / d; se.tick(t); a = .55 + .62 * ease(u * 1.15); lift(n, a); lift(s_, a, False); S.location = (-34 + 36 * u, 0, -8.7 + .08 * sin(t))
        for i, o in enumerate(g): o.o.location = (30 - 7 * t - i * 3.1, -14 + i * 5, 9 + i * 1.7 + .6 * sin(t * 2 + i)); o.o.rotation_euler.z = -pi / 2; o.flap(t + i * .3, 2.6, .25)
        cam.at(lerp((86, -38, 2), (70, -24, 7), ease(u)), lerp((0, 1, 9.5), (0, 0, 8.5), ease(u)), 33)
    return f


def gate(x, parent=None):
    """Iron gate leaf of 3.6 m, hinge at x. Turn rotation_euler.z."""
    e = empty(parent, (x, 0, 0)); s = -1 if x > 0 else 1; K = mat("#3f4a55", .45, .4); boxes([((3.55, .07, .09), (s * 1.8, 0, z)) for z in (.2, 1.0, 1.75)] + [((.04, .04, 1.75), (s * (.1 + i * .17), 0, 1.0)) for i in range(21)] + [((.09, .09, 1.9), (s * v, 0, 1.0)) for v in (.05, 3.52)], K, e); cyl(.26, .05, mat("#c0251d", .5), (s * 1.8, -.06, 1.35), (pi / 2, 0, 0), e); box((.36, .07, .08), mat("#f2efe6"), (s * 1.8, -.07, 1.35), parent=e); return e


def handbell(parent=None, loc=(0, 0, 0), k=1.0):
    """Hand bell, handle up, mouth at z 0."""
    e = empty(parent, loc, scale=k); lathe([(.15, 0), (.16, .01), (.125, .06), (.105, .17), (.075, .22), (0, .235)], GOLD(), parent=e); lathe([(.02, .23), (.028, .28), (.02, .33), (.032, .4), (0, .43)], WOOD("#5b371c"), parent=e, seg=14); ball(.035, IRON(), (0, 0, .015), parent=e, seg=10); return e


def signal(loc, green=True, rot=0.0):
    """British traffic light on a striped post."""
    e = empty(None, loc, (0, 0, rot)); boxes([((.13, .13, .32), (0, 0, .16 + i * .32)) for i in range(0, 8, 2)], mat("#1a1a1c", .5), e); boxes([((.13, .13, .32), (0, 0, .16 + i * .32)) for i in range(1, 8, 2)], mat("#eeeae0", .5), e); box((.42, .3, 1.1), mat("#1a1a1c", .4, coat=.3), (0, 0, 3.05), parent=e, bevel=.04)
    for i, (c, off) in enumerate((("#2aff6a", "#123a20"), ("#ffb02a", "#4a3410"), ("#ff2a1a", "#48120e"))): lit = (i == 0) == green and i != 1; cyl(.13, .04, GLOW(c, 3.2) if lit else mat(off, .2, coat=.6), (0, -.16, 2.72 + i * .33), (pi / 2, 0, 0), e); lathe([(.15, 0), (.155, 0), (.155, .2), (.15, .2)], mat("#1a1a1c"), (0, -.15, 2.72 + i * .33), (pi / 2, 0, 0), e)
    lamp((0, -.7, 2.75 if green else 3.4), 40, "#38ff78" if green else "#ff3a2a", .1, e); return e


def s3():
    sky("golden", side=150, angle=24); se = london(lit=.1, dusk=True, boat=False, n=30); spans(lamps=False); [lift(leaf(x), .9, x) for x in (True, False)]; g = [gate(3.55 * x, empty(None, (0, 33.2, 0))) for x in (-1, 1)]; w = cap(Fig(**{**NAVY, "coat": "#33415f"}, stache="#c9c4ba", hair="#c9c4ba", buttons=True, longcoat=True, loc=(.25, 36.0, 0), rot=pi, scale=1.0), "#33415f"); bl = handbell(w.hand[0], (0, -.02, -.47), 1.1); cam = Cam(36)
    def f(t, d):
        u = t / d; se.tick(t); k = 1 - ramp(t, .1, d * .62); [setattr(e, "rotation_euler", (0, 0, s * 1.45 * k)) for e, s in zip(g, (1, -1))]; w.pose("stand"); w.mood("happy"); w.idle(t, 1); r = sin(t * 13); w.arm(0, .55, 1.75, .25, -.9 + .28 * r); w.arm(1, -.15, .85, .25, 1.75); w.talk(t); bl.rotation_euler = (0, 0, 0); bpy.context.view_layer.update(); Q = w.hand[0].matrix_world.to_quaternion().inverted(); bl.rotation_euler = (Q @ Euler((0, .55 * r, 0)).to_quaternion()).to_euler(); bl.location = Vector(Q @ Vector((.0, 0, -.33)))
        cam.at(lerp((-.7, 41.3, 1.5), (.3, 40.2, 1.7), ease(u)), lerp((.1, 36, 1.6), (.12, 36, 1.42), ease(u)), 34)
    return f


def s4():
    night(side=150, light=1.4); se = london(n=30); spans(); n, s_ = leaf(), leaf(False); lift(n, 0); lift(s_, 0, False); g = [gate(3.55 * x, empty(None, (0, 33.2, 0))) for x in (-1, 1)]; [setattr(e, "rotation_euler", (0, 0, s * 1.5)) for e, s in zip(g, (1, -1))]; signal((3.75, 40.6, .1), True, pi); b = RT(); P = empty(None, (2.95, 43.6, .1)); boxes([((.62, .62, .95), (0, 0, .47)), ((.74, .74, .12), (0, 0, 1.0))], STN(), P); bl = handbell(P, (0, 0, 1.06), 1.25); web = mat("#e8eaee", .5); cam = Cam(32); lamp((2.0, 45.8, 2.6), 60, "#ffd8a0", .5); fl = lamp((0, 0, 0), 34, "#ffe0b0", .4)
    def f(t, d):
        u = t / d; se.tick(t); y = 43.5 - 4.9 * t; b.put(y, x=.55 + 1.3 * ramp(y, 36, 20), bump=.012 * sin(t * 15)); b.drive(t); b.hold(t); b.con.root.rotation_euler.z = pi - .5; bpy.context.view_layer.update(); b.con.reach(0, b.b.matrix_world @ Vector((1.06, 3.68, 1.5))); b.con.look(.2 * sin(t * 2), .0); fl.location = (1.9, y + 5.6, 2.3)
        cam.at(lerp((1.2, 50.2, 2.1), (1.55, 48.0, 2.35), ease(u)), lerp((1.75, 38, 2.35), (2.0, 38, 2.5), ease(u)), 31)
    return f


def s5():
    """Over the driver's shoulder, the far half of the bridge sinks out of sight."""
    night(side=150, light=1.5); se = london(); spans(); n, s_ = leaf(), leaf(False); lift(s_, 0, False); e = empty(None, (2.2, 0, 0)); C = mat(RED, .35, coat=.4); K = mat("#1d1d20", .5, coat=.3); W_ = mat("#cdbb8c", .7); a = albert(parent=e, loc=(-.74, -2.86, .72), scale=.92); st = steer(e, (-.74, -3.27, 1.5), .25)
    for x in (-1.24, .1): box((.1, .12, 1.7), C, (x, -3.74, 2.0), parent=e); box((.07, 2.2, .9), W_, (x, -2.7, 1.0), parent=e); box((.07, 2.2, .1), C, (x, -2.7, 1.47), parent=e)
    box((1.5, 2.2, .1), W_, (-.57, -2.7, 2.9), parent=e); box((1.5, .14, .24), C, (-.57, -3.74, 2.76), parent=e); box((1.4, .2, .8), K, (-.57, -3.66, 1.0), parent=e); box((1.36, .26, .07), mat("#6a4128", .4, coat=.4), (-.57, -3.6, 1.43), parent=e); box((1.4, 2.0, .1), K, (-.57, -2.8, .5), parent=e)
    for x in (-.28, -.06): cyl(.085, .05, mat("#cfd3d6", .2, .8), (x, -3.52, 1.55), (pi / 2 - .3, 0, 0), e); cyl(.07, .06, GLOW("#ffe2a0", .8), (x, -3.515, 1.55), (pi / 2 - .3, 0, 0), e); box((.01, .012, .055), K, (x + .01, -3.475, 1.56), (-.3, .6, 0), e, 0)
    box((.8, 1.15, .8), C, (.55, -3.2, 1.05), parent=e, bevel=.14); lamp((-.3, -2.5, 2.7), 7, "#ffd9a0", .2, e); [post(x * 3.75, -y, 190) for x in (-1, 1) for y in (4, 13)]; lamp((2.2, -7, 6), 260, "#cfe0ff", 1); cam = Cam(20)
    def f(t, d):
        u = t / d; se.tick(t); a_ = .004 + .17 * ease((t - .2) / (d * .95)); lift(n, a_); y, z = on(8.2 + 3.4 * ease(u), a_); e.location = (2.2, y, z + .01 * sin(t * 19)); e.rotation_euler = (-a_, 0, 0); a.pose("sit"); a.mood("shock"); a.idle(t); a.look(.15 * sin(t * 3) + .2, -.1); a.spine.rotation_euler.x = .12 * ramp(t, .5, 1); st.rotation_euler = (.55, 0, .15 * sin(t * 5)); bpy.context.view_layer.update(); [a.reach(i, st.matrix_world @ Vector((.2 * (-1 if i == 0 else 1), .02, .03))) for i in (0, 1)]; M = e.matrix_world
        cam.at(M @ Vector(lerp((-.25, -1.75, 2.42), (-.3, -1.95, 2.38), u)), M @ Vector((-.42, -6, 1.5)), 21, roll=.025 * sin(t * 4))
    return f


def s6():
    night(side=-120, angle=30, light=1.35); se = london(seed=8); spans(); n, s_ = leaf(), leaf(False); lift(s_, 0, False); b = RT(riders=("neutral", "shock")); ball(6, GLOW("#fff3d0", 1.6), (230, 75, 120)); lamp((-9, 6, 5), 1100, "#bcd2ff", 2); cam = Cam(33); wt = Puffs((0, .3, -.8), "splash", .5, 99, 14, .16, 1.1, .25, up=0)
    def f(t, d):
        u = t / d; se.tick(t); a = .012 + (A0 - .012) * ease(t / (d * .95)); lift(n, a + .004 * sin(t * 30) * .2); y, z = on(9.0 + 4.0 * ease(u * 1.1), a); b.put(y, z, -a); b.drive(t, "shock"); b.hold(t, "scared"); b.scare("neutral" if t < d * .35 else "shock"); wt.loc = Vector((0, .6, z * 1.6 - .9)); wt.tick(t)
        cam.at(lerp((-27, -12.5, -3.5), (-25, -7.5, 3.2), ease(u)), lerp((0, 4.9, 1.3), (0, 3.7, .7), ease(u)), 46)
    return f


def s7():
    """In the cab, seen from the pedals."""
    night(side=-30, light=1.0); C = mat(RED, .4, coat=.3); K = mat("#1d1d20", .6); F = mat("#5c6068", .6, .2, grain=.4, scale=4); box((3.2, 3, .1), F, (0, 0, -.05)); boxes([((.03, 2.9, .03), (-1.0 + i * .12, 0, .01)) for i in range(18)], mat("#474b52", .6, .3)); W_ = mat("#d8c9a0", .7)
    box((2.6, .1, 1.05), W_, (0, 1.0, .52)); box((2.6, .1, .5), W_, (0, 1.0, 2.35)); [box((.12, .12, 2.6), C, (x, 1.0, 1.3)) for x in (-1.0, 1.0)]; [box((.1, 2.4, 1.2), C, (x, 0, .6)) for x in (-1.05, 1.05)]; [box((.1, 2.4, .3), C, (x, 0, 2.45)) for x in (-1.05, 1.05)]; box((2.3, 2.6, .1), W_, (0, 0, 2.62)); box((.7, .5, .36), K, (0, .42, .18), bevel=.08); box((.72, .14, .8), mat("#5a3a26", .6, grain=.3), (0, .72, .8), bevel=.06)
    sal = mat("#b89a63", .8); box((3.4, .1, 5), sal, (0, 5.2, 2.5)); box((3.4, 4.3, .1), sal, (0, 3.2, 3.45)); [box((.14, .9, .04), GLOW('#ffdf9c', 2.0), (x, y, 3.38), bevel=0) for x in (-.6, .6) for y in (2.4, 4.0)]; [box((.1, 4.2, 4), sal, (x, 3.2, 2.0)) for x in (-1.5, 1.5)]; P = people(5, "shock"); pas = [copy(P[i], (x, y, z), (0, 0, 0), 1.25) for i, (x, y, z) in enumerate(((-.66, 2.0, .75), (.66, 2.0, .75), (-.34, 3.2, 1.15), (.4, 3.3, 1.15), (0, 2.6, .9)))]; lamp((0, 2.4, 2.3), 45, "#ffca7c", .3)
    a = albert(loc=(0, .32, .0), scale=1.0); st = steer(None, (0, -.16, .84), .24); area((-1.3, -2.4, 2.1), (0, 0, 1.0), 70, "#ffe2b8", .9); area((1.6, -2.2, .7), (0, 0, .5), 34, "#9fc0ff", 1.0); ped = []
    for x, c in ((.0, "#c0251d"), (-.215, "#d8a93a"), (.22, "#8a9098")): e = empty(None, (x, -.1, .1)); box((.14, .26, .03), mat(c, .5), (0, -.02, 0), (0, 0, 0), e, .01); boxes([((.12, .02, .012), (0, -.12 + i * .05, .02)) for i in range(5)], mat("#25262a", .6), e); capsule(.02, (0, 0, -.02), (0, .06, -.16), IRON(), e, seg=8); ped.append(e)
    for c in list(pas): c["y"] = c.location.y
    cam = Cam(26); lights = [lamp((x, -1.2, 2.2), 0, "#ffcf80", .2) for x in (-1.6,)]
    def f(t, d):
        u = t / d; T = d * .66; go = ramp(t, d * .5, d * .6); st_ = ramp(t, T, T + .12); a.pose("sit"); a.hip.location.z = .47; a.mood("scared" if t < d * .45 else "angry"); a.idle(t, 1); a.look(.08 * sin(t * 5) * (1 - go), .05 - .1 * st_); a.spine.rotation_euler.x = .12 + .1 * st_
        a.leg(1, 1.38, 1.0, .05); a.th[1].rotation_euler.z = .3; lift_ = .16 * sin(pi * go); a.th[0].rotation_euler = (-1.42 - lift_ + .07 * st_, 0, lerp(.36, -.38, go)); a.kn[0].rotation_euler = (1.0 - .5 * lift_ - .1 * st_, 0, 0); a.ft[0].rotation_euler = (.34 - .1 * st_, 0, 0); b0 = ramp(t, .3, .6) * (1 - ramp(t, d * .48, d * .52))
        ped[0].rotation_euler.x = -.42 + .14 * b0; ped[1].rotation_euler.x = -.42 + .34 * st_; ped[2].rotation_euler.x = -.42; ped[1].location.z = .1 - .04 * st_; st.rotation_euler = (.85, 0, .12 * sin(t * 9)); bpy.context.view_layer.update(); [a.reach(i, st.matrix_world @ Vector((.2 * (-1 if i == 0 else 1), .04, .03))) for i in (0, 1)]
        for i, c in enumerate(pas): c.location.z = (.75, .75, 1.15, 1.15, .9)[i] + .04 * abs(sin(t * 7 + i)); c.location.y = c["y"] + .18 * st_
        j = .012 * shake(t) * (st_ + .2); cam.at(lerp((-.75, -2.25, .55), (-.5, -1.95, .42), ease(u)) if False else tuple(Vector(lerp((-.62, -2.45, .62), (-.42, -2.05, .5), ease(u))) + Vector((j, 0, j))), (-.02, .0, lerp(.68, .62, u)), 31)
    return f


def s8():
    night(side=35, light=1.4); se = london(n=40); spans(); n, s_ = leaf(), leaf(False); lift(s_, 0, False); b = RT(riders=("shock",)); sp = Sparks(34, 5); lamp((-3, -13, 5), 420, "#cfe0ff", 1.5); cam = Cam(28); sm = Puffs((0, 0, 0), "steam", 99, .25, 50, .55, .7, 1.1)
    def f(t, d):
        u = t / d; T = d * .34; se.tick(t); lift(n, A0); y, z, p, h = jump(t, T, stop=2.0); k = land(t, T); b.put(y, z, p, bump=k); b.drive(t, "angry" if t < T + T_FLY else "scared", .2 * sin(t * 12) * (t > T + T_FLY)); b.hold(t, "scared", h); b.sit["shock"].location.z = .1 * h; L = T + T_FLY; yl = jump(L, T)[0]; sp.tick(t - L, (2.2, yl - 3.1, 0)); q = shake(t, .09) * math.exp(-4 * (t - L)) if t > L else 0; b.hl[0].data.energy = 260
        v = ease((t - T * .4) / (T_FLY + T * .6)); cam.at((lerp(-1.9, -3.3, v) + q, lerp(-15.2, -19.0, v), lerp(.9, 1.6, v) + q), (lerp(2.1, 1.75, v), min(y - 2.5, 1.5), lerp(4.2, 2.35, v)), lerp(40, 30, v))
    return f


def s9():
    night(side=-40, light=1.45); se = london(n=30); spans(); [lift(leaf(x), 0, x) for x in (True, False)]; b = RT(riders=("neutral",)); [show(o, False) for o in (b.driver.root, b.sit["neutral"], b.con.root)]; y0 = -36.5
    c = conductor(loc=(2.95, y0 + .1, .05), rot=.15); crate(.5, (2.95, y0 + .3, .03), .2); crate(.36, (3.0, y0 - .62, .03), .5); BW = mat("#f2efe8", .9, bump=.3, scale=18); cyl(.105, .3, BW, (0, 0, -.1), parent=c.kn[1]); cyl(.11, .22, BW, (0, 0, -.16), parent=c.th[1]); [box((.03, .05, .52), WOOD("#c9a06a"), (x * .11, 0, -.06), parent=c.kn[1]) for x in (-1, 1)]; cs = smile(c)
    nurse = Fig(coat="#3f6f9a", pants="#3f6f9a", hair="#7a3a1c", hat=None, apron="#f5f3ee", loc=(3.72, y0 + .15, .03), rot=-.45, scale=.97); lathe([(.19, .12), (.25, .02), (.36, -.2), (.4, -.47), (.3, -.47), (.2, 0)], mat("#3f6f9a", .8, grain=.25, scale=14), parent=nurse.spine); lathe([(.2, .12), (.215, .13), (.21, .24), (.0, .27)], mat("#f5f3ee", .7), (0, .03, .03), (-.3, 0, 0), nurse.head); smile(nurse)
    a = albert(loc=(1.98, y0 - .35, .03), rot=.15); pp = [Fig(coat=k, pants="#33323a", hair=h, hat=ht, hatc=hc, scarf=s, stache=m, loc=(x, y0 + y, .03), rot=r) for k, h, ht, hc, s, m, x, y, r in (("#6b4a35", "#3a2618", "flatcap", "#4e4438", "#c9b46a", "#3a2618", 2.42, 1.35, 0), ("#8a5060", "#c9a45a", "beanie", "#d8c48c", "#7f97a8", None, 3.3, 1.7, -.1), ("#43606b", "#7a3a1c", "flatcap", "#3c4250", "#a8483a", None, 4.1, 1.9, -.3))]; [smile(p) for p in pp]
    sg = empty(None); M = mat("#aab3ba", .3, .8)
    for i in range(5): w = .46 - .075 * i; tube([(x * w, 0, .042 * i + .3 * (x * w) ** 2) for x in [k / 6 - 1 for k in range(13)] if not (i == 0 and x > .6)], .021, M, sg)
    box((.09, .1, .22), IRON(), (0, 0, .07), parent=sg); cam = Cam(32); area((2.4, y0 - 5.2, 3.6), (2.8, y0, 1.2), 300, "#ffdcae", 1.4); [setattr(l.data, "energy", 0) for l in b.hl]
    def f(t, d):
        u = t / d; se.tick(t); b.put(y0 + 5.2, x=.75, roll=.045); b.b.location.z = -.07; ok = t > d * .3; c.pose("sit"); c.hip.location.z = .7; c.leg(0, 1.35, 1.35, .15); c.leg(1, 1.3, .1, .05); c.mood("happy" if ok else "sad"); show(cs, ok); show(c.mouth, not ok); c.look(.25 if not ok else .1 * sin(t), .25 if not ok else 0); c.idle(t, 2); c.arm(0, .35, .15, .7); up = ramp(t, d * .28, d * .38); c.arm(1, .2, .2 + 2.0 * up + .1 * sin(t * 9) * up, .2, -.25 * up)
        nurse.pose("stand"); nurse.mood("happy"); nurse.look(-.1, .25); nurse.idle(t, 1); nurse.arm(0, .9, .25, .4); nurse.arm(1, .2, .15, .4); T = d * .7
        for i, p in enumerate(pp): p.pose("stand"); p.mood("happy"); p.idle(t, i * 2); j = ramp(t, d * .28 + i * .12, d * .38 + i * .12) * (1 - ramp(t, d * .66, d * .76)); p.arm(i % 2, .25, .2 + 2.1 * j + .12 * sin(t * 10) * j, .15, -.25 * j); p.look(-.3 * ramp(t, T, T + .2), .05)
        k = ramp(t, T, T + .35); a.pose("stand"); a.idle(t, 3); a.mood("neutral" if k < .5 else "shock"); a.look(.45 * (1 - k), .0 + .18 * k); a.spine.rotation_euler.x = .5 * sin(pi * ramp(t, T - .45, T + .35)); p = Vector(lerp((1.98, y0 - .78, .25), (1.95, y0 - .76, .86), k)); sg.location = p; sg.rotation_euler = (0, .12 * sin(t * 4) * k, .12); show(sg, t > T - .2); bpy.context.view_layer.update()
        if t > T - .2: [a.reach(i, p + Vector((.2 * x, .05, .03))) for i, x in ((0, -1), (1, 1))]
        cam.at(lerp((3.3, y0 - 6.2, 1.85), (2.65, y0 - 5.2, 1.65), ease(u * 1.1)), lerp((3.0, y0, 1.2), (2.85, y0, 1.02), ease(u * 1.1)), 33)
    return f


def s10():
    room((6.2, 5.2, 4.6), "#8fa68c", "#8a6a48"); area((-2.4, -3.2, 3.6), (0, 0, 1), 190, "#ffe9c8", 1.8); area((2.8, -3, 2.2), (0, 0, 1.1), 50, "#cfe0ff", 2.5); window((-1.75, 2.53, 2.3), 1.2, 1.3, "#c9d8e4", 1.6); [box((.34, .05, 1.6), mat("#c2553f", .9, grain=.5, scale=9, color2="#e9d8a6"), (-1.75 + x * .78, 2.42, 2.3)) for x in (-1, 1)]; box((2.0, .06, .22), mat("#c2553f", .9), (-1.75, 2.4, 3.08))
    st = empty(None, (1.75, 2.05, 0)); box((1.15, .8, 1.15), mat("#e6e2d2", .35, coat=.4), (0, 0, .58), parent=st, bevel=.05); box((.8, .04, .55), mat("#3a4a44", .3, coat=.4), (0, -.41, .5), parent=st); [cyl(.05, .05, K_, (x * .22, -.43, 1.0), (pi / 2, 0, 0), st) for x in (-1.5, -.5, .5, 1.5) for K_ in (mat("#23252a"),)]; lathe([(0, 0), (.2, 0), (.23, .06), (.2, .2), (.09, .28), (0, .3)], mat("#3f7a8a", .25, .2, coat=.6), (-.2, -.05, 1.17), parent=st); tube([(-.02, -.05, 1.3), (.1, -.05, 1.42)], .035, mat("#3f7a8a", .25, .2, coat=.6), st); pf = Puffs((1.68, 2.0, 1.6), "steam", -3, 99, 2.5, .2, 1.8, .06, up=.5)
    sh = empty(None, (1.6, 2.4, 2.55)); box((1.7, .28, .06), WOOD(), parent=sh); [cyl(.16, .03, mat(c, .3, coat=.5), (-.6 + i * .4, .02, .2), (pi / 2 - .15, 0, 0), sh) for i, c in enumerate(("#e9e4d6", "#7fa3b8", "#e9e4d6", "#c98a7a"))]; cal = empty(None, (.15, 2.52, 2.35)); box((.62, .03, .8), mat("#f3eee0", .8), parent=cal); text3d("1953", .2, mat("#a8141a"), (0, -.03, .22), parent=cal, depth=.004); boxes([((.07, .01, .06), (-.22 + i * .075, -.02, .02 - j * .1)) for i in range(7) for j in range(4)], mat("#6a6a70"), cal)
    table(1.75, .8, .8, (0, -.35, 0)); box((1.3, .6, .012), mat("#d9624c", .9, grain=.6, scale=5, color2="#f1e9d6"), (0, -.35, .842)); [(lathe([(0, 0), (.06, 0), (.085, .12), (.075, .12), (.05, .015), (0, .015)], mat("#f1ede2", .3, coat=.5), (x, -.5, .85)), cyl(.11, .012, mat("#f1ede2", .3, coat=.5), (x, -.5, .852))) for x in (-.72, .72)]
    a = Fig(coat="#7a6a50", pants="#3a3a44", hair="#4a3424", tie="#8a2f2a", loc=(-.55, .35, 0), rot=.3); wv = lambda c: lathe([(.19, .12), (.24, .02), (.33, -.22), (.38, -.45), (.3, -.45), (.2, 0)], mat(c, .8, grain=.25, scale=14), parent=m.spine); m = Fig(coat="#3f6f8a", pants="#c99a7c", hair="#8a4a22", boots="#3a241c", apron="#f1e3c8", loc=(.58, .35, 0), rot=-.3, scale=.97); wv("#3f6f8a"); H = mat("#8a4a22", .6, bump=.5, scale=30); [ball(.11, H, p, parent=m.head, scale=(1, 1, .9)) for p in ((-.2, .06, .0), (.2, .06, .0), (-.17, .1, -.12), (.17, .1, -.12), (0, .2, -.05), (.1, -.1, .22), (-.06, -.11, .24))]; smile(m); smile(a)
    N_ = []; G = mat("#5f9a6c", .8, grain=.3, scale=20, color2="#cfe0bd")
    for i in range(10): e = empty(None); box((.3, .17, .006), G, parent=e, bevel=.001); box((.1, .1, .008), mat("#d9e6c6", .8), (-.07, 0, 0), parent=e, bevel=0); cyl(.034, .009, mat("#3f6f4c"), (.075, 0, 0), parent=e, bevel=0); N_.append(e)
    cam = Cam(40)
    def f(t, d):
        u = t / d; pf.tick(t); a.pose("stand"); m.pose("stand"); a.mood("happy"); m.mood("happy"); a.idle(t); m.idle(t, 2); t1, t2 = d * .5, d * .74; second = t > t2; a.look(-.1 + .55 * ramp(t, t2 - .1, t2 + .2), .12 - .1 * second); m.look(-.4 + .3 * (t1 < t < t2), .15 - .12 * second); d * .4 < t < d * .95 and a.talk(t)
        bpy.context.view_layer.update(); src = Vector((0, -.2, .9)); hand = Vector((-.16, -.12, .95)); act = 0
        for i, e in enumerate(N_):
            right = i >= 5; T = (t1 + (i) * .13) if not right else (t2 + (i - 5) * .13); k = ramp(t, T, T + .16); dst = Vector(((.34 if right else -.34) + .015 * (i % 3 - 1), -.5 + .012 * (i % 2), .855 + .008 * (i % 5))); p0 = Vector((.0, -.3, .855 + .008 * (10 - i))); e.location = p0.lerp(dst, k) + Vector((0, 0, .16 * sin(pi * k))); e.rotation_euler = (0, 0, .25 * sin(i * 2.3) * (.3 + .7 * k))
            if 0 < k < 1: hand = Vector(e.location) + Vector((-.05, .08, .05)); act = 1
        a.reach(1, hand); a.reach(0, (-.62, -.08, .93)); cl = ramp(t, t2 + .2, t2 + .5); m.reach(0, Vector((.4, -.05, .93)).lerp(Vector((.44, .02, 1.12)), cl)); m.reach(1, Vector((.78, -.05, .93)).lerp(Vector((.54, .0, 1.12)), cl))
        cam.at(lerp((.5, -5.3, 2.05), (.0, -4.3, 1.9), ease(u)), lerp((0, 0, 1.12), (0, 0, 1.08), ease(u)), 46)
    return f


SHOTS = [
    ("In 1952, a London bus jumped across Tower Bridge, with twenty passengers inside.", s0, {"full": True, "exposure": .3, "big": "1952", "sfx": [("engine", 0, .8), ("whoosh", .3, .8, 2.4), ("boom", 3.4, 1.0), ("crack", 3.45, .6)]}),
    ("Half past nine at night. Albert Gunter drives the number 78 towards the Thames.", s1, {"sfx": [("engine", 0, .6)]}),
    ("Tower Bridge opens in the middle, to let ships through.", s2, {"sfx": [("horn", .2, .6), ("sea", 0, .4)]}),
    ("Before that, a watchman rings a bell and closes the gates.", s3, {"full": True, "sfx": [("bell", .1, .5), ("bell", .6, .5), ("bell", 1.1, .5), ("hit", 2.1, .5)]}),
    ("But tonight, no bell. The gates are open. And Albert sees a green light.", s4, {"full": True, "sfx": [("engine", 0, .6), ("wind", 0, .3), ("ding", 3.2, .3)]}),
    ("Then the road in front of him seems to fall away.", s5, {"sfx": [("engine", 0, .5), ("rumble", .2, .9)]}),
    ("It isn't falling. His half of the bridge is going up.", s6, {"sfx": [("rumble", 0, 1.0), ("alarm", 1.2, .15)]}),
    ("If he brakes, they could all end up in the river. So the former tank driver floors it.", s7, {"full": True, "cy": 1540, "sfx": [("rumble", 0, .5), ("hit", 3.3, .7), ("engine", 3.2, 1.0)]}),
    ("At twelve miles an hour, the bus leaps off the edge, and drops up to six feet.", s8, {"full": True, "big": "12 MPH", "sfx": [("engine", 0, .9), ("whoosh", 1.4, .9, 1.4), ("boom", 2.9, 1.0), ("crack", 2.95, .7)]}),
    ("The conductor breaks a leg, but everyone survives. The bus? One broken spring.", s9, {"sfx": [("wind", 0, .2), ("hit", 3.9, .5), ("ding", 3.95, .6)]}),
    ("Albert gets ten pounds and a day off. Five for me, he says, and five for the missus.", s10, {"full": True, "sfx": [("flap", 2.6, .5, .7), ("flap", 3.9, .5, .7)], "hold": .3}),
]
