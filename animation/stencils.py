# Contact placement in local space on individual moving assemblies
from mathutils.bvhtree import BVHTree


class Skin:
    def __init__(self, key, prefix=None):
        par = GEAR[key]
        v = []
        polys = []
        for obj in par.children:
            if obj.type != "MESH" or (prefix and not obj.name.startswith(prefix)):
                continue
            m = obj.matrix_basis
            n = len(v)
            v.extend(m @ u.co for u in obj.data.vertices)
            polys.extend(tuple(j + n for j in f.vertices) for f in obj.data.polygons)
        self.bvh = BVHTree.FromPolygons(v, polys)
        self.g = Builder(par, name="Service markings · " + key)
        self.face()

    def face(self, face="F"):
        self.axis = {
            "F": RX(90),
            "B": RZ(180) @ RX(90),
            "R": RZ(90) @ RX(90),
            "L": RZ(-90) @ RX(90),
            "U": I,
        }[face]
        return self

    def hit(self, x, y):
        vec = self.axis @ Z
        p, n, idx, d = self.bvh.ray_cast(self.axis @ V((x, y, 5.0)), -vec, 10)
        if p == None:
            return None, None
        if n.dot(vec) < 0:
            n = -n
        return p, n

    def at(self, x, y, k=0.0, h=0.00098):
        p, n = self.hit(x, y)
        if not p:
            return None
        return self.g.at(*(p + n * h), basis_zx(n, self.axis @ X) @ RZ(k))

    def fasten(self, xy, r=0.006, kind=0):
        for x, y in xy:
            f = self.at(x, y, h=0.00028)
            if not f:
                continue
            if kind == 0:
                f.bolt((0, 0, -r * 0.081), r, "U", ti if r < 0.009 else metal)
            elif kind == 1:
                f.cyl((0, 0, -0.001), r * 1.161, 0.0029, black, n=24, b=0)
                f.cyl((0, 0, 0.0006), r, 0.0013, bone, n=20, b=0)
                f.to(RZ((y + x) * 376)).box((0, 0, 0.0015), (1.51 * r, 0.224 * r, 0.0008), graph, 0)
            else:
                f.box((0, 0, -0.001), (r * 2.37, r * 1.345, 0.004), black, 0.00096)
                f.box((-0.56 * r, 0, 0.001), (r * 0.874, r * 0.755, 0.001), brass, 0.00021)
                f.box((0.47 * r, 0, 0.001), (r * 0.331, r * 0.754, 0.001), steel, 0)

    def line(self, xy, w=0.00151, m=graph):
        coords = []
        for a, b in zip(xy[:-1], xy[1:]):
            a, b = V(a), V(b)
            L = max(1, int((b - a).length / 0.019))
            for j in range(L + 1):
                p, n = self.hit(*a.lerp(b, j / L))
                if p != None:
                    p = p - n * w * 0.19
                if p == None or (coords and (p - coords[-1]).length > 0.046):
                    if len(coords) >= 2:
                        self.g.etch(coords, w, m)
                    coords = []
                if p != None and (not coords or (p - coords[-1]).length > 0.00001):
                    coords.append(p)
        if len(coords) >= 2:
            self.g.etch(coords, w, m)

    def print(self, x, y, txt, size=0.025, col=None, roll=0, font="mono"):
        f = self.at(x, y, roll, 0.00146)
        if f:
            f.label(txt, (0, 0, 0), size, col or stripe, rot=I, font=font, depth=0.000086)

    def tag(self, x, y, r=1, roll=0, reverse=False, idx=0):
        f = self.at(x, y, roll, 0.00182)
        if not f:
            return
        f = f.to(S(r))
        mk = ivory if reverse else stripe
        c = yellow if reverse else red
        if idx == 0:
            for j in range(3):
                a = f.to(T(-0.034, 0.002, 0) @ RZ(j * 120))
                a.box((0, 0.007, 0.0001), (0.026, 0.003, 0.00035), c, 0)
            f.box((-0.034, 0.003, 0.0002), (0.002, 0.01, 0.0004), c, 0)
            f.box((-0.034, 0.011, 0.0002), (0.002, 0.002, 0.0004), c, 0)
            f.label("CAUTION", (0.012, 0.008, 0), 0.0134, mk, rot=I, font="wide", depth=0.00009)
            for j in range(2):
                f.box(
                    (0.012 - j * 0.003, -0.002 - j * 0.004, 0.00028),
                    (0.061 - 0.006 * j, 0.0016, 0.00046),
                    mk,
                    0,
                )
        elif idx == 1:
            f.box((0, 0.012, 0.00012), (0.077, 0.004, 0.00025), mk, 0)
            f.label("NO STEP", (0, 0.001, 0), 0.0159, mk, rot=I, font="wide", depth=0.00011)
            f.box((0, -0.009, 0.00012), (0.077, 0.004, 0.00025), mk, 0)
        else:
            for j in range(5):
                f.to(T(-0.024 + 0.012 * j, 0.005, 0) @ RZ(-29)).box(
                    (0, 0, 0), (0.006, 0.016, 0.00029), c, 0
                )
            f.box((0, -0.009, 0.00012), (0.068, 0.003, 0.00022), mk, 0)

    def louvres(self, x, y, w, h, count, angle=0):
        f = self.at(x, y, angle, 0.00161)
        if not f:
            return
        for j in range(count):
            pos = h * ((j + 0.5) / count - 0.5)
            f.box((0, pos, 0), (w, h * 0.728 / count, 0.002), ink, 0.00065)
            f.box(
                (0, pos + h * 0.281 / count, 0.00087),
                (w * 0.985, h * 0.173 / count, 0.0017),
                metal,
                0.0005,
            )
        f.bolt((w * 0.59, 0, 0), 0.0034, "U", metal)
        f.bolt((-w * 0.59, 0, 0), 0.0034, "U", metal)

    def finish(self):
        self.g.finish()


def detail_machine():
    a = Skin("head")
    for s in (-1, 1):
        a.face().fasten(
            [
                (s * 0.047, 0.673),
                (s * 0.227, 0.567),
                (s * 0.148, 0.451),
                (s * 0.115, 0.249),
                (s * 0.296, 0.522),
            ],
            0.00412,
        )
        a.line(
            [(s * 0.106, 0.607), (s * 0.109, 0.564), (s * 0.128, 0.548), (s * 0.14, 0.434)],
            0.00155,
            ink,
        )
        a.line([(s * 0.191, 0.618), (s * 0.233, 0.629), (s * 0.266, 0.661)], 0.00147, steel)
        a.line([(s * 0.093, 0.274), (s * 0.097, 0.246), (s * 0.117, 0.222)], 0.0011)
        a.face("U").line(
            [
                (s * 0.149, -0.647),
                (s * 0.149, -0.561),
                (s * 0.163, -0.522),
                (s * 0.156, -0.358),
                (s * 0.183, -0.289),
                (s * 0.173, -0.127),
            ],
            0.00153,
        )
        a.fasten(
            [(s * 0.137, -0.562), (s * 0.175, -0.452), (s * 0.177, -0.314), (s * 0.146, -0.169)],
            0.0043,
            1,
        )
        a.face("R" if s > 0 else "L").fasten(
            [(-s * 0.219, 0.58), (-s * 0.145, 0.611), (-s * 0.108, 0.475), (-s * 0.406, 0.215)], 0.0039
        )
        a.tag(0.078 * s, 0.379, 0.686, 0, False, 2)
        a.louvres(-0.248 * s, 0.25, 0.041, 0.033, 4, -2)
        a.line(
            [(-s * 0.146, 0.144), (-s * 0.241, 0.173), (-s * 0.251, 0.151), (-s * 0.382, 0.169)], 0.0014
        )
        if s > 0:
            a.print(-0.372, 0.263, "AS / 007", 0.013, graph)
    a.face("F").print(0, 0.567, "SENSOR    07", 0.0114, ghost)
    a.face("B").tag(0, 0.672, 1.04, 0, False, 0)
    a.fasten([(-0.142, 0.523), (0.142, 0.523), (-0.143, 0.671), (0.143, 0.671)], 0.006, 1)
    a.finish()
    a = Skin("spine", "Sternum")
    for s in (-1, 1):
        a.line(
            [
                (s * 0.136, 1.917),
                (s * 0.138, 1.864),
                (s * 0.128, 1.851),
                (s * 0.136, 1.635),
                (s * 0.106, 1.604),
                (s * 0.088, 1.368),
            ],
            0.00198,
            metal,
        )
        a.fasten(
            [
                (s * 0.113, 1.877),
                (s * 0.076, 1.402),
                (s * 0.118, 1.667),
                (s * 0.231, 1.788),
                (s * 0.229, 1.61),
            ],
            0.00642,
            1,
        )
        a.fasten(
            [
                (s * 0.625, 1.843),
                (s * 0.731, 1.989),
                (s * 0.711, 1.746),
                (s * 0.775, 1.852),
                (s * 0.691, 1.128),
                (s * 0.681, 1.439),
                (s * 0.672, 1.694),
            ],
            0.00815,
        )
        a.line([(s * 0.579, 1.98), (s * 0.724, 1.938), (s * 0.785, 1.937)], 0.0023, graph)
        a.line(
            [
                (s * 0.563, 1.526),
                (s * 0.617, 1.357),
                (s * 0.647, 1.342),
                (s * 0.658, 1.214),
                (s * 0.729, 1.199),
            ],
            0.0026,
            gun,
        )
        a.line([(s * 0.338, 0.657), (s * 0.339, 0.739), (s * 0.473, 0.889), (s * 0.539, 1.039)], 0.0028)
        a.tag(s * 0.698, 1.302, 0.89, 0, True, 2)
        a.tag(s * 0.678, 1.829, 1.24, 0, False, 0)
        a.fasten(
            [
                (s * 0.201, 0.79),
                (s * 0.377, 0.77),
                (s * 0.495, 1.00),
                (s * 0.477, 0.58),
                (s * 0.22, 0.328),
            ],
            0.0078,
            0,
        )
        a.louvres(s * 0.464, 1.754, 0.108, 0.064, 7)
        a.louvres(s * 0.447, 1.548, 0.081, 0.112, 9)
    a.line(
        [
            (-0.134, 1.799),
            (-0.047, 1.798),
            (-0.039, 1.79),
            (0.039, 1.79),
            (0.047, 1.798),
            (0.134, 1.799),
        ],
        0.0017,
        metal,
    )
    a.print(0, 1.847, "ARX-7", 0.034, graph, 0, "wide")
    a.print(0, 1.817, "TDD-1    /    U R U Z", 0.0105, graph)
    a.tag(0, 1.428, 1.06, 0, False, 0)
    a.tag(0, 0.73, 1.3, 0, False, 2)
    a.face("U").tag(0, -1.034, 1.427, 0, False, 1)
    a.finish()
    for s, side in pairs:
        a = Skin("blade" + side)
        a.fasten(
            [
                (s * 0.251, 0.188),
                (s * 0.409, 0.177),
                (s * 0.512, 0.121),
                (s * 0.711, 0.153),
                (s * 0.811, 0.078),
                (s * 0.744, -0.138),
                (s * 0.381, -0.163),
                (s * 0.341, -0.069),
            ],
            0.00729,
        )
        a.line(
            [(s * 0.423, 0.241), (s * 0.424, 0.193), (s * 0.473, 0.149), (s * 0.474, 0.082)],
            0.0027,
            black,
        )
        a.line([(s * 0.617, -0.183), (s * 0.672, -0.181), (s * 0.79, -0.114)], 0.00194, black)
        a.tag(s * 0.574, 0.059, 1.165, 0, True, 0)
        a.tag(s * 1.008, 0.447, 1.044, 0, False, 2)
        a.face("U").tag(s * 0.507, -0.013, 1.61, 0, False, 1)
        a.fasten(
            [
                (s * 0.311, -0.176),
                (s * 0.43, -0.104),
                (s * 0.367, 0.132),
                (s * 0.791, -0.124),
                (s * 0.758, 0.182),
            ],
            0.0093,
        )
        a.face("B").tag(-s * 0.474, 0.041, 1.237, 0, True, 0)
        a.fasten(
            [(-s * 0.392, 0.174), (-s * 0.615, 0.114), (-s * 0.309, -0.145), (-s * 0.693, -0.11)],
            0.0075,
        )
        a.finish()
        for key in ("arm", "forearm", "thigh", "shin", "foot", "knee"):
            a = Skin(key + side)
            if key == "arm":
                a.tag(0, -0.661, 1.078)
                a.fasten([(-0.152, -0.768), (0.143, -0.768), (-0.182, -0.628), (0.148, -0.619)], 0.0088)
            if key == "forearm":
                a.tag(0, -0.55, 1.153)
                a.fasten([(-0.126, -0.769), (0.115, -0.769), (-0.151, -0.621), (0.126, -0.484)], 0.0077)
                a.line([(-0.11, -0.877), (0.031, -0.877), (0.054, -0.9), (0.115, -0.9)], 0.0024)
                a.louvres(0, -1.024, 0.108, 0.068, 5)
                a.face("R" if s > 0 else "L").print(
                    0, -0.711, "ARX // R" if s < 0 else "ARX // L", 0.028, bone
                )
                a.tag(0.037, -0.54, 1.1, 0, True, 2)
            if key == "thigh":
                a.tag(s * 0.142, -1.174, 0.935)
                a.line([(-0.14, -1.341), (0.0, -1.341), (0.035, -1.304), (0.141, -1.304)], 0.0026)
            if key == "knee":
                a.fasten(
                    [
                        (-0.104, 0.543),
                        (0.104, 0.543),
                        (-0.129, 0.065),
                        (0.129, 0.065),
                        (-0.074, -0.166),
                        (0.074, -0.166),
                    ],
                    0.0071,
                    1,
                )
                a.line(
                    [(-0.183, 0.271), (-0.129, 0.203), (0.126, 0.203), (0.178, 0.271)], 0.0024, metal
                )
                a.tag(0.007, 0.289, 1.115, 0, False, 0)
                a.louvres(0, -0.536, 0.081, 0.044, 4)
            if key == "shin":
                a.tag(0, -1.106, 1.016)
                a.fasten([(-0.142, -1.477), (0.142, -1.477), (0.122, -1.865), (-0.116, -1.865)], 0.0078)
                a.face("R" if s > 0 else "L").tag(0.041, -0.577, 1.5, 0, True, 0)
            if key == "foot":
                a.face("U").tag(0, -0.728, 1.07, 0, False, 1)
                a.fasten([(-0.082, -0.822), (0.082, -0.822), (-0.157, -0.685), (0.151, -0.685)], 0.0076)
            a.finish()
    a = Skin("spine", "Dorsal")
    a.face("B").tag(0, 1.33, 2, 0, False, 0)
    a.print(0, 1.514, "ARBALEST", 0.053, stripe, 0, "wide")
    a.fasten([(-0.168, 1.307), (0.168, 1.307), (-0.187, 1.686), (0.187, 1.686)], 0.0083, 1)
    a.face("U").tag(0.017, 0.768, 1.245, 0, False, 2)
    a.finish()
    a = Skin("door")
    a.face("B").tag(0.0, 2.09, 1.642, 0, True, 0)
    a.finish()
