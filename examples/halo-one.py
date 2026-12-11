"""Halo One (fictional wireless headphones): modelled from scratch, shot like a studio product film.
blender -b --factory-startup -P examples/halo-one.py -- --out <film>/public/plates [--res 720x1280]
"""
import bpy, bmesh, os, math, random
from mathutils import Vector

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(SKILL, "blender", "kit.py"), encoding="utf-8").read())

ORANGE = "#FF5A1F"


def mesh_from_rings(name, rings, m, close_ends=True, parent=None):
    """loft a list of equally sized vertex rings into a smooth solid"""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if close_ends:
        bm.faces.new(vs[0][::-1])
        bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(50))
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    return o


def lathe(name, profile, m, sy, sz, parent=None, seg=128, close=False):
    """revolve (x, r) pairs around the X axis; sy/sz make the circle an oval"""
    rings = [[(x, r * sy * math.cos(2 * math.pi * i / seg), r * sz * math.sin(2 * math.pi * i / seg)) for i in range(seg)] for x, r in profile]
    if close:
        rings.append(rings[0])
    return mesh_from_rings(name, rings, m, close_ends=not close, parent=parent)


def band(name, t0, t1, width, thick, inset, m, parent, steps=90):
    """headband: rounded-rectangle section swept along an arch in the XZ plane"""
    def path(t):
        c, s = math.cos(t), math.sin(t)
        return Vector((-0.089 * math.copysign(abs(c) ** 0.85, c), 0, 0.028 + 0.108 * abs(s) ** 0.75))
    rings = []
    for k in range(steps + 1):
        u = k / steps
        t = t0 + (t1 - t0) * u
        p = path(t)
        tan = (path(min(math.pi, t + 0.01)) - path(max(0, t - 0.01))).normalized()
        nrm = Vector((tan.z, 0, -tan.x))  # points toward the head
        if nrm.dot(Vector((0, 0, 0.06)) - p) < 0:
            nrm = -nrm
        end = min(1.0, min(u, 1 - u) / 0.05)
        taper = 0.55 + 0.45 * math.sin(end * math.pi / 2)
        ring = []
        for i in range(40):
            a = 2 * math.pi * i / 40
            ca, sa = math.cos(a), math.sin(a)
            y = math.copysign(abs(ca) ** 0.55, ca) * width / 2 * taper
            r = math.copysign(abs(sa) ** 0.55, sa) * thick / 2 * taper
            ring.append(p + nrm * (inset + r) + Vector((0, y, 0)))
        rings.append(ring)
    return mesh_from_rings(name, rings, m, parent=parent)


def leather(name, color="#17171A"):
    m = hmat(name, color, rough=0.52)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc, noise, bump = (nt.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeBump"))
    noise.inputs["Scale"].default_value = 900
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.0006
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mats():
    return dict(
        shell=hmat("Shell", "#2B2D33", rough=0.34, metal=0.75, coat=0.25),
        alu=hmat("Brushed", "#B9BCC4", rough=0.28, metal=1.0),
        orange=hmat("Anodised", ORANGE, rough=0.3, metal=0.85, glow=0.25),
        pad=leather("Leather"),
        band=hmat("BandShell", "#222429", rough=0.4, metal=0.7),
        mesh=hmat("Fabric", "#0C0C0E", rough=0.9),
        copper=hmat("Copper", "#D9824A", rough=0.25, metal=1.0),
    )


def earcup(side, M, parent):
    """side -1 = left, 1 = right. Local +X is outward. Returns dict of part empties for the exploded view."""
    root = empty(f"cup{side}", (side * 0.089, 0, -0.012))
    root.parent = parent
    if side < 0:
        root.rotation_euler = (0, 0, math.pi)
    parts = {k: empty(f"{k}{side}") for k in ("cushion", "driver", "shell", "plate")}
    for p in parts.values():
        p.parent = root
    sy, sz = 0.84, 1.08
    lathe("housing", [(-0.006, 0.030), (-0.006, 0.0425), (-0.003, 0.046), (0.006, 0.047), (0.015, 0.0455), (0.021, 0.041), (0.0235, 0.036)],
          M["shell"], sy, sz, parts["shell"])
    # accent ring + brushed face plate
    lathe("ring", [(0.022, 0.0372), (0.0262, 0.0368), (0.0268, 0.034), (0.0235, 0.0332)], M["orange"], sy, sz, parts["plate"], close=True)
    lathe("face", [(0.0225, 0.0338), (0.0258, 0.0325), (0.0272, 0.02), (0.0276, 0.004)], M["alu"], sy, sz, parts["plate"])
    for i, r in enumerate((0.008, 0.0135, 0.019, 0.0245)):
        lathe(f"groove{i}", [(0.0278, r), (0.0281, r + 0.0006), (0.0278, r + 0.0012)], M["shell"], sy, sz, parts["plate"], close=True)
    lathe("dot", [(0.027, 0.0035), (0.0292, 0.0028), (0.0296, 0.0005)], M["orange"], 1, 1, parts["plate"])
    # driver
    lathe("basket", [(-0.015, 0.026), (-0.012, 0.030), (-0.009, 0.029)], M["alu"], sy, sz, parts["driver"])
    lathe("cone", [(-0.0085, 0.025), (-0.0065, 0.017), (-0.0085, 0.011), (-0.0035, 0.006), (-0.0025, 0.001)], M["copper"], sy, sz, parts["driver"])
    for r in (0.0255, 0.0165, 0.0095):
        lathe("coil", [(-0.0075, r), (-0.0058, r + 0.001), (-0.0075, r + 0.002)], M["orange"], sy, sz, parts["driver"], close=True)
    # cushion: fat oval torus
    prof = [(-0.019 + 0.0115 * math.cos(a), 0.034 + 0.0125 * math.sin(a)) for a in (2 * math.pi * i / 28 for i in range(28))]
    lathe("cushion", prof, M["pad"], sy, sz, parts["cushion"], close=True)
    lathe("liner", [(-0.014, 0.0225), (-0.013, 0.001)], M["mesh"], sy, sz, parts["cushion"])
    # yoke + hinge to the band
    cyl("stem", 0.0042, 0.04, (0.004, 0, 0.056), M["alu"], 0.001, parent=parts["shell"], verts=48)
    cyl("hinge", 0.0075, 0.02, (0.006, 0, 0.042), M["shell"], 0.003, rot=(0, math.pi / 2, 0), parent=parts["shell"], verts=48)
    return root, parts


def headphones(loc=(0, 0, 0), rz=0.0):
    M = mats()
    root = empty("headphones", loc, (0, 0, rz))
    band("band", 0.03, math.pi - 0.03, 0.025, 0.0075, 0.0, M["band"], root)
    band("bandline", 0.5, math.pi - 0.5, 0.004, 0.0022, -0.0042, M["orange"], root)
    band("pad", 0.55, math.pi - 0.55, 0.022, 0.012, 0.0085, M["pad"], root)
    cups = [earcup(s, M, root) for s in (-1, 1)]
    return root, cups


def studio(floor=True):
    world("#030304")
    sc = bpy.context.scene
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    if floor:
        wood_floor_plane("floor", (8, 8), hmat("Floor", "#060607", rough=0.38, metal=0.25), (0, 0, -0.085))
    t = (0, 0, 0.02)
    aim(area("key", (-0.45, -0.4, 0.38), (0, 0, 0), 0.35, 4.6, (1, 0.97, 0.94)), t)
    aim(area("strip", (0.5, -0.12, 0.12), (0, 0, 0), 0.05, 2.2, (0.82, 0.88, 1.0), sx=0.6), t)
    aim(area("rim", (0.22, 0.4, 0.22), (0, 0, 0), 0.18, 5.5, lin(ORANGE)), t)
    aim(area("rim2", (-0.4, 0.3, 0.1), (0, 0, 0), 0.12, 3.0, (0.75, 0.82, 1.0)), t)
    aim(area("top", (0, -0.05, 0.6), (0, 0, 0), 0.5, 2.6), t)


def shoot(keys, vertical, lens=75, fstop=4.0, shift=(0.0, 0.0), vshift=(0.0, 0.0), vdist=1.5):
    if vertical:
        keys = [(f, tuple(Vector(t) + (Vector(p) - Vector(t)) * vdist), t) for f, p, t in keys]
    c = cam("cam", keys, lens=lens, fstop=fstop)
    c.data.shift_x, c.data.shift_y = vshift if vertical else shift
    bpy.context.scene.camera = c


def spin(o, N, a, b, bob=0.006):
    z = o.location.z
    for i in range(7):
        t = i / 6
        e = t * t * (3 - 2 * t)
        f = 1 + round(t * (N + 15))
        key(o, f, rotation_euler=(0, 0, math.radians(a + (b - a) * e)), location=(o.location.x, o.location.y, z + bob * math.sin(t * math.pi)))


def s_macro(N, vertical, here):
    """crawl across the right ear cup while a strip light sweeps over the metal"""
    studio(floor=False)
    headphones(rz=math.radians(-62))
    sweep = area("sweep", (0, 0, 0), (0, 0, 0), 0.02, 0.9, (1, 0.93, 0.85), sx=0.4)
    for f, x in ((1, -0.28), (N + 15, 0.3)):
        sweep.location = (x, -0.24, 0.06)
        aim(sweep, (0.05, -0.07, -0.01))
        sweep.keyframe_insert("location", frame=f)
        sweep.keyframe_insert("rotation_euler", frame=f)
    # centre of the right cup after the turn
    c = Vector((0.089 * math.cos(math.radians(-62)), 0.089 * math.sin(math.radians(-62)), -0.012))
    n = Vector((math.cos(math.radians(-62)), math.sin(math.radians(-62)), 0))
    side = Vector((-n.y, n.x, 0))
    a = c + n * 0.27 - side * 0.12 + Vector((0, 0, 0.07))
    b = c + n * 0.34 + side * 0.02 + Vector((0, 0, 0.02))
    shoot([(1, a, c + n * 0.02 + Vector((0, 0, 0.012))), (N + 15, b, c + n * 0.02)], vertical,
          lens=100, fstop=2.2, shift=(-0.17, 0.0), vshift=(0, 0.1), vdist=1.55)


def s_waves(N, vertical, here):
    studio()
    root, _ = headphones(loc=(0, 0, 0.01))
    spin(root, N, -38, -16)
    for i in range(7):
        m = hmat(f"wave{i}", ORANGE, glow=3.0 - i * 0.2)
        t = torus(f"wave{i}", 0.11, 0.00075, (0, 0.14, 0.03), m, rot=(math.pi / 2, 0, 0))
        start = 1 + i * 9 - 20
        key(t, start, scale=(0.35, 0.35, 0.35))
        key(t, start + 58, scale=(3.4, 3.4, 3.4))
    shoot([(1, (0, -1.28, 0.12), (0, 0, 0.04)), (N + 15, (0, -1.08, 0.08), (0, 0, 0.04))], vertical,
          lens=75, fstop=4.0, shift=(0, 0.075), vshift=(0, 0.04), vdist=1.05)


def s_explode(N, vertical, here):
    """one ear cup comes apart on its axis: cushion, driver, shell, face plate"""
    studio(floor=False)
    M = mats()
    holder = empty("holder", (0, 0, 0.0), (0, 0, math.radians(-24)))
    root, parts = earcup(1, M, holder)
    root.location = (0, 0, 0)
    for name in ("shell",):
        for ch in list(parts[name].children):
            if ch.name.startswith(("stem", "hinge")):
                bpy.data.objects.remove(ch)
    off = dict(cushion=-0.088, driver=-0.045, shell=0.0, plate=0.052)
    for i, (k, x) in enumerate(off.items()):
        key(parts[k], 1, location=(0, 0, 0))
        key(parts[k], 12 + i * 3, location=(0, 0, 0))
        key(parts[k], 48 + i * 3, location=(x, 0, 0))
        key(parts[k], N + 15, location=(x * 1.12, 0, 0))
    key(holder, 1, rotation_euler=(0, 0, math.radians(-68)))
    key(holder, 55, rotation_euler=(0, 0, math.radians(-30)))
    key(holder, N + 15, rotation_euler=(0, 0, math.radians(-18)))
    shoot([(1, (0, -0.66, 0.07), (-0.006, 0, 0)), (N + 15, (0, -0.86, 0.11), (-0.006, 0, 0))], vertical,
          lens=75, fstop=5.6, shift=(-0.19, 0.0), vshift=(0, 0.06), vdist=1.16)


def big_word(text, size, loc, color, strength):
    cu = bpy.data.curves.new(text, "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = text, size, "CENTER", "CENTER"
    cu.font = bpy.data.fonts.load("C:/Windows/Fonts/impact.ttf") if os.path.exists("C:/Windows/Fonts/impact.ttf") else cu.font
    o = bpy.data.objects.new(text, cu)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, (math.pi / 2, 0, 0)
    o.data.materials.append(hmat("word" + text, color, glow=strength, rough=1))
    return o


def s_spin(N, vertical, here):
    """hero turn in front of a giant word"""
    studio()
    root, _ = headphones(loc=(0, 0, 0.012))
    spin(root, N, 62, -34, 0.012)
    if vertical:
        words = [big_word("ALL", 0.17, (0, 0.5, 0.335), ORANGE, 0.62), big_word("DAY", 0.17, (0, 0.5, 0.195), ORANGE, 0.62)]
    else:
        words = [big_word("ALL DAY", 0.29, (0, 0.55, 0.075), ORANGE, 0.62)]
    for w in words:
        x, y, z = w.location
        key(w, 1, location=(x + 0.035, y, z))
        key(w, N + 15, location=(x - 0.035, y, z))
    shoot([(1, (0, -1.2, 0.17), (0, 0, 0.04)), (N + 15, (0, -1.1, 0.1), (0, 0, 0.04))], vertical,
          lens=75, fstop=7.0, shift=(0, -0.022), vshift=(0, -0.01), vdist=1.05)


def s_end(N, vertical, here):
    studio()
    root, _ = headphones(loc=(0, 0, 0.012))
    spin(root, N, -52, -30, 0.008)
    torus("halo", 0.15, 0.0016, (0, 0.16, 0.035), hmat("halo", ORANGE, glow=5.0), rot=(math.pi / 2, 0, 0))
    shoot([(1, (0, -1.24, 0.13), (0, 0, 0.04)), (N + 15, (0, -1.12, 0.1), (0, 0, 0.04))], vertical,
          lens=75, fstop=4.5, shift=(-0.21, 0.0), vshift=(0, 0.13), vdist=1.15)


run_shots({"macro": (75, s_macro), "waves": (78, s_waves), "explode": (118, s_explode), "spin": (100, s_spin), "end": (115, s_end)},
          os.path.join(os.getcwd(), "public"))
