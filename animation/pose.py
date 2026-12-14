# Foot placement from contact points. All distances in m
pairs = [(-1, "R"), (1, "L")]


def two(L1, L2, offset, pole):
    D = V(offset)
    l = D.length
    v = D / l
    p = V(pole)
    q = norm(p - v * p.dot(v))
    d = max(0.01, min(l, L1 + L2 - 0.001))
    a = (L1**2 - L2**2 + d * d) / (2 * d)
    bend = math.sqrt(max(0, L1**2 - a * a))
    return v * a + q * bend


def basis_zx(z, x):
    z = norm(z)
    y = norm(z.cross(V(x)))
    x = y.cross(z)
    return Matrix([x, y, z]).transposed().to_4x4()


def solve_leg(s, side, hipmatrix, ankle, toe, yaw, pole):
    anchor = hipmatrix @ V((s * 0.558, 0, 0))
    d = ankle - anchor
    kn = two(LTH, LSH, d, pole)
    lo = d - kn
    axle = norm(kn.cross(lo))
    hi_R = basis_zx(-kn, axle)
    lo_R = basis_zx(-lo, axle) @ RZ(s * 16.5 * (1.0 - sm(0.96, 1.74, abs(ankle.y))))
    ankle_R = RZ(yaw) @ RX(toe)
    thigh = T(*anchor) @ hi_R
    put(GEAR["thigh" + side], hipmatrix.inverted() @ thigh)
    rotate("shin" + side, hi_R.transposed() @ lo_R)
    rotate("foot" + side, lo_R.transposed() @ ankle_R)
    kneerot = (
        lo_R.to_quaternion().inverted().to_matrix().to_4x4()
        @ lo_R.to_quaternion().slerp(hi_R.to_quaternion(), 0.284).to_matrix().to_4x4()
    )
    slide = 1.0 - sm(2.0, 2.91, abs(ankle.y) + max(0, 4.98 - anchor.z) * 0.54)
    translate("knee" + side, (0, -0.014 * slide, 0.382 * slide), kneerot)
    mem["knee" + side] = anchor + kn
    mem["ankle" + side] = ankle
    mem["stretch" + side] = d.length - LTH - LSH


def stance(t):
    # stand, plant left foot, draw right foot back, settle softly
    # inverse movement when pilot initiates rise
    phase = t
    if t >= 28:
        phase = 14.78 - (t - 32.90) * 1.08
    a = sm(8.2, 9.15, phase)
    b = s5(9.02, 10.72, phase)
    c = s5(10.88, 12.62, phase)
    low = sm(10.14, 13.81, phase)
    drift = hump(8.32, 9.174, 9.62, 10.8, phase)
    shift = hump(9.82, 11.0, 11.46, 13.5, phase)
    plant = hump(9.46, 10.65, 10.72, 11.2, phase)
    settling = hump(13.24, 13.84, 13.84, 14.37, phase)
    # displacement plus compensation for long stride
    y = 0.07 - 0.474 * hump(9.05, 11, 11.1, 13.5, phase) + 0.062 * low
    z = (
        5.17
        - 0.202 * a
        - 0.379 * sm(9.2, 10.58, phase)
        - 1.7485 * low
        - 0.039 * plant
        - 0.052 * hump(10.608, 10.811, 10.82, 11.235, phase)
        - 0.007 * settling
    )
    x = -0.254 * drift + 0.431 * shift - 0.109 * low
    hipmatrix = T(x, y, z) @ R(0, -3 * drift + 2.35 * shift, 4 * b - 3 * c)
    put(GEAR["hip"], hipmatrix)
    for s, side in pairs:
        toe = 0
        h = 0
        if s == 1:
            step = b
            toe = -6 * sin(pi * b)
            y = 0.048 - 2.015 * b
            x = 1.667 - 0.343 * b
            h = 0.293 * sm(9.045, 9.99, phase) * (1 - sat((phase - 10.073) / 0.592) ** 1.52)
            yaw = 25 - 5 * b
            pole = (0.109 + 0.17 * b, -1, 0)
        else:
            step = c
            toe = 11 * sm(10.21, 11.05, phase) + 68 * c + 12 * sm(12.71, 13.82, phase)
            y = 0.102 + 2.019 * c + 0.088 * sin(pi * c)
            x = -1.665 + 0.831 * c
            h = 0.137 * sin(pi * c)
            yaw = -24 + 19 * c
            pole = (-0.107 - 0.033 * c, -1, 0)
        z = (
            max(
                (ANK - hh) * cos(rad(toe)) - yy * sin(rad(toe))
                for yy, hh in [(-0.98, 0), (-1.049, 0.179), (0.45, 0.031), (0.399, 0)]
            )
            + h
            - 0.0017
        )
        solve_leg(s, side, hipmatrix, V((x, y, z)), toe, yaw, pole)
    lean = 3.58 * drift + 6.32 * shift + 12.62 * low + 1.78 * settling
    sway = 1.2 * sin(1.97 * t) * hump(4, 8, 11, 14, t)
    translate(
        "spine", (0, 0, 0.2945 * low), R(lean, -3.71 * shift + 1.5 * low + sway, -5.2 * b + 4 * c)
    )
    mem["spine"] = hipmatrix @ GEAR["spine"].matrix_basis
    glance = hump(4.79, 7.06, 8.71, 11.09, t)
    eye = sm(8.25, 10.01, phase)
    translate(
        "head",
        (0, 0, 0.05 * glance),
        R(3.0 + 4.813 * glance - 7.8 * eye, 1.67 * glance, -4.0 + 21.5 * glance + 4 * eye),
    )
    if t >= 29:
        rotate("head", R(-4.7 * eye + 1.2, 0, 0))
    for s, side in pairs:
        # inertial swing
        swing = hump(8.78, 9.96, 10.1, 11.68, phase)
        reach = hump(10.25, 12.32, 12.51, 14.46, phase)
        lt = max(0, low - 0.1)
        flex = 18.8 * reach + 7 * plant
        u = R(
            12.8 + 4.2 * s * swing + 6 * reach - (5 if s < 0 else 18) * low,
            -s * (11.0 + 5.3 * reach + 7 * low),
            s * (5.5 + 1.5 * low),
        )
        v = R(-25.6 - 5 * drift - flex - (21 if s > 0 else 9) * low, -3.1 * s, -s * 2)
        rotate("arm" + side, u)
        rotate("forearm" + side, v)
        rotate("hand" + side, R(6 + 7 * low, 0, 0) @ wrist_ori(side, s))
        rotate("blade" + side, R(-2, -s * (2.5 * low + 1.55 * reach), s * 1.5))
        gesture(side, [0.61, 0.53, 0.489, 0.366, 0.33], 0.27, 0.413)
    if "door" in GEAR:
        open_hatch(t)
