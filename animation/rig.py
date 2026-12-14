mem = {}
GEAR = {}
BIND = {}
NAMES = {}


def joint(k, parent=None, loc=(0, 0, 0), r=I):
    par = GEAR.get(parent) if type(parent) == str else parent
    o = pivot(par, k, loc, r)
    GEAR[k] = o
    BIND[k] = T(*loc) @ r
    return o


def rotate(k, r=I):
    put(GEAR[k], BIND[k] @ r)


def translate(k, v=(0, 0, 0), r=I):
    put(GEAR[k], T(*v) @ BIND[k] @ r)


def light(t, name, p, target, color, energy, size=1, h=None, angle=None, parent=None):
    l = bpy.data.lights.new(name, t)
    o = new(name, l, parent, T(*p))
    l.color = color
    l.energy = energy
    if target != None:
        o.rotation_euler = (V(target) - V(p)).to_track_quat("-Z", "Y").to_euler()
    if t == "AREA":
        l.size = size
        if h:
            l.shape = "RECTANGLE"
            l.size_y = h
        if angle:
            l.spread = rad(angle)
    if t in ["POINT", "SPOT"]:
        l.shadow_soft_size = size
    if t == "SPOT":
        l.spot_size = rad(angle or 62)
        l.spot_blend = 0.835
    if t == "SUN":
        l.angle = rad(size)
    return o


def action(ob, channels, first):
    # Blender key times are one-based, rendered filenames are zero-based
    ac = bpy.data.actions.new("First contact · " + ob.name)
    for code, idx, row in channels:
        if np.ptp(row) < 0.0000001:
            continue
        keep = np.ones(row.shape, bool)
        keep[1:-1] = abs(np.diff(row)[:-1]) + abs(np.diff(row)[1:]) > 1e-8
        ids = np.flatnonzero(keep)
        fn = ac.fcurves.new(code, index=idx)
        pts = fn.keyframe_points
        pts.add(len(ids))
        pts.foreach_set("co", np.stack([first + 1 + ids, row[ids]], axis=1).astype("f").ravel())
        for j, p in enumerate(pts):
            p.interpolation = "CONSTANT" if ids[j] + first + 1 in cuts else "LINEAR"
        fn.update()
    if len(ac.slots):
        anim = ob.animation_data_create()
        anim.action = ac
        anim.action_slot = ac.slots[0]
