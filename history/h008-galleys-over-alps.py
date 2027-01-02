from studio import *
from mathutils import noise

RED, CREAM = "#a8231f", "#efe3c6"
VEN = lambda: mat(RED, .8)
LIFT = 1.44                                  # height of the waterline of a galley on its cradle above the road


# ---------------------------------------------------------------- tools: baking, walking copies, mountains
def bake(e, keep=False):
    """Like freeze(), but keeps all colours of every part."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); ms = []; todo = [e]; seen = []
    while todo:
        o = todo.pop(); todo += list(o.children); seen.append(o)
        if o.type not in ("MESH", "CURVE", "FONT") or o.hide_render: continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); mm = list(o.data.materials); n = len(bm.faces); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        for m in mm:
            if m not in ms: ms.append(m)
        for f in bm.faces[n:]: f.material_index = ms.index(mm[min(f.material_index, len(mm) - 1)])
        if o.matrix_world.determinant() < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[n:])
    me = bpy.data.meshes.new("baked"); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in ms]
    if not keep: [bpy.data.objects.remove(o) for o in seen]
    return link(bpy.data.objects.new("baked", me))


class Flip:
    """Walking copies for big crowds: n baked phases of one figure, add() puts cheap copies in, tick(t) changes their phase."""
    def __init__(s, root, anim, period, n=8):
        s.T = period; s.p = []; s.m = []
        for k in range(n): anim(period * k / n); b = bake(root, True); s.m.append(b.data); bpy.data.objects.remove(b)
        show(root, False)
    def add(s, loc, rot=(0, 0, 0), phase=0.0, scale=1, parent=None): o = link(bpy.data.objects.new("f", s.m[0]), parent, loc, rot, scale); s.p.append((o, phase)); return o
    def tick(s, t):
        for o, ph in s.p: o.data = s.m[int(((t / s.T + ph) % 1) * len(s.m))]


def ALP(snow=46, steep=.8, grass="#6f8a3c", grass2="#4c6a2c", rock_="#9a938a"):
    """Mountain: meadow where it is flat, rock where it is steep, snow above the given height."""
    key = ("alp", snow, steep, grass)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new("alp"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .95; g = N.new("ShaderNodeNewGeometry"); sn = N.new("ShaderNodeSeparateXYZ"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Normal"], sn.inputs[0]); L.new(g.outputs["Position"], sp.inputs[0])
    def no(scale, det=5): n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = det; L.new(g.outputs["Position"], n.inputs["Vector"]); return n.outputs[0]
    def rng(x, a, c): r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value = a; r.inputs[2].default_value = c; L.new(x, r.inputs[0]); return r.outputs[0]
    def mix(f, a, c):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L.new(f, x.inputs[0])
        for i, v in ((6, a), (7, c)):
            if isinstance(v, str): x.inputs[i].default_value = srgb(v)
            else: L.new(v, x.inputs[i])
        return x.outputs[2]
    def add(a, c, k): q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY_ADD"; L.new(a, q.inputs[0]); q.inputs[1].default_value = k; L.new(c, q.inputs[2]); return q.outputs[0]
    gr = mix(rng(no(.5), .4, .62), grass, grass2); ro = mix(rng(no(.07), .3, .75), rock_, "#7d786f"); z = add(no(.07), sn.outputs[2], .35); c = mix(rng(z, steep + .13, steep + .22), ro, gr); h = add(no(.06), sp.outputs[2], 26); c = mix(rng(h, snow + 12, snow + 15), c, "#f4f7fb"); L.new(c, b.inputs["Base Color"])
    bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .5; bu.inputs["Distance"].default_value = .25; L.new(no(1.3), bu.inputs["Height"]); L.new(bu.outputs[0], b.inputs["Normal"]); MATS[key] = m; return m


def ridge(x, y, seed=0, f=.011): return noise.ridged_multi_fractal(Vector((x * f, y * f, seed * 3.7)), 1.0, 2.1, 6, 1.0, 2.0)


def land(h, x=(-170, 170), y=(-40, 300), n=(170, 190), material=None, px=2.0, py=1.7, y0=None):
    """Terrain from the function h(x, y), fine near x = 0 and y = y0, coarse far away."""
    y0 = y[0] if y0 is None else y0; bm = bmesh.new(); rows = []
    for j in range(n[1] + 1):
        v = j / n[1]; yy = y0 + (y[1] - y0) * v ** py if y0 == y[0] else y0 + (lambda w: (abs(w) ** py) * ((y[1] - y0) if w > 0 else (y[0] - y0)))(v * 2 - 1)
        rows.append([])
        for i in range(n[0] + 1): u = i / n[0] * 2 - 1; xx = (abs(u) ** px) * (x[1] if u > 0 else x[0]); rows[-1].append(bm.verts.new((xx, yy, h(xx, yy))))
    for a, b in zip(rows, rows[1:]):
        for i in range(n[0]): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    HILL[0] = h; return _o(bm, material or ALP())


def _o(bm, m):
    me = bpy.data.meshes.new("land"); bm.normal_update(); bm.to_mesh(me); bm.free(); [setattr(p, "use_smooth", True) for p in me.polygons]; me.materials.append(m); return link(bpy.data.objects.new("land", me))


def cypress(h=6.0, loc=(0, 0, 0), seed=0): e = empty(None, loc, (0, 0, seed)); cyl(h * .025, h * .14, WOOD("#5b3d25"), (0, 0, h * .07), parent=e, seg=8); lathe([(0, h * .08), (h * .085, h * .14), (h * .105, h * .35), (h * .08, h * .65), (h * .035, h * .88), (0, h)], mat("#2c4a2b", .95, grain=.6, scale=4, bump=1), parent=e, seg=12); return e


def olive(h=4.0, loc=(0, 0, 0), seed=0):
    e = empty(None, loc, (0, 0, seed)); W = WOOD("#6e6252"); q = random.Random(seed); tube([(0, 0, -.2), (.05 * h, 0, .18 * h), (-.02 * h, .03 * h, .36 * h), (.03 * h, 0, .55 * h)], h * .06, W, e); [tube([(0, 0, .32 * h), (x * h * .14, y * h * .1, .48 * h), (x * h * .25, y * h * .2, .62 * h)], h * .03, W, e) for x, y in ((1, .3), (-1, -.2), (.2, 1))]; L = mat("#7f8f5e", .95, grain=.6, scale=3, bump=1, color2="#56683f")
    for i in range(8): rock(h * q.uniform(.15, .22), L, (h * q.uniform(-.28, .28), h * q.uniform(-.24, .24), h * q.uniform(.6, .88)), e, scale=(1.2, 1.1, .8), seed=seed * 9 + i, detail=3)
    return e


def grove(h, n=40, area=(-60, 60, 10, 110), seed=1, free=9, kinds=(cypress, olive), size=(4, 7), water=None):
    """Trees of Lake Garda on the terrain h, |x| < free stays empty, nothing below the height water."""
    q = random.Random(seed); P = [bake(k(1.0, (0, 0, 0), i + 1)) for k in kinds for i in range(2)]; [show(p, False) for p in P]; k = 0
    while k < n:
        x, y = q.uniform(*area[:2]), q.uniform(*area[2:])
        if abs(x) < free: x += math.copysign(free, x)
        z = h(x, y); k += 1
        if water is not None and z < water + .4: continue
        o = copy(q.choice(P), (x, y, z - .1), (0, 0, q.uniform(0, 6)), q.uniform(*size)); show(o, True)


# ---------------------------------------------------------------- flags, galley, oxen, people
class Banner:
    """Waving flag along +y from its pole. kind: ven (red and gold) or mil (white with the blue snake of Milan)."""
    def __init__(s, parent, loc, size=(2.4, 1.3), kind="ven", rot=0.0, pole=0.0, hang=False):
        s.w, s.h = size; s.n, s.k = (26, 14) if kind == "ven" or size[0] < 1 else (132, 80); s.hang = hang; me = bpy.data.meshes.new("b"); n, k = s.n, s.k; me.from_pydata([(0, i, j) for i in range(n + 1) for j in range(k + 1)], [], [(i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j) for i in range(n) for j in range(k)])
        [me.materials.append(m) for m in ((mat(RED, .8), mat("#dfa92f", .6)) if kind == "ven" else (mat("#f0eee6", .8), mat("#2c5fa5", .7)))]
        for f, p in enumerate(me.polygons):
            i, j = f // k, f % k; u, v = (i + .5) / n, (j + .5) / k; p.use_smooth = True
            if kind == "ven": on = min(u, v, 1 - v) < .07 or u > .95 or (abs((u - .5) * 1.5) + abs(v - .5) < .27 and abs((u - .5) * 1.5) + abs(v - .5) > .12)
            else: a, b = (v, u) if not hang else (u, v); on = abs((b - .5) - .2 * sin(a * 11)) < .075 and .1 < a < .9 or math.hypot((b - .5) - .2 * sin(9.6), a - .88) < .1
            p.material_index = int(on)
        s.o = link(bpy.data.objects.new("b", me), parent, loc, (0, 0, rot)); s.ph = loc[0] + loc[1]; s.tick(0)
        if pole: cyl(min(.045, s.h * .05), pole, WOOD("#6d4a2c"), (loc[0], loc[1], loc[2] + s.h / 2 + .15 * (s.h > .5) + .01 - pole / 2), parent=parent, seg=10); ball(min(.09, s.h * .09), GOLD(), (loc[0], loc[1], loc[2] + s.h / 2 + .15 + .05 * (s.h > .5)), parent=parent, seg=12)
    def tick(s, t):
        k = s.k + 1
        for i in range(s.n + 1):
            u = i / s.n; a = t * 7 - u * 6 + s.ph; x = .16 * s.w * u ** .8 * sin(a) * .7
            for j in range(k): s.o.data.vertices[i * k + j].co = (x + .03 * sin(a + j * 7 / s.k), u * s.w * .96, (j / s.k - .5) * s.h - .12 * s.w * u * u + .04 * u * sin(a * .7 + 1))
        s.o.data.update()


class Galley:
    """Venetian war galley, 20 m long, bow towards -y, waterline z = 0. o moves it. cradle: timber frame for the road. rig(turn, open, wind): yard turned by turn (0 = along the ship, pi/2 = across), sail open from 0 (rolled up) to 1,
    wind = depth of the belly (> 0 towards the stern when the yard is across). row(t) moves the oars, tick(t) the flag. kind: ven or mil."""
    def __init__(s, loc=(0, 0, 0), rot=0.0, scale=1.0, kind="ven", cradle=False, oars=False, parent=None, mast=True, hull="#7a4c29"):
        e = s.o = empty(parent, loc, (0, 0, rot), scale); H = mat(hull, .6, grain=.7, scale=1.6, bump=.25, coat=.15); D = WOOD("#a8794a"); K = mat(RED if kind == "ven" else "#2c5fa5", .55, coat=.2); G = mat("#dfa92f", .4, .3)
        st = s.st = [(-10, .07, 1.5, .6), (-9.2, .5, 1.35, .05), (-7.4, 1.1, 1.15, -.45), (-4, 1.6, 1.0, -.75), (1, 1.72, 1.0, -.78), (5, 1.5, 1.1, -.65), (7.6, 1.12, 1.45, -.3), (9.2, .78, 2.0, .35), (10.2, .5, 2.7, 1.3)]
        s.hull = loft([[(-w, y, d), (-w * 1.02, y, k + (d - k) * .62), (-w * .8, y, k + (d - k) * .26), (-w * .3, y, k + .04), (0, y, k), (w * .3, y, k + .04), (w * .8, y, k + (d - k) * .26), (w * 1.02, y, k + (d - k) * .62), (w, y, d)] for y, w, d, k in st], H, parent=e)
        s.deck = loft([[(-w * .96, y, d - .06), (w * .96, y, d - .06), (w * .96, y, d + .02), (-w * .96, y, d + .02)] for y, w, d, k in st], D, parent=e, smooth=False)
        for x in (-1, 1):
            tube([(x * (w + .02), y, d) for y, w, d, k in st], .075, K, e); tube([(x * (w * 1.02 + .015), y, k + (d - k) * .64) for y, w, d, k in st], .05, G, e); tube([(x * (w * .96 + .02), y, k + (d - k) * .45) for y, w, d, k in st[1:]], .045, K, e)
            box((.13, 12.6, .15), K, (x * 2.25, -.9, 1.3), parent=e); boxes([((.75, .1, .1), (x * 1.9, -6.8 + i * 1.07, 1.18)) for i in range(12)], D, e)
            for i in range(11): box((.05, .62, .5), K if i % 2 else mat(CREAM, .7), (x * 2.33, -6.2 + i * 1.07, 1.42), (0, x * .1, 0), e, .02); cyl(.1, .07, G, (x * 2.37, -6.2 + i * 1.07, 1.42), (0, pi / 2, 0), e, seg=12)
        boxes([((3.0 - .03 * i * i * .0, .26, .07), (0, -5.8 + i * 1.07, 1.28)) for i in range(11)], D, e); box((.62, 13.5, .16), WOOD("#8a5f34"), (0, -.6, 1.28), parent=e)
        capsule(.15, (0, -9.4, 1.35), (0, -12.6, 1.95), H, e, .06); ball(.13, G, (0, -12.65, 1.96), parent=e, seg=14); box((1.9, 1.7, .12), D, (0, -7.9, 1.6), parent=e); boxes([((.07, 1.7, .3), (x * .95, -7.9, 1.78)) for x in (-1, 1)], K, e)
        for x in (-1, 1): ball(.19, mat("#f4f0e4", .4), (x * .36, -9.42, 1.02), (0, 0, x * .5), e, (.45, 1, .8), 16); ball(.09, mat("#191512", .3), (x * .44, -9.52, 1.02), (0, 0, x * .5), e, (.5, 1, 1), 12)
        n = 14; cv = []
        for y, r, z in ((6.3, .98, 1.55), (7.6, 1.02, 1.85), (9.0, .92, 2.3), (9.9, .7, 2.75)): cv.append([(r * cos(pi * i / n), y, z + 1.15 * r * sin(pi * i / n) + .15) for i in range(n + 1)] + [((r - .05) * cos(pi * i / n), y, z + 1.15 * (r - .05) * sin(pi * i / n) + .15) for i in range(n, -1, -1)])
        loft(cv, K, parent=e); [tube([(p[0] * 1.02, p[1], p[2] + .02) for p in c[:n + 1]], .04, G, e) for c in cv]; ball(.16, mat("#ffd98a", .3, emit=1), (0, 10.5, 3.5), parent=e); cyl(.04, .9, G, (0, 10.45, 3.0), parent=e); cyl(.2, .1, G, (0, 10.5, 3.7), parent=e, r2=.02)
        s.flag = Banner(e, (0, 9.9, 5.0), (2.6, 1.4), kind, pole=3.2); s.kind = kind; s.mast = None
        if mast:
            s.top = 10.2; cyl(.17, 9.6, WOOD("#8f6a42"), (0, -1.6, 5.6), parent=e, r2=.11, seg=14); lathe([(.14, 0), (.42, .12), (.46, .6), (.4, .6), (.36, .16), (0, .14)], K, (0, -1.6, 9.5), parent=e, seg=16); s.pen = Streamer(RED if kind == "ven" else "#2c5fa5", 16, .34, 3.0) if kind else None; s.yr = empty(e, (0, -1.6, 0)); s.A, s.B = Vector((0, -6.6, 3.9)), Vector((0, 6.8, 11.4))
            [tube([(0, -1.6, 9.39), (x * 1.62, -1.6 + y, 1.1)], .022, mat("#4a3a28"), e) for x in (-1, 1) for y in (-.5, 1.2, 2.6)]; s.mast = s.yr; capsule(.085, s.A + Vector((-.16, 0, 0)), s.B + Vector((-.16, 0, 0)), WOOD("#8f6a42"), s.yr, .06)
            a, b = s.m = (22, 10); me = bpy.data.meshes.new("sail"); me.from_pydata([(0, i, j) for i in range(a + 1) for j in range(b + 1)], [], [(i * (b + 1) + j, i * (b + 1) + j + 1, (i + 1) * (b + 1) + j + 1, (i + 1) * (b + 1) + j) for i in range(a) for j in range(b)])
            [me.materials.append(m) for m in (mat(CREAM, .9, grain=.12, scale=1.5, bump=.2), K)]
            for f, p in enumerate(me.polygons): p.use_smooth = True; p.material_index = int((f // b) % 6 in (2, 3))
            s.sail = link(bpy.data.objects.new("sail", me), s.yr); s.sail.modifiers.new("t", "SOLIDIFY").thickness = .03; s.roll = capsule(.2, s.A * .9 + s.B * .1 + Vector((.1, 0, -.12)), s.A * .1 + s.B * .9 + Vector((.1, 0, -.12)), mat(CREAM, .9, bump=.5, scale=6), s.yr, .15); s.ties = [ball(.215, K, s.A * (1 - u) + s.B * u + Vector((.1, 0, -.12)), (-.52, 0, 0), s.yr, (1, .3, 1.02), 14) for u in (.2, .35, .5, .65, .8)]; s.rig(0, 0)
        s.cr = empty(e)
        if cradle:
            W = WOOD("#9a7044"); boxes([((.24, 14, .26), (x * 1.05, -.6, -.99)) for x in (-1, 1)] + [((3.5, .24, .22), (0, y, -.76)) for y in (-6.4, -3.5, -.6, 2.3, 5.2)], W, s.cr)
            for y, r in ((-6.4, 1.2), (-3.5, 1.5), (-.6, 1.62), (2.3, 1.55), (5.2, 1.3)):
                for x in (-1, 1): capsule(.085, (x * 1.66, y, -.75), (x * r * .98, y, .45), W, s.cr, seg=10)
        s.oars = []
        if oars:
            for x in (-1, 1):
                for i in range(11): o = empty(e, (x * 2.25, -5.7 + i * 1.07, 1.4)); cyl(.035, 5.2, D, (x * 1.9, 0, 0), (0, pi / 2, 0), o, seg=8); box((1.0, .2, .03), K, (x * 4.3, 0, 0), parent=o); s.oars.append((o, x, i))
            s.row(0)

    def rig(s, turn=0.0, open=0.0, wind=1.2, t=0.0):
        s.yr.rotation_euler.z = turn; a, b = s.m; A, B = s.A, s.B; C = Vector((0, 5.6, 2.9)); op = clamp(open); s.sail.hide_render = op < .03; show(s.roll, op < .6); [show(o, op < .05) for o in s.ties]
        for i in range(a + 1):
            u = i / a; p = A.lerp(B, u); q = A.lerp(C, u); q = p.lerp(q, op)
            for j in range(b + 1): v = j / b; w = p.lerp(q, v); w.x += wind * u ** .6 * sin(pi * v * .92) * op + .1 * op * v * sin(t * 9 + u * 7 + v * 3); s.sail.data.vertices[i * (b + 1) + j].co = w
        s.sail.data.update()

    def row(s, t, speed=.55, amp=.42):
        for o, x, i in s.oars: p = t * speed * 2 * pi; o.rotation_euler = (0, x * (.34 + .16 * sin(p + .06 * i)), x * amp * cos(p + .06 * i))

    def tick(s, t):
        s.flag.tick(t)
        if s.mast and s.pen: bpy.context.view_layer.update(); s.pen.tick(t, s.o.matrix_world @ Vector((0, -1.6, 10.7)))


def still(**k):
    """One object of a whole galley with its sail rolled up, for copy()."""
    g = Galley(**k)
    if g.mast: bpy.data.objects.remove(g.pen.o)
    return bake(g.o)


def boat(L=8, loc=(0, 0, 0), rot=0.0, parent=None, cradle=False):
    """Copano: flat river boat with one short mast and barrels on board."""
    e = empty(parent, loc, (0, 0, rot)); H = mat("#8a6236", .7, grain=.7, scale=2, bump=.3); st = [(-L * .5, .25, .95, .35), (-L * .36, .8, .7, -.15), (0, 1.1, .6, -.25), (L * .36, .9, .7, -.15), (L * .5, .45, .9, .2)]
    loft([[(-w, y, d), (-w * .8, y, k), (w * .8, y, k), (w, y, d)] for y, w, d, k in st], H, parent=e, smooth=False); loft([[(-w * .9, y, d - .05), (w * .9, y, d - .05), (w * .9, y, d + .01), (-w * .9, y, d + .01)] for y, w, d, k in st], WOOD("#5f4024"), parent=e, smooth=False); [tube([(x * w, y, d) for y, w, d, k in st], .06, VEN(), e) for x in (-1, 1)]; cyl(.08, 4.6, WOOD("#8f6a42"), (0, -.5, 2.7), parent=e, seg=10); capsule(.11, (-.1, -2.3, 3.4), (-.1, 1.5, 5.0), mat(CREAM, .9, bump=.4), e)
    for x, y in ((-.35, 1.6), (.35, 1.7), (0, 2.4)): barrel(.28, .7, (x, y, .6)).parent = e
    if cradle: boxes([((.2, L * .8, .22), (x * .6, 0, -.42)) for x in (-1, 1)] + [((2.1, .2, .2), (0, y, -.3)) for y in (-2, 0, 2)], WOOD("#9a7044"), e)
    return e


class Ox(Cow):
    """Grey Italian ox."""
    def __init__(s, color="#d6cfc2", **k):
        super().__init__(color, bell=False, **k); U = mat("#e0a99a", .6); [bpy.data.objects.remove(c) for c in list(s.b.children) if c.type == "MESH" and c.data.materials[0] == U]


def team(colors=("#d6cfc2", "#bdb3a3")):
    """Two oxen under one yoke. Returns (empty, [ox, ox])."""
    e = empty(); O = [Ox(c, loc=(x * .52, 0, 0)) for c, x in zip(colors, (-1, 1))]; [setattr(o.o, "parent", e) for o in O]; W = WOOD("#8a5f34"); capsule(.07, (-.95, -.66, 1.5), (.95, -.66, 1.5), W, e); [tube([(x * .52 + .24 * cos(a * pi / 8), -.68, 1.48 - .6 * sin(a * pi / 8)) for a in range(9)], .03, W, e) for x in (-1, 1)]; return e, O


def cap(f, c=RED):
    """Round felt cap of the 1400s with a rolled brim."""
    M = mat(c, .9); lathe([(.24, .07), (.262, .12), (.262, .17), (.215, .25), (.11, .3), (0, .31)], M, (0, .015, .02), (-.16, 0, 0), f.head); lathe([(.262 + .03 * cos(a * pi / 4), .1 + .03 * sin(a * pi / 4)) for a in range(9)], M, (0, .015, .02), (-.16, 0, 0), f.head); return f


def man(i=0, **k):
    """Workers and sailors of 1439: tunic, hose, cap."""
    c = ("#8a3f2a", "#4f6a86", "#a8843f", "#5f6e3c", "#7a5a78", "#b0a488"); d = dict(coat=c[i % 6], pants=("#4a4238", "#6b5136", "#3a4656")[i % 3], hat=(None, "straw", None, None)[i % 4], belt=True, longcoat=True, boots="#4a3322", hair=("#3a2618", "#6b4020", "#241811")[i % 3], beard=(None, "#5a3a22", None)[i % 3], stache=(None, None, "#3a2618", None, None)[i % 5])
    f = Fig(**{**d, **k}); return f if i % 4 == 1 else cap(f, ("#a8231f", None, "#2f5f78", "#3f5a46")[i % 4])


def pull(f, t, seed=0.0, speed=.8, lean=.42):
    """Walks forward and drags a rope over the shoulder."""
    f.pose("stand"); f.walk(t + seed, speed, .5, False); f.spine.rotation_euler.x = lean; f.neck.rotation_euler = (-lean * .75, 0, .1 * sin(t * 2 + seed * 7)); f.arm(0, .55, .05, 2.0, .35); f.arm(1, .95, .05, 1.7, .5); f.mood("angry" if seed * 10 % 2 < 1 else "neutral")


def plankroad(k, y0, y1, w=5.0, step=.62, loc=(0, 0, 0)):
    """Road of beams and planks on the slope z = k * y from y0 to y1, on an empty that is tilted like the road."""
    e = empty(None, loc, (math.atan(k), 0, 0)); s = math.sqrt(1 + k * k); q = random.Random(5); n = int((y1 - y0) * s / step); A, B, C = [], [], []
    for i in range(n): (A, B, C)[i % 3].append(((w + q.uniform(-.5, .6), step * .84, .1), (q.uniform(-.15, .15), y0 * s + (i + .5) * step, .03)))
    for L, c in ((A, "#a47a4b"), (B, "#8d653b"), (C, "#b58c5a")): boxes(L, WOOD(c), e)
    boxes([((.3, (y1 - y0) * s, .1), (x * 1.05, (y0 + y1) / 2 * s, .1)) for x in (-1, 1)], WOOD("#6f4c2c"), e); return e


def rollers(parent, y0, y1, step=1.25):
    """Round logs below the cradle. tick with roll(o, way)."""
    o = empty(parent); o["n"] = 1; [cyl(.14, 3.9, WOOD("#b98d58"), (0, y0 + i * step, .28), (0, pi / 2, 0), o, seg=14) for i in range(int((y1 - y0) / step) + 1)]; return o


def roll(o, way):
    o.location.y = way / 2
    for c in o.children: c.rotation_mode = "ZYX"; c.rotation_euler = (0, pi / 2, -way / 2 / .14)


def haze(p, color="#dccbad", alpha=.3):
    """Makes Puffs round and smooth, like little clouds."""
    M = mat(color, 1, sss=.2, emit=.12 if alpha < .45 else 0)
    for o, *_ in p.p: o.data.materials.clear(); o.data.materials.append(M); [setattr(f, "use_smooth", True) for f in o.data.polygons]
    return p


def line(a, b, sag=0.0, n=10): a, b = Vector(a), Vector(b); return [tuple(a.lerp(b, i / n) - Vector((0, 0, sag * 4 * i / n * (1 - i / n)))) for i in range(n + 1)]


ROPE = lambda: mat("#c9ab72", .9, bump=.5, scale=40)


# ---------------------------------------------------------------- shots
def s1():
    sky("golden", side=-62, angle=20, power=4.6); k = .24
    def h(x, y):
        r = k * min(y, 46) - .5 * max(0, y - 46) * .5; w = clamp((abs(x) - 4.5) / 22); far = clamp((y - 62) / 70) * 46 * ridge(x, y, 1); return r - .06 + w * (5 * ridge(x, y, 2, .03) - 2.2) + far
    land(h, y=(-34, 330)); grove(h, 46, (-46, 46, 0, 60), 4, 10, size=(4, 7)); R_ = plankroad(k, -32, 46); g = Galley(parent=R_, cradle=True); g2 = Galley(parent=R_, cradle=True); ro = rollers(R_, -14, 22); M = [man(i, parent=R_) for i in range(6)]; rp = [tube(line((0, 0, 0), (0, 1, 0)), .035, ROPE(), R_) for _ in range(2)]; cam = Cam(30); [g.rig(pi / 2, 1, 2.2), g2.rig(pi / 2, 1, 2.2)]
    def f(t, d):
        u = t / d; y = 8 - 1.5 * t; g.o.location = (0, y, LIFT); g2.o.location = (0, y + 31, LIFT); g.o.rotation_euler.y = .018 * sin(t * 2.3); roll(ro, -1.5 * t); g.rig(pi / 2 + .05 * sin(t * 1.5), 1, 2.1 + .35 * sin(t * 3), t); g2.rig(pi / 2, 1, 2.2, t + 2); g.tick(t); g2.tick(t)
        for i, m in enumerate(M): x = (-3.5, 3.5)[i % 2]; m.root.location = (x, y - 7 + i * 3.6, 0); m.root.rotation_euler = (-math.atan(k), 0, 0); m.pose("stand"); m.walk(t + i * .3, 1.1); m.look(-.5 if i % 2 else .5, -.2); i < 4 and m.arm(i % 2, .5, 1.0 + .2 * sin(t * 5), .4); m.mood("happy" if i % 2 else "shock")
        for i, r in enumerate(rp): x = (-1, 1)[i]; retube(r, line((x * .7, y + 9, 2.6), (x * 1.8, y + 36, .6), .8))
        cam.at(lerp((-10, -17, -.4), (-6.5, -18, -2.2), ease(u)), lerp((.3, 2, 6.8), (1.6, 0, 6.0), ease(u)), lerp(30, 27, ease(u)))
    return f


def wall(w, h, loc, rot=0.0, d=1.2, c="#c9b18a"):
    """City wall with battlements (swallow tails, as in northern Italy)."""
    e = empty(None, loc, (0, 0, rot)); W = mat(c, .95, grain=.5, scale=1.2, bump=.4); box((w, d, h), W, (0, 0, h / 2), parent=e, bevel=.04); n = max(2, round(w / 1.1)); [slab([(-.3, 0), (.3, 0), (.3, 1.0), (0, .7), (-.3, 1.0)], .4, W, ((i + .5) * w / n - w / 2, -d / 2 + .25, h), parent=e) for i in range(n)]; return e


def tower(w, h, loc, c="#c9b18a", roof=None):
    e = wall(w, h, loc, 0, w, c); boxes([((.35, .1, 1.0), (x * w * .2, -w / 2 - .02, h * z)) for x in (-1, 1) for z in (.45, .75)], mat("#241b14"), e); wall(w, .1, (loc[0], loc[1] + w - .5, loc[2] + h - .1), 0, .5, c)
    if roof: lathe([(w * .8, 0), (0, w * .7)], mat(roof, .85, grain=.6, scale=3), (0, 0, h), (0, 0, pi / 4), e, 4, smooth=False)
    return e


def tentm(loc, r=1.5, c=("#f0eee6", "#2c5fa5"), rot=0.0):
    e = empty(None, loc, (0, 0, rot)); n = 12
    for i in range(n):
        a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n; M = mat(c[i % 2], .9, bump=.2); bm = bmesh.new(); P = [[bm.verts.new((rr * cos(x), rr * sin(x), z)) for x in (a, b)] for rr, z in ((r, 0), (r * 1.02, r * .95), (r * .02, r * 2.0))]; [bm.faces.new((p[0], p[1], q[1], q[0])) for p, q in zip(P, P[1:])]; me = bpy.data.meshes.new("t"); bm.to_mesh(me); bm.free(); me.materials.append(M); link(bpy.data.objects.new("t", me), e)
    box((r * .55, .05, r * .85), mat("#2b241c", .9), (0, -r * .97, r * .42), parent=e); ball(.09, GOLD(), (0, 0, r * 2.03), parent=e, seg=12); return e


def soldier(i=0, **k): return Fig(**{**dict(coat=("#eeece4", "#2c5fa5")[i % 2], pants=("#2c5fa5", "#d9d5c8")[i % 2], hat="tommy", hatc="#a9b0b6", belt=True, longcoat=True, stache=("#3a2618", None, "#6b4020")[i % 3]), **k})


def spear(f, side=0, L=2.7):
    e = empty(f.hand[side], (0, -.03, 0), (1.6, 0, 0)); cyl(.022, L, WOOD("#8a6a42"), (0, 0, .35), parent=e, seg=8); cyl(.05, .28, STEEL("#c3c9ce"), (0, 0, .35 + L / 2 + .1), parent=e, r2=.004, seg=8); return e


def s2():
    sky("grey", light=.95, angle=38, side=-50, power=2.6, color="#fff0d8", soft=6)
    def h(x, y): c = 9 * ease(1 - math.hypot(x - 1, (y - 62) * .8) / 46); return c + .5 * ridge(x, y, 5, .05) * clamp((y - 12) / 10) + clamp((y - 110) / 60) * 34 * ridge(x, y, 2) - .02
    land(h, y=(-16, 320)); z = lambda x, y: h(x, y) - .5
    for x0, y0, x1, y1 in ((-21, 52, -11, 45), (-11, 45, 1, 42), (1, 42, 13, 45), (13, 45, 23, 52)): a = math.atan2(y1 - y0, x1 - x0); wall(math.hypot(x1 - x0, y1 - y0), 6.5, ((x0 + x1) / 2, (y0 + y1) / 2, min(z(x0, y0), z(x1, y1)) - .8), a)
    for x, y, w, q in ((-21, 52, 4, 10), (-11, 45, 4, 10.5), (1, 42, 4.6, 11.5), (13, 45, 4, 10.5), (23, 52, 4, 10)): tower(w, q, (x, y, z(x, y) - .8))
    for i, (x, y) in enumerate(((-12, 56), (-5, 54), (3, 53), (10, 57), (-8, 62), (1, 61), (8, 64), (15, 60), (-2, 68))): house(5, 5, 5.2, ("#e3c79a", "#d9b184", "#ecd9b4")[i % 3], "#b0573a", (x, y, z(x, y) + 1), .3 * (-1) ** i, 2)
    tower(4.4, 17, (-3, 64, z(-3, 64)), "#d8c39c", "#b0573a"); box((4, .5, 5), mat("#3a2a1c", .9), (1, 39.6, z(1, 42) + 1.6)); TT = [tentm((x, y, z(x, y) + .5), r, rot=.2 * i) for i, (x, y, r) in enumerate(((-4.4, 9, 1.7), (4.8, 10, 1.7), (-7.5, 17, 1.9), (8.4, 18, 1.9), (-3.4, 20, 1.6), (4.0, 22, 1.7)))]
    B = [Banner(None, (x, y, 3.6), (1.9, 1.5), "mil", -pi / 2 + .25, pole=4.4) for x, y in ((-2.2, 4.5), (1.0, 6.0))]; S = [soldier(i, loc=(x, y, 0), rot=r) for i, (x, y, r) in enumerate(((-.98, 1.0, pi - .75), (.98, 1.3, .25), (-2.2, 6.6, pi), (1.9, 6.2, pi), (.1, 9, pi), (-1.1, 11, pi + .2), (2.6, 11, pi)))]; [spear(s, int(i == 0)) for i, s in enumerate(S[1:])]
    c = empty(None, (-.1, 4.2, .25)); lathe([(0, 0), (.3, 0), (.4, .05), (.38, 1.6), (.46, 1.65), (.46, 1.85), (.27, 1.85), (.27, 1.5), (0, 1.5)], IRON(), (0, -.8, .35), (-pi / 2 + .18, 0, 0), c); boxes([((.25, 2.4, .25), (x * .45, -.1, .0)) for x in (-1, 1)] + [((1.3, .25, .25), (0, y, -.1)) for y in (-.9, .8)], WOOD(), c); sm = haze(Puffs((-.1, 6.6, 1.1), "steam", .95, .5, 44, .6, 2.2, .7, wind=(.5, 1.4, 0)), "#f1efe8", .4); fl = lamp((-.1, 6.4, 1.2), 0, "#ffb050", .3); cam = Cam(34)
    def f(t, d):
        u = t / d; [b.tick(t) for b in B]; sm.tick(t); fl.data.energy = 900 if .95 < t < 1.05 else 0
        for i, s in enumerate(S): s.pose("stand"); s.idle(t, i); i and s.arm(int(i == 1), .75, .25, .85); s.mood("smug" if i < 2 else "neutral")
        S[0].pose("point"); S[0].arm(0, 1.5, .15, .05); S[0].idle(t); S[1].talk(t); S[1].look(-.2); j = math.exp(-5 * (t - .95)) if t > .95 else 0; c.location.y = 4.2 - .35 * j; q = shake(t, .05) * j
        cam.at(lerp((.5 + q, -5.4, 2.0 + q), (.0 + q, -4.6, 2.3 + q), ease(u)), lerp((0, 12, 2.1), (0, 14, 1.9), ease(u)), 30)
    return f


def s3():
    room((7, 6, 5), "#a58c66", "#7a5433"); window((-2.0, 2.93, 2.7), 1.1, 1.9); window((2.0, 2.93, 2.7), 1.1, 1.9); area((-2.6, -3.0, 3.8), (0, 0, 1), 230, "#ffe2ba", 2); area((3, -3.4, 2.6), (0, .4, 1), 70, "#bcd4ff", 3); table(2.3, 1.3, .86, (0, 0, 0)); box((1.1, .05, 1.9), mat(RED, .85, bump=.3, scale=14), (0, 2.9, 2.7)); box((1.1, .06, .1), GOLD(), (0, 2.89, 1.8)); box((1.1, .06, .1), GOLD(), (0, 2.89, 3.6))
    hz = lambda x, y: .9 + .012 + .3 * math.exp(-((x - .1 * sin(y * 7)) / .2) ** 2) * (.45 + .55 * noise.ridged_multi_fractal(Vector((x * 2.4, y * 2.4, 3)), 1.0, 2.1, 5, 1.0, 2.0) / 1.2) * clamp((y + .62) * 3.5)
    bm = bmesh.new(); n, m = 90, 56; V = [[bm.verts.new((x, y, hz(x, y))) for x in [-1.02 + 2.04 * i / n for i in range(n + 1)]] for y in [-.56 + 1.12 * j / m for j in range(m + 1)]]; [bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i])) for j in range(m) for i in range(n)]; o_ = _o(bm, mat("#cdb77c", .9, grain=.3, scale=6)); [o_.data.materials.append(m) for m in (mat("#7f9a4a", .9, grain=.3, scale=9), mat("#99918a", .9, grain=.4, scale=12), mat("#f4f6fa", .8))]; [setattr(p, "material_index", int(p.center.z > .945) + int(p.center.z > 1.06) + int(p.center.z > 1.17)) for p in o_.data.polygons]; box((2.12, 1.2, .05), WOOD("#5b3a20"), (0, 0, .905))
    BL = mat("#3a86b0", .15, coat=1); slab([(-.62 + .15 * cos(a * pi / 10) * (1 + .25 * sin(a * pi / 10)), .05 + .42 * sin(a * pi / 10)) for a in range(20)], .02, BL, (0, 0, .945), (-pi / 2, 0, 0)); tube([(.98, -.3, .935), (.75, -.12, .935), (.5, -.2, .935), (.36, .05, .94), (.3, .3, .95), (.33, .5, .95)], .028, BL)
    for x, y, c in ((-.5, -.38, "mil"), (-.72, -.42, "mil"), (-.84, .1, "mil"), (.86, -.42, "ven")): Banner(None, (x, y, 1.13), (.13, .09), c, -pi / 2, pole=.24)
    g = still(scale=.022, cradle=False); g.scale = (1, 1, 1); S = Fig(coat="#3f6a7a", pants="#6b5136", beard="#2b1c14", hair="#2b1c14", belt=True, scarf="#d9b36a", loc=(.62, .98, .1), rot=-.3); cap(S); E = robe(Fig(coat="#6d2f3a", beard="#a9a49a", hair="#a9a49a", loc=(-.68, 1.0, .1), rot=.3), "#6d2f3a", "#c9a24a"); cap(E, "#2b2a33"); cam = Cam(40)
    def f(t, d):
        u = t / d; k = ramp(t, .5, d * .8); x = .34 - .84 * k; y = -.05 + .03 * sin(k * 3); z = hz(x, y) + .035 if k < .97 else .97; z = max(z, .97); zz = hz(x - .05, y) - hz(x + .05, y); g.location = (x, y, z + .01 * abs(sin(t * 9)) * (0 < k < 1)); g.rotation_euler = Euler((0, 0, -pi / 2)).to_matrix().to_4x4().to_euler(); g.rotation_euler.y = 0; g.rotation_euler.x = clamp(-zz * 6, -.7, .7)
        for q, s in ((S, 1), (E, 2)): q.pose("stand"); q.idle(t, s)
        S.spine.rotation_euler.x = .2; S.look(-.15 - .25 * k, .2); S.mood("happy"); S.talk(t); S.arm(1, .5, .3, .9); E.look(.35 - .4 * k, .2); E.mood("neutral" if t < d * .55 else "shock"); E.arm(1, .45, .25, .9, .2); E.arm(0, .6, .1, 1.9 if t > d * .55 else 1.0, .3); S.reach(0, (x + .07, y + .09, z + .14)); cam.at(lerp((.5, -3.3, 2.15), (-.05, -2.5, 2.0), ease(u)), lerp((0, .4, 1.28), (-.05, .4, 1.22), ease(u)), 36)
    return f


def s4():
    sky("morning", side=-48); k = -.2
    def h(x, y): bank = -k * -y if y < 0 else 0; z = k * y; z = max(z, -2.4) if y > 0 else z; z = min(z, 2.4) ; far = clamp((y - 52) / 16) * 4.2 + clamp((y - 90) / 70) * 36 * ridge(x, y, 3); return (z if y < 40 else -2.4) + (0 if y < 44 else far) + clamp((abs(x) - 5) / 12) * 1.2 * (y < 2)
    land(h, y=(-34, 330)); sea = Sea(wave=.06, scale=1.1, color="#4f8f8a", deep="#1f5560", size=500); grove(h, 50, (-60, 60, 56, 100), 2, 0, size=(5, 8)); grove(h, 12, (-22, 22, -10, 0), 7, 10, size=(3.5, 5)); R_ = plankroad(k, -17, 7); g = Galley(parent=R_, cradle=True); ro = rollers(R_, -12, 6); p = still(oars=True); show(p, False); W = [copy(p, (x, y, 0), (0, 0, r)) for x, y, r in ((-15, 26, 1.1), (13, 31, 1.35), (3, 42, 1.7))]; [show(w, True) for w in W]; B = [boat(8, (x, y, 0), r) for x, y, r in ((9, 13, .5), (-10.5, 12, -.4))]
    M = [man(i, parent=R_, scale=1.05) for i in range(6)]; rp = [tube(line((0, 0, 0), (0, 1, 0)), .035, ROPE(), R_) for _ in range(2)]; sp = [Puffs((x, 3.5, 0), "splash", 0, 99, 8, .5, .9, .6, seed=i, up=2.4) for i, x in enumerate((-2, 2))]; cam = Cam(32)
    def f(t, d):
        u = t / d; sea.tick(t); y = 6.5 - 1.15 * t - .12 * sin(t * 4); g.o.location = (0, y, LIFT); g.tick(t); roll(ro, y - 6.5); [q.tick(t + 1) for q in sp]
        for i, w in enumerate(W): w.location.z = .05 * sin(t * 1.5 + i); w.rotation_euler.y = .02 * sin(t + i)
        for i, b in enumerate(B): b.location.z = .06 * sin(t * 1.7 + i); b.rotation_euler.y = .03 * sin(t * 1.3 + i)
        for i, m in enumerate(M): x = (-1, 1)[i % 2]; m.root.location = (x * (1.15 + .12 * (i // 2)), y - 16.3 + (i // 2) * 1.35 + .4 * (i % 2), .08); pull(m, t, i * .31)
        for i, r in enumerate(rp): x = (-1, 1)[i]; retube(r, line((x * .95, y - 16.6, 1.15), (x * .45, y - 9.2, LIFT + 1.1), .12))
        cam.at(lerp((-5.6, -17, 7.6), (-3.0, -19.6, 7.4), ease(u)), lerp((.7, 0, 2.7), (.9, -3, 3.0), ease(u)), 28)
    return f


def s5():
    sky("day", side=-50, angle=42, clouds=.6); k = -.13
    def h(x, y): return k * clamp(y, -30, 130) - .08 + clamp((abs(x) - 8) / 30) * (16 * ridge(x, y, 4, .02)) + clamp((y - 130) / 70) * 42 * ridge(x, y, 6)
    land(h, y=(-30, 330)); grove(h, 50, (-55, 55, 5, 120), 5, 14, size=(4, 7)); R_ = plankroad(k, -28, 125, 7.2); mv = empty(R_); e, O = team(); [setattr(o.o, "scale", (1.15,) * 3) for o in O]; F = Flip(e, lambda t: [(o.walk(t + i * .4, 1.0), setattr(o.tail, "rotation_euler", (.05, 0, .3 * sin(t * 2 * pi * .8)))) for i, o in enumerate(O)], 1.25)
    q = random.Random(8); n = 24
    for r in range(n): [F.add((x + q.uniform(-.08, .08), r * 3.0 + q.uniform(-.15, .15), .1), (0, 0, q.uniform(-.05, .05)), q.uniform(0, 1), q.uniform(.96, 1.06), mv) for x in (-1.65, 1.65)]
    [tube([(x, -.7, 1.5), (x, n * 3.0 - 2, 1.45), (x * .3, n * 3.0 + 5, 2.4)], .045, ROPE(), mv) for x in (-1.65, 1.65)]; g = Galley(parent=mv, cradle=True, loc=(0, n * 3.0 + 17, LIFT)); p = still(cradle=True); p.parent = R_; cam = Cam(32); M = [man(i + 1, parent=mv) for i in range(6)]
    def f(t, d):
        u = ease(t / d); mv.location.y = 2 - 1.1 * t; p.location = (0, 2 - 1.1 * t + n * 3 + 47, LIFT); F.tick(t); g.tick(t)
        for i, m in enumerate(M): x = (-3.6, 3.6)[i % 2]; m.root.location = (x, 1.0 + i * 3.4, .05); m.pose("stand"); m.walk(t + i * .37, 1.0); m.arm(1 - i % 2, .3, 1.7 + .5 * sin(t * 5 + i), .2); m.mood("angry" if i % 2 else "happy"); m.talk(t + i); m.look(0, -.1)
        cam.at(lerp((-3.6, -6.5, 3.2), (-5.5, -11, 12.5), u), lerp((.2, 7, 1.0), (.3, 22, -2.2), u), 30)
    return f


def s6():
    sky("day", side=-40, angle=35, clouds=.6)
    def h(x, y): return -.05 + clamp((math.hypot(x, y * .5) - 16) / 30) * 9 * ridge(x, y, 7, .03) + clamp((y - 75) / 70) * 36 * ridge(x, y, 8)
    land(h, y=(-20, 320)); grove(h, 30, (-45, 45, 22, 80), 3, 13, size=(4, 7)); cyl(13, .05, mat("#a99068", .95, grain=.5, scale=.8, color2="#8a7350"), (0, 2, 0), seg=40); [house(4.2, 4.4, 3.4, c, "#a5563a", (x, y, 0), r, 1) for x, y, r, c in ((-7.4, 3.5, .25, "#d9c39a"), (7.6, 4.5, -.3, "#cdb38a"), (-9, 12, .2, "#e0cda6"), (9.5, 14, -.2, "#d4bd94"))]; R_ = plankroad(0, 7, 60); g = Galley(parent=R_, cradle=True); ro = rollers(R_, 6, 40)
    W_ = mat("#dcc7a0", .9, grain=.3, scale=1.6, bump=.35); T = mat("#a5563a", .85, grain=.6, scale=5, bump=.6); D = WOOD("#5a3c25"); w, dd, hh = 4.6, 3.4, 2.3; H = []; Y = 3.2; G = mat("#241b14", .6)
    fr = empty(None, (0, Y - dd / 2, 0)); slab([(-w / 2, 0), (w / 2, 0), (w / 2, hh), (0, hh + 1.4), (-w / 2, hh)], .22, W_, parent=fr); box((.95, .08, 1.75), D, (0, -.12, .87), parent=fr); [(box((.75, .06, .85), D, (x * 1.45, -.12, 1.55), parent=fr), box((.58, .08, .68), G, (x * 1.45, -.13, 1.55), parent=fr)) for x in (-1, 1)]; box((.7, .06, .7), D, (0, -.12, 2.72), parent=fr); box((.52, .08, .52), G, (0, -.13, 2.72), parent=fr)
    bk = empty(None, (0, Y + dd / 2, 0)); slab([(-w / 2, 0), (w / 2, 0), (w / 2, hh), (0, hh + 1.4), (-w / 2, hh)], .22, W_, parent=bk); sd = [empty(None, (x * w / 2, Y, 0)) for x in (-1, 1)]; [box((.22, dd, hh), W_, (0, 0, hh / 2), parent=s) for s in sd]; L = math.hypot(w / 2, 1.4) + .3; rf = [empty(None, (x * w / 2, Y, hh)) for x in (-1, 1)]
    for x, r in zip((-1, 1), rf): box((L, dd + .7, .14), T, (-x * (L / 2 - .3), 0, .12), parent=r); r["x"] = x
    a = math.atan2(1.4, w / 2); A = man(1, loc=(-1.15, -3.3, 0), rot=-.55, scale=1.05); B = lady("#5f6e3c", "#e8dcc0", loc=(1.15, -3.2, 0), rot=.55, scale=1.02); q = random.Random(3); RB = [(box((q.uniform(.3, .6), q.uniform(.25, .45), q.uniform(.2, .35)), W_, rot=(q.uniform(0, 3), q.uniform(0, 3), 0)), q.uniform(-2.2, 2.2), Y + q.uniform(-1.6, 1.6), q.uniform(.1, .5)) for _ in range(26)]; cam = Cam(34)
    def f(t, d):
        u = t / d; T0 = d * .42; k = clamp((t - T0) / .75) ** 2; y = 21.5 - 1.5 * t - 1.4 * ramp(t, T0, d); g.o.location = (0, y, LIFT); g.tick(t); roll(ro, y - 21.5); wob = .025 * sin(t * 40) * clamp((t - T0 + .6) / .6) * (k < .02)
        fr.rotation_euler.x = wob + 1.52 * k; bk.rotation_euler.x = -1.5 * k
        for s, x in zip(sd, (-1, 1)): s.rotation_euler.y = x * 1.52 * k
        for r in rf: x = r["x"]; r.rotation_euler.y = x * a * (1 - k) + x * .12 * k; r.location = (x * (w / 2 + 1.0 * k), Y, hh * (1 - k) + .3 * k + (.02 * sin(t * 37) if wob else 0))
        for o, x, yy, z in RB: o.hide_render = k < .9; o.location = (x, yy, z)
        for i, p in enumerate((A, B)): p.pose("stand"); p.idle(t, i); s = ramp(t, T0 + .1, T0 + .35); p.root.rotation_euler.z = (-.5, .5)[i] * (1 - s) + (-2.2, 2.2)[i] * s * 0 ; p.mood("happy" if t < T0 else "shock"); p.look((.5, -.5)[i] * (1 - s) + (.15, -.15)[i] * s, -.1 * s); [p.arm(j, .3 * s, .15 + 1.75 * s, .2 + .9 * s, -.9 * s) for j in (0, 1)]; p.root.location.z = .25 * 4 * (lambda j: j * (1 - j))(clamp((t - T0 - .5) / .35))
        if t < T0: A.talk(t)
        j = math.exp(-4 * (t - T0 - .6)) if t > T0 + .6 else 0; q_ = shake(t, .06) * j; cam.at(lerp((1.6 + q_, -11.6, 3.6 + q_), (-.9 + q_, -11.0, 3.2), ease(u)), lerp((0, 4, 2.3), (0, 5, 2.4), ease(u)), 30)
    return f


def s7():
    sky("morning", side=60, angle=26, clouds=.4)
    def h(x, y): r = math.hypot(x * .62, y - 20) / 23; return -2.2 + 3.2 * clamp((r - .72) / .32) + clamp((r - 1.1) / 1.6) * clamp((y - 6) / 14) * 15 * ridge(x, y, 9, .018) + clamp((y - 95) / 60) * 36 * ridge(x, y, 11)
    land(h, y=(-26, 320)); sea = Sea(wave=.035, scale=.9, color="#5aa0a8", deep="#1c5566", size=300); grove(h, 60, (-60, 60, 44, 90), 9, 0, size=(4.5, 7.5), water=0); g = Galley(oars=True); p = still(oars=True); b = boat(8, (-9, 30, 0), 1.9); O = [Ox(c, loc=(x, y, h(x, y) - .02), rot=r, scale=1.0) for c, x, y, r in (("#d6cfc2", -1.25, -5.0, pi - .5), ("#b5a895", 1.25, -5.5, pi + .6))]; m = man(0, loc=(0, -5.3, h(0, -5.3)), rot=pi - .2); S = [man(i + 2, parent=g.o, loc=(x, y, 1.66)) for i, (x, y) in enumerate(((0, -7.7), (-.3, -4.2), (.2, 2.2)))]; q = random.Random(2)
    boxes([((.035, .035, q.uniform(.6, 1.5)), (x, y, h(x, y) + .5)) for x, y in [(q.choice((-1, 1)) * q.uniform(1.9, 9), q.uniform(-4.2, -1)) for _ in range(90)]], mat("#7f8f45", .9)); cam = Cam(34)
    def f(t, d):
        u = t / d; sea.tick(t); g.o.location = (6.5 - 2.1 * t, 14 - .35 * t, .0); g.o.rotation_euler = (0, .015 * sin(t * 1.4), -pi / 2 + .42); g.row(t); g.tick(t); p.location = (17 - 1.6 * t, 33, .0); p.rotation_euler.z = -pi / 2 + .3; b.location.x = -10 - 1.2 * t
        for i, o in enumerate(O): o.stand(t + i); o.neck.rotation_euler = (-.05 + .05 * sin(t * 1.4 + i), 0, (.35, -.35)[i] * sin(t * .8 + 1) + .2); o.head.rotation_euler.x = .5 + .1 * sin(t * 7 + i * 2)
        for i, s in enumerate(S): s.pose("stand"); s.idle(t, i); s.mood("happy"); s.root.rotation_euler.z = .9; s.arm(i % 2, .2, 2.3 + .25 * sin(t * 6 + i), .1, -.2)
        m.pose("hipshands"); m.idle(t); cam.at(lerp((-.9, -12.4, 3.9), (.7, -11.8, 4.2), ease(u)), lerp((0, 10, 2.5), (-.4, 10, 2.6), ease(u)), 31)
    return f


def garda(seed=12, top=34.0):
    """Lake Garda far below a steep slope that falls towards +y. Returns the height function, the lake is at z = -top."""
    def h(x, y):
        a = -.42 * max(0, y); a = max(a, -top - 3); s = clamp((abs(x) - 5) / 26) * (9 * ridge(x, y, seed, .028) + .25 * max(0, abs(x) - 12)) * (1 - .75 * clamp((y - 55) / 40)); far = clamp((y - 240) / 70) * 52 * ridge(x, y, seed + 1, .009); side = clamp((abs(x) - 62) / 50) * 70 * ridge(x, y, seed + 2, .012) * clamp((y - 20) / 60)
        return a - .06 + (s if y < 95 else 0) * (1 if y > -6 else .6) + far + side
    return h


def s8():
    sky("golden", side=-75, angle=26, power=4.2, light=.95); h = garda(); land(h, y=(-20, 420), n=(190, 210), x=(-210, 210)); sea = Sea(wave=.0, scale=3, color="#3f86a0", deep="#1d5876", size=900); sea.o.location.z = -33; grove(h, 40, (-40, 40, 12, 80), 6, 8, size=(4, 7)); R_ = plankroad(-.42, 1, 70); g = Galley(parent=R_, cradle=True, rot=pi); ro = rollers(R_, 4, 50)
    cyl(5, .1, mat("#a08a62", .95, grain=.5, scale=.8, color2="#7f6c4a"), (0, -2.2, .0), seg=40); ca = empty(None, (0, -1.6, .05)); cyl(1.0, .2, WOOD("#7a5433"), (0, -1.6, .12)); lathe([(.34, .1), (.26, .25), (.24, .9), (.36, 1.02), (.36, 1.25), (0, 1.25)], WOOD("#9a7044"), parent=ca); [capsule(.05, (0, 0, 1.13), (1.75 * cos(a), 1.75 * sin(a), 1.13), WOOD("#c49a62"), ca) for a in (0, pi / 2, pi, 3 * pi / 2)]; M = [man(i, scale=1.0) for i in range(4)]
    for i in range(4): tube([(.29 * cos(a / 6), .29 * sin(a / 6), .36 + i * .1 + a * .0025) for a in range(39)], .05, ROPE(), ca)
    rk = rock(1.5, STONE("#a29a8c"), (3.0, 1.6, .7), scale=(1, .9, 1.05), seed=3, rough=.3, detail=4); tr = olive(3.9, (-3.9, 2.4, 0), 2); rr = tube([(3.0 + 1.63 * cos(a * pi / 10), 1.6 + 1.5 * sin(a * pi / 10), .85) for a in range(21)], .06, ROPE()); tt = tube([(-3.87 + .33 * cos(a * pi / 8), 2.4 + .33 * sin(a * pi / 8), .9) for a in range(17)], .06, ROPE()); rp = [tube(line((0, 0, 0), (0, 1, 0)), .05, ROPE()) for _ in range(3)]; cam = Cam(32); th = math.atan(.42)
    def f(t, d):
        u = t / d; sea.tick(t); jerk = .18 * sin(t * 3.4); y = 17 + 1.5 * t + jerk; g.o.location = (0, y, LIFT); g.tick(t); roll(ro, y - 17); a0 = -t * .8 + .4; ca.rotation_euler.z = a0
        bpy.context.view_layer.update(); st = [g.o.matrix_world @ Vector((x, 9.0, 1.9)) for x in (.7, 0, -.7)]
        for r, a, b in zip(rp, ((-3.6, 2.7, .95), (0, -1.3, .75), (2.6, 2.9, .9)), st): retube(r, line(a, b, .12 + .08 * sin(t * 6.8)))
        tr.rotation_euler = (-.05 - .03 * sin(t * 6.8), .02 * sin(t * 11), 2)
        for i, m in enumerate(M): a = a0 + i * pi / 2; m.root.location = (1.45 * cos(a) + .5 * sin(a), -1.6 + 1.45 * sin(a) - .5 * cos(a), .1); m.root.rotation_euler.z = a + pi; m.pose("stand"); m.walk(t + i * .3, .75, .45, False); m.spine.rotation_euler.x = -.12; [m.arm(s, 1.25, .1, .35) for s in (0, 1)]; m.mood("scared" if i % 2 else "angry"); m.neck.rotation_euler.x = 0
        cam.at(lerp((-2.6, -9.6, 6.2), (-.6, -9.2, 6.0), ease(u)), lerp((.2, 10, -1.9), (.1, 12, -2.5), ease(u)), 28)
    return f


def s9():
    sky("day", side=-130, angle=38, power=3.8, clouds=.55); h = garda(); land(h, y=(-20, 420), n=(190, 210), x=(-210, 210)); sea = Sea(wave=.0, scale=3, color="#3f93b0", deep="#1d5f80", size=900); sea.o.location.z = -33; grove(h, 44, (-40, 40, 22, 84), 6, 8, size=(4, 7)); R_ = plankroad(-.42, 1, 74); g = Galley(parent=R_, cradle=True, rot=pi); cam = Cam(28)
    M = [man(i, parent=g.o) for i in (2, 0, 3)]; rp = [tube(line((0, 0, 0), (0, 1, 0)), .025, ROPE(), g.o) for _ in range(2)]; g.pen.w = Vector((0, -1, .15)).normalized()
    def f(t, d):
        u = t / d; sea.tick(t); T0 = .55; op = back(ramp(t, T0, T0 + .7)); y = 20 + 1.9 * t - .8 * ramp(t, T0 + .4, T0 + 1.4) * (t - T0) ; g.o.location = (0, y, LIFT); g.tick(t); g.rig(pi / 2, clamp(op), 2.5 + .6 * bounce(t - T0 - .6, 1.6, 2.5) + .2 * sin(t * 4) if t > T0 + .6 else 1.0, t)
        P = ((-.85, 3.1, 1.02), (.85, 3.4, 1.02), (0, -5.6, 1.36))
        for i, m in enumerate(M): m.root.location = P[i]; m.root.rotation_euler.z = (pi - .25, pi + .25, pi * .0)[i]; m.pose("stand"); m.idle(t, i); k = sin(t * 7 + i); m.spine.rotation_euler.x = -.18 + .1 * k if i < 2 else 0; m.mood("happy"); m.look(0, -.35); ([m.arm(s, 1.3 + .22 * (k if s else -k), .1, .35) for s in (0, 1)] if i < 2 else [m.arm(s, .2, 2.3 + .2 * sin(t * 7), .1, -.2) for s in (0, 1)])
        for i, r in enumerate(rp): x = (-1, 1)[i]; retube(r, line((x * .85, 2.75, 2.15), (x * (4.9 if x < 0 else 3.0), -1.2, 3.6 if x < 0 else 4.6), .05))
        bpy.context.view_layer.update(); W = lambda p: tuple(g.o.matrix_world @ Vector(p)); cam.at(W(lerp((2.6, 12.8, 7.2), (1.3, 12.2, 8.0), ease(u))), W(lerp((-.3, -4, 5.6), (-1.3, -4, 6.2), ease(u))), 23)
    return f


def s10():
    sky("morning", side=40, angle=32)
    def h(x, y): r = clamp((abs(x) - 34 - .12 * y) / 30); return -3 + r * 34 * ridge(x, y, 21, .014) + clamp((y - 120) / 60) * 46 * ridge(x, y, 22, .01) + r * 3
    land(h, x=(-210, 210), y=(-60, 380)); sea = Sea(wave=.07, scale=1.6, color="#2f7f9c", deep="#124a66", size=800); G_ = [Galley(oars=True) for _ in range(2)]; p = still(oars=True); show(p, False); P0 = ((-4.2, 10, .35), (4.8, 15, .25), (-10.0, 23, .3), (1.0, 31, .3), (13, 33, .25)); C = [copy(p, (0, 0, 0)) for _ in range(3)]; [show(c, True) for c in C]; E_ = [Galley(kind="mil", oars=True, hull="#5a4632") for _ in range(2)]; F = [x.o for x in G_] + C; sm = [haze(Puffs((0, 0, 0), "smoke", 99, 4, 14, 1.4, 2.2, .7, seed=i, wind=(1, 0, .6)), "#4a4643", .45) for i in range(3)]; sp = [Puffs((0, 0, 0), "splash", 99, .8, 22, .9, 1.1, 1.3, seed=i + 5, up=4) for i in range(5)]; cam = Cam(32)
    def f(t, d):
        u = t / d; sea.tick(t); T0 = d * .56; [g.row(t if i else t + .3) for i, g in enumerate(G_)]
        for i, (o, (x, y, r)) in enumerate(zip(F, P0)): t1 = T0 + .1 + (0, .3, .45, .7, .9)[i]; k = clamp((t - t1) / 1.9); s = min(t, t1); o.location = (x + .5 * s, y - 1.5 * s, .05 * sin(t * 1.4 + i) - 5.2 * k ** 1.5); o.rotation_euler = (-.55 * ease(k * 1.6), (.5, -.55, .45, -.5, .5)[i] * ease(k * 1.5), r); sp[i].loc = Vector((o.location.x, o.location.y, .1)); sp[i].t0 = t1; sp[i].tick(t); (sm[i - 1].tick(-1) if 0 < i < 4 and t < t1 else None)
        for i in range(3): sm[i].loc = Vector((F[i + 1].location.x, F[i + 1].location.y, 1.5)); sm[i].t0 = T0 + .5 + .3 * i; sm[i].tick(t)
        for i, g in enumerate(E_): k = clamp((t - T0 + .9) / (d - T0 + .9)); g.o.location = ((-20 + 13.5 * k, 25 - 9 * k)[i], (-11 - 1.0 * k, -2 - 2 * k)[i], 0); g.o.rotation_euler = (0, .02 * sin(t * 1.5), (1.75, -1.6)[i]); g.row(t, .8); g.rig((.5, -.5)[i], 1, (1.5, -1.5)[i], t)
        [g.tick(t) for g in G_ + E_]; cam.at(lerp((-5, -31, 11), (3, -34, 15), ease(u)), lerp((0, 8, 6.0), (0, 4, 4.0), ease(u)), 29)
    return f


def s11():
    sky("morning", side=-50, angle=30)
    def h(x, y): return (-.5 - .1 * clamp(y - 7, -30, 24)) * (1 if y > 2 else 0) + (0 if y > 2 else 0) + clamp((y - 130) / 60) * 40 * ridge(x, y, 31, .01) + clamp((abs(x) - 44) / 50) * 30 * ridge(x, y, 32, .013)
    land(h, x=(-210, 210), y=(-26, 380), material=ALP(60, .8, "#b7a070", "#8f8a4c")); sea = Sea(wave=.05, scale=1.3, color="#3f93b0", deep="#1a5876", size=800); sea.o.location.z = -1.1; W = WOOD("#c49a62"); e = empty(None, (0, 1.5, 1.35), (0, 0, pi - .32)); g = Galley(parent=e, cradle=True); parts = [c for c in g.o.children if c not in (g.cr,)]; rest_ = [c for c in parts if c is not g.yr]; hull, deck = g.hull, g.deck; ribs = []
    for i in range(19):
        y = -8.6 + i * 1.0; a, b = next((a, b) for a, b in zip(g.st, g.st[1:]) if a[0] <= y <= b[0]); q = (y - a[0]) / (b[0] - a[0]); w, d_, k = [lerp(a[j], b[j], q) for j in (1, 2, 3)]; ribs.append(tube([(-w * .94, y, d_), (-w * .95, y, k + (d_ - k) * .62), (-w * .8, y, k + (d_ - k) * .26), (-w * .3, y, k + .04), (0, y, k), (w * .3, y, k + .04), (w * .8, y, k + (d_ - k) * .26), (w * .95, y, k + (d_ - k) * .62), (w * .94, y, d_)], .085, W, e))
    capsule(.12, (0, -9.6, .25), (0, 9.4, -.0), W, e); M = [man(i, loc=(x, y, z), rot=r) for i, (x, y, z, r) in enumerate(((-3.1, -3.6, 0, -1.9), (3.2, -2.2, 0, 1.7), (4.2, 3.4, -.1, 1.7), (-3.9, 2.0, 0, -1.6)))]; H = []
    for m in M: q = empty(m.hand[0], (0, -.03, 0)); capsule(.02, (0, .1, 0), (0, -.34, 0), WOOD(), q); box((.1, .1, .22), IRON(), (0, -.36, 0), parent=q)
    K = robe(Fig(coat=RED, beard="#8f8d86", hair="#8f8d86", loc=(-.25, -12.4, 0), rot=.15), RED, "#dfa92f", "#dfa92f"); cap(K, "#7d1a18"); [box((3.4, .3, .1), WOOD(c), (-3.4, -6.6, .1 + .11 * i), (0, 0, .1 * i)) for i, c in enumerate(("#c49a62", "#a87c4a", "#b58c5a", "#c49a62"))]; barrel(.34, .9, (3.0, -6.8, 0)); barrel(.34, .9, (3.7, -6.5, 0)); p = still(oars=True); p.location = (-13, 34, -1.1); p.rotation_euler.z = 1.9; p2 = copy(p, (12, 46, -1.1), (0, 0, 1.3)); show(p, True); cam = Cam(34)
    top = lambda c: (c.type == "CURVE" and max(q.co.z for q in c.data.splines[0].points) > 9) * 50 + (max(v[2] for v in c.bound_box) if c.type == "MESH" else 0) + c.location.z * (c.type != "MESH"); order = [hull, deck] + sorted([c for c in rest_ if c not in (hull, deck)], key=top)
    def f(t, d):
        u = t / d; sea.tick(t); a, b, c = d * .28, d * .55, d * .74; [setattr(r, "hide_render", t < i * .05 - .55 or t > a + .25) for i, r in enumerate(ribs)]; show(hull, t > a); hull.scale = (1 + .03 * (1 - ramp(t, a, a + .2)),) * 3; show(deck, t > a + .25)
        for i, o in enumerate(order[2:]): show(o, t > a + .35 + (b - a) * i / len(order))
        show(g.yr, t > b); op = ramp(t, c, c + .6); g.rig(.9, op, 1.6 + .2 * sin(t * 4), t)
        if t <= b: show(g.yr, False)
        g.tick(t); g.pen.o.hide_render = t < b; p.location.x = -13 + .8 * t; p2.location.x = 12 - .7 * t
        for i, m in enumerate(M): m.pose("stand"); m.idle(t, i); k = abs(sin(t * 7 + i * 1.1)); (m.arm(0, 1.0 + 1.3 * k, .1, .4), m.arm(1, 1.0, .1, .5)) if t < c else [m.arm(s, .2, 2.3 + .2 * sin(t * 8 + i), .1, -.2) for s in (0, 1)]; m.mood("neutral" if t < c else "happy"); m.root.location.z = (0 if i != 2 else -.1) + (.18 * abs(sin(t * 6 + i)) if t > c else 0)
        K.pose("hipshands"); K.idle(t); K.mood("smug" if t < c else "happy"); K.look(.1, 0); t > c and [K.arm(s, .2, 2.35 + .12 * sin(t * 8), .1, -.25) for s in (0, 1)]; cam.at(lerp((2.2, -18.5, 3.2), (.6, -18.2, 3.6), ease(u)), lerp((-.3, 0, 4.0), (-.3, 0, 5.0), ease(u)), 27)
    return f


SHOTS = [
    ("In 1439, Venice sent a fleet of warships over the mountains.", s1, {"big": "1439", "sfx": [("wind", 0, .7), ("rumble", 0, .5), ("crack", .5, .5), ("hit", 0, .8)], "hold": .1}),
    ("Milan was besieging the city of Brescia, and blocked the river to Lake Garda.", s2, {"say": "Milan was besieging the city of Breshah, and blocked the river to Lake Garda.", "sfx": [("boom", .95, .9), ("crowd", 0, .25)]}),
    ("So an engineer and a Greek sailor had a plan: come in from behind, over land.", s3, {"exposure": .25, "sfx": [("pop", .5, .4), ("steps", .8, .25, 2)]}),
    ("About thirty ships went up another river, and then right out of the water.", s4, {"sfx": [("sea", 0, .5), ("splash", .2, .5), ("crack", 1.6, .5), ("rumble", 0, .35)]}),
    ("Two thousand oxen pulled. A single big galley took more than two hundred.", s5, {"big": "2,000 OXEN", "sfx": [("steps", 0, .5, 4), ("rumble", 0, .45), ("bell", .6, .25)]}),
    ("Some houses stood in the way. So they were torn down.", s6, {"full": True, "sfx": [("rumble", 0, .4), ("crack", 1.2, .6), ("boom", 1.95, .8)]}),
    ("On the way there was a small lake. For a moment, they were ships again.", s7, {"sfx": [("sea", 0, .4), ("splash", .5, .3), ("splash", 2.3, .3)]}),
    ("Then came the steep drop to Lake Garda. They tied the ships to trees and rocks.", s8, {"sfx": [("wind", 0, .5), ("crack", .4, .5), ("crack", 2.1, .6), ("rumble", 0, .4)]}),
    ("And they opened the sails. The wind from the lake became a brake.", s9, {"sfx": [("wind", 0, .9), ("whoosh", .5, .8), ("flap", .6, .6, 1)]}),
    ("After fifteen days, the fleet was on the lake. In September, Milan destroyed it.", s10, {"sfx": [("sea", 0, .6), ("horn", 2.0, .4), ("crack", 3.0, .8), ("splash", 3.2, .7), ("crack", 3.7, .7)]}),
    ("Only two ships got away. So Venice built a new fleet, right on the shore. And won.", s11, {"sfx": [("click", .2, .5), ("click", .6, .5), ("click", 1.0, .5), ("click", 1.5, .5), ("click", 2.0, .5), ("crowd", 4.0, .6), ("bell", 4.1, .4)], "hold": .4}),
]
