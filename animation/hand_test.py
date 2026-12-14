# Cubic Hermite interpolation without overshoot at mechanical stops
def curve(t, table):
    if t <= table[0][0]:
        return tuple(table[0][1:])
    if t >= table[-1][0]:
        return tuple(table[-1][1:])
    n = next(j for j in range(len(table) - 1) if table[j][0] <= t < table[j + 1][0])
    a, b = table[n : n + 2]
    dt = b[0] - a[0]
    u = (t - a[0]) / dt

    def deriv(j, k):
        if j <= 0 or j >= len(table) - 1:
            return 0.0
        p, q, r = table[j - 1 : j + 2]
        d1 = (q[k] - p[k]) / (q[0] - p[0])
        d2 = (r[k] - q[k]) / (r[0] - q[0])
        return (2 * d1 * d2 / (d1 + d2)) if d1 * d2 > 0 else 0.0

    return tuple(
        mix(a[k], b[k], u * u * (3 - 2 * u))
        + dt * u * (1 - u) * ((1 - u) * deriv(n, k) - u * deriv(n + 1, k))
        for k in range(1, len(a))
    )


# Spatial hand calibration and stabilised viewfinder
def softrot(a, b, t):
    return a.to_quaternion().slerp(b.to_quaternion(), sat(t)).to_matrix().to_4x4()


def arm_check(t):
    wrist = GEAR["handR"]
    reach = s5(39.32, 42.16, t) - s5(47.93, 50.393, t)
    openp = sm(40.31, 42.59, t) - sm(47.89, 49.22, t)
    if t <= 39.32 or t >= 50.393:
        return
    # physically reachable placement, fingertips extend away from the eye
    x, y, z, yaw, roll, tilt = curve(
        t,
        [
            (39.26, -1.369, -1.592, 0.303, 88, -28, -36),
            (40.5, -0.911, -1.888, 0.686, 113, -28, -39),
            (41.669, -0.545, -1.954, 0.931, 142, -15, -34),
            (42.51, -0.449, -1.921, 1.022, 179, -7, -30),
            (43.242, -0.437, -1.904, 1.036, 194, -2, -28),
            (44.147, -0.431, -1.883, 1.048, 201, -6, -31),
            (45.084, -0.453, -1.872, 1.082, 187, -12, -39),
            (45.687, -0.461, -1.889, 1.115, 174, -17, -36),
            (46.57, -0.427, -1.914, 1.07, 158, -14, -30),
            (47.129, -0.426, -1.937, 1.011, 157, -12, -24),
            (47.81, -0.455, -1.957, 0.976, 174, -9, -26),
            (48.243, -0.562, -1.954, 0.916, 196, -5, -33),
            (49.2, -0.996, -1.932, 0.55, 224, -12, -48),
            (50.41, -1.453, -1.624, 0.377, 242, -13, -51),
        ],
    )
    W = V((x, y, z))
    O = BIND["armR"].translation
    d = W - O
    kn = two(LU, LF, d, (-0.94, 0.116, -0.89))
    lo = d - kn
    ax = norm(lo.cross(kn))
    U = basis_zx(-kn, ax)
    F = basis_zx(-lo, ax)
    uv = GEAR["armR"].matrix_basis.to_quaternion().to_matrix().to_4x4()
    fv = uv @ GEAR["forearmR"].matrix_basis.to_quaternion().to_matrix().to_4x4()
    wr = fv @ GEAR["handR"].matrix_basis.to_quaternion().to_matrix().to_4x4()
    # softly control the elbow at both ends of travel
    uv = softrot(uv, U, reach)
    fv = softrot(fv, F, reach)
    palm = RZ(yaw) @ RY(roll) @ RX(tilt)
    p = softrot(wr, palm, reach)
    rotate("armR", uv)
    rotate("forearmR", uv.transposed() @ fv)
    rotate("handR", fv.transposed() @ p)
    mem["wrist"] = O - uv @ Z * LU - fv @ Z * LF
    mem["reach"] = d.length
    # Small movements in sequence before a deliberate full grip, then release
    curls = []
    for i in range(5):
        rest = [0.61, 0.53, 0.489, 0.366, 0.33][i]
        check = hump(
            41.89 + 0.202 * (3 - i),
            42.214 + 0.202 * (3 - i),
            42.291 + 0.202 * (3 - i),
            42.773 + 0.202 * (3 - i),
            t,
        )
        fist = s5(43.517 + 0.138 * i, 44.751 + 0.151 * i, t) - sm(
            45.58 + 0.108 * (3 - i), 46.641 + 0.147 * (3 - i), t
        )
        near = [0.113, 0.064, 0.043, 0.055, 0.172][i]
        v = mix(rest, near, openp)
        v += (
            check * ([0.553, 0.473, 0.359, 0.48, 0.433][i])
            + fist * ([0.849, 0.863, 0.845, 0.808, 0.832][i])
        )
        v += 0.062 * hump(47.01 + 0.081 * i, 47.376 + 0.082 * i, 47.842, 48.337, t)
        curls.append(v)
    flex = sm(43.41, 44.75, t) - sm(45.89, 46.86, t)
    gesture("R", curls, 0.27 + openp * (0.989 - 1.138 * flex), mix(0.413, 0.315 + 0.683 * flex, openp))
