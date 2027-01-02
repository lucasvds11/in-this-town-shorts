from studio import *

SUIT = dict(coat="#6b5138", pants="#4c5a72", boots="#2a211b")
BLUE = "#2f3d5c"                                    # RAAF uniform


def TRAINER(z=.3):
    """Paint of a British built trainer of 1940: green and brown above, yellow sides and belly."""
    key = ("trainer", z)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new("tr"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .55; tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Normal"], sx.inputs[0])
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .38; n.inputs["Detail"].default_value = 1; L.new(tc.outputs["Object"], n.inputs["Vector"]); a = N.new("ShaderNodeMapRange"); a.inputs[1].default_value = .49; a.inputs[2].default_value = .51; L.new(n.outputs[0], a.inputs[0])
    c = N.new("ShaderNodeMix"); c.data_type = "RGBA"; c.inputs[6].default_value = srgb("#56663a"); c.inputs[7].default_value = srgb("#85623c"); L.new(a.outputs[0], c.inputs[0]); g = N.new("ShaderNodeMapRange"); g.inputs[1].default_value = z - .02; g.inputs[2].default_value = z + .02; L.new(sx.outputs[2], g.inputs[0])
    d = N.new("ShaderNodeMix"); d.data_type = "RGBA"; d.inputs[6].default_value = srgb("#d6a012"); L.new(g.outputs[0], d.inputs[0]); L.new(c.outputs[2], d.inputs[7]); L.new(d.outputs[2], b.inputs["Base Color"]); MATS[key] = m; return m


class Anson:
    """Avro Anson in real size (12.9 m long, 17.2 m span), nose towards -y, its left (port) wing is at +x. You can look into the cabin, pilot seat at SEAT.
    o moves it, tick(t) spins the propellers. dead: stopped, bent propellers. gear: wheels down. glass=False: open windows for close pictures. serial: number on the rear body."""
    SEAT = (.3, -2.45, -.66)
    ST = [(-5.0, .1, -.3, -.1), (-4.85, .28, -.46, .08), (-4.5, .46, -.62, .24), (-4.0, .6, -.74, .36), (-3.6, .68, -.79, .46), (-3.05, .72, -.82, 1.0), (-2.6, .73, -.82, 1.06), (1.3, .73, -.8, 1.04), (2.0, .7, -.72, .9), (4.4, .48, -.4, .72), (6.4, .27, -.02, .62), (7.5, .1, .2, .5), (7.7, .03, .28, .42)]

    def sec(s, y):
        for a, b in zip(s.ST, s.ST[1:]):
            if y <= b[0] + 1e-9: return lerp(a[1:], b[1:], clamp((y - a[0]) / (b[0] - a[0])))
        return s.ST[-1][1:]

    def __init__(s, loc=(0, 0, 0), serial="N4876", dead=False, gear=False, glass=True):
        e = s.o = empty(None, loc); P = TRAINER(.45); W = TRAINER(0); K = mat("#1d1f23", .6); G = mat("#86aebf", .08, .1, coat=1); s.dead = dead
        win = [(-3.02, -1.98)] + [(-1.9 + i * .64, -1.9 + i * .64 + .56) for i in range(5)]; ys = sorted({*[a[0] for a in s.ST], -3.56, -3.12, *[v for w in win for v in w], *[1.6, 2.6, 3.2, 3.8, 5, 5.7]}); n = 64; ex = 2 / 2.7; bm = bmesh.new(); rows = []
        pw = lambda v: math.copysign(abs(v) ** ex, v)
        for y in ys: w, a, b = s.sec(y); rows.append([bm.verts.new((w * pw(cos(2 * pi * i / n)), y, (a + b) / 2 + (b - a) / 2 * pw(sin(2 * pi * i / n)))) for i in range(n)])
        for A, B in zip(rows, rows[1:]):
            y0, y1 = A[0].co.y, B[0].co.y
            for i in range(n):
                j = (i + 1) % n; z = (A[i].co.z + B[j].co.z) / 2; x = (A[i].co.x + B[j].co.x) / 2; side = any(abs(y0 - a) < .01 and y1 <= b + .01 for a, b in win) and (.08 if y0 < -2 else .2) < z < (.9 if y0 < -2 else .82); front = y0 > -3.57 and y1 < -3.11 and z > .4 and not .03 > abs(x)
                if (side or front) and not glass: continue
                f = bm.faces.new((A[i], A[j], B[j], B[i])); f.material_index = 1 if side or front else 0
        bm.faces.new(rows[0]); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); s.body = _obj_(bm, P, e); s.body.data.materials.append(G)
        sm = s.body.modifiers.new("t", "SOLIDIFY"); sm.thickness = .03; sm.offset = -1
        sc = ((-1, 0), (-.94, .5), (-.78, .85), (-.45, 1), (0, .9), (.5, .5), (1, .05), (1, -.05), (.3, -.5), (-.4, -.75), (-.85, -.55))
        s.wing = loft([[(x, -.6 + sw + c * cx, zz + th * cz) for cx, cz in sc] for x, c, th, sw, zz in ((-8.6, .3, .03, .4, .2), (-8.3, .7, .07, .3, .18), (-6, 1.12, .15, .1, -.06), (-2.45, 1.6, .26, 0, -.42), (0, 1.72, .3, 0, -.5), (2.45, 1.6, .26, 0, -.42), (6, 1.12, .15, .1, -.06), (8.3, .7, .07, .3, .18), (8.6, .3, .03, .4, .2))], W, parent=e)
        # cabin
        box((.94, 4.4, .04), mat("#4d5148", .8), (0, -.8, -.64), parent=e); box((1.3, .05, .5), mat("#23262a", .7), (0, -3.42, .0), parent=e); [cyl(.075, .03, mat("#e9e6d8", .5), (x, -3.38, .1), (pi / 2, 0, 0), e, bevel=0) for x in (-.45, -.25, 0, .2, .4)]
        box((.5, .1, .8), mat("#5a3b25", .7), (.3, -2.12, -.1), parent=e); box((.5, .5, .1), mat("#5a3b25", .7), (.3, -2.4, -.34), parent=e); s.yoke = empty(e, (.3, -3.0, .02)); capsule(.025, (0, 0, -.6), (0, 0, 0), IRON(), s.yoke); tube([(.17 * cos(a), 0, .17 * sin(a)) for a in [pi * .8 + pi * 1.4 * i / 14 for i in range(15)]], .022, mat("#2a2320", .4, coat=.4), s.yoke)
        # turret
        cyl(.52, .2, P, (0, 2.1, .95), parent=e); s.turret = empty(e, (0, 2.1, 1.0)); cyl(.47, .5, mat("#9cc4d6", .08, .1, coat=1), (0, 0, .25), parent=s.turret); lathe([(.47, .5), (.3, .6), (0, .63)], P, parent=s.turret); [cyl(.02, .5, P, (.48 * cos(a), .48 * sin(a), .25), parent=s.turret, seg=8) for a in [i * pi / 5 for i in range(10)]]; lathe([(.47, .24), (.495, .24), (.495, .28), (.47, .28)], P, parent=s.turret); cyl(.025, .8, K, (0, .8, .3), (pi / 2, 0, 0), s.turret, seg=10)
        # tail
        s.fin = slab([(-.95, 0), (1.05, -.25), (1.12, .6), (1.0, 1.35), (.7, 1.72), (.3, 1.78), (-.1, 1.55), (-.5, .8)], .12, P, (0, 6.75, .5), (0, 0, pi / 2), e, .04)
        loft([[(x, 6.75 + sw + c * cx, .3 + th * cz) for cx, cz in ((-1, 0), (-.5, 1), (1, 0), (-.5, -1))] for x, c, th, sw in ((-3.1, .25, .03, .2), (-2.8, .5, .06, .12), (0, .85, .1, 0), (2.8, .5, .06, .12), (3.1, .25, .03, .2))], W, parent=e)
        cyl(.14, .1, K, (0, 6.5, -.25), (0, pi / 2, 0), e); cyl(.03, .3, IRON(), (0, 6.5, -.1), parent=e); tube([(0, 2.9, .9), (0, 2.95, 1.5)], .012, IRON(), e)
        # engines
        s.props = []; s.disc = []
        for x in (-2.45, 2.45):
            z = -.38; body([(-3.6, .5, .5, z), (-3.5, .6, .6, z), (-2.7, .6, .6, z), (-2.5, .52, .52, z), (-.6, .5, .5, z - .08), (.9, .1, .12, z - .05)], W, e, (x, 0, 0)); cyl(.5, .04, mat("#0e0d0c", 1), (x, -3.61, z), (pi / 2, 0, 0), e, bevel=0); cyl(.17, .3, STEEL(), (x, -3.72, z), (pi / 2, 0, 0), e)
            for i in range(7): a = i * 2 * pi / 7 + .2; cyl(.085, .28, STEEL("#6b7178"), (x + .33 * cos(a), -3.66, z + .33 * sin(a)), (0, pi / 2 - a, 0), e, seg=10); ball(.13, W, (x + .58 * cos(a), -3.15, z + .58 * sin(a)), parent=e, scale=(.9, 2.3, .9), seg=14)
            p = empty(e, (x, -3.95, z)); ball(.12, K, parent=p, scale=(1, 1.3, 1), seg=14); s.props.append(p); bl = mat("#3a3d42", .4, .4)
            for i in range(2):
                q = empty(p, rot=(0, i * pi, 0))
                if dead: loft([[(u * w_ - .02, by + u * .03, r_) for u, by in ((-1, b_), (0, b_ - .03), (1, b_), (0, b_ + .03))] for r_, w_, b_ in ((.05, .06, 0), (.35, .1, 0), (.62, .1, .05), (.8, .09, .2), (.86 - .1 * i, .08, .42), (.78, .05, .6))], bl, parent=q)
                else: box((.17, .035, 1.0), bl, (0, 0, .52), (0, 0, .4), q, .015); box((.17, .04, .1), mat("#d8b02e"), (0, 0, .99), (0, 0, .4), q, .01)
            if not dead: s.disc.append(cyl(1.05, .01, mat("#d9dde2", .6, alpha=.13), (x, -3.95, z), (pi / 2, 0, 0), e, bevel=0, seg=40))
            wz = -2.0 if gear else -.92; lathe([(.15, -.11), (.38, -.11), (.43, -.05), (.43, .05), (.38, .11), (.15, .11)], mat("#1c1a19", .9), (x, -1.9, wz), (0, pi / 2, 0), e); cyl(.18, .2, STEEL(), (x, -1.9, wz), (0, pi / 2, 0), e)
            if gear: [cyl(.045, 1.4, IRON(), (x + k * .2, -1.9, -1.35), parent=e) for k in (-1, 1)]
        for x in (-1, 1):
            for k, (r, c) in enumerate(((.55, "#e0b93a"), (.46, "#1f3a78"), (.32, "#ebe9e0"), (.17, "#b7262b"))): drape(s.body, (x * .5, 3.5, .18), r, mat(c, .6), (x, 0, 0), .008 + k * .004, n=36)
            text3d(serial, .36, mat("#1b1c1e", .7), (x * .41, 5.05, .24), (pi / 2, 0, x * (pi / 2 + .1)), e, .02)
            for k, (r, c) in enumerate(((.78, "#1f3a78"), (.32, "#b7262b"))): drape(s.wing, (x * 6.2, -.35, .1), r, mat(c, .6), (0, 0, 1), .01 + k * .006, n=36)

    def pilot(s, **k): f = Fig(**{**SUIT, "hat": "flight", "hair": "#4a2c18", **k}, loc=s.SEAT, parent=s.o); f.pose("sit"); return f

    def tick(s, t, rps=7.3, on=True):
        if s.dead: [setattr(p.rotation_euler, "y", (1.25, .5)[i]) for i, p in enumerate(s.props)]; return
        for i, p in enumerate(s.props): p.rotation_euler.y = (t * rps + i * .13) * 2 * pi
        for o in s.disc: o.hide_render = not on


def _obj_(bm, m, parent):
    me = bpy.data.meshes.new("x"); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); [setattr(p, "use_smooth", True) for p in me.polygons]; me.materials.append(m); return link(bpy.data.objects.new("x", me), parent)


LOW = Vector((1.35, -1.45, -1.95))                  # the lower plane as seen from the upper one: its turret sits in the left wing root, its fin under the left tailplane


class Stack:
    """Both Ansons, locked together. o moves them. The upper one has dead engines. REST = height of o when they lie on the ground."""
    REST = 3.05

    def __init__(s, loc=(0, 0, 0), glass=False, pilot=True):
        s.up = Anson(loc, "N4876", dead=True, glass=glass); s.o = s.up.o; s.low = Anson(tuple(LOW), "L9162"); s.low.o.parent = s.o; s.low.o.rotation_euler = (.0, -.05, .05); s.f = s.up.pilot() if pilot else None; lamp((.3, -3.2, .72), 16, "#fff0d8", .15, s.o)
        torn(s.up.wing, (1.35, .55, -.3), .62, seed=4); torn(s.low.body, (.3, -2.2, 1.0), .3, seed=7); M = mat("#a9a68e", .4, .5)
        q = random.Random(5)
        for i in range(9): a = i * .7; slab([(-.1, 0), (.1, 0), (.03, q.uniform(.2, .42))], .015, M if i % 2 else TRAINER(.45), (1.35 + .56 * cos(a), .62 + .5 * sin(a), -.25), (q.uniform(-.7, .7), q.uniform(-.7, .7), a + pi / 2), s.o, .004)
        s.sm = Blaze((-2.45, -3.0, .1), (0, 1.9, .5), .2, 10, 0, s.o, 3, smoke=True)

    def tick(s, t, on=True, smoke=.9): s.up.tick(t); s.low.tick(t, on=on); s.sm.tick(t, smoke)

    def fly(s, t, k=1.0): s.o.rotation_euler = (.02 * sin(t * 1.9) * k, (.06 * sin(t * 1.35) + .012 * sin(t * 9)) * k, .02 * sin(t * 1.1) * k); s.o.location.z = s.z0 + .18 * sin(t * 1.6) * k if hasattr(s, "z0") else s.o.location.z


def steer(f, a, t=0, turn=0.0, mood="neutral", yaw=0.0, pitch=0.0, i=0):
    f.pose("sit"); f.mood(mood); f.idle(t, i); f.look(yaw, pitch); a.yoke.rotation_euler = (0, turn, 0); bpy.context.view_layer.update(); M = a.yoke.matrix_world
    for s in (0, 1): f.reach(s, M @ Vector((.17 * (-1 if s == 0 else 1), .03, .02)))


GUM = lambda h, seed=0: tree(h, (0, 0, -900), seed, "#7f8f58")


def paddocks(z=-75, n=120, seed=4, farm=True, clear=0):
    """Australian farm land from above. Everything hangs on the returned empty, move it with its location.y."""
    e = empty(None, (0, 0, z)); q = random.Random(seed); g = ground(mat("#a39a55", .95, grain=.6, scale=.02, color2="#7f8a45"), size=2400, res=2); g.parent = e; cs = ("#8f9a48", "#b9a65c", "#6f8a3e", "#c4b06a", "#94793f", "#7c9246", "#a8a050")
    for ix in range(-4, 5):
        for iy in range(-4, 9): box((q.uniform(46, 56), q.uniform(48, 57), .1), mat(q.choice(cs), .95, grain=.45, scale=.06), (ix * 60 + q.uniform(-2, 2), iy * 60, .0), parent=e, bevel=0)
    R_ = mat("#b98a5c", .95, grain=.3, scale=.3); box((5, 900, .1), R_, (-31, 120, .1), parent=e, bevel=0); box((900, 4, .1), R_, (0, 90, .14), parent=e, bevel=0); P = [GUM(1, i) for i in range(4)]
    for i in range(n):
        on = i % 3; x, y = ((-31 + q.choice((-6, 6)), q.uniform(-220, 480)), (q.randint(-4, 4) * 60 + 30, q.uniform(-200, 450)), (q.uniform(-230, 230), q.randint(-4, 7) * 60 + 30))[on]
        if math.hypot(x, y) > clear: copy(P[i % 4], (x, y, 0), (0, 0, q.uniform(0, 6)), q.uniform(6, 11), e)
    for i in range(16): rock(1, mat(("#7d95a0", "#8ba3b0")[i % 2], 1), (-680 + i * 90, (900, 1010)[i % 2] + q.uniform(-30, 30), -6), e, (q.uniform(210, 300), 60, q.uniform(15, 27) + 16 * (i % 2)), i, .3, 4)
    if farm: [setattr(farmhouse((x, y, 0), r), "parent", e) for x, y, r in ((38, 60, .4), (-75, 160, -.3), (95, 260, .2))]
    return e


def farmhouse(loc=(0, 0, 0), rot=0.0):
    """Australian homestead: low, iron roof, veranda, water tank."""
    e = empty(None, loc, (0, 0, rot)); I = mat("#a9b0b0", .45, .4, grain=.35, scale=1.2, color2="#a06a4a"); w = mat("#e6dcc2", .9, grain=.2, scale=2); box((9, 6, 2.7), w, (0, 0, 1.35), parent=e); loft([[(-5.0, y_ * 3.5, 2.7), (5.0, y_ * 3.5, 2.7)] for y_ in (-1, 1)] and [[(-5, -3.6, 2.7), (5, -3.6, 2.7), (5, 3.6, 2.7), (-5, 3.6, 2.7)], [(-2.2, -.1, 4.7), (2.2, -.1, 4.7), (2.2, .1, 4.7), (-2.2, .1, 4.7)]], I, parent=e, smooth=False)
    box((10, 2.1, .08), I, (0, -4.3, 2.45), (.16, 0, 0), e); box((10, 2.2, .15), WOOD("#8a6a48"), (0, -4.1, .08), parent=e); [box((.12, .12, 2.3), mat("#f0ead8"), (x, -5.1, 1.2), parent=e) for x in (-4.8, -2.4, 0, 2.4, 4.8)]; box((.95, .1, 2.0), WOOD("#5a3c25"), (0, -3.02, 1.1), parent=e)
    for x in (-3, 3): box((1.3, .08, 1.2), mat("#f0ead8"), (x, -3.02, 1.5), parent=e); box((1.1, .1, 1.0), GLASS(), (x, -3.03, 1.5), parent=e)
    box((.7, .7, 1.8), BRICKRED(), (2.8, .8, 4.2), parent=e); cyl(1.1, 2.0, I, (6.3, 0, 1.6), parent=e); box((2.4, 2.4, .6), WOOD(), (6.3, 0, .3), parent=e); return e


def fence(x0, x1, y, parent=None):
    it = [((.12, .12, 1.25), (x, y, .6)) for x in [x0 + i * 2.5 for i in range(int((x1 - x0) / 2.5) + 1)]]; boxes(it, WOOD("#8f8068"), parent); [box((x1 - x0, .02, .02), IRON(), ((x0 + x1) / 2, y, z), parent=parent, bevel=0) for z in (.45, .75, 1.05)]


class Sheep:
    def __init__(s, loc=(0, 0, 0), rot=0.0, scale=1.0):
        s.o = empty(None, loc, (0, 0, rot), scale); s.b = empty(s.o, (0, 0, .62)); W = mat("#ece4d0", .95, bump=1, scale=12); D = mat("#3a2f28", .7); rock(.34, W, parent=s.b, scale=(.85, 1.35, .9), rough=.2, detail=3); s.h = empty(s.b, (0, -.45, .2)); ball(.13, D, (0, -.08, 0), parent=s.h, scale=(.8, 1.35, .9)); ball(.13, W, (0, .05, .08), parent=s.h)
        for x in (-1, 1): ball(.05, D, (.14 * x, .02, .03), (0, .5 * x, 0), s.h, (1.5, .5, .7), 12); ball(.026, mat("#fbfaf5", .2), (.07 * x, -.17, .05), parent=s.h, seg=10); ball(.014, mat("#120e0c", .1), (.075 * x, -.192, .05), parent=s.h, seg=8)
        s.l = []
        for x, y in ((-.14, -.25), (.14, -.25), (-.14, .25), (.14, .25)): a = empty(s.b, (x, y, -.15)); capsule(.04, (0, 0, 0), (0, 0, -.44), D, a, seg=8); s.l.append(a)
    def stand(s, t, i=0): s.h.rotation_euler = (.15 * sin(t * 1.3 + i), 0, .4 * sin(t * .9 + i * 2)); [setattr(a.rotation_euler, "x", 0) for a in s.l]; s.b.location.z = .62
    def run(s, t, i=0): p = t * 17 + i; s.b.location.z = .66 + .12 * abs(sin(p * .5)); [setattr(a.rotation_euler, "x", .75 * sin(p * .5 + (0 if k < 2 else 2.2))) for k, a in enumerate(s.l)]; s.h.rotation_euler = (-.2, 0, 0)


def outback(seed=2, trees=36):
    """Flat paddock on the ground with gum trees and low hills."""
    ground(mat("#93984c", .95, grain=.6, scale=.35, bump=.5, color2="#7a8440"), size=600, hills=0); q = random.Random(seed); P = [GUM(1, i) for i in range(4)]
    for i in range(trees): copy(P[i % 4], (q.uniform(-60, 60), q.uniform(42, 110), -.05), (0, 0, q.uniform(0, 6)), q.uniform(6, 10))
    for i in range(12): rock(1, mat(("#70887a", "#8aa0a8")[i % 2], 1), (-260 + i * 48, 290 + 40 * (i % 2), -4), None, (105, 30, q.uniform(9, 14) + 9 * (i % 2)), i, .3, 4)


class Chute:
    """Open parachute with a man below. o moves it."""
    def __init__(s, loc, rot=0.0, scale=1.0, **k):
        s.o = empty(None, loc, (0, 0, rot), scale); n = 20; C = mat("#f2efe4", .8, grain=.12, scale=1); D = mat("#d8d2bd", .8); R0 = 2.5; bm = bmesh.new(); rows = []
        for u in [i / 7 for i in range(8)]: a = u * pi * .52; rows.append([bm.verts.new((R0 * sin(a) * (1 - .05 * (i % 2)) * cos(i * pi / n), R0 * sin(a) * (1 - .05 * (i % 2)) * sin(i * pi / n), 4.6 + 1.75 * cos(a) - .05 * (i % 2))) for i in range(2 * n)])
        for A, B in zip(rows, rows[1:]): [bm.faces.new((A[i], B[i], B[(i + 1) % (2 * n)], A[(i + 1) % (2 * n)])) for i in range(2 * n)]
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); s.c = _obj_(bm, C, s.o); m = s.c.modifiers.new("t", "SOLIDIFY"); m.thickness = .03
        s.f = Fig(**{**SUIT, "hat": "flight", **k}, parent=s.o); [tube([(R0 * .99 * cos(i * pi / 6), R0 * .99 * sin(i * pi / 6), 4.5), (.17 * (1 if cos(i * pi / 6 + .01) > 0 else -1), 0, 1.25)], .012, D, s.o) for i in range(12)]
        for x in (-1, 1): tube([(.11 * x, -.19, .0), (.13 * x, -.2, .3), (.16 * x, -.1, .5), (.16 * x, .1, .5), (.11 * x, .2, .05)], .02, D, s.f.spine)
    def tick(s, t, i=0):
        s.o.rotation_euler.y = .12 * sin(t * 1.5 + i * 2); f = s.f; f.pose("stand"); f.idle(t, i); f.mood("shock" if i else "happy"); f.leg(0, .2 + .25 * sin(t * 3 + i), .3); f.leg(1, .2 - .25 * sin(t * 3 + i), .3); [f.arm(j, .2, 2.5, .05, -.1) for j in (0, 1)]; f.look(.2 * sin(t + i), .1)


def cumulus(items): M = mat("#fbfaf6", 1); return [[rock(k * s, M, (x + dx * s, y, z + dz * s), None, (1.5, 1, .8), i * 5 + j, .5, 4) for j, (dx, dz, k) in enumerate(((0, 0, 1), (1.3, -.2, .7), (-1.3, -.25, .75), (.4, .5, .7)))] for i, (x, y, z, s) in enumerate(items)]


def smile(f, w=.062):
    """Broad smile instead of the round mouth."""
    o = tube([(w * k / 5, -.212 + .9 * (w * k / 5) ** 2, -.115 + .03 * (k / 5) ** 2) for k in range(-5, 6)], .0095, mat("#5b1f1c", .5), f.head); show(f.mouth, False); return f


# ------------------------------------------------------------------ shots
def s1():
    sky("morning", top="#4b83c6", horizon="#dfe3dc", cloud="#fffaf0", clouds=.6, side=-50, angle=30); W = paddocks(-60); S = Stack(); S.z0 = 0; cam = Cam(32)
    def f(t, d):
        u = t / d; W.location.y = 32 * t - 60; S.tick(t); S.fly(t, 1.5); steer(S.f, S.up, t, .3 * sin(t * 1.6), "scared", .25 * sin(t * 2.1), .12)
        cam.at(lerp((-9.0, -14.6, 1.0), (-4.4, -16.4, 4.2), ease(u)), lerp((1.0, -1.5, -1.3), (1.3, -1, -1.5), ease(u)), 34)
    return f


class Roo:
    """Kangaroo, 1.5 m high, looks towards -y. hop(t)."""
    def __init__(s, loc=(0, 0, 0), rot=0.0, scale=1.0):
        s.o = empty(None, loc, (0, 0, rot), scale); s.b = empty(s.o, (0, 0, .62)); C = mat("#a06a42", .85, grain=.3, scale=6); B = mat("#dcc3a0", .85); D = mat("#1a1310", .3)
        body([(-.06, .05, .05, .62), (-.02, .11, .11, .5), (.02, .16, .17, .3), (.1, .23, .26, .08), (.25, .2, .22, -.05), (.4, .1, .11, -.12)], C, s.b); ball(.15, B, (0, -.03, .12), parent=s.b, scale=(.9, .7, 1.4)); s.h = empty(s.b, (0, -.08, .74)); body([(-.24, .04, .04, -.03), (-.18, .065, .06, -.02), (0, .095, .1, .02), (.08, .05, .05, .03)], C, s.h); ball(.035, D, (0, -.24, -.02), parent=s.h)
        for x in (-1, 1): ball(.06, C, (.06 * x, .04, .2), (0, .25 * x, 0), s.h, (.55, .4, 2.0)); ball(.022, D, (.07 * x, -.08, .06), parent=s.h, seg=10); capsule(.03, (.13 * x, -.02, .42), (.1 * x, -.2, .25), C, s.b, .022)
        s.t = empty(s.b, (0, .35, -.1)); capsule(.09, (0, 0, 0), (0, .8, -.35), C, s.t, .03); s.l = []
        for x in (-1, 1): a = empty(s.b, (.17 * x, .12, -.05)); capsule(.12, (0, 0, 0), (0, -.2, -.25), C, a, .07); capsule(.05, (0, -.2, -.25), (0, .08, -.46), C, a, .04); capsule(.045, (0, .08, -.5), (0, -.3, -.53), C, a, .03); s.l.append(a)
    def hop(s, t, rate=1.9): p = (t * rate) % 1; j = 4 * p * (1 - p); s.b.location.z = .62 + .55 * j; s.b.rotation_euler.x = .45 - .25 * j; s.h.rotation_euler.x = -.4 + .2 * j; s.t.rotation_euler.x = .45 - .7 * j; [setattr(a.rotation_euler, "x", .55 * cos(p * 2 * pi) * (j > .05)) for a in s.l]


def s2():
    sky("morning", top="#4b83c6", horizon="#dfe3dc", cloud="#fffaf0", clouds=.6, side=-40, angle=28); outback(3); hut(11, 14, 5, (-13, 34, 0), .35, "#8a8f80"); hut(11, 14, 5, (14, 40, 0), -.3, "#8a8f80"); a = Anson((2.3, 8.2, 2.43), "N4876", gear=True); a.o.rotation_euler = (-.14, 0, .5); a.tick(.03, on=False); b = Anson((-9, 25, 2.43), "L9162", gear=True); b.o.rotation_euler = (-.14, 0, .5); b.tick(.1, on=False)
    f1 = Fig(**SUIT, hat="flight", hair="#4a2c18", scarf="#e6dcc2", loc=(-.35, -.1, 0), rot=.12); bk = empty(None, (0, 0, 0)); box((.36, .03, .25), mat("#3f5f8a", .7), (0, .02, 0), parent=bk); box((.17, .02, .22), mat("#f3eee0", .8), (-.088, -.005, 0), (0, 0, .12), bk); box((.17, .02, .22), mat("#f3eee0", .8), (.088, -.005, 0), (0, 0, -.12), bk); r = Roo((3, 14, 0), pi / 2 - .15, 1.3); fp = flagpole(("#d8742c", "#f0ead8", "#d8742c"), 6, (-4.2, 17, 0)); cam = Cam(38)
    def f(t, d):
        u = t / d; wave(fp, t); k = ramp(t, d * .55, d * .68); f1.pose("stand"); f1.mood("neutral" if k < .5 else "smug"); f1.idle(t); f1.look(.1 + .3 * k, .32 * (1 - k)); bpy.context.view_layer.update(); M = f1.spine.matrix_world; c = Vector((0, -.38, .2)); bk.location = M @ c; bk.rotation_euler = (-.7, pi, .12); bk.rotation_euler = (.75, 0, .12 + pi); f1.reach(0, M @ (c + Vector((-.17, 0, -.02)))); f1.reach(1, M @ (c + Vector((.17, 0, -.02))))
        r.o.location = (-3.3 + 1.55 * t, 5.0 + .3 * t, 0); r.hop(t); cam.at(lerp((-.9, -5.0, 1.5), (-.1, -4.1, 1.55), ease(u)), lerp((.1, 2, 1.6), (.0, 2, 1.55), ease(u)), 36)
    return f


def s3():
    sky("day", side=-45, angle=42, clouds=.5); W = paddocks(-70, seed=6); a = Anson((0, 0, 0), "N4876"); b = Anson(tuple(LOW), "L9162"); p1 = a.pilot(); p2 = b.pilot(hair="#c9a45a"); q = random.Random(2); M = [mat(c, .5, .2) for c in ("#d6a012", "#56663a", "#a9a68e", "#22201e")]; B = [(slab([(-.24, -.12), (.2, -.17), (.28, .13), (-.1, .22)], .02, M[i % 4], bevel=.003), Vector((q.uniform(-6, 6), q.uniform(-7, 1), q.uniform(-1, 6))), q.uniform(.6, 1.6)) for i in range(34)]; SP = [(ball(.06, GLOW("#ffc34a", 5), seg=6), Vector((q.uniform(-6, 6), q.uniform(0, 7), q.uniform(-4, 6)))) for _ in range(40)]; fl = lamp((1.5, -3.6, -1), 0, "#ffc060", .3); cam = Cam(30)
    def f(t, d):
        u = t / d; T = d * .735; h = t - T; k = ramp(t, 0, T); W.location.y = 34 * t - 50; j = .5 * math.exp(-3 * h) * sin(h * 21) if h > 0 else 0
        gap = (1 - clamp(t / T) ** 1.7); a.o.location = (0, 0, j * .5); a.o.rotation_euler = (.02, .2 * (1 - k) + .05 * sin(t * 1.5) + .1 * j, .03); b.o.location = Vector(LOW) + Vector((3.6 * gap, 8.0 * gap, -4.6 * gap + j * .3)); b.o.rotation_euler = (-.07 * gap, .24 * gap - .05 + .07 * j, .05 - .1 * gap); a.tick(t, 7.3 if h < 0 else 2.0, h < .05); b.tick(t)
        steer(p1, a, t, -.5 * (1 - k), "neutral" if h < 0 else "shock", -.5 * (1 - ramp(t, T * .8, T)), 0); steer(p2, b, t, .2, "neutral" if h < 0 else "shock", 0, -.3, 1)
        for i, (o, v, s) in enumerate(B): on = h > i * .006; o.hide_render = not on; g = max(0, h); o.location = Vector((1.9, -2.6 + (i % 3) * 1.4, -1.0)) + v * g + Vector((0, 5 * g * g, -4 * g * g)); o.rotation_euler = (g * 11 * s, g * 8, i)
        for i, (o, v) in enumerate(SP): o.hide_render = not 0 < h < .55; o.location = Vector((2.2, -3.8, -1.2)) + v * max(0, h)
        fl.data.energy = 3500 * math.exp(-9 * h) if h > 0 else 0; s = shake(t, .22) * math.exp(-4 * h) if h > 0 else 0
        cam.at(lerp((6.5, -21, 1.5), (6.6, -15.5, .6), ease(u)) if s == 0 else [x + s for x in lerp((6.5, -21, 1.5), (6.6, -15.5, .6), ease(u))], lerp((3.0, 2, -2.6), (1.3, -1, -1.0), ease(u)), 32)
    return f


def s4():
    sky("day", side=40, angle=38, clouds=.5); W = paddocks(-70, seed=8); S = Stack(); S.z0 = 0; cam = Cam(34)
    def f(t, d):
        u = t / d; W.location.y = 32 * t - 40; S.tick(t); S.fly(t, .7); S.low.turret.rotation_euler.z = .1 * sin(t * 13); steer(S.f, S.up, t, 0, "shock", .6)
        cam.at(lerp((5.9, 5.2, 1.9), (9.5, 11.5, 4.4), ease(u)), lerp((1.2, .4, -.45), (1.1, 1.2, -.9), ease(u)), 34)
    return f


def s5():
    sky("morning", top="#4b83c6", horizon="#dfe3dc", cloud="#fffaf0", clouds=.6, side=-35, angle=34); W = paddocks(-65, seed=5); S = Stack(glass=False); S.z0 = 0; cam = Cam(34)
    def f(t, d):
        u = t / d; W.location.y = 32 * t - 70; S.tick(t); S.fly(t, .5); y = -.85 * ramp(t, .2, .5) * (1 - ramp(t, 1.0, 1.25)) + .95 * ramp(t, 1.0, 1.25) * (1 - ramp(t, d * .48, d * .56)); v = ramp(t, d * .38, d * .72); steer(S.f, S.up, t, .1 * sin(t * 5), "scared", y * .8 + .3 * v, .05 + .45 * v)
        cam.at(lerp((-3.3, -7.9, 1.3), (5.6, -11.5, -1.2), v), lerp((-1.2, -3.2, .0), (2.2, -4.2, -1.75), v), 32)
    return f


def s6():
    sky("day", side=-50, angle=40, clouds=.45); W = paddocks(-85, seed=9); S = Stack((0, 6, 10.5)); S.z0 = 10.5; CH = [Chute((0, 0, 0), r, 1.0, hair=h, scarf=c) for r, h, c in ((.2, "#3a2618", None), (-.2, "#7a3a1c", None), (.05, "#c9a45a", None))]; fa = [Fig(**SUIT, hat="flight", hair=h) for h in ("#3a2618", "#7a3a1c", "#c9a45a")]; PK = [box((.34, .2, .4), mat("#9a9468", .9), (0, .26, .25), parent=x.spine, bevel=.05) for x in fa]; cumulus(((-32, 75, 2, 7), (34, 95, 14, 9), (-10, 130, 34, 10))); cam = Cam(32); E = [(-.9, 7.6, 8.6), (2.1, 6.9, 6.9), (.4, 2.2, 6.4)]; T = (.05, .75, 1.45); X = [(-3.1, 0, 0), (3.2, 5, 0), (.3, -3, 0)]
    def f(t, d):
        u = t / d; W.location.y = 22 * t - 60; S.tick(t); S.fly(t); S.o.location.y = 6 - 1.6 * t; S.o.location.x = -.6; steer(S.f, S.up, t, 0, "scared", -.3, .3)
        for i in range(3):
            e = t - T[i]; op = .62; g = min(max(e, 0), op); z = E[i][2] + 1.5 - 2.6 * g - 15 * g * g; m = ramp(e, 0, 1.5); x = lerp(E[i][0] - .6, X[i][0], m); y = lerp(E[i][1], X[i][1], m); fl = 0 < e < op; show(fa[i].root, fl); show(CH[i].o, e >= op)
            fa[i].root.location = (x, y, z - .8); fa[i].pose("stand"); fa[i].mood("scared"); [fa[i].arm(j, .4, 1.6 + .5 * sin(t * 16 + j * 2), .3) for j in (0, 1)]; [fa[i].leg(j, .7 * sin(t * 13 + j * 3), .6) for j in (0, 1)]; fa[i].hip.rotation_euler = (.5 * sin(e * 3), .4 * e, 0); fa[i].idle(t, i)
            if e >= op: k = back(clamp((e - op) / .38)); CH[i].c.scale = (.25 + .75 * k, .25 + .75 * k, 1); CH[i].o.location = (x, y, z - .8 - .55 * (e - op)); CH[i].tick(t, i)
        cam.at(lerp((-3.2, -17.5, 1.2), (-1.5, -20.5, .6), ease(u)), lerp((-.2, 1, 6.4), (.1, 1, 4.3), ease(u)), 31)
    return f


def s7():
    sky("morning", top="#4b83c6", horizon="#dfe3dc", cloud="#fffaf0", clouds=.6, side=30, angle=32); W = paddocks(-60, seed=12); S = Stack(glass=False); S.z0 = 0; cam = Cam(42); cumulus(((-60, 120, 30, 13), (-95, 130, 52, 12), (-38, 150, 62, 11))); was = set(S.f.head.children); smile(S.f, .075); sm = [o for o in S.f.head.children if o not in was][0]
    def f(t, d):
        u = t / d; W.location.y = 32 * t - 80; S.tick(t); a = .33 * sin(max(0, t - d * .32) * 2.6) * ramp(t, d * .3, d * .45); S.fly(t, .4); S.o.rotation_euler.y += a * .55; k = ramp(t, d * .42, d * .55); steer(S.f, S.up, t, a * 1.0, "shock" if k < .5 else "happy", .62 - .2 * k + .2 * sin(t * 2.6) * k, .02); show(sm, k > .5); show(S.f.mouth, k <= .5)
        cam.at(lerp((3.7, -4.9, 1.25), (2.75, -4.45, .95), ease(u)), lerp((.25, -2.7, .36), (.28, -2.65, .4), ease(u)), 40)
    return f


def s8():
    sky("golden", side=-50, angle=26, clouds=.5); outback(5, 30); farmhouse((-3.6, 13, 0), .22); fence(-30, 30, 6.2); S = Stack((0, 30, 15)); g = Fig(coat="#7f93a8", pants="#5a4a38", hat="straw", hatc="#b9975a", stache="#8f8d86", hair="#8f8d86", loc=(-.75, 1.2, 0), rot=pi - .5); w = Fig(coat="#a8483a", pants="#4a5a78", hair="#c9a45a", loc=(.42, 1.0, 0), rot=pi + .7, scale=.74); sh = [Sheep((x, y, 0), r) for x, y, r in ((3.0, 8.6, 1.2), (4.6, 10.5, -1), (1.9, 3.0, .7))]; cam = Cam(32)
    def f(t, d):
        u = t / d; S.tick(t); S.o.location = (lerp(10, -7, u), 33 - 5 * sin(u * pi), 14.5 - 1.2 * u + .2 * sin(t * 2)); S.o.rotation_euler = (.02, .22 + .03 * sin(t * 2), -1.15 - .5 * u); steer(S.f, S.up, t, .3, "neutral", -.4, .3)
        y = -.62 * (S.o.location.x - 0) / 25
        for i, x in enumerate((g, w)): x.pose("stand"); x.mood("shock"); x.idle(t, i); x.look(-.5 * (S.o.location.x / 12), -.35)
        g.arm(1, 2.4, .5, .1); w.arm(0, 2.3, .3, .05); [s.stand(t, i) for i, s in enumerate(sh)]; cam.at(lerp((.5, -7.2, 1.5), (-.2, -6.2, 1.35), ease(u)), lerp((.6, 12, 5.4), (-.2, 12, 5.0), ease(u)), 29)
    return f


def s9():
    sky("golden", side=-60, angle=26, clouds=.5); outback(8, 40); farmhouse((-24, 62, 0), .3); fence(-60, 60, 50); S = Stack(); q = random.Random(4); DU = mat("#c9b48a", 1, alpha=.3); D = [(rock(1, DU, seed=i, detail=3, rough=.25), q.uniform(-1.4, 1.4), q.uniform(0, 1), q.uniform(.7, 1.3)) for i in range(0)]; C = [(box((.17, .12, .09), mat(("#6b5138", "#7a8440", "#8a6a48")[i % 3], .95)), (-2.45, 0, 2.45)[i % 3] / 3 + q.uniform(-.25, .25), q.uniform(0, 1), q.uniform(2, 5)) for i in range(80)]; tr = [box((.9, 1, .03), mat("#6b5138", .95, grain=.5, scale=1), (1.35 + x, 0, .012), bevel=0) for x in (-2.45, 0, 2.45)]; sh = [Sheep((x, y, 0), r) for x, y, r in ((-4.6, -6.5, -1.3), (-3.3, -9, -1.0), (6.2, -7, 1.3), (-2.0, -5, -1.2))]; cam = Cam(30)
    def pos(t, d): T = d * .78; k = clamp(t / T); return 30 * (1 - k) ** 2 - 2
    def f(t, d):
        u = t / d; T = d * .78; y = pos(t, d); v = clamp(1 - t / T); td = d * .13; air = 1.9 * (1 - ramp(t, -.3, td)); S.o.location = (-1.0, y, S.REST + air + .1 * abs(sin(t * 14)) * v); S.o.rotation_euler = (-.03 * (1 - ramp(t, 0, td)) + .012 * sin(t * 19) * v, .03 * sin(t * 11) * v, .16 - .28 * ramp(t, td, T)); S.tick(min(t, td), on=t < td, smoke=.6); S.sm.tick(t, .6); steer(S.f, S.up, t, .2 * sin(t * 15) * v, "scared" if t < T else "shock", 0, .05)
        for i, o in enumerate(tr): y0 = pos(td, d) + 3; L = max(.05, y0 - y); o.scale.y = L; o.location.y = y + L / 2 - 1
        for o, x, p, k in D: a = (t * .8 + p) % 1; b = t - a / .8; on = b > td and b < T; o.hide_render = not on; yy = pos(max(0, b), d) + 1.5; o.location = (.35 + x * 3.4 * (.7 + a), yy, .2 + 1.3 * a); o.scale = (1.5 * (z_ := k * (.45 + 1.7 * a) * (1 - a) ** .4 * (.35 + .8 * clamp(1 - b / T))), 1.5 * z_, .8 * z_)
        for o, x, p, k in C: a = (t * 1.5 + p) % 1; b = t - a / 1.5; o.hide_render = not (b > td and b < T * .9); o.location = (.35 + x * 3 * (1 + a), pos(max(0, b), d) - 3.5 - 3 * a, k * 2.2 * a * (1 - a) * 1.6); o.rotation_euler = (a * 9, a * 7, k)
        for i, s in enumerate(sh): g = max(0, t - .25 - .1 * i); s.run(t, i) if g > 0 else s.stand(t, i); si = -1 if i != 2 else 1; s.o.location.x = ((-4.6, -3.3, 6.2, -2.0)[i]) + si * 3.4 * g; s.o.location.y = (-6.5, -9, -7, -5)[i] - 2.0 * g; s.o.rotation_euler.z = si * 1.05
        j = shake(t, .05) * v * (t > td); cam.at([a + j for a in lerp((-5.0, -14.5, 1.3), (-4.4, -17, 2.4), ease(u))], lerp((-.6, 6, 2.6), (.2, 0, 2.4), ease(u)), 31)
    return f


def s10():
    sky("morning", top="#4b83c6", horizon="#dfe3dc", cloud="#fffaf0", clouds=.6, side=-45, angle=30); outback(6, 34); S = Stack((-1.0, 12, 0), pilot=False); S.o.location.z = S.REST; S.o.rotation_euler = (-.01, .0, .55); S.tick(.04, on=False, smoke=0); a = Fig(**SUIT, hair="#4a2c18", hat="flight", scarf="#e6dcc2", loc=(-.62, 0, 0), rot=.42); b = Fig(coat=BLUE, hat="officer", hatc="#2b3854", stache="#77756f", hair="#77756f", belt=True, buttons=True, tie="#14161c", loc=(.66, .05, 0), rot=-.45); nb = empty(None); box((.2, .02, .27), mat("#f4efdf", .8), parent=nb); box((.22, .025, .29), mat("#5a3326", .6), (0, .012, 0), parent=nb); pn = empty(b.hand[0], (0, -.05, .0)); capsule(.01, (0, 0, -.02), (0, -.02, .12), mat("#c8372d", .4), pn); mg = [Fig(coat=BLUE, hat="tommy" if i == 9 else None, hair=h, loc=(x, y, 0), rot=pi + r) for i, (x, y, r, h) in enumerate(((-2.9, 7.0, .4, "#3a2618"), (3.5, 6.4, -.3, "#7a3a1c")))]; cam = Cam(40)
    def f(t, d):
        u = t / d; k = ramp(t, d * .5, d * .6); a.pose("stand"); a.idle(t); a.mood("neutral" if k < .5 else "smug"); a.look(.35, .0, -.1 * k); a.talk(t); [a.arm(i, .45 * k + .1, .12 + .5 * k, .25 + 1.0 * k, -.8 * k) for i in (0, 1)]; a.spine.location.z = .035 * k
        if k < .5: a.arm(1, .1 + .9 * ramp(t, .2, .5), .15, .4, -.2)
        b.pose("stand"); b.idle(t, 2); b.mood("neutral" if k < .6 else "shock"); b.look(-.35, .28 * (1 - k)); bpy.context.view_layer.update(); M = b.spine.matrix_world; c = Vector((.1, -.36, .24)); nb.location = M @ c; nb.rotation_euler = (-.7, 0, -.45 + pi); nb.rotation_euler = (.75, 0, -.45 + pi); b.reach(1, M @ (c + Vector((.08, .02, -.06)))); b.reach(0, M @ (c + Vector((-.06 + .03 * sin(t * 12) * (k < .5), -.05, .06))))
        [(m.pose("hipshands"), m.idle(t, i), m.look(.3 * sin(t + i), -.3)) for i, m in enumerate(mg)]; cam.at(lerp((.25, -5.1, 1.55), (0, -4.1, 1.5), ease(u)), lerp((0, 1, 1.75), (0, 1, 1.55), ease(u)), 38)
    return f


def paper(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Newspaper with a drawing of the two planes, no readable words."""
    e = empty(parent, loc, rot, scale); K = mat("#2a2724", .9); box((.5, .012, .66), mat("#ece5d0", .9), parent=e, bevel=0); box((.44, .014, .035), K, (0, -.002, .27), parent=e, bevel=0); box((.44, .014, .2), mat("#b9b3a2", .9), (0, -.002, .11), parent=e, bevel=0)
    for dx, dz in ((.02, .14), (-.03, .085)): slab([(-.17, 0), (-.1, .022), (.1, .018), (.14, .05), (.16, .05), (.16, 0), (-.1, -.018)], .018, K, (dx, -.003, dz), parent=e, bevel=0)
    boxes([((.13, .014, .009), (x, -.002, -.03 - i * .024)) for x in (-.155, 0, .155) for i in range(11)], mat("#6f6a60", .9), e); return e


def s11():
    room((5.6, 5, 6.2), "#a7ad96", "#7a5a3a"); area((-2.2, -3.2, 3.6), (0, 0, 1), 330, "#ffe6c0", 2); area((2.8, -3.4, 2.4), (0, 1, 1), 110, "#cfe0ff", 3); window((-1.35, 2.43, 2.45), 1.0, 1.2, "#a9cbe6", 2.0); I = mat("#3f4a52", .5, .4); bx, by = .25, .95
    for x in (-1, 1): [cyl(.035, h, I, (bx + x * 1.25, by + y * .5, h / 2), parent=None) for y in (-1, 1) for h in ((1.15 if x > 0 else .8),)]; [tube([(bx + x * 1.25, by - .5, z), (bx + x * 1.25, by + .5, z)], .025, I) for z in ((.6, .85, 1.12) if x > 0 else (.55, .78))]
    box((2.5, 1.0, .16), mat("#d9d2bd", .9, bump=.3, scale=10), (bx, by, .42), bevel=.06); box((1.7, 1.04, .1), mat("#6f7f92", .95, bump=.5, scale=14), (bx - .35, by, .51), bevel=.04); rock(.26, mat("#efeadb", .95), (bx + .95, by, .58), None, (.8, 1.5, .5), 2, .15, 3)
    a = Fig(coat=BLUE, pants=BLUE, hair="#4a2c18", tie="#14161c", buttons=True, belt=BLUE, loc=(-.38, .62, .1), rot=.15); L = mat("#dceaf6", .7, emit=.15)
    for i in range(3):
        for s_ in (0, 1): [slab([(-.05, .035), (0, -.015), (.05, .035), (.05, .06), (0, .01), (-.05, .06)], .02, L, (.067 * sin(w_ * pi / 2), -.067 * cos(w_ * pi / 2), -.07 - .042 * i), (0, 0, w_ * pi / 2), a.sh[s_]) for w_ in range(4)]; 
    g = Fig(coat=BLUE, hat="officer", hatc="#2b3854", stache="#5a3a22", belt="#e9e4d4", buttons=True, loc=(.98, .0, 0), rot=-.6); pp = paper(None); paper(None, (.05, 2.43, 2.5), (0, .03, 0), 1.35); was = set(a.head.children); smile(a, .07); sm = [o for o in a.head.children if o not in was][0]; tl = [box((.022, .01, .17), mat("#f2efe4", .9), (.95 + (i % 5) * .07 + (i // 5) * .0, 2.44, 2.85 - (i // 5) * .27), bevel=0) for i in range(14)]; table(.6, .45, .55, (-1.75, .8, 0)); cyl(.07, .13, mat("#e9e6dc", .4, coat=.4), (-1.75, .75, .65)); cam = Cam(40)
    def f(t, d):
        u = t / d; a.pose("sit"); a.idle(t); k = ramp(t, d * .28, d * .38); n = ramp(t, d * .68, d * .76); a.mood("happy" if k < .5 else "sad" if n < .5 else "smug"); show(sm, k < .5 or n > .5); show(a.mouth, k >= .5 and n <= .5); a.look(-.1 + .55 * k * (1 - n) - .1 * n, .05 + .0 * n); bpy.context.view_layer.update(); M = a.spine.matrix_world; c = Vector((0, -.4, lerp(-.02, .12, n))); pp.location = M @ c; pp.rotation_euler = (-.5 + .25 * n, 0, .05); a.reach(0, M @ (c + Vector((-.25, 0, -.02)))); a.reach(1, M @ (c + Vector((.25, 0, -.02)))); pp.scale = (.9,) * 3
        for i, o in enumerate(tl): o.hide_render = t < d * .36 + i * d * .024
        g.pose("hipshands" if k > .3 else "stand"); g.mood("angry"); g.idle(t, 2); g.look(-.3, .1); cam.at(lerp((.1, -5.0, 1.8), (.2, -4.3, 1.65), ease(u)), lerp((.15, .8, 1.3), (.22, .8, 1.22), ease(u)), 37)
    return f


SHOTS = [
    ("In 1940, two planes got stuck together in midair. And one man flew them both.", s1, {"big": "1940", "sfx": [("engine", 0, .8), ("wind", 0, .6), ("hit", 0, .8)], "hold": .1}),
    ("Leonard Fuller was twenty-two, and still learning to fly, in Australia.", s2, {"full": True, "sfx": [("wind", 0, .25), ("steps", .1, .3, 1.5)]}),
    ("In a turn, he lost sight of the plane below him. Then came the bang.", s3, {"full": True, "sfx": [("engine", 0, .8), ("wind", 0, .4)], "hold": .5}),
    ("Its gun turret jammed into his wing. They were locked together.", s4, {"sfx": [("engine", 0, .6), ("wind", 0, .7), ("crack", .3, .6)]}),
    ("Both of Fuller's engines were dead. But the plane underneath was still pulling.", s5, {"full": True, "sfx": [("wind", 0, .8), ("engine", 1.9, .9)]}),
    ("The three other men jumped, and all of them survived. Fuller stayed.", s6, {"full": True, "cy": 1500, "sfx": [("wind", 0, .8), ("engine", 0, .4), ("whoosh", .05, .5), ("flap", .6, .6, .4), ("whoosh", .75, .5), ("flap", 1.35, .6, .4), ("whoosh", 1.45, .5), ("flap", 2.05, .6, .4)]}),
    ("He had noticed something crazy. With his own controls, he could steer both planes.", s7, {"sfx": [("wind", 0, .6), ("engine", 0, .5), ("ding", 2.0, .4)]}),
    ("He flew five miles like that, circled a farmhouse, and picked an empty field.", s8, {"big": "5 MILES", "big_at": .5, "sfx": [("engine", 0, .9), ("wind", 0, .3)]}),
    ("They hit the grass, slid two hundred yards, and stopped. Still stacked.", s9, {"full": True, "exposure": .2, "big": "200 YARDS", "big_at": 1.0, "sfx": [("engine", 0, .6, 1.8), ("hit", .45, .9), ("rumble", .45, 1.0, 2.4)]}),
    ("He told the inspector he'd just followed the rules. \"She was pretty heavy on the controls, though.\"", s10, {"sfx": [("wind", 0, .3), ("pop", 2.9, .3)]}),
    ("The air force made him a sergeant. And confined him to barracks for two weeks. He had talked to the newspapers.", s11, {"big": "14 DAYS", "big_at": 2.0, "sfx": [("ding", .6, .5), ("hit", 2.0, .6), ("type", 2.2, .4, 1.4)], "hold": .5}),
]
