"""Weird History 3D studio: everything that is needed to build and animate a real 3D scene in Blender (module bpy).
Read STUDIO.md first. Units are metres, z is up, figures look towards -y (towards the default camera)."""
import bpy, bmesh, math, random
from mathutils import Vector, Euler, Matrix

sin, cos, pi = math.sin, math.cos, math.pi
R = random.Random(7)


# ---------------------------------------------------------------- time helpers
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, a, b): return ease((t - a) / (b - a)) if b != a else float(t >= a)      # 0 before a, 1 after b, smooth
def lerp(a, b, u): return [x + (y - x) * u for x, y in zip(a, b)] if hasattr(a, "__len__") else a + (b - a) * u
def back(x): x = clamp(x); return 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2         # overshoot, for pop-ups
def bounce(t, f=2.0, d=4.0): return math.exp(-d * t) * cos(2 * pi * f * t) if t > 0 else 1.0
def shake(t, amp=1.0, seed=0): return (sin(t * 47 + seed) * .6 + sin(t * 83 + seed * 2) * .4) * amp


# ---------------------------------------------------------------- materials
MATS = {}
def srgb(c):
    """(230, 120, 40) or '#e67828' to linear colour."""
    if isinstance(c, str): c = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return tuple(((v / 255) / 12.92 if v <= 10 else (((v / 255) + .055) / 1.055) ** 2.4) for v in c[:3]) + (1,)


def mat(color, rough=.55, metal=0.0, emit=0.0, coat=0.0, grain=0.0, scale=8.0, bump=0.0, color2=None, sss=0.0, alpha=1.0, glass=False):
    """Paint. grain mixes in color2 (or a darker tone) with noise of the given scale, bump makes the surface rough to the eye."""
    key = (str(color), rough, metal, emit, coat, grain, scale, bump, str(color2), sss, alpha, glass)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new("m"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; c = srgb(color)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .15
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.05, .02, .01)
    if emit: b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = emit
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if glass: b.inputs["Transmission Weight"].default_value = 1; b.inputs["IOR"].default_value = 1.2
    if grain or bump:
        tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 4
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        if grain:
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
            mx.inputs[6].default_value = c
            mx.inputs[7].default_value = srgb(color2) if color2 else tuple(v * .45 for v in c[:3]) + (1,)
            r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value = .42; r.inputs[2].default_value = .68; r.inputs[4].default_value = grain
            nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        if bump:
            bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = bump; bu.inputs["Distance"].default_value = .05
            nt.links.new(n.outputs[0], bu.inputs["Height"]); nt.links.new(bu.outputs[0], b.inputs["Normal"])
    MATS[key] = m
    return m


WOOD = lambda c="#8a5a33": mat(c, .7, grain=.8, scale=6, bump=.3)
STEEL = lambda c="#7f8790": mat(c, .4, .35, grain=.35, scale=5)
IRON = lambda: mat("#30343a", .45, .6, grain=.3, scale=9)
STONE = lambda c="#9a958c": mat(c, .9, grain=.7, scale=3, bump=.6)
BRICKRED = lambda: mat("#9c4a38", .85, grain=.6, scale=9, bump=.4)
GRASS = lambda c="#5d8a3a": mat(c, .95, grain=.8, scale=1.6, bump=.8, color2="#3f6a2a")
SAND = lambda: mat("#d3b27c", .95, grain=.5, scale=1.2, bump=.6, color2="#b8935e")
SNOW = lambda: mat("#eef3f8", .7, grain=.25, scale=.9, bump=.6, color2="#c9d9ea")
ICE = lambda: mat("#bfe3f2", .18, grain=.7, scale=.35, bump=.5, color2="#eefaff", coat=.6)
MUD = lambda: mat("#6b5138", .95, grain=.8, scale=2, bump=.9, color2="#46331f")
CONCRETE = lambda: mat("#8f9193", .85, grain=.5, scale=1.1, bump=.3, color2="#6f7274")
GOLD = lambda: mat("#e2b23c", .25, .9)
GLASS = lambda: mat("#9cc4d6", .08, .1, coat=1)
SKIN = "#e0a583"


# ---------------------------------------------------------------- objects
def link(o, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=None):
    bpy.context.scene.collection.objects.link(o)
    if parent is not None: o.parent = parent
    o.location = loc; o.rotation_euler = rot
    if scale is not None: o.scale = scale if hasattr(scale, "__len__") else (scale,) * 3
    return o


def empty(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=None):
    """Invisible joint. Move, turn or scale it and everything that hangs on it follows."""
    return link(bpy.data.objects.new("e", None), parent, loc, rot, scale)


def _obj(bm, material, smooth, parent, loc, rot, scale):
    me = bpy.data.meshes.new("x"); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    me.materials.append(material if not isinstance(material, (str, tuple, list)) else mat(material))
    return link(bpy.data.objects.new("x", me), parent, loc, rot, scale)


def box(size, material, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, bevel=.02, scale=None):
    """Box, loc is its centre."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    b = min(bevel, min(size) * .45)
    if b > 0: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=b, segments=2, affect="EDGES", profile=.6)
    return _obj(bm, material, False, parent, loc, rot, scale)


def cyl(r, h, material, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, r2=None, seg=28, bevel=.01, scale=None):
    """Cylinder or cone along z, loc is its centre. r2 is the upper radius."""
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if bevel and (r2 is None or r2 > bevel * 2):
        e = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
        bmesh.ops.bevel(bm, geom=e, offset=min(bevel, h * .3, r * .3), segments=2, affect="EDGES", profile=.6)
    o = _obj(bm, material, True, parent, loc, rot, scale)
    for p in o.data.polygons:
        if len(p.vertices) > 8: p.use_smooth = False
    return o


def ball(r, material, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, scale=None, seg=28):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg // 2), radius=r)
    return _obj(bm, material, True, parent, loc, rot, scale)


def rock(r, material, loc=(0, 0, 0), parent=None, scale=None, seed=0, rough=.35, detail=2):
    """Uneven lump: rock, bush, cloud, snow heap, tree crown."""
    q = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=r)
    dirs = [Vector((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-1, 1))).normalized() for _ in range(9)]
    for v in bm.verts:
        n = v.co.normalized(); v.co *= 1 + rough * (max(n.dot(d) for d in dirs) - .75) * 1.6
    return _obj(bm, material, detail > 2, parent, loc, (0, 0, q.uniform(0, 6)), scale)


def capsule(r, a, b, material, parent=None, r2=None, seg=20):
    """Rounded stick from point a to point b (arms, legs, handles)."""
    a, b = Vector(a), Vector(b); r2 = r if r2 is None else r2; L = (b - a).length
    prof = [(r * cos(x), -r * sin(x)) for x in [pi / 2 * (1 - i / 5) for i in range(6)]] + [(r2 * cos(x), L + r2 * sin(x)) for x in [pi / 2 * i / 5 for i in range(6)]]
    o = lathe(prof, material, parent=parent, seg=seg); o.location = a
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return o


def lathe(profile, material, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=32, scale=None, smooth=True):
    """Turns a profile [(radius, z), ...] around z: bottles, barrels, domes, wheels, bells."""
    bm = bmesh.new(); rings = []
    for r, z in profile:
        rings.append([bm.verts.new((0, 0, z))] if r < 1e-5 else [bm.verts.new((r * cos(2 * pi * i / seg), r * sin(2 * pi * i / seg), z)) for i in range(seg)])
    for A, B in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            f = [A[0], B[i], B[j]] if len(A) == 1 and len(B) > 1 else [A[i], A[j], B[0]] if len(B) == 1 and len(A) > 1 else [A[i], A[j], B[j], B[i]] if len(A) > 1 else None
            if f: bm.faces.new(f)
    return _obj(bm, material, smooth, parent, loc, rot, scale)


def slab(points, depth, material, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, bevel=.01, scale=None):
    """Flat shape from 2D points (x, z) in order around the outline (lines must not cross, or it turns black), depth goes along y, centred: wings, fins, signs, house fronts."""
    bm = bmesh.new()
    a = [bm.verts.new((x, -depth / 2, z)) for x, z in points]; b = [bm.verts.new((x, depth / 2, z)) for x, z in points]
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(len(a)): bm.faces.new((a[i], b[i], b[(i + 1) % len(a)], a[(i + 1) % len(a)]))
    if bevel: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, depth * .3), segments=2, affect="EDGES", profile=.6)
    return _obj(bm, material, False, parent, loc, rot, scale)


def tube(points, r, material, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Rope, pipe, wire or rail through 3D points."""
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(points) - 1)
    for p, q in zip(sp.points, points): p.co = (*q, 1)
    cu.materials.append(material)
    return link(bpy.data.objects.new("t", cu), parent, loc, rot)


def loft(sections, material, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, smooth=True, caps=True, scale=None):
    """Skin over cross sections, each a list of (x, y, z) with the same number of points: ship hulls, fuselages, animals."""
    bm = bmesh.new(); rows = [[bm.verts.new(p) for p in s] for s in sections]; n = len(rows[0])
    for A, B in zip(rows, rows[1:]):
        for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    if caps: bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return _obj(bm, material, smooth, parent, loc, rot, scale)


def body(stations, material, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=24, scale=None):
    """Round body along y from [(y, radius_x, radius_z, z_centre), ...]: fuselages, submarines, bombs, fish, birds."""
    return loft([[(rx * cos(2 * pi * i / seg), y, z + rz * sin(2 * pi * i / seg)) for i in range(seg)] for y, rx, rz, z in stations], material, loc, rot, parent, scale=scale)


def text3d(s, size, material, loc=(0, 0, 0), rot=(pi / 2, 0, 0), parent=None, depth=.02):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = s; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = depth; cu.bevel_depth = depth * .2
    cu.materials.append(material); return link(bpy.data.objects.new("txt", cu), parent, loc, rot)


def copy(o, loc, rot=None, scale=None, parent=None):
    """Cheap copy with its children, shares the mesh. Use it for crowds, forests, waves of planes."""
    n = o.copy(); bpy.context.scene.collection.objects.link(n); n.parent = parent if parent is not None else o.parent
    if loc is not None: n.location = loc
    if rot is not None: n.rotation_euler = rot
    if scale is not None: n.scale = scale if hasattr(scale, "__len__") else (scale,) * 3
    for c in list(o.children):
        k = copy(c, None, parent=n); k.matrix_parent_inverse = c.matrix_parent_inverse.copy()
    return n


def show(o, on=True):
    o.hide_render = not on
    for c in o.children: show(c, on)


def aim(o, target, up="Y", track="-Z"):
    d = Vector(target) - Vector(o.location); o.rotation_euler = d.to_track_quat(track, up).to_euler()


# ---------------------------------------------------------------- figures
class Fig:
    """Toy figure with joints, 1.75 m tall. Options:
    coat, pants, skin, boots, hair (colours) | hat: None, officer, sailor, helmet, tommy (flat British helmet), us (US helmet), flight (leather cap with goggles),
    fur, top, flatcap, tricorn, straw, crown, beanie | stache, beard (colour) | belt, buttons, tie, scarf, apron, longcoat, epaulettes (True or colour) | glasses | bald (hair colour only for the brows) | fat (1.0 normal)."""

    def __init__(s, coat="#4e5b3c", pants=None, skin=SKIN, boots="#2c221b", hair="#3a2618", hat=None, hatc=None, stache=None, beard=None, belt=None, buttons=None,
                 tie=None, scarf=None, apron=None, longcoat=False, epaulettes=None, glasses=False, bald=False, fat=1.0, loc=(0, 0, 0), rot=0.0, scale=1.0, parent=None):
        C = mat(coat, .8, grain=.25, scale=14, bump=.12); P = mat(pants or coat, .8, grain=.25, scale=14, bump=.12)
        S = mat(skin, .5, sss=.08); B = mat(boots, .35, coat=.3); H = mat(hair, .6, bump=.5, scale=30)
        s.root = empty(parent, loc, (0, 0, rot), scale); s.hip = empty(s.root, (0, 0, .62)); s.spine = empty(s.hip)
        f = fat
        lathe([(0, -.06), (.17 * f, -.05), (.215 * f, .03), (.225 * f, .15), (.215 * f, .32), (.2, .45), (.15, .54), (.07, .58), (0, .585)], C, parent=s.spine, scale=(1, .82, 1))
        if longcoat: lathe([(.2 * f, .1), (.24 * f, -.1), (.29 * f, -.36), (.27 * f, -.36), (.2 * f, -.05)], C, parent=s.spine, scale=(1, .88, 1))
        if belt: lathe([(.219 * f, .06), (.235 * f, .065), (.235 * f, .115), (.219 * f, .12)], mat(belt if isinstance(belt, str) else "#2b1d12", .4, coat=.3), parent=s.spine, scale=(1, .84, 1)); box((.075, .02, .06), GOLD(), (0, -.2 * f, .09), parent=s.spine)
        if buttons:
            for z in (.2, .29, .38): ball(.016, GOLD() if buttons is True else mat(buttons), (0, -.182 * (f if z < .3 else 1) + (z - .2) * .06, z), parent=s.spine, seg=12)
        if tie: slab([(-.03, .52), (.03, .52), (.035, .25), (0, .2), (-.035, .25)], .02, mat(tie), (0, -.18, 0), (-.1, 0, 0), s.spine)
        if apron: box((.3 * f, .03, .5), mat(apron, .85, bump=.2), (0, -.19 * f, .05), parent=s.spine)
        if scarf: lathe([(.1, .5), (.17, .5), (.18, .55), (.15, .6), (.09, .6)], mat(scarf, .9, bump=.5, scale=30), parent=s.spine)
        if epaulettes:
            for x in (-1, 1): box((.13, .11, .03), GOLD() if epaulettes is True else mat(epaulettes), (.18 * x, 0, .5), (0, .35 * x, 0), s.spine)
        # head
        s.neck = empty(s.spine, (0, 0, .56)); h = s.head = empty(s.neck, (0, 0, .2))
        ball(.225, S, (0, 0, .02), parent=h, scale=(1, .95, 1.04)); ball(.17, S, (0, -.03, -.09), parent=h, scale=(1, .95, .75))
        ball(.045, S, (0, -.228, -.01), parent=h, scale=(.9, .9, .85))
        for x in (-1, 1): ball(.05, S, (.222 * x, .01, 0), parent=h, scale=(.45, .8, 1))
        W = mat("#fbfaf5", .2, coat=.6); K = mat("#17110d", .12, coat=1)
        s.eyes, s.brows = [], []
        for x in (-1, 1):
            e = empty(h, (.082 * x, -.186, .045)); ball(.043, W, parent=e, scale=(.92, .55, 1.12)); ball(.024, K, (-.004 * x, -.021, 0), parent=e, scale=(1, .55, 1.1), seg=16)
            ball(.007, mat("#ffffff", .2, emit=.8), (.008, -.036, .012), parent=e, seg=8); s.eyes.append(e)
            b = empty(h, (.085 * x, -.212, .118)); capsule(.012, (-.036, 0, 0), (.036, 0, 0), H, b, seg=10); s.brows.append(b)
        s.mouth = empty(h, (0, -.2, -.105), (.25, 0, 0)); ball(.034, mat("#5b1f1c", .5), parent=s.mouth, scale=(1.1, .35, .34), seg=16)
        if stache:
            M = mat(stache, .7, bump=.5, scale=30)
            for x in (-1, 1): ball(.042, M, (.034 * x, -.212, -.062), (0, .35 * x, 0), h, (1.25, .6, .55), 16)
        if beard: ball(.17, mat(beard, .8, bump=.7, scale=26), (0, -.045, -.15), parent=h, scale=(1.02, .95, .8)); s.mouth.location = (0, -.215, -.1)
        if glasses:
            for x in (-1, 1): tube([(.082 * x + .055 * cos(a * pi / 8), -.235, .045 + .055 * sin(a * pi / 8)) for a in range(17)], .006, IRON(), h)
            tube([(-.03, -.237, .05), (.03, -.237, .05)], .006, IRON(), h)
        if hair and not bald and hat not in ("flight", "fur", "helmet"):
            lathe([(0, .275), (.1, .262), (.18, .205), (.232, .12), (.246, .05), (.243, .02), (.21, .01)], H, (0, .012, .006), (-.5, 0, 0), h)
        s._hat(hat, hatc, coat, h)
        # limbs: shoulder -> elbow -> hand, hip -> knee -> foot
        s.sh, s.el, s.hand, s.th, s.kn, s.ft = [], [], [], [], [], []
        for x in (-1, 1):
            a = empty(s.spine, (.2 * x, 0, .47)); capsule(.068, (0, 0, 0), (0, 0, -.2), C, a, .06); e = empty(a, (0, 0, -.22)); capsule(.06, (0, 0, 0), (0, 0, -.15), C, e, .055)
            hnd = empty(e, (0, 0, -.235)); ball(.062, S, parent=hnd, scale=(.85, .95, 1.1), seg=18); ball(.024, S, (0, -.05, .025), parent=hnd, seg=12)
            s.sh.append(a); s.el.append(e); s.hand.append(hnd)
            l = empty(s.hip, (.105 * x, 0, -.02)); capsule(.09, (0, 0, 0), (0, 0, -.24), P, l, .08); k = empty(l, (0, 0, -.27)); capsule(.078, (0, 0, 0), (0, 0, -.12), P, k, .075)
            cyl(.085, .16, B, (0, 0, -.2), parent=k); ft = empty(k, (0, 0, -.27)); ball(.095, B, (0, -.05, -.015), parent=ft, scale=(.95, 1.55, .72)); s.th.append(l); s.kn.append(k); s.ft.append(ft)
        s.pose("stand")

    def _hat(s, k, c, coat, h):
        if not k: return
        cm = mat(c or coat, .75, grain=.2, scale=16)
        if k == "officer":
            lathe([(.2, .1), (.235, .1), (.235, .17), (.3, .235), (.27, .27), (0, .285)], cm, (0, .01, .01), (-.08, 0, 0), h); lathe([(.236, .105), (.241, .11), (.241, .15), (.236, .155)], mat("#1d1a18", .5), (0, .01, .01), (-.08, 0, 0), h)
            ball(.17, mat("#14110f", .15, coat=1), (0, -.15, .115), (.3, 0, 0), h, (1.1, .95, .12)); ball(.026, GOLD(), (0, -.262, .205), parent=h, seg=12)
        elif k == "sailor": lathe([(.2, .1), (.225, .1), (.235, .16), (.235, .2), (0, .235)], mat(c or "#f3f3ee", .8), (0, .02, .02), (-.15, 0, 0), h); lathe([(.228, .1), (.238, .1), (.243, .14), (.236, .145)], mat("#1b2747"), (0, .02, .02), (-.15, 0, 0), h)
        elif k == "tommy": lathe([(.36, .1), (.37, .108), (.27, .15), (.22, .22), (.12, .27), (0, .28)], mat(c or "#5c5a3e", .6, .2, grain=.4), (0, 0, .015), (-.05, 0, 0), h, scale=(1, 1.05, 1))
        elif k == "us": lathe([(.255, .02), (.272, .03), (.264, .1), (.237, .19), (.14, .27), (0, .295)], mat(c or "#4d5533", .7, .1, grain=.4), (0, .01, .05), (-.26, 0, 0), h, scale=(1, 1.1, 1))
        elif k == "helmet": lathe([(.29, -.05), (.3, -.04), (.262, .05), (.24, .17), (.15, .27), (0, .295)], mat(c or "#4f5650", .55, .2, grain=.4), (0, .015, .05), (-.36, 0, 0), h, scale=(1, 1.08, 1))
        elif k == "flight":
            L = mat(c or "#5a3820", .55, grain=.4, scale=10, coat=.2); lathe([(.215, -.09), (.248, -.05), (.258, .05), (.22, .17), (.125, .245), (0, .268)], L, (0, .012, .01), (-.8, 0, 0), h)
            for x in (-1, 1): ball(.07, L, (.226 * x, .02, -.03), parent=h, scale=(.45, 1, 1.1)); cyl(.062, .05, IRON(), (.078 * x, -.19, .205), (1.0, 0, 0), h); cyl(.05, .054, GLASS(), (.078 * x, -.194, .208), (1.0, 0, 0), h)
        elif k == "fur":
            F = mat(c or "#4a3626", .95, bump=1, scale=26); lathe([(.24, .06), (.275, .08), (.275, .19), (.22, .27), (0, .29)], F, (0, .01, 0), (-.08, 0, 0), h)
            for x in (-1, 1): ball(.085, F, (.225 * x, .02, -.05), parent=h, scale=(.5, 1, 1.5))
        elif k == "top": lathe([(.33, .13), (.34, .14), (.215, .155), (.2, .19), (.215, .5), (0, .51)], mat(c or "#1c1a20", .35, coat=.3), (0, .01, .02), (-.08, 0, 0), h); lathe([(.21, .16), (.214, .16), (.206, .22), (.2, .22)], mat("#7d1f27"), (0, .01, .02), (-.08, 0, 0), h)
        elif k == "flatcap": ball(.25, cm, (0, -.01, .15), (-.05, 0, 0), h, (1.02, 1.12, .42)); ball(.15, cm, (0, -.2, .115), (.25, 0, 0), h, (1.1, .8, .14))
        elif k == "tricorn":
            cyl(.2, .14, cm, (0, .01, .2), (-.08, 0, 0), h, r2=.17)
            for i in range(3): slab([(-.33, 0), (.33, 0), (.2, .15), (0, .19), (-.2, .15)], .03, cm, (.17 * sin(i * 2.094), .01 - .17 * cos(i * 2.094), .13), (-.18 * cos(i * 2.094) - .08, -.18 * sin(i * 2.094), i * 2.094), h)
        elif k == "straw": lathe([(.38, .12), (.385, .13), (.21, .15), (.2, .25), (0, .28)], mat(c or "#e0c070", .85, bump=.6, scale=40), (0, .01, .01), (-.08, 0, 0), h)
        elif k == "crown":
            lathe([(.2, .1), (.215, .1), (.225, .2), (.21, .2)], GOLD(), (0, .01, .02), (-.08, 0, 0), h)
            for i in range(8): cyl(.035, .11, GOLD(), (.215 * cos(i * pi / 4), .01 + .215 * sin(i * pi / 4), .27), parent=h, r2=.002, seg=8, bevel=0)
        elif k == "beanie": lathe([(.235, .05), (.25, .06), (.25, .12), (.24, .13), (.2, .21), (.1, .265), (0, .28)], mat(c or "#27406b", .9, bump=.6, scale=36), (0, .015, .045), (-.25, 0, 0), h)

    # ---- animation, call these every frame
    def arm(s, side, fwd=0.0, out=.12, bend=.2, inward=0.0, turn=0.0):
        """side 0 = its right (left in the picture), 1 = its left. fwd: 0 hangs down, 1.57 straight forward, more than 2 covers the face. out: away from the body, 1.57 sideways, 2.45 up beside the head (waving, cheering).
        bend: elbow forwards. inward: elbow sideways, > 0 brings the hand to the belly, < 0 up to the head when the arm is raised sideways."""
        x = -1 if side == 0 else 1
        s.sh[side].rotation_euler = (-fwd, -out * x, turn * x); s.el[side].rotation_euler = (-bend, inward * x, 0)

    def reach(s, side, p, pole=None):
        """Puts a hand on the world point p (bar, rope, glass, own mouth). Call it last, after pose, idle and everything that moves the body. Arm length is .45 m times the scale."""
        bpy.context.view_layer.update(); x = -1 if side == 0 else 1; a, b = .22, .235; S = Vector((.2 * x, 0, .47)); d = s.spine.matrix_world.inverted() @ Vector(p) - S; L = clamp(d.length, .06, a + b - .004); d = d.normalized()
        o = Vector(pole or (.7 * x, .25, -1)); o = (o - d * o.dot(d)).normalized(); c = (a * a + L * L - b * b) / (2 * a * L); E = d * a * c + o * a * math.sqrt(max(0, 1 - c * c)); q = E.to_track_quat("-Z", "Y"); s.sh[side].rotation_euler = q.to_euler(); s.el[side].rotation_euler = (q.inverted() @ (d * L - E)).to_track_quat("-Z", "Y").to_euler()

    def leg(s, side, fwd=0.0, bend=0.0, out=.02):
        x = -1 if side == 0 else 1
        s.th[side].rotation_euler = (-fwd, -out * x, 0); s.kn[side].rotation_euler = (bend, 0, 0); s.ft[side].rotation_euler = (clamp(fwd - bend, -.6, .6), 0, 0)

    def pose(s, name, t=0.0):
        s.hip.location.z = .62; s.hip.rotation_euler = s.spine.rotation_euler = s.neck.rotation_euler = (0, 0, 0)
        for i in (0, 1): s.arm(i); s.leg(i)
        if name == "sit": s.hip.location.z = .42; [s.leg(i, 1.5, 1.45) for i in (0, 1)]; [s.arm(i, .7, .1, .7) for i in (0, 1)]
        elif name == "kneel": s.hip.location.z = .4; s.leg(0, 1.45, 1.5); s.leg(1, -.1, 1.45)
        elif name == "crouch": s.hip.location.z = .4; [s.leg(i, 1.2, 1.9) for i in (0, 1)]; s.spine.rotation_euler.x = .45; [s.arm(i, .9, .2, .8) for i in (0, 1)]
        elif name == "salute": s.arm(0, .35, 1.25, .1, -2.25)
        elif name == "point": s.arm(0, 1.5, .15, .05)
        elif name == "armsup": [s.arm(i, .25, 2.45, .1, -.25) for i in (0, 1)]
        elif name == "hipshands": [s.arm(i, -.15, .85, .25, 1.75) for i in (0, 1)]
        elif name == "think": s.arm(0, .8, .05, 2.1, .45); s.arm(1, .55, .1, 1.1, 1.0); s.neck.rotation_euler.x = .1
        elif name == "hold": [s.arm(i, .85, .1, .75, .3) for i in (0, 1)]
        elif name == "swim": s.hip.rotation_euler.x = 1.35; [s.arm(i, 2.8, .2, .1) for i in (0, 1)]

    def idle(s, t, seed=0.0):
        """Breathing, blinking, small head movements. Add it after pose()."""
        s.spine.scale = (1, 1, 1 + .012 * sin(t * 2.6 + seed)); s.neck.rotation_euler.z += .07 * sin(t * .9 + seed * 3); s.neck.rotation_euler.x += .03 * sin(t * 1.7 + seed)
        b = (t + seed * 1.7) % 3.1; s.blink(b < .12)

    def blink(s, on=True):
        for e in s.eyes: e.scale.z = .12 if on else 1

    def look(s, yaw=0.0, pitch=0.0, roll=0.0):
        """yaw > 0 looks to the right side of the picture, pitch > 0 looks down."""
        s.neck.rotation_euler = (pitch, roll, yaw)

    def mood(s, m="neutral"):
        a, z, w, o = {"neutral": (0, 0, 1, .34), "angry": (.45, -.02, .9, .3), "sad": (-.4, .01, .8, .3), "shock": (-.15, .035, .75, 1.15), "smug": (.12, .01, 1.35, .25), "happy": (-.1, .02, 1.5, .55), "scared": (-.45, .03, 1.2, .7)}[m]
        for x, b in zip((-1, 1), s.brows): b.rotation_euler = (0, -a * x, 0); b.location.z = .118 + z
        s._mw, s._mo = w, o; s.mouth.scale = (w, 1, o / .34)
        for e in s.eyes: e.scale = (1.15, 1, 1.18) if m in ("shock", "scared") else (1, 1, 1)

    def talk(s, t):
        s.mouth.scale.z = 1 + 1.9 * abs(sin(t * 11) * sin(t * 4.3 + 1)); s.neck.rotation_euler.x += .05 * sin(t * 7)

    def walk(s, t, speed=1.0, stride=.62, arms=True):
        """Steps on the spot. Move root.location yourself: about 1.25 m per second at speed 1."""
        p = t * 2 * pi * speed * .95
        for i, k in ((0, 0), (1, pi)):
            s.leg(i, stride * sin(p + k), .75 * max(0, cos(p + k)) + .08)
            if arms: s.arm(i, -stride * .8 * sin(p + k), .13, .45)
        s.hip.location.z = .61 + .022 * abs(cos(p)); s.spine.rotation_euler = (.05, 0, .07 * sin(p))

    def run(s, t, speed=1.7):
        s.walk(t, speed, 1.0); s.spine.rotation_euler.x = .28; [s.arm(i, -1.0 * sin(t * 2 * pi * speed * .95 + k), .15, 1.5) for i, k in ((0, 0), (1, pi))]


# ---------------------------------------------------------------- places
def world(top="#3f7fc4", horizon="#cfe2ee", light=1.0, clouds=.55, cloud="#ffffff", cloud_scale=2.2, stars=False):
    """Sky with drawn clouds. It also lights the scene."""
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links
    bg = N["Background"]; bg.inputs[1].default_value = light
    tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sx.inputs[0])
    r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value = -.02; r.inputs[2].default_value = .55; L.new(sx.outputs[2], r.inputs[0])
    m = N.new("ShaderNodeMix"); m.data_type = "RGBA"; m.inputs[6].default_value = srgb(horizon); m.inputs[7].default_value = srgb(top); L.new(r.outputs[0], m.inputs[0]); out = m.outputs[2]
    if clouds:
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 3.2); L.new(tc.outputs["Generated"], mp.inputs[0])
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = cloud_scale; n.inputs["Detail"].default_value = 6; n.inputs["Roughness"].default_value = .58; L.new(mp.outputs[0], n.inputs["Vector"])
        q = N.new("ShaderNodeMapRange"); q.inputs[1].default_value = .72 - .32 * clouds; q.inputs[2].default_value = .86 - .3 * clouds; q.interpolation_type = "SMOOTHSTEP"; L.new(n.outputs[0], q.inputs[0])
        f = N.new("ShaderNodeMapRange"); f.inputs[1].default_value = .0; f.inputs[2].default_value = .16; L.new(sx.outputs[2], f.inputs[0])
        mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(q.outputs[0], mu.inputs[0]); L.new(f.outputs[0], mu.inputs[1])
        m2 = N.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.inputs[7].default_value = srgb(cloud); L.new(mu.outputs[0], m2.inputs[0]); L.new(out, m2.inputs[6]); out = m2.outputs[2]; w["map"] = mp.name
    if stars:
        v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 95; L.new(tc.outputs["Generated"], v.inputs["Vector"]); st = N.new("ShaderNodeMapRange"); st.inputs[1].default_value = .1; st.inputs[2].default_value = .04; L.new(v.outputs[0], st.inputs[0])
        m3 = N.new("ShaderNodeMix"); m3.data_type = "RGBA"; m3.blend_type = "ADD"; m3.inputs[0].default_value = 1; L.new(out, m3.inputs[6]); L.new(st.outputs[0], m3.inputs[7]); out = m3.outputs[2]
    L.new(out, bg.inputs[0])
    return w


def cloud_drift(x):
    w = bpy.context.scene.world
    if w and "map" in w: w.node_tree.nodes[w["map"]].inputs["Location"].default_value = (x, 0, 0)


def sun(angle=40, side=-35, power=3.6, color="#fff0d8", soft=2.5):
    """angle: height above the horizon in degrees. side: 0 = from behind the camera, -90 = from the left, 180 = against the camera."""
    l = bpy.data.lights.new("sun", "SUN"); l.energy = power; l.color = srgb(color)[:3]; l.angle = math.radians(soft)
    return link(bpy.data.objects.new("sun", l), rot=(math.radians(90 - angle), 0, math.radians(side)))


def lamp(loc, power=60, color="#ffc27a", size=.3, parent=None):
    l = bpy.data.lights.new("p", "POINT"); l.energy = power; l.color = srgb(color)[:3]; l.shadow_soft_size = size; return link(bpy.data.objects.new("p", l), parent, loc)


def area(loc, target, power=300, color="#ffffff", size=3.0):
    l = bpy.data.lights.new("a", "AREA"); l.energy = power; l.color = srgb(color)[:3]; l.size = size; o = link(bpy.data.objects.new("a", l), loc=loc); aim(o, target); return o


SKIES = {   # world, sun
    "day": (dict(), dict()),
    "morning": (dict(top="#6f9fd0", horizon="#fbe3c0", clouds=.5, cloud="#fff3e2"), dict(angle=22, side=-55, power=3.8, color="#ffd9a0")),
    "golden": (dict(top="#5b7fb5", horizon="#ffc27d", clouds=.6, cloud="#ffd9b0", light=.8), dict(angle=14, side=-60, power=4.2, color="#ffb566")),
    "grey": (dict(top="#8c9aa8", horizon="#c9d1d6", clouds=.8, cloud="#dfe4e8", light=.95), dict(angle=50, power=1.4, color="#eef4ff", soft=20)),
    "storm": (dict(top="#39434f", horizon="#78848e", clouds=.95, cloud="#59646f", light=.7), dict(angle=45, power=1.3, color="#cfe0ff", soft=15)),
    "night": (dict(top="#070d20", horizon="#1d3157", clouds=.3, cloud="#223a63", light=.55, stars=True), dict(angle=38, side=50, power=1.1, color="#a9c6ff", soft=3)),
    "winter": (dict(top="#6f9fcf", horizon="#e6eef5", clouds=.5), dict(angle=28, side=-50, power=3.2, color="#fff1dc")),
}


def sky(name="day", **over):
    a, b = SKIES[name]; world(**{**a, **{k: v for k, v in over.items() if k not in ("angle", "side", "power", "color", "soft")}})
    return sun(**{**b, **{k: v for k, v in over.items() if k in ("angle", "side", "power", "color", "soft")}})


def boards(x, y, color="#7a5433", loc=(0, 0, 0), width=.32, parent=None):
    """Wooden floor of single planks, also good for decks, piers and stages."""
    c = [int(color[i:i + 2], 16) for i in (1, 3, 5)]; q = random.Random(4); n = max(1, round(x / width)); w = x / n
    for i in range(n): k = q.choice((.86, .94, 1, 1.08)); box((w - .012, y, .08), mat(tuple(min(255, v * k) for v in c), .55, grain=.35, scale=3, coat=.15), (loc[0] - x / 2 + w * (i + .5), loc[1], loc[2] - .04), parent=parent, bevel=.008)


def room(size=(6, 6, 4.6), wall="#b9a889", floor="#7a5433", back=True, left=True, right=True):
    """Inside of a room, open towards the camera. Light it with area() and lamp()."""
    x, y, z = size; W = mat(wall, .9, grain=.12, scale=.7, bump=.12); box((x, y + 6, .1), mat("#1c130c"), (0, -3, -.14)); boards(x, y + 6, floor, (0, -3, 0))
    if back: box((x, .06, .16), WOOD(floor), (0, y / 2 - .06, .08)); box((x, .05, .07), WOOD(floor), (0, y / 2 - .06, 1.0)); box((x, .04, .98), mat(tuple(int(int(wall[i:i + 2], 16) * .72) for i in (1, 3, 5)) if isinstance(wall, str) else wall, .8, grain=.12, scale=1), (0, y / 2 - .05, .5))
    if back: box((x, .1, z), W, (0, y / 2, z / 2))
    if left: box((.1, y, z), W, (-x / 2, 0, z / 2))
    if right: box((.1, y, z), W, (x / 2, 0, z / 2))
    world("#2a2622", "#3a332b", .5, 0)


def window(loc, w=1.0, h=1.4, view="#a9cbe6", light=2.0):
    """Bright window for a back wall, y of loc = just before the wall."""
    e = empty(None, loc); box((w, .03, h), mat(view, .5, emit=light), (0, 0, 0), parent=e, bevel=0); F = mat("#efe8d8", .5)
    for x in (-1, 0, 1): box((.07, .08, h + .1), F, (x * w / 2, -.03, 0), parent=e)
    for z in (-1, 0, 1): box((w + .1, .08, .07), F, (0, -.03, z * h / 2), parent=e)
    return e


def wallmap(loc, w=1.7, h=1.1, seed=2):
    """Old map on the wall with land, sea and a red line."""
    e = empty(None, loc); q = random.Random(seed); box((w + .1, .04, h + .1), WOOD("#5b3a20"), parent=e); box((w, .05, h), mat("#a9c3c4", .8, grain=.2, scale=3), parent=e, bevel=0)
    for i in range(6):
        r = q.uniform(.1, .22) * h; cx, cz = (i % 3 - 1) * .3 * w + q.uniform(-.05, .05) * w, (.22 if i < 3 else -.22) * h + q.uniform(-.06, .06) * h; ks = [q.uniform(.75, 1.25) for _ in range(8)]
        slab([(cx + r * 1.3 * k * cos(a * pi / 4), cz + r * k * sin(a * pi / 4)) for a, k in enumerate(ks)], .056 + i * .003, mat("#d8c48c", .8), parent=e, bevel=0)
    tube([(-.36 * w, -.04, -.2 * h), (-.1 * w, -.04, .1 * h), (.15 * w, -.04, .02 * h), (.36 * w, -.04, .28 * h)], .012, mat("#c23b2a"), e); return e


def ground(material=None, size=240, hills=0.0, seed=1, flat=9.0, res=90):
    """Terrain. hills = height in metres, flat = radius around the centre that stays level."""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=res, y_segments=res, size=size / 2); q = random.Random(seed)
    ws = [(q.uniform(.02, .11), q.uniform(.02, .11), q.uniform(0, 6)) for _ in range(6)]
    hz = lambda x, y: hills * clamp((math.hypot(x, y) - flat) / (flat * 2.5)) * (.55 + sum(sin(x * a + p) * cos(y * b + p) for a, b, p in ws) / 5)
    if hills:
        for v in bm.verts: v.co.z = hz(v.co.x, v.co.y)
    HILL[0] = hz
    return _obj(bm, material or GRASS(), True, None, (0, 0, 0), (0, 0, 0), None)


HILL = [lambda x, y: 0.0]
def height(x, y): """Height of the last ground() at this place, for trees and houses on hills."""; return HILL[0](x, y)


class Sea:
    """Moving water. Call tick(t) every frame. wave = height of the real waves in metres."""

    def __init__(s, color="#1c5a78", deep="#0c3350", wave=.12, size=400, scale=1.0, near=46):
        m = bpy.data.materials.new("sea"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; s.wave = wave; s.scale = scale
        b.inputs["Roughness"].default_value = .16; b.inputs["IOR"].default_value = 1.33; b.inputs["Specular IOR Level"].default_value = .6
        tc = nt.nodes.new("ShaderNodeTexCoord"); s.n = nt.nodes.new("ShaderNodeTexNoise"); s.n.noise_dimensions = "4D"; s.n.inputs["Scale"].default_value = .55 / scale; s.n.inputs["Detail"].default_value = 4; s.n.inputs["Roughness"].default_value = .55
        nt.links.new(tc.outputs["Object"], s.n.inputs["Vector"]); bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Distance"].default_value = .55 * scale
        cd = nt.nodes.new("ShaderNodeCameraData"); fr = nt.nodes.new("ShaderNodeMapRange"); fr.inputs[1].default_value = 8 * scale; fr.inputs[2].default_value = 90 * scale; fr.inputs[3].default_value = .5; fr.inputs[4].default_value = .06; nt.links.new(cd.outputs["View Distance"], fr.inputs[0]); nt.links.new(fr.outputs[0], bu.inputs["Strength"])
        nt.links.new(s.n.outputs[0], bu.inputs["Height"]); nt.links.new(bu.outputs[0], b.inputs["Normal"])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = srgb(deep); mx.inputs[7].default_value = srgb(color); r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value = .3; r.inputs[2].default_value = .8
        nt.links.new(s.n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=90, y_segments=90, size=1)
        for v in bm.verts: v.co.x = math.copysign(abs(v.co.x) ** 2.2, v.co.x) * size / 2; v.co.y = math.copysign(abs(v.co.y) ** 2.2, v.co.y) * size / 2
        s.o = _obj(bm, m, True, None, (0, 0, 0), (0, 0, 0), None); s.base = [v.co.copy() for v in s.o.data.vertices]; s.tick(0)

    def z(s, x, y, t):
        k = 1 / s.scale
        return s.wave * (.6 * sin(x * .5 * k + t * 1.3) + .5 * sin(y * .62 * k - t * 1.1 + 1) + .35 * sin((x + y) * .9 * k + t * 1.9))

    def tick(s, t):
        s.n.inputs["W"].default_value = t * .35
        if s.wave:
            for v, c in zip(s.o.data.vertices, s.base): v.co.z = s.z(c.x, c.y, t)
            s.o.data.update()

    def float(s, o, t, base=0.0, amp=1.0):
        """Lets a ship ride on the waves."""
        x, y = o.location.x, o.location.y; o.location.z = base + s.z(x, y, t) * .6 * amp; o.rotation_euler.x = .035 * amp * sin(t * 1.1 + x); o.rotation_euler.y = .045 * amp * sin(t * .9 + y)


# ---------------------------------------------------------------- props (all return one empty that holds everything)
def pine(h=4.0, snow=False, loc=(0, 0, 0), seed=0, color="#2f5a35"):
    e = empty(None, loc, (0, 0, seed)); q = random.Random(seed); cyl(h * .035, h * .3, WOOD("#5b3d25"), (0, 0, h * .15), parent=e, seg=10)
    for i in range(5):
        u = i / 5; r = h * (.24 - .19 * u); z = h * (.22 + .165 * i); L = mat(color, .95, grain=.6, scale=5, bump=.9)
        lathe([(r * .25, -h * .02), (r, -h * .045), (r * .55, h * .08), (0, h * .2)], L, (0, 0, z), (q.uniform(-.06, .06), q.uniform(-.06, .06), 0), e, 11, smooth=False)
        if snow: lathe([(r * .93, -h * .02), (r * .5, h * .095), (0, h * .215)], SNOW(), (0, 0, z), (0, 0, .2), e, 11, smooth=False)
    return e


def tree(h=4.0, loc=(0, 0, 0), seed=0, color="#5c8a35"):
    e = empty(None, loc, (0, 0, seed)); q = random.Random(seed); cyl(h * .05, h * .5, WOOD("#6b4a2f"), (0, 0, h * .25), parent=e, r2=h * .03, seg=10); L = mat(color, .95, grain=.7, scale=3, bump=1)
    for i in range(6): rock(h * q.uniform(.15, .23), L, (h * q.uniform(-.17, .17), h * q.uniform(-.17, .17), h * q.uniform(.52, .85)), e, seed=seed * 9 + i, detail=2)
    return e


def palm(h=5.0, loc=(0, 0, 0), seed=0):
    e = empty(None, loc, (0, 0, seed)); pts = [(h * .12 * (i / 8) ** 2, 0, h * i / 8) for i in range(9)]; tube(pts, h * .028, WOOD("#8a6a45"), e); L = mat("#4f8f3a", .7, grain=.5, scale=4)
    for i in range(9):
        a = i * 2 * pi / 9; w = [(cos(a) * r * h + h * .12, sin(a) * r * h, h * (1 + .06 * sin(r * 9) - r * r * 1.7)) for r in (0, .1, .2, .3, .38)]
        loft([[(x - sin(a) * k, y + cos(a) * k, z), (x, y, z + .03), (x + sin(a) * k, y - cos(a) * k, z), (x, y, z - .01)] for (x, y, z), k in zip(w, (.03, .16, .2, .14, .01))], L, parent=e, smooth=False)
    return e


def forest(n=30, area=(-40, 40, 15, 80), seed=1, kinds=("tree", "pine"), size=(3.5, 6), snow=False, free=0.0, z=None):
    """Scatters n cheap copies of trees over area (x0, x1, y0, y1). free: keep |x| below this value empty. z: function (x, y) -> height."""
    q = random.Random(seed); P = [(tree(1.0, (0, 0, -500), i) if k == "tree" else pine(1.0, snow, (0, 0, -500), i)) for k in kinds for i in range(2)]
    for i in range(n):
        x, y = q.uniform(*area[:2]), q.uniform(*area[2:])
        if abs(x) < free: x += math.copysign(free, x)
        copy(q.choice(P), (x, y, (z(x, y) if z else 0) - .05), (0, 0, q.uniform(0, 6)), q.uniform(*size))


def house(w=4, d=4, h=2.8, wall="#d8c9ac", roof="#8c3f2e", loc=(0, 0, 0), rot=0.0, windows=2, chimney=True, lit=False):
    e = empty(None, loc, (0, 0, rot)); W = mat(wall, .9, grain=.25, scale=2, bump=.25); box((w, d, h), W, (0, 0, h / 2), parent=e); rh = w * .42
    slab([(-w / 2 - .25, 0), (w / 2 + .25, 0), (0, rh)], d + .5, mat(roof, .85, grain=.6, scale=5, bump=.6), (0, 0, h), parent=e); D = WOOD("#5a3c25"); box((.8, .1, 1.7), D, (0, -d / 2 - .02, .85), parent=e)
    G = mat("#ffcf7a", .4, emit=3) if lit else GLASS()
    for i in range(windows):
        for x in (-1, 1): box((.62, .06, .8), mat("#efe9dc"), (x * w * .32, -d / 2 - .02, 1.5 + i * 1.5 if h > 3.5 or i == 0 else 1.5), parent=e); box((.5, .08, .68), G, (x * w * .32, -d / 2 - .03, 1.5 + i * 1.5 if h > 3.5 or i == 0 else 1.5), parent=e)
    if chimney: box((.4, .4, 1.1), BRICKRED(), (w * .25, d * .2, h + rh * .75), parent=e)
    return e


def hut(w=5, d=9, h=2.2, loc=(0, 0, 0), rot=0.0, color="#6a6f52"):
    """Half round military hut / hangar."""
    e = empty(None, loc, (0, 0, rot)); n = 14; pts = [(w / 2 * cos(pi * i / n), h * sin(pi * i / n)) for i in range(n + 1)]; slab(pts, d, mat(color, .6, .2, grain=.5, scale=3, bump=.4), parent=e); box((w * .3, .1, h * .75), WOOD("#4c4632"), (0, -d / 2 - .02, h * .375), parent=e)
    for x in (-1, 1): box((w * .14, .1, h * .25), GLASS(), (x * w * .3, -d / 2 - .02, h * .45), parent=e)
    return e


def plane(color="#5a6b48", belly="#9aa6ad", loc=(0, 0, 0), rot=(0, 0, 0), star=None, engines=1, scale=1.0, prop=True):
    """Propeller aircraft, nose towards -y, 9 m long. engines 1, 2 or 4. star: 'us', 'raf', 'jp', 'de' or None. .props spin with spin(plane, t)."""
    e = empty(None, loc, rot, scale); C = mat(color, .55, .1, grain=.35, scale=1.5); k = 1 if engines == 1 else 1.7; L = 4.6 * k
    body([(-L, .05, .05, 0), (-L * .97, .3 * k, .3 * k, 0), (-L * .8, .5 * k, .52 * k, 0), (-L * .35, .55 * k, .62 * k, .03), (0, .5 * k, .58 * k, .05), (L * .5, .28 * k, .34 * k, .12), (L * .95, .06, .12, .2)], C, e)
    lathe([(0, .55), (.3, .42), (.42, 0), (.3, -.4), (0, -.5)], GLASS(), (0, -L * .28, .55 * k), parent=e, scale=(1 * k * .95, 1.9 * k, 1 * k))
    for x in (-1, 1): box((.04, 1.7 * k, .04), C, (.2 * x * k, -L * .28, .9 * k), parent=e)
    span = 5.6 * k * (1.25 if engines > 1 else 1)
    for x in (-1, 1):
        loft([[(x * u * span, -L * .32 + sw + c * cx, zz + th * cz) for cx, cz in ((-1, 0), (-.8, .8), (-.2, 1), (1, .1), (1, -.1), (-.2, -.5), (-.8, -.5))] for u, c, th, sw, zz in ((0, 1.05 * k, .16 * k, 0, -.15), (.55, .85 * k, .11 * k, .08, .02), (.93, .5 * k, .06, .22, .16), (1, .18, .02, .35, .18))], C, parent=e)
        loft([[(x * u, L * .84 + sw + c * cx, .24 + .05 * cz) for cx, cz in ((-1, 0), (-.3, 1), (1, 0), (-.3, -1))] for u, c, sw in ((0, .55 * k, 0), (1.5 * k, .34 * k, .1), (1.75 * k, .1, .25))], C, parent=e)
    slab([(-.75 * k, 0), (.55 * k, 0), (.6 * k, .9 * k), (.35 * k, 1.35 * k), (0, 1.35 * k)], .09, C, (0, L * .86, .22), (0, 0, pi / 2), e); e["props"] = 0
    spots = {1: [(0, -L - .03, 0)], 2: [(x * span * .38, -L * .62, 0) for x in (-1, 1)], 4: [(x * span * u, -L * .58, .04 + u * .1) for x in (-1, 1) for u in (.3, .6)]}[engines]; pr = []
    for x, y, z in spots:
        if engines > 1: body([(y - .1, .25, .25, z), (y + .2, .45, .45, z), (y + 1.6, .42, .42, z), (y + 2.6, .08, .12, z)], C, e, (x, 0, 0))
        p = empty(e, (x, y - .12, z)); ball(.17, mat("#c8372d", .4), parent=p, scale=(1, 1.5, 1), seg=16); r = 1.35 if engines == 1 else 1.25
        for a in range(3): q = empty(p, rot=(0, a * 2.094, 0)); box((.14, .035, r), mat("#22201e"), (0, 0, r / 2), (0, 0, .35), q)
        p["spin"] = 1; pr.append(p)
    if star:
        for x in (-1, 1): roundel(star, .62 * k, (x * span * .72, -L * .32 + .1, .235 if engines == 1 else .3), (0, -.03 * x, 0), e); roundel(star, .42 * k, (x * .47 * k, L * .2, .1), (0, pi / 2 * x, 0), e)
    return e


def roundel(kind, r, loc, rot, parent):
    e = empty(parent, loc, rot)
    if kind == "raf": rings = [(1, "#1f3a78"), (.68, "#f2f0e8"), (.36, "#b7262b")]
    elif kind == "jp": rings = [(1, "#b7262b")]
    elif kind == "de": box((r * 1.7, r * .55, .02), mat("#17171a"), parent=e, bevel=0); box((r * .55, r * 1.7, .021), mat("#17171a"), parent=e, bevel=0); return e
    else: rings = [(1, "#1f3a78")]
    for i, (k, c) in enumerate(rings): cyl(r * k, .012 + i * .006, mat(c, .6), parent=e, bevel=0, seg=36)
    if kind == "us": slab([((r * .95 if i % 2 == 0 else r * .38) * sin(i * pi / 5), (r * .95 if i % 2 == 0 else r * .38) * cos(i * pi / 5)) for i in range(10)], .024, mat("#f2f0e8", .6), rot=(pi / 2, 0, 0), parent=e, bevel=0)
    return e


def spin(o, t, rps=9.0):
    for c in o.children:
        if "spin" in c: c.rotation_euler.y = t * rps * 2 * pi


def ship(L=30, color="#8a959e", deck="#a98a5e", loc=(0, 0, 0), rot=0.0, guns=2, funnels=1, bridge=True, masts=True):
    """Steel ship, bow towards -y. The waterline is z = 0."""
    e = empty(None, loc, (0, 0, rot)); W = L * .13; H = L * .085; C = STEEL(color)
    def sec(y, w, h, keel): return [(-w, y, h), (-w * .92, y, h * .3), (-w * .6, y, keel), (w * .6, y, keel), (w * .92, y, h * .3), (w, y, h)]
    st = [(-L * .5, .02, H * 1.45, H * .3), (-L * .42, W * .32, H * 1.3, -H * .5), (-L * .28, W * .75, H * 1.1, -H * .7), (0, W, H, -H * .7), (L * .3, W * .95, H, -H * .7), (L * .46, W * .7, H * 1.05, -H * .3), (L * .5, W * .55, H * 1.08, 0)]
    loft([sec(*x) for x in st], C, parent=e, smooth=False); loft([[(-x[1] * .96, x[0], x[2] + .02), (x[1] * .96, x[0], x[2] + .02), (x[1] * .96, x[0], x[2] + .06), (-x[1] * .96, x[0], x[2] + .06)] for x in st], WOOD(deck), parent=e, smooth=False)
    if bridge:
        box((W * 1.3, L * .2, H * .9), C, (0, -L * .06, H * 1.45), parent=e); box((W * 1.0, L * .11, H * .8), C, (0, -L * .09, H * 2.3), parent=e); box((W * 1.04, L * .112, H * .22), GLASS(), (0, -L * .092, H * 2.4), parent=e, bevel=.01); box((W * 1.15, L * .13, H * .1), C, (0, -L * .09, H * 2.75), parent=e)
    for i in range(funnels): cyl(W * .27, H * 1.7, C, (0, L * (.08 + .1 * i), H * 2.2), (-.12, 0, 0), e); cyl(W * .275, H * .3, mat("#1d1f22"), (0, L * (.08 + .1 * i) + H * .1, H * 2.95), (-.12, 0, 0), e)
    if masts:
        for y, h in ((-L * .04, 4.6), (L * .3, 3.4)): cyl(W * .035, H * h, C, (0, y, H * (1 + h / 2)), parent=e, seg=10); box((W * .8, W * .04, W * .04), C, (0, y, H * (h * .85 + 1)), parent=e)
    for i in range(guns):
        y = (-L * .27, L * .38, -L * .18)[i]; g = empty(e, (0, y, H * 1.15), (0, 0, 0 if i != 1 else pi)); cyl(W * .34, H * .35, C, (0, 0, H * .15), parent=g); box((W * .5, W * .6, H * .45), C, (0, 0, H * .45), parent=g, bevel=.08)
        for x in (-1, 1): cyl(W * .045, W * 1.3, IRON(), (x * W * .12, -W * .75, H * .5), (pi / 2 - .12, 0, 0), g, seg=12)
    return e


def sailship(L=22, hull="#6d4426", sail="#eee3c8", loc=(0, 0, 0), rot=0.0, masts=3, flag="#2a62a8", ports=9, sails=True):
    """Wooden warship, bow towards -y. The waterline is z = 0."""
    e = empty(None, loc, (0, 0, rot)); W = L * .13; H = L * .13; C = WOOD(hull)
    st = [(-L * .5, .05, H * 1.2, H * .5), (-L * .42, W * .5, H * 1.05, -H * .3), (-L * .25, W * .9, H * .95, -H * .5), (0, W, H * .9, -H * .55), (L * .28, W * .92, H * 1.15, -H * .5), (L * .42, W * .75, H * 1.75, -H * .2), (L * .48, W * .68, H * 2.0, H * .3)]
    loft([[(-w * .82, y, h), (-w, y, h * .45), (-w * .55, y, k), (w * .55, y, k), (w, y, h * .45), (w * .82, y, h)] for y, w, h, k in st], C, parent=e, smooth=False)
    loft([[(-w * .8, y, h + .02), (w * .8, y, h + .02), (w * .8, y, h + .08), (-w * .8, y, h + .08)] for y, w, h, k in st], WOOD("#a37a4a"), parent=e, smooth=False)
    for x in (-1, 1):
        for z, c in ((.62, "#d9a93a"), (.28, "#3f2614")): tube([(x * w * (.955 if z > .5 else .985) + x * .03, y, h * z) for y, w, h, k in st[1:]], L * .006, mat(c, .5), e)
        for i in range(ports):
            y = -L * .27 + i * L * .6 / max(1, ports - 1); box((.1, L * .028, L * .026), mat("#c23b2a"), (x * W * 1.0, y, H * .5), parent=e, bevel=.01); box((.14, L * .02, L * .019), mat("#120d0a"), (x * W * 1.0, y, H * .5), parent=e, bevel=.005); cyl(L * .0075, L * .035, IRON(), (x * W * 1.09, y, H * .5), (0, pi / 2, 0), e, seg=10)
    cyl(L * .009, L * .28, C, (0, -L * .58, H * 1.45), (pi / 2 - .45, 0, 0), e, seg=10); s = []
    for i in range(masts):
        y = (-L * .27, 0, L * .27)[i]; h = L * (.62, .74, .5)[i]; cyl(L * .012, h, C, (0, y, H * .8 + h / 2), parent=e, seg=12)
        for j, (z, w) in enumerate(((.42, .34), (.72, .25), (.93, .15))):
            zz = H * .8 + h * z; cyl(L * .006, L * w, C, (0, y - .1, zz), (0, pi / 2, 0), e, seg=8)
            if sails:
                hh = h * .26; ww = L * w * .46; o = loft([[(-ww * k, y - .15 - b, zz - q * hh), (0, y - .15 - b * 1.9, zz - q * hh), (ww * k, y - .15 - b, zz - q * hh), (0, y - .12 - b * 1.9, zz - q * hh)] for q, b, k in ((0, 0, 1), (.35, L * .022, 1.03), (.7, L * .024, 1.06), (1, L * .008, 1.1))], mat(sail, .9, grain=.2, scale=2, bump=.2), parent=e); s.append(o)
        f = slab([(0, 0), (L * .1, -L * .015), (L * .1, L * .035), (0, L * .05)], .02, mat(flag, .8), (0, y, H * .8 + h * 1.0), (0, 0, .6), e)
    e["ports"] = ports
    return e


def tank(color="#5a5f43", loc=(0, 0, 0), rot=0.0, star=None):
    """Tank, front towards -y. children: .turret is the first child (turn it with rotation_euler.z)."""
    e = empty(None, loc, (0, 0, rot)); C = mat(color, .7, .2, grain=.5, scale=3, bump=.3); tu = empty(e, (0, 0, 1.55)); lathe([(0, .62), (.7, .6), (.98, .4), (1.02, .05), (.9, -.05), (0, -.05)], C, parent=tu, scale=(1, 1.15, 1), seg=20, smooth=False)
    cyl(.11, 2.7, C, (0, -2.3, .28), (pi / 2, 0, 0), tu); cyl(.16, .3, C, (0, -3.6, .28), (pi / 2, 0, 0), tu); cyl(.3, .18, C, (.3, .25, .68), parent=tu); loft([[(-1.0, y, a), (1.0, y, a), (1.0, y, b), (-1.0, y, b)] for y, a, b in ((-2.6, .75, .95), (-2.1, .5, 1.5), (2.2, .5, 1.55), (2.6, .7, 1.2))], C, parent=e, smooth=False)
    for x in (-1, 1):
        n = 40; pts = []
        for i in range(n):
            u = i / n * 2 * pi; pts.append((2.55 * cos(u) if abs(cos(u)) < .93 else 2.55 * cos(u), .52 + .5 * max(-.95, min(.95, 1.6 * sin(u)))))
        slab(pts, .55, mat("#2d2b28", .8, .3, grain=.5, scale=12, bump=1), (x * 1.3, 0, 0), (0, 0, pi / 2), e, bevel=.03)
        for i in range(5): cyl(.36, .6, C, (x * 1.32, -1.75 + i * .87, .5), (0, pi / 2, 0), e); cyl(.12, .64, IRON(), (x * 1.32, -1.75 + i * .87, .5), (0, pi / 2, 0), e)
        box((.62, 4.9, .08), C, (x * 1.3, 0, 1.12), parent=e)
    if star: roundel(star, .4, (0, -2.33, 1.16), (pi / 2 - .75, 0, 0), e)
    return e


def truck(color="#5d6545", loc=(0, 0, 0), rot=0.0, canvas="#8b8a63"):
    """Army truck, front towards -y."""
    e = empty(None, loc, (0, 0, rot)); C = mat(color, .6, .1, grain=.4, scale=3); box((1.9, 1.5, .9), C, (0, -2.5, 1.25), parent=e, bevel=.15); box((1.95, 1.2, 1.5), C, (0, -1.35, 1.6), parent=e, bevel=.12); box((1.7, .05, .6), GLASS(), (0, -1.96, 1.95), parent=e); box((2.1, 3.6, .7), C, (0, 1.2, 1.2), parent=e, bevel=.04)
    n = 10; slab([(1.04 * cos(pi * i / n), 1.35 * sin(pi * i / n)) for i in range(n + 1)], 3.5, mat(canvas, .95, bump=.4, grain=.4, scale=4), (0, 1.2, 1.5), parent=e)
    for x in (-1, 1):
        ball(.16, mat("#fff3cf", .3, emit=1.2), (x * .72, -3.27, 1.35), parent=e, seg=14)
        for y in (-2.4, .7, 1.9): w = empty(e, (x * .92, y, .5)); w["wheel"] = 1; lathe([(.2, -.14), (.46, -.14), (.5, -.08), (.5, .08), (.46, .14), (.2, .14)], mat("#1e1c1b", .9, bump=.5, scale=20), rot=(0, pi / 2, 0), parent=w); cyl(.26, .26, C, rot=(0, pi / 2, 0), parent=w)
    return e


def crate(s=.8, loc=(0, 0, 0), rot=0.0, label=None, color="#a87c4a"):
    e = empty(None, loc, (0, 0, rot)); box((s * .94, s * .94, s * .94), WOOD(color), (0, 0, s / 2), parent=e)
    for x in (-1, 1):
        for z in (.07, .93): box((s, .05 * s, .13 * s), WOOD("#8a5f34"), (0, x * s * .475, s * z), parent=e); box((.05 * s, s, .13 * s), WOOD("#8a5f34"), (x * s * .475, 0, s * z), parent=e)
        for y in (-1, 1): box((.13 * s, .05 * s, s * .8), WOOD("#8a5f34"), (y * s * .43, x * s * .475, s / 2), parent=e)
    if label: box((s * .8, .02, s * .3), mat("#e9dfc6", .8), (0, -s * .478, s / 2), parent=e, bevel=.004); text3d(label, min(s * .22, s * 1.05 / len(label)), mat("#2a1d12"), (0, -s * .478 - .014, s / 2), parent=e, depth=.004)
    return e


def barrel(r=.32, h=.9, loc=(0, 0, 0), color="#8a5a33", rot=(0, 0, 0)):
    e = empty(None, loc, rot); lathe([(0, 0), (r * .82, 0), (r, h * .35), (r, h * .65), (r * .82, h), (0, h * .985)], WOOD(color), parent=e)
    for z, k in ((.1, .885), (.32, .99), (.68, .99), (.9, .885)): lathe([(r * k, h * z - .025), (r * k + .02, h * z - .02), (r * k + .02, h * z + .02), (r * k, h * z + .025)], IRON(), parent=e)
    return e


def table(w=1.6, d=.8, h=.8, loc=(0, 0, 0), color="#7a4e2c"):
    e = empty(None, loc); W = WOOD(color); box((w, d, .07), W, (0, 0, h), parent=e)
    for x in (-1, 1):
        for y in (-1, 1): box((.08, .08, h), W, (x * (w / 2 - .08), y * (d / 2 - .08), h / 2), parent=e)
    return e


def flagpole(colors=("#b7262b", "#f2f0e8", "#1f3a78"), h=5, loc=(0, 0, 0), vertical=False):
    """Flag of three stripes. Wave it with wave(flag, t)."""
    e = empty(None, loc); cyl(.04, h, STEEL("#c9cdd0"), (0, 0, h / 2), parent=e, seg=10); ball(.08, GOLD(), (0, 0, h), parent=e, seg=12); F = []
    for i, c in enumerate(colors):
        for k in range(8):
            o = box((.2, .02, .36), mat(c, .8), parent=e, bevel=0); o["f"] = (k, i); F.append(o); o.location = (.13 + k * .195, 0, h - .3 - i * .36)
    if vertical:
        for o in F: k, i = o["f"]; o.data.materials.clear(); o.data.materials.append(mat(colors[min(2, k * 3 // 8)], .8))
    return e


def wave(flag, t):
    for o in flag.children:
        if "f" in o: k = o["f"][0]; o.location.y = .09 * (k / 7) * sin(t * 6 - k * .8) * 1.6; o.rotation_euler.z = .3 * cos(t * 6 - k * .8) * (k / 7)


class Bird:
    """Bird or bat, 0.34 m long, beak towards -y. kind: pigeon, crow, gull, bat. flap(t) flies, sit(t) stands with folded wings. o moves it.
    extras: message = red capsule on the leg, medal = medal on a ribbon, bomb = small capsule under the body."""

    def __init__(s, kind="pigeon", loc=(0, 0, 0), rot=0.0, scale=1.0, message=False, medal=False, bomb=False, parent=None):
        body_, wing, tip, neck = {"pigeon": ("#8d99a6", "#a9b3bd", "#3b434c", "#3f7f74"), "crow": ("#24262b", "#2b2e34", "#1a1b1f", "#24262b"), "gull": ("#f1f1ee", "#c3ccd3", "#33383d", "#f1f1ee"), "bat": ("#5a4334", "#6d4a3a", "#4a3128", "#5a4334")}[kind]
        s.o = empty(parent, loc, (0, 0, rot), scale); s.b = empty(s.o); s.kind = kind; B = mat(body_, .75, grain=.25, scale=20, bump=.3); W = mat(wing, .75, grain=.2, scale=14); T = mat(tip, .75); K = mat("#120e0c", .1, coat=1)
        body([(-.13, .035, .035, .06), (-.09, .062, .066, .03), (0, .075, .075, 0), (.08, .055, .05, .0), (.15, .02, .016, .012)], B, s.b, seg=18); s.head = h = empty(s.b, (0, -.13, .095)); ball(.052, B, parent=h, scale=(.95, 1, 1), seg=18)
        if kind != "bat":
            lathe([(.052, -.06), (.066, -.05), (.05, .01)], mat(neck, .35, .3), (0, .012, -.012), (.5, 0, 0), h, 18); cyl(.014, .05, mat("#d9a441" if kind == "gull" else "#3a3230", .5), (0, -.066, -.006), (pi / 2 + .15, 0, 0), h, r2=.003, seg=10, bevel=0)
            slab([(-.03, 0), (.03, 0), (.055, .13), (-.055, .13)], .012, T, (0, .13, .01), (-pi / 2 + .1, 0, 0), s.b, .004)
        else:
            for x in (-1, 1): cyl(.022, .06, B, (.03 * x, .005, .05), (0, .3 * x, 0), h, r2=.004, seg=8, bevel=0)
            ball(.018, mat("#8a5a4a"), (0, -.048, -.01), parent=h, seg=10)
        for x in (-1, 1): ball(.0155 if kind == "bat" else .012, mat("#f08a2a", .2, coat=1) if kind == "pigeon" else K, (.04 * x, -.026, .012), parent=h, seg=12); ball(.007, K, (.049 * x, -.031, .013), parent=h, seg=8)
        s.w = []
        for x in (-1, 1):
            a = empty(s.b, (.05 * x, -.03, .035)); z = empty(a, (.17 * x, 0, 0))
            if kind == "bat": p1, p2 = [(0, -.07), (.17, -.08), (.17, .1), (.09, .06), (0, .11)], [(0, -.08), (.2, -.02), (.14, .05), (.07, .07), (0, .1)]
            else: p1, p2 = [(0, -.06), (.17, -.075), (.17, .1), (0, .1)], [(0, -.075), (.12, -.04), (.23, .05), (.12, .1), (0, .1)]
            slab([(x * u, -v) for u, v in p1], .011, W, rot=(-pi / 2, 0, 0), parent=a, bevel=.003); slab([(x * u, -v) for u, v in p2], .009, T if kind != "pigeon" else mat("#6f7b87", .75), rot=(-pi / 2, 0, 0), parent=z, bevel=.003); s.w.append((a, z, x))
        s.fold = []
        for x in (-1, 1):
            f = empty(s.b, (.062 * x, .015, .012), (.1, 0, -.1 * x)); ball(.1, W, parent=f, scale=(.28, 1.15, .62), seg=18); ball(.07, T, (.004 * x, .1, -.004), parent=f, scale=(.24, 1.25, .42), seg=14); s.fold.append(f)
            if kind == "pigeon": [ball(.05, mat("#4a525b", .75), (.02 * x, .035 + k * .05, .005), (.5, 0, 0), f, (.2, .22, .85), 12) for k in (0, 1)]
        s.legs = empty(s.b, (0, 0, -.06)); L = mat("#c8514a" if kind == "pigeon" else "#3a3230", .6)
        for x in (-1, 1): capsule(.006, (.026 * x, .01, .02), (.026 * x, 0, -.05), L, s.legs, seg=8); [capsule(.005, (.026 * x, 0, -.05), (.026 * x + .018 * k, -.035, -.055), L, s.legs, seg=6) for k in (-1, 0, 1)]
        if message: capsule(.011, (.026, -.004, -.005), (.026, -.002, -.035), mat("#d6362b", .3, coat=.5), s.legs)
        if bomb: capsule(.018, (0, -.05, -.1), (0, .05, -.1), mat("#b5392c", .4, coat=.4), s.b)
        if medal: slab([(-.018, 0), (.018, 0), (.012, -.05), (-.012, -.05)], .006, mat("#2f6fb0"), (0, -.098, .035), (-.5, 0, 0), s.b, .001); cyl(.024, .007, GOLD(), (0, -.118, -.03), (pi / 2 - .3, 0, 0), s.b, bevel=.001)

    def flap(s, t, rate=5.0, glide=0.0):
        p = t * rate * 2 * pi; k = 1 - glide; s._wings(True)
        for a, z, x in s.w: a.rotation_euler = (0, -x * (.15 + .85 * k * sin(p)), 0); z.rotation_euler = (0, -x * .55 * k * sin(p - 1.1), 0)
        s.b.location.z = -.022 * k * sin(p); s.b.rotation_euler.x = 0; s.legs.rotation_euler.x = 1.1

    def _wings(s, fly):
        for a, _, _ in s.w: show(a, fly)
        for f in s.fold: show(f, not fly)

    def sit(s, t, seed=0.0):
        s._wings(False); s.b.rotation_euler.x = -.45; s.legs.rotation_euler.x = .45; s.b.location.z = .115; q = (t * 1.3 + seed) % 2; s.head.rotation_euler = (.35, 0, .6 * (1 if q < 1 else -1) * ramp(q % 1, 0, .12)); s.head.location.y = -.13 - .012 * abs(sin(t * 4 + seed))


# ---------------------------------------------------------------- towns, crowds, horses (used first in h003)
def boxes(items, material, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Many boxes as one fast object: items = [(size, centre), ...]. For windows, beams, planks, fences."""
    bm = bmesh.new()
    for s, c in items:
        for v in bmesh.ops.create_cube(bm, size=1)["verts"]: v.co = Vector((v.co.x * s[0] + c[0], v.co.y * s[1] + c[1], v.co.z * s[2] + c[2]))
    return _obj(bm, material, False, parent, loc, rot, None)


def freeze(e, keep=False):
    """Bakes an empty with everything on it into one object in its present pose, origin at the world centre. copy() of it is cheap: crowds, rows of machines. e disappears unless keep."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); ms = []; todo = [e]; seen = []
    while todo:
        o = todo.pop(); todo += list(o.children); seen.append(o)
        if o.type not in ("MESH", "CURVE", "FONT") or o.hide_render: continue
        ev = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev); me.transform(o.matrix_world); m = o.data.materials[0]
        if m not in ms: ms.append(m)
        n = len(bm.faces); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        for f in bm.faces[n:]: f.material_index = ms.index(m)
        if o.matrix_world.determinant() < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[n:])
    me = bpy.data.meshes.new("frozen"); bm.to_mesh(me); bm.free()
    for m in ms: me.materials.append(m)
    if not keep:
        for o in seen: bpy.data.objects.remove(o)
    return link(bpy.data.objects.new("frozen", me))


def BRICKS(color="#a5523c", mortar="#c9b8a0", size=3.2):
    """Real brick pattern for walls that stand along x or y."""
    key = ("bricks", color, mortar, size)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new("bricks"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .88
    tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); ad = N.new("ShaderNodeMath"); cb = N.new("ShaderNodeCombineXYZ"); t = N.new("ShaderNodeTexBrick"); L.new(tc.outputs["Object"], sx.inputs[0]); L.new(sx.outputs[0], ad.inputs[0]); L.new(sx.outputs[1], ad.inputs[1]); L.new(ad.outputs[0], cb.inputs[0]); L.new(sx.outputs[2], cb.inputs[1]); L.new(cb.outputs[0], t.inputs["Vector"])
    c = srgb(color); t.inputs["Color1"].default_value = c; t.inputs["Color2"].default_value = tuple(v * .68 for v in c[:3]) + (1,); t.inputs["Mortar"].default_value = srgb(mortar); t.inputs["Scale"].default_value = size; t.inputs["Mortar Size"].default_value = .012; L.new(t.outputs["Color"], b.inputs["Base Color"]); MATS[key] = m; return m


def masonry(w=6, d=6, floors=4, wall="#a5523c", trim="#dccfb4", loc=(0, 0, 0), rot=0.0, cols=4, fh=1.9, shop=None, sign=None, lit=0.25, seed=1, door=True):
    """Town house of the 1800s: brick, rows of windows on three sides, flat roof with cornice, front towards -y. shop: colour of an awning with shop windows below. sign: text above the ground floor. lit: share of warm windows.
    Window (column i, floor k) of the front sits at x = (i + .5) * w / cols - w / 2, z = k * fh + 1.1."""
    e = empty(None, loc, (0, 0, rot)); H = floors * fh + .3; q = random.Random(seed); T = mat(trim, .8, grain=.25, scale=2); box((w, d, H), BRICKS(wall), (0, 0, H / 2), parent=e, bevel=.01)
    fr, gl, li = [], [], []
    def win(x, y, z, side): (sz, g, l, s) = (((.86, .1, 1.2), (.66, .14, 1.0), (1.02, .2, .13), (.05, .17, 1.0)) if not side else ((.1, .86, 1.2), (.14, .66, 1.0), (.2, 1.02, .13), (.17, .05, 1.0))); fr.extend([(sz, (x, y, z)), (l, (x, y, z + .64)), (l, (x, y, z - .64)), (s, (x, y, z)), ((s[0], .66, .05) if side else (.66, s[1], .05), (x, y, z))]); (li if q.random() < lit else gl).append((g, (x, y, z)))
    n = max(2, round(d / 1.9))
    for k in range(floors):
        for i in range(cols):
            if k or not shop: (k or not door or i not in (cols // 2, (cols - 1) // 2)) and win((i + .5) * w / cols - w / 2, -d / 2, k * fh + 1.1, False)
        for i in range(n): [win(x * w / 2, (i + .5) * d / n - d / 2, k * fh + 1.1, True) for x in (-1, 1)]
    boxes(fr, T, e)
    if gl: boxes(gl, GLASS(), e)
    if li: boxes(li, mat("#ffcf7a", .4, emit=1.6), e)
    boxes([((w + .5, d + .5, .22), (0, 0, H)), ((w + .3, d + .3, .2), (0, 0, H - .2)), ((w + .16, d + .16, .14), (0, 0, fh + .06))] + [((.14, .3, .26), (-w / 2 + .2 + i * (w - .4) / round(w * 2), -d / 2 - .14, H - .36)) for i in range(round(w * 2) + 1)], T, e)
    for x in (-1, 1): box((.6, .5, 1.0), BRICKS(wall), (x * w * .3, d * .2, H + .5), parent=e)
    if shop:
        boxes([((w * .4, .1, 1.35), (x * w * .26, -d / 2 - .03, .95)) for x in (-1, 1)], GLASS(), e); boxes([((w * .43, .08, .14), (x * w * .26, -d / 2 - .05, z)) for x in (-1, 1) for z in (.25, 1.66)], T, e)
        k = 9; [box((w * .94 / k, 1.0, .05), mat(shop if i % 2 else "#f1e9d6", .85), ((i - (k - 1) / 2) * w * .94 / k, -d / 2 - .48, 1.84), (.42, 0, 0), e, .005) for i in range(k)]
    if door: box((1.15, .16, 1.72), T, (0, -d / 2 - .01, .86), parent=e); box((.9, .2, 1.58), WOOD("#4f2f1c"), (0, -d / 2 - .02, .8), parent=e); box((.6, .22, .5), GLASS(), (0, -d / 2 - .03, 1.2), parent=e)
    if sign: box((min(w * .96, len(sign) * .48 + .5), .1, .62), mat("#23304a", .5), (0, -d / 2 - .2, fh + .06), parent=e); text3d(sign, .5, GOLD(), (0, -d / 2 - .27, fh + .06), parent=e, depth=.015)
    return e


def jackscrew(h=.15, loc=(0, 0, 0), rot=0.0):
    """Big iron screw jack on a timber pile of height h. Returns (empty, screw). set screw.location.z = lift (0 to .5) and screw.rotation_euler.z. The plate is at h + .75 + lift, the bar at h + .56 + lift, .6 long towards +x."""
    e = empty(None, loc, (0, 0, rot)); n = max(1, round(h / .15)); W = WOOD("#a87c4a")
    for i in range(n): boxes([((.14, .62, h / n - .01) if i % 2 else (.62, .14, h / n - .01), ((x * .22, 0, h / n * (i + .5)) if i % 2 else (0, x * .22, h / n * (i + .5)))) for x in (-1, 0, 1)], W, e)
    lathe([(0, 0), (.22, 0), (.22, .05), (.15, .1), (.105, .36), (.125, .38), (.125, .46), (0, .46)], mat("#3b4754", .4, .5, grain=.3, scale=9), (0, 0, h), parent=e, seg=20); s = empty(e, (0, 0, 0)); z0 = h + .02
    S = mat("#b9bec2", .25, .8); lathe([(0, z0)] + [(.05 if i % 2 else .068, z0 + i * .0165) for i in range(36)] + [(0, h + .6)], S, parent=s, seg=14); lathe([(0, h + .47), (.1, h + .47), (.1, h + .69), (.05, h + .7), (.05, h + .72), (.15, h + .72), (.15, h + .75), (0, h + .75)], mat("#3b4754", .4, .5, grain=.3, scale=9), parent=s, seg=18); capsule(.022, (-.16, 0, h + .56), (.66, 0, h + .56), IRON(), s, seg=10); return e, s


def lady(dress="#7a3f5c", bonnet="#e8dcc0", hair="#4a2c1a", skirt=True, **k):
    """Figure in a wide dress of the 1800s with a bonnet. Same methods as Fig, the legs are hidden."""
    f = Fig(coat=dress, pants=dress, hair=hair, **k); D = mat(dress, .8, grain=.25, scale=14, bump=.12)
    if skirt: lathe([(.19, .12), (.25, .02), (.4, -.25), (.5, -.52), (.52, -.6), (.48, -.6), (.2, 0)], D, parent=f.spine); lathe([(.5, -.5), (.535, -.51), (.545, -.57), (.5, -.58)], mat(bonnet, .8), parent=f.spine)
    lathe([(.255, -.05), (.3, -.1), (.31, -.08), (.262, .02), (.235, .15), (.13, .25), (0, .275)], mat(bonnet, .85, bump=.3, scale=20), (0, .03, .01), (-.75, 0, 0), f.head, scale=1.09); ball(.035, mat(dress), (0, -.16, .53), parent=f.spine); return f


class Horse:
    """Horse, 1.5 m high at the back, head towards -y. walk(t) moves the legs, o moves it. collar: working harness."""

    def __init__(s, color="#6b4226", mane="#241811", loc=(0, 0, 0), rot=0.0, scale=1.0, collar=True):
        s.o = empty(None, loc, (0, 0, rot), scale); s.b = empty(s.o, (0, 0, 1.12)); C = mat(color, .6, grain=.25, scale=3); M = mat(mane, .8, bump=.5, scale=20)
        body([(-.78, .05, .1, .16), (-.7, .2, .27, .08), (-.45, .28, .34, .02), (0, .29, .33, -.02), (.45, .3, .35, .03), (.7, .2, .26, .05), (.8, .05, .08, .08)], C, s.b); s.neck = empty(s.b, (0, -.6, .15))
        loft([[(w * cos(a * pi / 6), y + .0 + l * sin(a * pi / 6) * .5, z + l * sin(a * pi / 6) * .6) for a in range(12)] for y, z, w, l in ((.12, -.12, .18, .42), (-.1, .18, .14, .34), (-.28, .45, .11, .26), (-.36, .62, .1, .2))], C, parent=s.neck); s.head = h = empty(s.neck, (0, -.36, .62), (.75, 0, 0))
        body([(-.5, .06, .06, -.01), (-.46, .085, .09, 0), (-.28, .085, .1, .01), (-.05, .12, .15, .02), (.1, .1, .12, .02), (.16, .03, .04, .02)], C, h); ball(.075, mat("#3a2a22", .6), (0, -.46, -.01), parent=h, scale=(1.1, .8, 1))
        for x in (-1, 1): cyl(.045, .17, C, (.07 * x, .08, .2), (.3, .25 * x, 0), h, r2=.012, seg=10, bevel=0); ball(.032, mat("#120c08", .1, coat=1), (.103 * x, -.08, .07), parent=h, seg=12)
        for i in range(7): ball(.085, M, (0, .06 - i * .07 + .17, .18 + i * .105), (.6, 0, 0), s.neck, (.35, .8, 1.1), 12)
        ball(.06, M, (0, -.02, .17), parent=h, scale=(.7, 1.3, .7)); s.tail = empty(s.b, (0, .76, .16)); capsule(.05, (0, 0, 0), (0, .14, -.7), M, s.tail, .075); s.l = []
        for x, y in ((-.16, -.48), (.16, -.48), (-.17, .5), (.17, .5)):
            a = empty(s.b, (x, y, -.12)); capsule(.115, (0, 0, .05), (0, 0, -.42), C, a, .065); k = empty(a, (0, 0, -.46)); capsule(.055, (0, 0, 0), (0, 0, -.42), C, k, .05); cyl(.08, .1, mat("#1d1815", .5), (0, -.015, -.49), parent=k, r2=.065); s.l.append((a, k))
        if collar: tube([(.24 * cos(a * pi / 8), -.6 - .16 * sin(a * pi / 8), .1 + .4 * sin(a * pi / 8)) for a in range(17)], .05, mat("#3a2316", .6), s.b); lathe([(.3, -.03), (.31, 0), (.3, .03)], mat("#3a2316", .6), (0, .1, 0), (pi / 2, 0, 0), s.b, scale=(1, 1.13, 1))

    def walk(s, t, speed=1.0, stride=.42):
        p = t * 2 * pi * speed * .8
        for (a, k), ph, back_ in zip(s.l, (0, pi, pi * .55, pi * 1.55), (0, 0, 1, 1)): a.rotation_euler.x = -stride * sin(p + ph); k.rotation_euler.x = (.9 * max(0, cos(p + ph)) if not back_ else .7 * max(0, cos(p + ph)))
        s.b.location.z = 1.12 + .02 * abs(cos(p)); s.neck.rotation_euler.x = .12 + .06 * sin(p * 2); s.tail.rotation_euler = (.1, 0, .2 * sin(t * 2.3))


# ---------------------------------------------------------------- effects
class Puffs:
    """Smoke, dust, splash, explosion. kind: smoke, steam, dust, fire, splash, snow. Call tick(t). Starts at t0, rate per second for dur seconds."""
    LOOK = {"smoke": ("#3a3734", 0, 1.1, .8), "steam": ("#f1f1ef", 0, 1.0, .8), "dust": ("#c2a988", 0, .35, 1.6), "fire": ("#ff8a2a", 7, 1.5, .5), "splash": ("#eaf6fb", 0, 3.2, 1.0), "snow": ("#f6fafc", 0, .5, 1.2)}

    def __init__(s, loc, kind="smoke", t0=0.0, dur=99, rate=7, size=.5, life=1.8, spread=.35, parent=None, seed=1, wind=(0, 0, 0), up=None):
        c, em, u, sp = s.LOOK[kind]; q = random.Random(seed); s.kind, s.t0, s.life, s.size, s.wind, s.up = kind, t0, life, size, wind, up if up is not None else u; m = mat(c, 1, emit=em); m2 = mat("#ffd45e", 1, emit=10) if kind == "fire" else m; s.p = []
        for i in range(int(min(dur, 9) * rate)):
            o = rock(1, m2 if i % 2 else m, parent=parent, seed=seed * 31 + i, detail=2); a = q.uniform(0, 2 * pi); s.p.append((o, i / rate, dur, Vector((cos(a), sin(a), 0)) * q.uniform(.1, 1) * spread * sp, q.uniform(.7, 1.3))); o["l"] = 1
        s.loc = Vector(loc); s.dur = dur; s.rate = rate; s.tick(-1)

    def tick(s, t):
        for o, t1, dur, v, k in s.p:
            a = t - s.t0 - t1
            if dur > 9 and a > s.life: a = a % max(s.life, len(s.p) / s.rate)
            if a < 0 or a > s.life: o.scale = (0, 0, 0); o.hide_render = True; continue
            u = a / s.life; o.hide_render = False; r = s.size * k * (.25 + .9 * u ** .6) * (1 - max(0, u - .6) / .4)
            if s.kind == "splash": z = s.up * a - 4.9 * a * a; o.location = s.loc + v * a * 2.2 + Vector((0, 0, max(z, -.3))); r = s.size * k * .5 * (1 - u)
            elif s.kind == "fire": o.location = s.loc + v * (.5 + .3 * sin(a * 9 + k * 9)) + Vector((0, 0, s.up * a)); r = s.size * k * (1 - u) * .8
            else: o.location = s.loc + v * a * 1.4 + Vector((0, 0, s.up * a)) + Vector(s.wind) * a
            o.scale = (max(r, 1e-4),) * 3


class Rain:
    """Falling things in a box around centre: rain, snow, confetti, bombs. make(i) returns one object, or None for the default drop."""

    def __init__(s, n=120, kind="snow", box_=(14, 14, 9), centre=(0, 2, 0), seed=3, make=None, speed=None):
        q = random.Random(seed); s.b, s.c = box_, centre; s.v = speed or {"snow": 1.3, "rain": 13}.get(kind, 4); s.k = kind; proto = None; s.p = []
        for i in range(n):
            if make: o = make(i)
            elif proto is None: proto = o = ball(.028, mat("#ffffff", .8, emit=.3), seg=8) if kind == "snow" else box((.005, .005, .34), mat("#8fa3b3", .3, emit=.12), bevel=0)
            else: o = copy(proto, (0, 0, 0))
            s.p.append((o, [q.uniform(-.5, .5) for _ in range(2)], q.uniform(0, 1), q.uniform(.8, 1.2)))

    def tick(s, t):
        for o, (x, y), p, k in s.p:
            z = (p - t * s.v * k / s.b[2]) % 1.0; d = .35 * sin(t * 1.4 + p * 20) if s.k == "snow" else 0; o.location = (s.c[0] + x * s.b[0] + d, s.c[1] + y * s.b[1], s.c[2] + z * s.b[2])


# ---------------------------------------------------------------- bomber, wind, burning fabric (used first in h004)
def drape(target, centre, r, material, normal=(0, 0, 1), lift=.012, seed=None, n=26, scale=(1, 1)):
    """Patch that lies on the curved surface of target (holes, scorch marks, roundels, oil). centre, normal: in the space of target, normal points away from the surface. seed: uneven edge, None = round."""
    bpy.context.view_layer.update(); N = Vector(normal).normalized(); A = N.orthogonal().normalized() if abs(N.z) < .9 else Vector((1, 0, 0)); A = (Vector((0, 1, 0)) if abs(N.x) > .9 else A); A = (A - N * A.dot(N)).normalized(); B = N.cross(A); q = random.Random(seed); ks = [1.0 if seed is None else q.uniform(.72, 1.22) for _ in range(n)]; c = Vector(centre); bm = bmesh.new()
    def at(p): ok, h, nn, _ = target.ray_cast(p + N * 3, -N, distance=6); return (h + N * lift) if ok else p + N * lift
    mid = bm.verts.new(at(c)); rings = [[bm.verts.new(at(c + A * (r * k * u * cos(i * 2 * pi / n) * scale[0]) + B * (r * k * u * sin(i * 2 * pi / n) * scale[1]))) for i, k in enumerate(ks)] for u in (.33, .66, 1)]
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((mid, rings[0][i], rings[0][j])); [bm.faces.new((a[i], b[i], b[j], a[j])) for a, b in zip(rings, rings[1:])]
    return _obj(bm, material, True, target.parent, (0, 0, 0), (0, 0, 0), None)


def torn(target, centre, r, normal=(0, 0, 1), seed=1, burnt=False, lift=.012):
    """Hole in the fabric of an aircraft: dark inside, metal lattice, ragged edge. Returns all parts as a list (show them with show())."""
    N = Vector(normal).normalized(); o = [drape(target, centre, r * 1.16, mat("#1a1512" if burnt else "#b9ad8c", .95), normal, lift, seed), drape(target, centre, r, mat("#060505", 1), normal, lift + .006, seed)]; A = Vector((0, 1, 0)) if abs(N.x) > .7 else Vector((1, 0, 0)); B = N.cross(A).normalized(); c = Vector(centre)
    for s in (-1, 1):
        for k in range(-2, 3):
            d = (A + B * s).normalized(); m = (A - B * s).normalized(); h = math.sqrt(max(0, .8 - (k * .36) ** 2)) * r; p = []
            for u in (-1, -.5, 0, .5, 1): w = c + m * (k * .36 * r) + d * (u * h * .95); ok, hit, _, _ = target.ray_cast(w + N * 3, -N, distance=6); p.append((hit if ok else w) + N * (lift + .012))
            o.append(tube(p, max(.008, r * .035), mat("#8f9578" if not burnt else "#5b554c", .5, .4), target.parent))
    return o


def NIGHTCAMO(z=.35):
    """Paint of a British night bomber: green and brown above, black sides and belly. z: how far up the black goes (1 = top)."""
    key = ("nightcamo", z)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new("nc"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .7; tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Normal"], sx.inputs[0])
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .42; n.inputs["Detail"].default_value = 1; L.new(tc.outputs["Object"], n.inputs["Vector"]); a = N.new("ShaderNodeMapRange"); a.inputs[1].default_value = .49; a.inputs[2].default_value = .51; L.new(n.outputs[0], a.inputs[0])
    c = N.new("ShaderNodeMix"); c.data_type = "RGBA"; c.inputs[6].default_value = srgb("#56643a"); c.inputs[7].default_value = srgb("#84643f"); L.new(a.outputs[0], c.inputs[0]); g = N.new("ShaderNodeMapRange"); g.inputs[1].default_value = z - .02; g.inputs[2].default_value = z + .02; L.new(sx.outputs[2], g.inputs[0])
    d = N.new("ShaderNodeMix"); d.data_type = "RGBA"; d.inputs[6].default_value = srgb("#25272c"); L.new(g.outputs[0], d.inputs[0]); L.new(c.outputs[2], d.inputs[7]); L.new(d.outputs[2], b.inputs["Base Color"]); MATS[key] = m; return m


class Wellington:
    """British Wellington bomber in real size (19.7 m long), nose towards -y, its right wing is at -x. o moves it, tick(t) spins the propellers. body and wing are the surfaces for drape() and torn(), top(x, y) = height of the wing, side(y, z) = x of the right side (negative).
    The roof hatch is at HATCH, the right engine at x -3.7. code: letters on the side. gear: wheels for the ground. hatch: open roof hatch instead of the glass dome."""
    HATCH = (0, .9, 1.24)

    def __init__(s, loc=(0, 0, 0), code="AA", letter="R", gear=False, hatch=True):
        e = s.o = empty(None, loc); C = NIGHTCAMO(.5); W = NIGHTCAMO(0); K = mat("#1d1f23", .6); F = mat("#3b4034", .5)
        s.body = body([(-7.9, .5, .55, -.1), (-7.5, .68, .8, -.06), (-6.6, .84, 1.05, -.02), (-5.0, .91, 1.2, 0), (-2, .92, 1.24, 0), (2, .92, 1.22, .02), (5, .78, 1.0, .14), (8.4, .5, .68, .34), (10.3, .36, .48, .44)], C, e, seg=40)
        sec = ((-1, 0), (-.94, .5), (-.78, .85), (-.45, 1), (0, .9), (.5, .5), (1, .05), (1, -.05), (.3, -.5), (-.4, -.75), (-.85, -.55))
        s.wing = loft([[(x, -.3 + sw + c * cx, zz + th * cz) for cx, cz in sec] for x, c, th, sw, zz in ((-13, .35, .04, .55, .52), (-12.6, .8, .1, .45, .5), (-9, 1.35, .22, .22, .34), (-3.7, 2.1, .36, 0, .06), (0, 2.35, .42, 0, -.06), (3.7, 2.1, .36, 0, .06), (9, 1.35, .22, .22, .34), (12.6, .8, .1, .45, .5), (13, .35, .04, .55, .52))], W, parent=e)
        G = mat("#9cc4d6", .08, .1, coat=1, emit=.06)
        for y, r in ((-8.05, .62), (10.55, .5)):
            z = -.1 if y < 0 else .44; ball(r, G, (0, y, z), parent=e, scale=(.95, .85, 1.05)); [tube([(r * .97 * cos(a) * .95, y + (r * .85 * .97 * sin(a) if y > 0 else -r * .85 * .97 * sin(a)), z + k * r * .5) for a in [pi * i / 12 for i in range(13)]], .025, F, e) for k in (-.6, .6)]; [cyl(.03, .9, IRON(), (x, y + (.75 if y > 0 else -.75), z), (pi / 2, 0, 0), e, seg=8) for x in (-.16, .16)]
        ball(1, G, (0, -5.2, 1.0), parent=e, scale=(.6, 1.25, .62)); [tube([(.615 * cos(a), -5.2 + k, 1.0 + .635 * math.sqrt(1 - (k / 1.25) ** 2) * sin(a)) for a in [pi * i / 12 for i in range(13)]], .025, F, e) for k in (-.7, -.2, .35)]; tube([(0, -5.2 + 1.27 * cos(a), 1.0 + .64 * sin(a)) for a in [pi * i / 14 for i in range(15)]], .025, F, e)
        if hatch: x, y, z = s.HATCH; lathe([(.4, -.1), (.47, -.06), (.49, .04), (.45, .08), (.41, .04)], F, (x, y, z), parent=e); cyl(.41, .02, mat("#0b0a09", 1), (x, y, z + .01), parent=e, bevel=0)
        else: x, y, z = s.HATCH; lathe([(.43, -.06), (.42, .1), (.3, .32), (0, .42)], G, (x, y, z), parent=e)
        slab([(-1.5, 0), (1.35, 0), (1.5, 1.0), (1.25, 2.7), (.9, 3.15), (.45, 3.2), (.1, 2.9)], .16, K, (0, 9.0, .72), (0, 0, pi / 2), e, .05)
        loft([[(x, 9.1 + sw + c * cx, .62 + th * cz) for cx, cz in ((-1, 0), (-.5, 1), (1, 0), (-.5, -1))] for x, c, th, sw in ((-4.2, .3, .03, .35), (-3.8, .7, .07, .2), (0, 1.25, .14, 0), (3.8, .7, .07, .2), (4.2, .3, .03, .35))], W, parent=e); s.props = []
        for x in (-3.7, 3.7):
            body([(-4.55, .62, .62, 0), (-4.45, .72, .72, 0), (-3.5, .74, .74, 0), (-1.5, .66, .66, -.02), (1.2, .5, .5, -.08), (2.9, .08, .1, -.1)], W, e, (x, 0, 0)); lathe([(.5, -.02), (.62, -.05), (.74, .05), (.755, .28), (.72, .3)], mat("#7a5a3a", .35, .6), (x, -4.62, 0), (-pi / 2, 0, 0), e); cyl(.6, .04, mat("#0e0d0c", 1), (x, -4.58, 0), (pi / 2, 0, 0), e, bevel=0); cyl(.22, .4, IRON(), (x, -4.7, 0), (pi / 2, 0, 0), e)
            for i in range(9): a = i * 2 * pi / 9; cyl(.1, .32, STEEL("#6b7178"), (x + .4 * cos(a), -4.66, .4 * sin(a)), (0, pi / 2 - a, 0), e, seg=12)
            p = empty(e, (x, -4.98, 0)); ball(.18, K, parent=p, scale=(1, 1.4, 1), seg=16); s.props.append(p); gear or cyl(1.9, .01, mat("#c9ced4", .6, alpha=.1), (x, -4.97, 0), (pi / 2, 0, 0), e, bevel=0, seg=48)
            for i in range(3): q = empty(p, rot=(0, i * 2.094, 0)); box((.2, .04, 1.8), K, (0, 0, .95), (0, 0, .4), q, .015); box((.2, .045, .16), mat("#d8b02e"), (0, 0, 1.79), (0, 0, .4), q, .01)
            if gear: cyl(.07, 1.5, IRON(), (x - .3, -1.9, -1.2), parent=e); cyl(.07, 1.5, IRON(), (x + .3, -1.9, -1.2), parent=e); lathe([(.25, -.17), (.58, -.17), (.66, -.08), (.66, .08), (.58, .17), (.25, .17)], mat("#1c1a19", .9), (x, -1.9, -1.95), (0, pi / 2, 0), e); cyl(.27, .3, STEEL(), (x, -1.9, -1.95), (0, pi / 2, 0), e)
        for x in (-1, 1):
            for k, (r, c) in enumerate(((.72, "#d9ae35"), (.6, "#1f3a78"), (.42, "#ebe9e0"), (.24, "#b7262b"))): drape(s.body, (x * .7, 5.5, .12), r, mat(c, .6), (x, 0, 0), .008 + k * .004, n=36)
            for t, y in ((code, 3.75), (letter, 7.15)): a = -.05 - .03 * (y > 5); text3d(t, .95, mat("#aab0b4", .7), (x * (.87 if y < 5 else .6), y, .1), (pi / 2, 0, x * (pi / 2 + .055 + (.03 if y > 5 else 0))), e, .03)
            for k, (r, c) in enumerate(((1.05, "#1f3a78"), (.42, "#b7262b"))): drape(s.wing, (x * 9.6, -.1, .4), r, mat(c, .6), (0, 0, 1), .01 + k * .006, n=36)

    def top(s, x, y): bpy.context.view_layer.update(); ok, h, _, _ = s.wing.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1))); return h.z if ok else 0.0
    def side(s, y, z): bpy.context.view_layer.update(); ok, h, _, _ = s.body.ray_cast(Vector((-4, y, z)), Vector((1, 0, 0))); return h.x if ok else 0.0
    def tick(s, t, rps=7.3):
        for i, p in enumerate(s.props): p.rotation_euler.y = (t * rps + i * .13) * 2 * pi


def GLOW(color, strength=1.5):
    """Pure light of one colour, other lamps do not wash it out. For flames and tracers."""
    key = ("glow", color, strength)
    if key not in MATS: m = MATS[key] = bpy.data.materials.new("glow"); m.use_nodes = True; nt = m.node_tree; e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = srgb(color); e.inputs[1].default_value = strength; nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0])
    return MATS[key]


class Blaze:
    """Fire that is blown by strong wind: long flickering tongues and a light (smoke=True: grey wisps of smoke, power 0). tick(t, size) with size 0 (out) to 1 or more. wind: direction and length of the tongues."""

    def __init__(s, loc, wind=(0, 1.5, .25), r=.28, n=18, power=90, parent=None, seed=1, smoke=False):
        q = random.Random(seed); s.e = empty(parent, loc); s.p = []; w = Vector(wind); s.L = w.length; rot = w.to_track_quat("Y", "Z").to_euler(); prof = [(0, .03, .03, 0), (.06, .11, .11, 0), (.2, .15, .15, 0), (.45, .11, .11, .015), (.72, .055, .055, .03), (1, .004, .004, .02)]
        for i in range(n): c, em = ((("#ff4600", .7), ("#ff7800", 1.0), ("#ffc400", 1.5)) if not smoke else (("#59616e", 0), ("#7b8492", 0), ("#9aa3b0", 0)))[i % 3]; o = body(prof, GLOW(c, em) if em else mat(c, 1), s.e, seg=10); o.rotation_euler = rot; a = q.uniform(0, 2 * pi); k = r * math.sqrt(q.uniform(0, 1)); o.location = (k * cos(a), k * sin(a), (.0, .03, .06)[i % 3]); s.p.append((o, q.uniform(5, 11), q.uniform(0, 6), (1.15, .85, .55)[i % 3], rot.copy()))
        s.sp = [(ball(.016, GLOW("#ffb03a", 3), parent=s.e, seg=6), q.uniform(0, 1), Vector((q.uniform(-.3, .3), q.uniform(-.3, .3), q.uniform(-.1, .6))), q.uniform(.9, 1.7)) for _ in range(0 if smoke else 12)]; s.w = w; s.power = power; s.th = .3 if smoke else 1; s.l = lamp(tuple(w * .3 + Vector((0, 0, .5))), power, "#ff9440", .25, s.e)

    def tick(s, t, size=1.0):
        for o, f, ph, k, rot in s.p: u = .62 + .25 * sin(t * f * 2 + ph) + .18 * sin(t * f * 3.3 + ph * 2); g = max(size, 1e-3); o.scale = (s.th * g ** .5 * (1.1 - .2 * u), s.L * k * u * g, s.th * g ** .5 * (1.1 - .2 * u)); o.rotation_euler = (rot.x + .1 * sin(t * f * 1.7 + ph), rot.y, rot.z + .16 * sin(t * f * 1.3 + ph)); o.hide_render = size < .02
        for o, ph, v, k in s.sp: a = (t * k + ph) % 1; o.location = s.w * (a * 2.2) + v * a; o.hide_render = size < .15 or a < .1
        s.l.data.energy = s.power * size * (.85 + .15 * sin(t * 31) + .12 * sin(t * 17 + 1))


class Streamer:
    """Scarf or ribbon in the wind. tick(t, point) with its start as a world point."""

    def __init__(s, color="#efe6cf", n=16, w=.13, length=.62, wind=(0, 1, .08), speed=17):
        s.n, s.L, s.wd, s.w, s.v = n, length, w, Vector(wind).normalized(), speed; me = bpy.data.meshes.new("s"); me.from_pydata([(0, i, j) for i in range(n) for j in (0, 1)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]); me.materials.append(mat(color, .9)); [setattr(f, "use_smooth", True) for f in me.polygons]; s.o = link(bpy.data.objects.new("s", me)); m = s.o.modifiers.new("t", "SOLIDIFY"); m.thickness = .014
    def tick(s, t, p):
        side = s.w.cross(Vector((0, 0, 1))).normalized(); up = side.cross(s.w); p = Vector(p)
        for i in range(s.n):
            u = i / (s.n - 1); ph = t * s.v - u * 7; a = .1 * u ** .7; c = p + s.w * (s.L * u) + side * (a * sin(ph)) + up * (a * .6 * sin(ph * .7 + 1)); tw = .5 * u * sin(ph * .8)
            for j in (0, 1): s.o.data.vertices[2 * i + j].co = c + (up * cos(tw) + side * sin(tw)) * (s.wd * (j - .5) * (1 - .15 * u))
        s.o.data.update()


def canvas(size=.7, color="#b3a874", crumple=.5, seed=1, parent=None, n=18):
    """Loose piece of cloth, crumpled from 0 (flat) to 1 (bundle), lies in x and y."""
    q = random.Random(seed); ws = [(q.uniform(4, 11), q.uniform(4, 11), q.uniform(0, 6), q.uniform(-1, 1)) for _ in range(7)]; bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=n, y_segments=n, size=size / 2)
    for v in bm.verts:
        x, y = v.co.x, v.co.y; f = lambda d: sum(sin(a * x / size + b * y / size + c + d) * k for a, b, c, k in ws) / 3; rr = math.hypot(x, y) / size; k = 1 - .45 * crumple; v.co = Vector((x * k + .09 * size * crumple * f(1), y * k + .09 * size * crumple * f(3), size * crumple * (.16 * f(0) + .22 * (.5 - rr)) ))
    o = _obj(bm, mat(color, .95, bump=.4, scale=14, grain=.35), True, parent, (0, 0, 0), (0, 0, 0), None); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = .018; return o


def retube(o, points):
    """New points for a tube() (same number), for ropes that move."""
    for p, q in zip(o.data.splines[0].points, points): p.co = (*q, 1)


# ---------------------------------------------------------------- giraffe and cow, 1820s (used first in h005)
def HIDE(patch="#a5602a", line="#f0d9a8", scale=4.6, width=.09, low=.95):
    """Giraffe pattern. Sticks to meshes that carry the attribute "rest" (position in the resting pose), so it bends with the neck. Below z = low it fades to plain cream."""
    key = ("hide", patch, line, scale, width, low)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new("hide"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .6
    a = N.new("ShaderNodeAttribute"); a.attribute_name = "rest"; v = N.new("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = scale; v.inputs["Randomness"].default_value = .75; L.new(a.outputs["Vector"], v.inputs["Vector"])
    r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value = width * .75; r.inputs[2].default_value = width * 1.25; L.new(v.outputs["Distance"], r.inputs[0]); s = N.new("ShaderNodeSeparateXYZ"); L.new(a.outputs["Vector"], s.inputs[0])
    z = N.new("ShaderNodeMapRange"); z.inputs[1].default_value = low - .1; z.inputs[2].default_value = low + .1; L.new(s.outputs[2], z.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(r.outputs[0], mu.inputs[0]); L.new(z.outputs[0], mu.inputs[1])
    x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[6].default_value = srgb(line); x.inputs[7].default_value = srgb(patch); L.new(mu.outputs[0], x.inputs[0]); L.new(x.outputs[2], b.inputs["Base Color"]); MATS[key] = m; return m


def rest(o, shift=(0, 0, 0)):
    """Stores the present vertex positions (plus shift) as attribute "rest" for HIDE."""
    a = o.data.attributes.new("rest", "FLOAT_VECTOR", "POINT"); s = Vector(shift)
    for d, v in zip(a.data, o.data.vertices): d.vector = v.co + s
    return o


class Giraffe:
    """Young giraffe, 3.7 m to the horns, head towards -y. o moves it, walk(t) or stand(t) moves the legs, neck(p, pitch, yaw) puts the head on the local point p (rest: HEAD), call it every frame.
    The neck is about 1.5 m long from (0, -.48, 2.1). coat: two-part yellow raincoat, boots: leather boots. halter() = world point where a rope is tied. s.coat and s.boots are lists of parts for show()."""
    HEAD = (0, -.95, 3.42)

    def __init__(s, loc=(0, 0, 0), rot=0.0, scale=1.0, coat=False, boots=False):
        H = HIDE(); C = mat("#f0d9a8", .6); D = mat("#3b2417", .7); K = mat("#140d09", .08, coat=1); s.o = empty(None, loc, (0, 0, rot), scale); s.b = empty(s.o); s.legs, s.coat, s.boots = [], [], []
        s.st = [(.7, .04, .07, 1.84), (.64, .17, .2, 1.8), (.42, .28, .31, 1.79), (.1, .31, .35, 1.83), (-.25, .3, .4, 1.92), (-.48, .23, .37, 2.0), (-.62, .12, .22, 2.02), (-.67, .03, .06, 2.02)]; rest(body(s.st, H, s.b, seg=32))
        for i, (x, y, z) in enumerate(((-.17, -.42, 1.72), (.17, -.42, 1.72), (-.18, .48, 1.72), (.18, .48, 1.72))):
            a = empty(s.b, (x, y, z))
            up = lathe([(0, .12), (.1, .09), (.14, 0), (.13, -.2), (.095, -.5), (.07, -.76), (.075, -.84), (.05, -.9), (0, -.91)], H, parent=a, seg=18); rest(up, (x * 2, y, z)); k = empty(a, (0, 0, -.83)); lathe([(0, .05), (.07, .03), (.055, -.12), (.046, -.5), (.06, -.72), (.06, -.78), (0, -.78)], C, parent=k, seg=16); cyl(.085, .13, D, (0, -.015, -.82), parent=k, r2=.062)
            if boots: s.boots.append(lathe([(.062, -.42), (.085, -.42), (.088, -.47), (.075, -.5), (.08, -.72), (.11, -.8), (.118, -.89), (0, -.89)], mat("#6b3d20", .45, coat=.4), (0, -.01, 0), parent=k, seg=18)); s.boots.append(lathe([(.076, -.5), (.082, -.5), (.083, -.53), (.077, -.53)], GOLD(), (0, -.01, 0), parent=k, seg=18))
            s.legs.append((a, k))
        s.tail = empty(s.b, (0, .68, 1.9)); capsule(.028, (0, 0, 0), (0, .1, -.55), C, s.tail, .016); ball(.055, D, (0, .115, -.68), parent=s.tail, scale=(.8, .8, 2.4))
        s.tubes = []; s._tube(H, lambda u: .235 * (1 - u) ** 1.5 + .108 + .02 * u, 0, 1, True); s._tube(D, None, .04, .97, False)
        s.head = h = empty(s.b, s.HEAD); hd = body([(-.56, .05, .035, -.075), (-.53, .085, .07, -.07), (-.42, .09, .08, -.055), (-.28, .09, .09, -.02), (-.12, .135, .14, .02), (.02, .145, .155, .03), (.12, .11, .12, .02), (.19, .03, .04, .0)], C, h, seg=28); hd.data.materials.clear(); hd.data.materials.append(mat("#e0b478", .6, grain=.25, scale=5, color2="#c08a4a"))
        ball(.095, mat("#c99a68", .6), (0, -.5, -.065), parent=h, scale=(1.08, .75, .82)); s.jaw = empty(h, (0, -.2, -.1)); capsule(.055, (0, 0, 0), (0, -.27, -.03), C, s.jaw, .05)
        for x in (-1, 1):
            capsule(.034, (.075 * x, .03, .14), (.095 * x, .075, .36), C, h, .03); ball(.05, D, (.096 * x, .08, .385), parent=h, scale=(1, 1, .85)); ball(.014, K, (.045 * x, -.575, -.045), parent=h, seg=10)
            e = empty(h, (.17 * x, .09, .09), (0, x * .95, -.25 * x)); ball(.1, mat("#e0b478", .7), (0, 0, .1), parent=e, scale=(.55, .32, 1.25)); ball(.07, mat("#8a5230", .8), (0, -.022, .1), parent=e, scale=(.5, .25, 1.2)); s.__dict__.setdefault("ears", []).append(e)
            y = empty(h, (.128 * x, -.1, .07)); ball(.05, K, parent=y, scale=(.7, 1, 1.1)); ball(.013, mat("#ffffff", .2, emit=.8), (.027 * x, -.026, .026), parent=y, seg=8); lid = ball(.056, mat("#c99a68", .6), (0, 0, .012), parent=y, scale=(.72, 1.02, 1.05)); s.__dict__.setdefault("lids", []).append(lid); [capsule(.006, (.03 * x, -.035 + j * .03, .045), (.062 * x, -.05 + j * .045, .085), D, y, .003, 8) for j in range(3)]
        R = mat("#7a2a1e", .6); tube([(.1 * cos(a * pi / 8) * 1.0, -.36, -.03 + .1 * sin(a * pi / 8)) for a in range(17)], .013, R, h); [tube([(.1 * x, -.36, -.03), (.142 * x, -.03, -.02), (.11 * x, .09, .1)], .011, R, h) for x in (-1, 1)]; s.knot = empty(h, (0, -.34, -.15)); ball(.022, GOLD(), parent=s.knot, seg=12)
        if coat: s._coat()
        s.stand(0); s.neck()

    def _coat(s):
        Y = mat("#dba000", .6, grain=.12, scale=2.5, coat=.12, color2="#c48a00"); n = 20; secs = []
        for y, rx, rz, z in [(.8, .2, .3, 1.8)] + s.st[1:6] + [(-.6, .26, .36, 2.0)]:
            rx, rz = max(rx + .05, .24), rz + .05; arc = []
            for k in (0, .02): arc.append([(-(rx + .07 - k), y * 1.03, 1.2)] + [(-(rx + .0 - k) * cos(pi * i / n), y * 1.03, z + (rz - k) * sin(pi * i / n)) for i in range(n + 1)] + [((rx + .07 - k), y * 1.03, 1.2)])
            secs.append(arc[0] + arc[1][::-1])
        c = empty(s.b); s.coat = [c]; loft(secs, Y, parent=c); B = mat("#a8620a", .5)
        for x in (-1, 1): tube([(x * (a[1][0] * -1 + .07), a[0][1], 1.2) for a in secs], .022, B, c); e = empty(c, (x * .405, .1, 1.6), (0, x * -.05, x * pi / 2)); cyl(.235, .03, GOLD(), rot=(pi / 2, 0, 0), parent=e); cyl(.215, .04, mat("#24407a", .5), rot=(pi / 2, 0, 0), parent=e); fleur(.17, (0, -.03, 0), e)
        s._tube(Y, lambda u: (.235 * (1 - u) ** 1.5 + .128) * 1.17 + .02 + .05 * max(0, (u - .82) / .1), .0, .9, True); s.coat.append(s.tubes[-1][0]); s.btn = [ball(.03, mat("#7a3a14", .3, coat=.5), parent=s.b, seg=12) for _ in range(5)]; s.coat += s.btn

    def _tube(s, m, r, u0, u1, round_):
        n = 20; k = 18 if round_ else 6; o = loft([[(cos(2 * pi * i / k), sin(2 * pi * i / k), j) for i in range(k)] for j in range(n + 1)], m, parent=s.b); s.tubes.append((o, r, u0, u1, n, k))

    def neck(s, p=None, pitch=.55, yaw=0.0, roll=0.0, bow=1.0):
        """p: where the head is (local). pitch > 0 nose down. Bends the neck there in a soft curve, the pattern follows."""
        p = Vector(p or s.HEAD); A = Vector((0, -.46, 1.98)); L = (p - A).length; d = (p - A).normalized(); q = Euler((pitch, roll, yaw)).to_matrix(); back_ = q @ Vector((0, .5, -1)).normalized(); a1 = A + (d * .55 + Vector((0, -.35, .75 * bow))).normalized() * L * .36; a2 = p + back_ * L * .3; end = p + q @ Vector((0, .04, -.02)); s.head.location = p; s.head.rotation_euler = (pitch, roll, yaw)
        P = lambda u: A * (1 - u) ** 3 + a1 * 3 * u * (1 - u) ** 2 + a2 * 3 * u * u * (1 - u) + end * u ** 3
        def frame(u):
            t = (P(min(1, u + .01)) - P(max(0, u - .01))).normalized(); x = Vector((1, 0, 0)); x = (x - t * x.dot(t)).normalized(); return P(u), x, t.cross(x)
        for o, r, u0, u1, n, k in s.tubes:
            first = r and "rest" not in o.data.attributes
            for j in range(n + 1):
                u = u0 + (u1 - u0) * j / n; c, x, y = frame(u)
                for i in range(k):
                    a = 2 * pi * i / k; f = (x * cos(a) * r(u) + y * sin(a) * r(u) * 1.06) if r else None
                    if f is None: w = .235 * (1 - u) ** 1.5 + .12; f = y * (w * 1.06 + .035 * sin(a) + .012 * (j % 2)) + x * .03 * cos(a)
                    o.data.vertices[j * k + i].co = c + f
            o.data.update(); first and rest(o)
        for i, b in enumerate(s.__dict__.get("btn", ())): u = .12 + i * .16; c, x, y = frame(u); b.location = c - y * ((.235 * (1 - u) ** 1.5 + .128) * 1.17 * 1.06 + .025)
        s.at = P

    def mouth(s, w, pitch=.9, yaw=0.0, bow=1.0):
        """Bends the neck so that the lips touch the world point w (hand, bucket, hay)."""
        bpy.context.view_layer.update(); s.neck(s.b.matrix_world.inverted() @ Vector(w) - Euler((pitch, 0, yaw)).to_matrix() @ Vector((0, -.56, -.07)), pitch, yaw, 0, bow)

    def halter(s): bpy.context.view_layer.update(); return s.knot.matrix_world.translation.copy()

    def stand(s, t=0.0):
        for a, k in s.legs: a.rotation_euler = k.rotation_euler = (0, 0, 0)
        s.b.location.z = .07 + .006 * sin(t * 1.6); s._life(t)

    def _life(s, t):
        s.tail.rotation_euler = (.08, 0, .35 * sin(t * 2.1)); [setattr(e, "rotation_euler", (.12 * sin(t * 3.1 + i), (1, -1)[i] * -(.95 + .12 * sin(t * 2.3 + i * 2)), (.25, -.25)[i])) for i, e in enumerate(s.ears)]; b = t % 2.7 < .13; [setattr(l, "scale", (.95, 1.05, 1.15) if b else (.01, .01, .01)) for l in s.lids]

    def walk(s, t, speed=1.0, stride=.36):
        """Giraffes move both legs of one side almost together. About 1.1 m per second at speed 1."""
        p = t * 2 * pi * speed * .62; s._life(t)
        for (a, k), ph in zip(s.legs, (.6, pi + .6, 0, pi)): a.rotation_euler.x = stride * sin(p + ph); k.rotation_euler.x = .75 * max(0, -cos(p + ph)) ; a.rotation_euler.x -= .3 * max(0, -cos(p + ph))
        s.b.location.z = .05 + .025 * abs(cos(p)); s.b.rotation_euler = (.012 * sin(p * 2), .02 * sin(p), 0)

    def gallop(s, t, speed=1.0):
        p = t * 2 * pi * speed * 1.5; s._life(t)
        for (a, k), ph in zip(s.legs, (0, .5, pi, pi + .5)): a.rotation_euler.x = .62 * sin(p + ph); k.rotation_euler.x = .95 * max(0, -cos(p + ph))
        s.b.location.z = .1 + .14 * abs(sin(p * .5)); s.b.rotation_euler = (.08 * sin(p), 0, 0); s.tail.rotation_euler.x = 1.4


def fleur(r, loc=(0, 0, 0), parent=None, material=None):
    """Golden lily of the kings of France, upright in x and z."""
    e = empty(parent, loc); G = material or GOLD(); d = .012
    slab([(0, r), (.24 * r, .45 * r), (.1 * r, -.1 * r), (-.1 * r, -.1 * r), (-.24 * r, .45 * r)], d, G, parent=e, bevel=.002)
    for x in (-1, 1): slab([(x * a * r, b * r) for a, b in ((.1, -.1), (.3, .42), (.62, .55), (.82, .25), (.66, .05), (.6, .28), (.45, .25), (.2, -.12))], d, G, parent=e, bevel=.002); slab([(x * a * r, b * r) for a, b in ((0, -.25), (.14, -.25), (.42, -.62), (.16, -.55), (0, -.8))], d, G, parent=e, bevel=.002)
    box((.75 * r, d * 1.3, .12 * r), G, (0, 0, -.18 * r), parent=e, bevel=.002); return e


class Cow:
    """Milk cow, 1.3 m high, head towards -y. o moves it, walk(t) or stand(t), head can be turned."""

    def __init__(s, color="#9a5f36", loc=(0, 0, 0), rot=0.0, scale=1.0, spots=None, bell=True):
        s.o = empty(None, loc, (0, 0, rot), scale); s.b = empty(s.o, (0, 0, .92)); C = mat(color, .7, grain=1 if spots else .25, scale=2.2 if spots else 3, color2=spots); M = mat("#e6c7a8", .6); D = mat("#2a1c14", .6)
        body([(-.72, .06, .12, .1), (-.66, .2, .27, .05), (-.4, .28, .34, .0), (0, .33, .37, -.03), (.4, .31, .35, .01), (.66, .24, .28, .07), (.74, .07, .12, .1)], C, s.b); ball(.17, mat("#e0a99a", .6), (0, .36, -.32), parent=s.b, scale=(1, 1.1, .7)); [capsule(.022, (x * .07, .36 + y * .07, -.4), (x * .075, .36 + y * .07, -.48), mat("#e0a99a", .6), s.b, seg=8) for x in (-1, 1) for y in (-1, 1)]
        s.neck = empty(s.b, (0, -.58, .12)); body([(-.4, .11, .14, .16), (-.2, .14, .2, .08), (.1, .18, .28, -.02)], C, s.neck); s.head = h = empty(s.neck, (0, -.42, .22), (.5, 0, 0)); body([(-.42, .09, .07, -.03), (-.36, .12, .1, -.02), (-.2, .11, .11, 0), (0, .15, .15, .02), (.12, .12, .12, .03), (.17, .03, .03, .03)], C, h); ball(.118, M, (0, -.37, -.02), parent=h, scale=(1.06, .7, .85))
        for x in (-1, 1): tube([(.1 * x, .04, .13), (.22 * x, .02, .2), (.27 * x, -.02, .33)], .026, mat("#e9dfc6", .4), h); ball(.085, C, (.22 * x, .07, .06), (0, .5 * x, 0), h, (1.3, .4, .7)); ball(.036, D, (.128 * x, -.09, .07), parent=h, seg=14); ball(.009, mat("#ffffff", .2, emit=.8), (.155 * x, -.112, .09), parent=h, seg=8); ball(.018, D, (.045 * x, -.448, .0), parent=h, seg=10)
        if bell: tube([(.2 * cos(a * pi / 8), -.18 - .03 * sin(a * pi / 8), .07 + .25 * sin(a * pi / 8)) for a in range(17)], .018, mat("#5a2f1a", .6), s.neck); lathe([(0, .02), (.04, .02), (.07, -.11), (0, -.11)], GOLD(), (0, -.17, -.2), parent=s.neck)
        s.tail = empty(s.b, (0, .74, .18)); capsule(.022, (0, 0, 0), (0, .05, -.6), C, s.tail); ball(.05, D, (0, .055, -.66), parent=s.tail, scale=(1, 1, 1.8)); s.l = []
        for x, y in ((-.17, -.45), (.17, -.45), (-.18, .5), (.18, .5)): a = empty(s.b, (x, y, -.15)); capsule(.11, (0, 0, .05), (0, 0, -.32), C, a, .065); k = empty(a, (0, 0, -.35)); capsule(.058, (0, 0, 0), (0, 0, -.33), C, k, .052); cyl(.075, .09, D, (0, -.01, -.37), parent=k, r2=.06); s.l.append((a, k))

    def stand(s, t=0.0): s.tail.rotation_euler = (.05, 0, .5 * sin(t * 2.4)); s.neck.rotation_euler = (.05 * sin(t * 1.3), 0, .1 * sin(t * .8)); s.head.rotation_euler.x = .5 + .04 * sin(t * 6)

    def walk(s, t, speed=1.0, stride=.36):
        p = t * 2 * pi * speed * .8; s.stand(t); s.b.location.z = .92 + .015 * abs(cos(p))
        for (a, k), ph in zip(s.l, (0, pi, pi * .55, pi * 1.55)): a.rotation_euler.x = -stride * sin(p + ph); k.rotation_euler.x = .7 * max(0, cos(p + ph))


def turban(f, color="#f1ead8", cap="#a32b2b"):
    """Turban with a red cap on a Fig made without a hat."""
    lathe([(.16, .17), (.21, .2), (.17, .31), (0, .34)], mat(cap, .8), (0, .01, .0), (-.1, 0, 0), f.head); M = mat(color, .9, bump=.3, scale=18)
    for i, (r, z, a, b) in enumerate(((.215, .13, .12, .1), (.222, .175, -.1, -.12), (.2, .22, .08, -.1))): lathe([(r + .05 * cos(k * pi / 5), .05 * sin(k * pi / 5)) for k in range(11)], M, (0, .012, z), (a - .12, b, 0), f.head, seg=30)
    return f


def robe(f, color="#efe8d6", sash="#a33a2a", trim=None, length=.5):
    """Long robe with a sash over a Fig (Egypt, Middle Ages, night shirt). The legs still move below it."""
    M = mat(color, .85, grain=.15, scale=10, bump=.15); lathe([(.21, .14), (.235, .02), (.27, -.2), (.3, -length), (.28, -length), (.2, 0)], M, parent=f.spine, scale=(1, .9, 1)); lathe([(.222, .06), (.245, .07), (.245, .16), (.222, .17)], mat(sash, .8, bump=.3, scale=20), parent=f.spine, scale=(1, .86, 1))
    if trim: lathe([(.302, -length), (.307, -length + .01), (.3, -length + .06), (.295, -length + .05)], mat(trim, .5), parent=f.spine, scale=(1, .9, 1))
    return f


# ---------------------------------------------------------------- camera
class Cam:
    """cam.at(position, target, lens) every frame. focus: distance or object that is sharp, blur 0 = everything is sharp."""

    def __init__(s, lens=35, blur=0.0):
        c = bpy.data.cameras.new("cam"); s.o = link(bpy.data.objects.new("cam", c)); bpy.context.scene.camera = s.o; c.lens = lens; c.sensor_fit = "VERTICAL"; c.sensor_height = 36; s.c = c; c.clip_end = 2000; c.dof.use_dof = blur > 0; c.dof.aperture_fstop = 1 / blur if blur else 8

    def at(s, pos, target, lens=None, roll=0.0, focus=None):
        s.o.location = pos; d = Vector(target) - Vector(pos); s.o.rotation_euler = (d.to_track_quat("-Z", "Y") @ Euler((0, 0, roll)).to_quaternion()).to_euler(); s.c.dof.focus_distance = focus or d.length
        if lens: s.c.lens = lens

    def move(s, u, a, b, ta, tb, la=None, lb=None, roll=0.0):
        """Travels from a to b while looking from ta to tb, u runs from 0 to 1."""
        s.at(lerp(a, b, u), lerp(ta, tb, u), None if la is None else lerp(la, lb if lb is not None else la, u), roll)

    def orbit(s, ang, dist, height, target=(0, 0, 1), lens=None):
        """ang 0 = in front (from -y), positive goes to the right side."""
        s.at((target[0] + dist * sin(ang), target[1] - dist * cos(ang), height), target, lens)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
