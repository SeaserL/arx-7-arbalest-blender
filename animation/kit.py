import bpy, bmesh, os, sys, time, math, random, json, collections, functools
from math import radians as rad, pi, sin, cos, tan, atan2, asin, acos, sqrt, exp
from mathutils import Vector as V, Matrix, Euler, Quaternion
import numpy as np

TAU = pi * 2
Z = V((0, 0, 1))
Y = V((0, 1, 0))
X = V((1, 0, 0))
I = Matrix.Identity(4)
T = lambda *a: Matrix.Translation(a)
RX = lambda a: Matrix.Rotation(rad(a), 4, "X")
RY = lambda a: Matrix.Rotation(rad(a), 4, "Y")
RZ = lambda a: Matrix.Rotation(rad(a), 4, "Z")


def R(x=0, y=0, z=0):
    return Euler((rad(x), rad(y), rad(z)), "XYZ").to_matrix().to_4x4()


def S(x, y=None, z=None):
    return Matrix.Diagonal((x, x if y == None else y, x if z == None else z, 1.0))


def norm(a):
    return V(a).normalized()


def vec(a):
    return tuple(float(q) for q in a)


def sat(x):
    return min(1.0, max(0.0, x))


def sm(a, b, t):
    u = sat((t - a) / (b - a))
    return u * u * (3 - 2 * u)


def s5(a, b, t):
    u = sat((t - a) / (b - a))
    return u**3 * (10 - 15 * u + 6 * u**2)


def hump(a, b, c, d, t):
    return sm(a, b, t) - sm(c, d, t)


def mix(a, b, t):
    return a + (b - a) * t


def point(a, b, t):
    return V(a).lerp(V(b), t)


def axis(a, b):
    return (V(b) - V(a)).to_track_quat("Z", "Y").to_matrix().to_4x4()


def rgba(v):
    if isinstance(v, (int, float)):
        v = (v, v, v)
    if isinstance(v, str):
        v = tuple((int(v[i : i + 2], 16) / 255.0) ** 2.2 for i in [0, 2, 4])
    return tuple(v) + (1.0,) if len(v) == 3 else tuple(v)


def linkobj(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(232)


def new(name, shape=None, parent=None, m=I):
    o = bpy.data.objects.new(name, shape)
    linkobj(o)
    if parent != None:
        o.parent = parent
    o.matrix_basis = m
    return o


def put(o, m):
    o.matrix_basis = m


def pivot(parent, name, loc=(0, 0, 0), r=I):
    o = new(name, None, parent, T(*loc) @ r)
    o.empty_display_type = "PLAIN_AXES"
    o.empty_display_size = 0.065
    return o


def cmap(nodes, fromsocket, lo, hi, x=-300, y=0):
    no = nodes.nodes.new("ShaderNodeValToRGB")
    no.location = x, y
    r = no.color_ramp
    r.elements[0].color = rgba(lo)
    r.elements[1].color = rgba(hi)
    nodes.links.new(fromsocket, no.inputs[0])
    return no


def nd(tr, ty, x, y, **kw):
    a = tr.nodes.new("ShaderNode" + ty)
    a.location = (x, y)
    for k, v in kw.items():
        setattr(a, k, v)
    return a


def lk(tr, a, b, i=0, j=0):
    tr.links.new(a.outputs[i], b.inputs[j])


def mathn(tr, op, a, b, x=0, y=0):
    n = nd(tr, "Math", x, y, operation=op)
    for j, q in enumerate((a, b)):
        if isinstance(q, (int, float)):
            n.inputs[j].default_value = q
        else:
            tr.links.new(q, n.inputs[j])
    return n.outputs[0]


def bump(tr, socket, bs, strength=0.25, distance=0.003, x=-260, y=-300):
    bu = nd(tr, "Bump", x, y)
    bu.inputs["Strength"].default_value = strength
    bu.inputs["Distance"].default_value = distance
    tr.links.new(socket, bu.inputs["Height"])
    lk(tr, bu, bs, 0, "Normal")
    return bu


def surf(
    name, col, met=0.0, rough=0.4, clear=0.0, em=0.0, tex=None, scale=1.0, contrast=0.27, micro=0.0
):
    ma = bpy.data.materials.new(name)
    ma.diffuse_color = rgba(col)
    ma.use_nodes = True
    tr = ma.node_tree
    bs = tr.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = rgba(col)
    bs.inputs["Metallic"].default_value = met
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Coat Weight"].default_value = clear
    bs.inputs["Coat Roughness"].default_value = rough * 0.7
    if em:
        bs.inputs["Emission Color"].default_value = rgba(col)
        bs.inputs["Emission Strength"].default_value = em
    if tex:
        co = nd(tr, "TexCoord", -1550, 0)
        sc = nd(tr, "VectorMath", -1330, 0, operation="SCALE")
        sc.inputs["Scale"].default_value = scale
        lk(tr, co, sc, "Object")
        # Built-in noise replaces the film's image maps in this standalone study.
        tex = "noise"
        tx = nd(tr, "TexNoise", -1090, 0)
        tx.inputs["Scale"].default_value = 5
        tx.inputs["Detail"].default_value = 6
        tx.inputs["Roughness"].default_value = 0.72
        lk(tr, sc, tx)
        l = rgba(col)[:3]
        v = tuple(i * (1.0 - contrast) for i in l)
        w = tuple(i * (1.0 + contrast) for i in l)
        cr = cmap(tr, tx.outputs[0], v, w, -634, 310)
        r = cr.color_ramp
        center = 0.5
        span = 0.22
        r.elements[0].position = center - span
        r.elements[1].position = center + span
        lk(tr, cr, bs, 0, "Base Color")
        ra = cmap(tr, tx.outputs[0], min(0.94, rough + 0.18), max(0.08, rough - 0.13), -681, -10)
        ra.color_ramp.elements[0].position = center - span
        ra.color_ramp.elements[1].position = center + span
        lk(tr, ra, bs, 0, "Roughness")
        if micro:
            bump(tr, tx.outputs[0], bs, 0.35, micro)
    return ma


def paint():
    global \
        ice, \
        pearl, \
        bone, \
        ghost, \
        stripe, \
        navy, \
        blue, \
        ink, \
        black, \
        graph, \
        steel, \
        metal, \
        gun, \
        ti, \
        alu, \
        silver, \
        rubber, \
        seal, \
        brass, \
        yellow, \
        ochre, \
        red, \
        teal, \
        laser, \
        lime, \
        socket, \
        amber, \
        led, \
        redlight, \
        glass, \
        lens, \
        leather, \
        cloth, \
        carbon, \
        painted, \
        slate, \
        ivory, \
        matte, \
        electric
    silver = surf(
        "Satin nickel", (0.48, 0.515, 0.55), 0.89, 0.258, 0.12, tex="metal_plate_02", contrast=0.16
    )
    alu = surf("Turned aluminium", (0.51, 0.535, 0.54), 0.88, 0.195)
    ti = surf(
        "Titanium",
        (0.315, 0.308, 0.28),
        0.85,
        0.29,
        0.09,
        tex="metal_plate_02",
        contrast=0.28,
        micro=0.0012,
    )
    metal = surf(
        "Steel · gunmetal",
        (0.148, 0.16, 0.177),
        0.8,
        0.31,
        0.08,
        tex="metal_plate_02",
        contrast=0.37,
        micro=0.001,
    )
    steel = surf(
        "Steel · heat tempered",
        (0.089, 0.094, 0.103),
        0.82,
        0.255,
        0.13,
        tex="metal_plate_02",
        contrast=0.31,
        micro=0.00045,
    )
    graph = surf(
        "Ceramic graphite",
        (0.053, 0.055, 0.062),
        0.51,
        0.416,
        0.075,
        tex="metal_plate_02",
        contrast=0.34,
        scale=1.3,
        micro=0.00078,
    )
    black = surf(
        "Phosphate",
        (0.016, 0.018, 0.021),
        0.45,
        0.34,
        0.05,
        tex="noise",
        scale=6,
        contrast=0.33,
        micro=0.00018,
    )
    ink = surf("Cutouts", (0.0035, 0.0046, 0.0067), 0.22, 0.51)
    rubber = surf(
        "Rubber", (0.018, 0.019, 0.024), 0.0, 0.66, tex="noise", scale=12, contrast=0.46, micro=0.00045
    )
    seal = surf("Seal", (0.007, 0.009, 0.012), 0.02, 0.47)
    ice = surf(
        "Alpine white",
        (0.717, 0.731, 0.708),
        0.145,
        0.352,
        0.26,
        tex="metal_plate_02",
        scale=0.84,
        contrast=0.119,
        micro=0.00061,
    )
    pearl = surf(
        "Warm ivory",
        (0.806, 0.813, 0.777),
        0.16,
        0.303,
        0.24,
        tex="metal_plate_02",
        scale=0.86,
        contrast=0.086,
        micro=0.00044,
    )
    bone = surf(
        "Pearl gray",
        (0.504, 0.519, 0.516),
        0.222,
        0.389,
        0.19,
        tex="metal_plate_02",
        scale=1,
        contrast=0.173,
        micro=0.00078,
    )
    ghost = surf(
        "Moon grey",
        (0.255, 0.286, 0.317),
        0.4,
        0.349,
        0.11,
        tex="metal_plate_02",
        contrast=0.22,
        micro=0.00082,
    )
    slate = surf(
        "Blued steel",
        (0.077, 0.103, 0.158),
        0.53,
        0.32,
        0.17,
        tex="blue_metal_plate",
        scale=0.75,
        contrast=0.29,
        micro=0.00074,
    )
    navy = surf(
        "Midnight violet",
        (0.011, 0.022, 0.049),
        0.487,
        0.312,
        0.163,
        tex="blue_metal_plate",
        scale=0.76,
        contrast=0.24,
        micro=0.0007,
    )
    blue = surf(
        "Indigo",
        (0.103, 0.103, 0.178),
        0.41,
        0.379,
        0.151,
        tex="blue_metal_plate",
        scale=0.824,
        contrast=0.23,
        micro=0.00078,
    )
    gun = surf(
        "Blue black",
        (0.018, 0.024, 0.047),
        0.41,
        0.355,
        0.19,
        tex="metal_plate_02",
        scale=0.68,
        contrast=0.26,
        micro=0.0007,
    )
    brass = surf("Anodized gold", (0.65, 0.369, 0.061), 0.8, 0.271, 0.27)
    yellow = surf(
        "Rescue yellow",
        (0.99, 0.637, 0.012),
        0.27,
        0.34,
        0.21,
        tex="metal_plate_02",
        contrast=0.26,
        scale=1.4,
        micro=0.0004,
    )
    ochre = surf(
        "Amber ochre", (0.598, 0.32, 0.026), 0.32, 0.33, tex="metal_plate_02", contrast=0.34, scale=1.45
    )
    red = surf(
        "Safety red", (0.63, 0.042, 0.019), 0.22, 0.36, 0.14, tex="metal_plate_02", contrast=0.25
    )
    stripe = surf("Black decal", (0.034, 0.035, 0.037), 0.23, 0.38)
    ivory = surf("Off white markings", (0.745, 0.729, 0.665), 0.28, 0.359)
    teal = surf("Traces", (0.105, 0.535, 0.442), 0.29, 0.236, 0.23, 1.2)
    laser = surf("Active optics", (0.026, 0.657, 0.116), 0.12, 0.344, 0.011, 2.31)
    lime = surf("Emerald", (0.007, 0.223, 0.054), 0.28, 0.333, 0.12, 0.85)
    for optic in [lime, laser]:
        bp = optic.node_tree.nodes.get("Principled BSDF")
        bp.inputs["Specular IOR Level"].default_value = 0.067
        bp.inputs["Coat Weight"].default_value = 0.011
        bp.inputs["Metallic"].default_value = 0.033
    socket = surf("Dichroic", (0.008, 0.122, 0.063), 0.59, 0.277, 0.125)
    lens = surf("Sensor lens", (0.012, 0.036, 0.047), 0.58, 0.092, 0.83)
    glass = surf("Smoked glass", (0.006, 0.011, 0.021), 0.336, 0.162, 0.835)
    amber = surf("Pilot light", (1.0, 0.305, 0.024), 0.084, 0.213, 0.19, 4.0)
    redlight = surf("Warning light", (1.0, 0.029, 0.014), 0.1, 0.208, 0.22, 3.38)
    led = surf("OLED", (0.297, 0.772, 0.974), 0.18, 0.287, 0.2, 2.46)
    electric = surf("Lamp", (0.808, 0.889, 1.0), 0.08, 0.25, 0.17, 6)
    leather = surf(
        "Hide",
        (0.028, 0.027, 0.026),
        0.041,
        0.574,
        tex="fabric_leather_01",
        contrast=0.46,
        scale=2.68,
        micro=0.003,
    )
    cloth = surf(
        "Nomex", (0.083, 0.091, 0.092), 0.09, 0.674, tex="noise", scale=41.0, contrast=0.48, micro=0.001
    )
    carbon = surf(
        "Composite", (0.027, 0.036, 0.04), 0.26, 0.41, tex="noise", scale=27, contrast=0.3, micro=0.0006
    )
    matte = surf(
        "Hard anodized", (0.034, 0.039, 0.042), 0.58, 0.445, 0.06, tex="metal_plate_02", contrast=0.25
    )
    painted = surf(
        "Industrial grey",
        (0.147, 0.155, 0.141),
        0.335,
        0.421,
        tex="metal_plate_02",
        contrast=0.52,
        micro=0.003,
    )


# Assembly batching, centimetre-scale detailing without independent draw calls
class Builder:
    def __init__(self, parent=None, mat=I, cache=None, name="Part"):
        self.parent = parent
        self.m = mat
        self.name = name
        self.cache = collections.defaultdict(lambda: [[], [], [], {}]) if cache == None else cache

    def to(self, m):
        return Builder(self.parent, self.m @ m, self.cache, self.name)

    def at(self, x=0, y=0, z=0, r=I):
        return self.to(T(x, y, z) @ r)

    def flip(self, s):
        return self.to(S(s, 1, 1))

    def piece(self, v, f, ma, b=0.0, smooth=False, seg=2):
        verts, faces, ids, mats = self.cache[(round(float(b), 5), smooth, seg)]
        m = self.m
        start = len(verts)
        verts.extend([tuple(m @ V(p)) for p in v])
        if m.to_3x3().determinant() < 0:
            f = [tuple(reversed(q)) for q in f]
        faces.extend([tuple(start + j for j in face) for face in f])
        if type(ma) in (list, tuple):
            ids.extend([mats.setdefault(a, len(mats)) for a in ma])
        else:
            ids.extend([mats.setdefault(ma, len(mats))] * len(f))

    def finish(self):
        objects = []
        for (bevel, smooth, seg), (verts, faces, ids, mats) in self.cache.items():
            if not verts:
                continue
            me = bpy.data.meshes.new(self.name)
            me.from_pydata(verts, [], faces)
            for material in mats:
                me.materials.append(material)
            me.polygons.foreach_set("material_index", np.asarray(ids, dtype=np.int32))
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            bm.to_mesh(me)
            bm.free()
            me.update()
            ob = new(self.name, me, self.parent)
            objects.append(ob)
            if smooth or bevel:
                me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), dtype=bool))
                me.set_sharp_from_angle(angle=rad(34 if smooth else 32))
            if bevel:
                be = ob.modifiers.new("Machined edges", "BEVEL")
                be.width = bevel
                be.segments = seg
                be.limit_method = "ANGLE"
                be.angle_limit = rad(27)
                be.use_clamp_overlap = False
                be.harden_normals = True
                we = ob.modifiers.new("Panel normals", "WEIGHTED_NORMAL")
                we.keep_sharp = True
                we.weight = 65
        self.cache.clear()
        return objects

    def loft(self, rings, ma, b=0.012, smooth=False, seg=2):
        n = len(rings[0])
        assert all(len(k) == n for k in rings)
        f = (
            [tuple(reversed(range(n)))]
            + [
                (i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)
                for i in range(len(rings) - 1)
                for j in range(n)
            ]
            + [tuple(range((len(rings) - 1) * n, len(rings) * n))]
        )
        self.piece(sum((list(r) for r in rings), []), f, ma, b, smooth, seg)

    def hull(self, sections, ma, b=0.012, smooth=False, seg=2):
        rings = []
        for section in sections:
            z, x, y, w, d, *q = section
            a = q[0] if len(q) else 0.19
            ax, ay, bx, by = (a, a, a, a) if isinstance(a, (int, float)) else a
            if getattr(self, "cut", False):
                a0 = y - d * 0.5
                b0 = min(y + d * 0.5, -0.49)
                d = max(0.073, b0 - a0)
                y = a0 + d / 2
            points = [
                (-0.5 + ax, -0.5),
                (0.5 - ax, -0.5),
                (0.5, -0.5 + ay),
                (0.5, 0.5 - by),
                (0.5 - bx, 0.5),
                (-0.5 + bx, 0.5),
                (-0.5, 0.5 - by),
                (-0.5, -0.5 + ay),
            ]
            rings.append(
                [
                    (x + u * w, y + v * d, z if not isinstance(z, (tuple, list)) else z[i])
                    for i, (u, v) in enumerate(points)
                ]
            )
        self.loft(rings, ma, b, smooth, seg)

    def box(self, p, d, ma, b=0.008, r=None, seg=2):
        if r != None:
            return self.at(*p, r).box((0, 0, 0), d, ma, b, seg=seg)
        x, y, z = p
        w, h, l = [i * 0.5 for i in d]
        self.loft(
            [
                [(x + i * w, y + j * h, z + k * l) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
                for k in [-1, 1]
            ],
            ma,
            min(b, min(w, h, l) * 0.74),
            False,
            seg,
        )

    def front(self, pts, y, depth, ma, b=0.008, shrink=0.0, seg=2):
        cx = sum(p[0] for p in pts) / len(pts)
        cz = sum(p[1] for p in pts) / len(pts)
        self.loft(
            [
                [
                    (
                        cx + (p[0] - cx) * (1 - k * shrink),
                        y + depth * k + (p[2] if len(p) > 2 else 0),
                        cz + (p[1] - cz) * (1 - k * shrink),
                    )
                    for p in pts
                ]
                for k in [0, 1]
            ],
            ma,
            b,
            False,
            seg,
        )

    def side(self, pts, x, depth, ma, b=0.008, shrink=0.0, seg=2):
        self.to(RZ(90)).front(pts, -x, -depth, ma, b, shrink, seg)

    def cap(self, pts, z, d, ma, b=0.008, shrink=0.0, seg=2):
        self.to(RX(-90)).front(pts, z, d, ma, b, shrink, seg)

    def tube(self, a, b, ra, ma, n=24, bevel=0.002, rb=None, seg=2):
        ax = V(b) - V(a)
        l = ax.length
        if l < 0.00001:
            return
        f = self.at(*a, axis(a, b))
        rb = ra if rb == None else rb
        f.loft(
            [
                [(r * cos(i * TAU / n), r * sin(i * TAU / n), z) for i in range(n)]
                for z, r in [(0, ra), (l, rb)]
            ],
            ma,
            min(bevel, ra * 0.23, l * 0.21),
            n > 8,
            seg,
        )

    def cyl(self, p, ra, h, ma, ax="Z", n=24, b=0.002):
        v = {"X": X, "Y": Y, "Z": Z}.get(ax, ax) if isinstance(ax, str) else ax
        v = V(v).normalized() * h * 0.5
        self.tube(V(p) - v, V(p) + v, ra, ma, n, b)

    def ring(self, p, r1, r2, h, ma, ax="Z", n=32, b=0.0016):
        f = self.at(*p, {"X": RY(90), "Y": RX(-90), "Z": I}[ax])
        v = [
            (r * cos(i * TAU / n), r * sin(i * TAU / n), z * h * 0.5)
            for z, r in [(-1, r2), (-1, r1), (1, r1), (1, r2)]
            for i in range(n)
        ]
        faces = [
            (j * n + i, j * n + (i + 1) % n, ((j + 1) % 4) * n + (i + 1) % n, ((j + 1) % 4) * n + i)
            for j in range(4)
            for i in range(n)
        ]
        f.piece(v, faces, ma, b, True)

    def oval(self, p, d, ma, r=I, n=24, m=12):
        a = self.at(*p, r @ S(*d))
        rings = []
        for j in range(m + 1):
            t = (j / m - 0.5) * (pi - 0.027)
            rings.append(
                [(cos(i * TAU / n) * cos(t), sin(i * TAU / n) * cos(t), sin(t)) for i in range(n)]
            )
        a.loft(rings, ma, 0, True)

    def wire(self, points, radius, ma, steps=4, n=8):
        from mathutils.geometry import interpolate_bezier

        ps = [V(x) for x in points]
        qs = []
        for i in range(len(ps) - 1):
            p0 = ps[max(0, i - 1)]
            p1 = ps[i]
            p2 = ps[i + 1]
            p3 = ps[min(i + 2, len(ps) - 1)]
            qs.extend(
                interpolate_bezier(p1, p1 + (p2 - p0) / 6, p2 - (p3 - p1) / 6, p2, steps + 1)[:-1]
            )
        qs.append(ps[-1])
        rings = []
        tang = norm(qs[1] - qs[0])
        side = tang.orthogonal().normalized()
        for i, p in enumerate(qs):
            t = norm(qs[min(i + 1, len(qs) - 1)] - qs[max(0, i - 1)])
            side = tang.rotation_difference(t) @ side
            tang = t
            up = t.cross(side)
            rings.append(
                [p + radius * (side * cos(k * TAU / n) + up * sin(k * TAU / n)) for k in range(n)]
            )
        self.loft(rings, ma, 0, True)

    def bolt(self, p, r=0.016, face="F", col=None):
        if col == None:
            col = steel
        f = self.at(
            *p, {"F": RX(90), "B": RX(-90), "R": RY(90), "L": RY(-90), "U": I, "D": RX(180)}[face]
        )
        f.cyl((0, 0, 0), r * 1.21, r * 0.22, ink, n=12, b=0)
        f.cyl((0, 0, r * 0.156), r, r * 0.29, col, n=12, b=0)
        f.cyl((0, 0, r * 0.31), r * 0.469, r * 0.055, ink, n=6, b=0)

    def etch(self, points, w=0.0035, ma=None):
        for i in range(len(points) - 1):
            self.tube(points[i], points[i + 1], w, ma or black, 6, 0)

    def hinge(self, p, r, h, ax="X", col=None):
        a = self.at(*p, {"X": RY(90), "Y": RX(-90), "Z": I}[ax])
        col = col or graph
        a.cyl((0, 0, 0), r, h, black, n=32, b=0.007)
        for s in [-1, 1]:
            q = a.to(S(1, 1, s))
            for z, ra, dep, m in [
                (0.414, 0.986, 0.147, col),
                (0.495, 0.855, 0.041, steel),
                (0.522, 0.718, 0.033, black),
                (0.536, 0.513, 0.04, ti),
                (0.556, 0.402, 0.037, graph),
            ]:
                q.cyl((0, 0, z * h), r * ra, dep * h, m, n=32, b=0.003)
            for j in range(6):
                t = j * pi / 3
                q.bolt((0.8 * r * cos(t), 0.8 * r * sin(t), 0.518 * h), r * 0.05, "U")
            q.bolt((0, 0, 0.576 * h), r * 0.15, "U", metal)

    def label(self, txt, p, sz, ma=None, rot=None, font="DIN", align="CENTER", depth=0.00028):
        if rot == None:
            rot = RX(90)
        fo = bpy.data.curves.new("Stencil", "FONT")
        fo.body = txt
        fo.size = sz
        fo.align_x = align
        fo.align_y = "CENTER"
        fo.resolution_u = 3
        fo.extrude = depth
        fo.materials.append(ma or ivory)
        ob = new("Lettering " + txt[:16], fo, self.parent, self.m @ T(*p) @ rot)
        ob.visible_shadow = False
        return ob
