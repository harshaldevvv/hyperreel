"""Brightside Home (fictional cleaning service): a toy-like isometric living room that goes from chaos to spotless.
blender -b --factory-startup -P examples/brightside.py -- --out <film>/public/plates
"""
import bpy, bmesh, os, math, random
from mathutils import Vector

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(SKILL, "blender", "kit.py"), encoding="utf-8").read())

C = dict(wall="#BFE0EE", wall2="#A9D3E6", floor="#E5B77E", floor2="#D9A66B", rug="#F6EFE1", sofa="#2F7F8F", cushion="#FFC93C",
         wood="#B9794A", dark="#14304A", white="#FFFDF7", coral="#FF7A5C", green="#4C9A5B", pot="#E8835A", yellow="#FFC93C", pink="#F7A8B8")


def m(name, rough=0.75, glow=0.0):
    return hmat(f"{name}_{rough}_{glow}", C.get(name, name), rough=rough, glow=glow)


def box(name, w, d, h, loc, col, r=0.012, rz=0.0, parent=None):
    o = rbox(name, w, d, h, min(r, w / 2.2, d / 2.2, h / 2.2), m(col), seg=4, loc=loc, parent=parent)
    o.rotation_euler = (0, 0, rz)
    return o


def stage(bg="#FFE7A8"):
    sc = bpy.context.scene
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    w = world("#000000")
    nt = w.node_tree
    nt.nodes.clear()
    back, soft, path, mix, out = (nt.nodes.new(t) for t in ("ShaderNodeBackground", "ShaderNodeBackground", "ShaderNodeLightPath", "ShaderNodeMixShader", "ShaderNodeOutputWorld"))
    back.inputs[0].default_value = (*lin(bg), 1)
    soft.inputs[0].default_value = (0.55, 0.58, 0.66, 1)
    nt.links.new(path.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(soft.outputs[0], mix.inputs[1])
    nt.links.new(back.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.color, sun.angle = 2.1, (1.0, 0.91, 0.76), math.radians(12)
    o = bpy.data.objects.new("sun", sun)
    bpy.context.collection.objects.link(o)
    o.rotation_euler = (math.radians(44), math.radians(20), 0)


def sofa():
    y = 0.31
    box("sofa_base", 0.56, 0.23, 0.09, (0.04, y, 0.085), "sofa", 0.03)
    box("sofa_back", 0.56, 0.08, 0.21, (0.04, y + 0.1, 0.2), "sofa", 0.035)
    for x in (-0.255, 0.335):
        box("arm", 0.08, 0.25, 0.15, (x, y, 0.115), "sofa", 0.035)
    for x in (-0.085, 0.165):
        box("seat", 0.245, 0.19, 0.05, (x, y - 0.025, 0.148), "sofa", 0.022)
    for x in (-0.22, 0.3):
        for yy in (y - 0.09, y + 0.09):
            cyl("leg", 0.012, 0.045, (x, yy, 0.022), m("wood"))


def cushion(x, rz, col, tilt=0.0):
    o = box("cushion", 0.11, 0.05, 0.1, (x, 0.355, 0.222), col, 0.025)
    o.rotation_euler = (math.radians(-14), tilt, rz)
    return o


def plant(x, y, s=1.0):
    cyl("pot", 0.055 * s, 0.09 * s, (x, y, 0.045 * s), m("pot"), 0.008)
    rnd = random.Random(int((x + 2) * 100))
    for i in range(20):
        a, r, z = rnd.uniform(0, 6.28), rnd.uniform(0.01, 0.065) * s, rnd.uniform(0.13, 0.27) * s
        o = ball("leaf", 0.045 * s, (x + r * math.cos(a), y + r * math.sin(a), z), m("green", 0.5), scale=(1, 0.5, 0.18), seg=24)
        o.rotation_euler = (rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), a)


def cat(x, y, z):
    fur = m("#F29B45", 0.85)
    ball("cat_body", 0.05, (x, y, z), fur, scale=(1.3, 0.9, 0.7))
    ball("cat_head", 0.032, (x - 0.055, y - 0.02, z + 0.012), fur)
    for dx in (-0.018, 0.018):
        bpy.ops.mesh.primitive_cone_add(radius1=0.012, depth=0.024, location=(x - 0.055 + dx, y - 0.02, z + 0.045))
        bpy.context.active_object.data.materials.append(fur)
        torus("eye", 0.0055, 0.0013, (x - 0.055 + dx * 0.75, y - 0.0515, z + 0.014), m("dark"), rot=(math.pi / 2, 0, 0))
    torus("tail", 0.045, 0.011, (x + 0.02, y - 0.025, z - 0.018), fur)


def room(tidy_frames=True):
    box("slab", 1.04, 1.04, 0.07, (0, 0, -0.036), "floor", 0.01)
    for i in range(10):
        box("plank", 1.03, 0.004, 0.002, (0, -0.46 + i * 0.102, 0.0), "floor2", 0.001)
    box("wall_back", 1.04, 0.045, 0.72, (0, 0.52, 0.325), "wall", 0.008)
    box("wall_left", 0.045, 1.04, 0.72, (-0.52, 0, 0.325), "wall2", 0.008)
    box("skirt", 0.99, 0.012, 0.03, (0.01, 0.493, 0.015), "white", 0.003)
    box("skirt2", 0.012, 0.99, 0.03, (-0.493, -0.01, 0.015), "white", 0.003)
    # window on the left wall
    box("win_frame", 0.02, 0.38, 0.3, (-0.495, 0.03, 0.41), "white", 0.008)
    box("win_sky", 0.006, 0.34, 0.26, (-0.482, 0.03, 0.41), "#FFF3C4", 0.002).data.materials[0] = m("#FFF1B8", 0.6, 0.9)
    box("win_v", 0.012, 0.012, 0.27, (-0.476, 0.03, 0.41), "white", 0.002)
    box("win_h", 0.012, 0.35, 0.012, (-0.476, 0.03, 0.41), "white", 0.002)
    for y in (-0.19, 0.25):
        for k in range(3):
            cyl("curtain", 0.021, 0.4, (-0.468, y + k * 0.022 - 0.02, 0.39), m("coral", 0.9))
    cyl("rail", 0.006, 0.56, (-0.466, 0.03, 0.6), m("wood"), rot=(math.pi / 2, 0, 0))
    # frames above the sofa
    frames = []
    for i, (x, w, h, art) in enumerate(((-0.11, 0.14, 0.18, "coral"), (0.07, 0.17, 0.13, "yellow"), (0.25, 0.11, 0.15, "green"))):
        root = empty(f"frame{i}", (x, 0.49, 0.49))
        box("frame", w, 0.018, h, (0, 0, 0), "white", 0.004, parent=root)
        box("art", w - 0.025, 0.004, h - 0.025, (0, -0.01, 0), art, 0.002, parent=root)
        frames.append(root)
    box("rug", 0.62, 0.42, 0.012, (0.07, -0.06, 0.008), "rug", 0.006)
    for k in (-0.17, 0.17):
        box("rugline", 0.6, 0.02, 0.002, (0.07, -0.06 + k, 0.0145), "coral", 0.001)
    sofa()
    # coffee table
    cyl("table", 0.13, 0.025, (0.08, -0.06, 0.115), m("wood", 0.4), 0.008)
    for a in (0.5, 2.6, 4.7):
        cyl("tleg", 0.01, 0.1, (0.08 + 0.085 * math.cos(a), -0.06 + 0.085 * math.sin(a), 0.062), m("dark"))
    # lamp, shelf, plant
    cyl("lamp_base", 0.05, 0.015, (0.43, 0.38, 0.008), m("dark"), 0.004)
    cyl("lamp_pole", 0.007, 0.4, (0.43, 0.38, 0.2), m("dark"))
    bpy.ops.mesh.primitive_cone_add(radius1=0.085, radius2=0.048, depth=0.1, vertices=64, location=(0.43, 0.38, 0.43))
    bpy.context.active_object.data.materials.append(m("yellow", 0.7, 0.35))
    box("shelf", 0.1, 0.24, 0.26, (-0.44, -0.34, 0.13), "wood", 0.008)
    rnd = random.Random(2)
    y = -0.44
    while y < -0.25:
        w = rnd.uniform(0.016, 0.028)
        box("book", 0.07, w, rnd.uniform(0.07, 0.1), (-0.43, y + w / 2, 0.31), rnd.choice(["coral", "dark", "yellow", "white", "sofa"]), 0.002)
        y += w + 0.003
    plant(-0.39, 0.38, 1.15)
    plant(0.42, -0.4, 0.75)
    return frames


def mess(seed=4):
    """returns the loose junk, each as one root object"""
    rnd = random.Random(seed)
    items = []

    def add(o):
        items.append(o)
        return o

    for i, (x, y, col) in enumerate(((-0.24, -0.2, "pink"), (0.27, -0.28, "dark"), (-0.05, -0.36, "coral"), (0.35, 0.05, "white"), (-0.33, 0.12, "yellow"), (0.15, -0.38, "green"))):
        root = empty(f"sock{i}", (x, y, 0.025), (0, 0, rnd.uniform(0, 6.28)))
        box("leg", 0.085, 0.036, 0.022, (0, 0, 0), col, 0.01, parent=root)
        box("foot", 0.036, 0.062, 0.022, (0.04, 0.024, 0), col, 0.01, parent=root)
        add(root)
    for i, (x, y, z) in enumerate(((-0.18, -0.33, 0.035), (0.31, -0.13, 0.035), (-0.3, -0.05, 0.035), (0.12, -0.03, 0.16), (0.24, 0.27, 0.205), (0.0, 0.18, 0.03), (-0.1, -0.12, 0.04))):
        o = ball(f"paper{i}", 0.032, (x, y, z), m("white", 0.9), seg=10)
        for v in o.data.vertices:
            v.co *= rnd.uniform(0.7, 1.15)
        for p in o.data.polygons:
            p.use_smooth = False
        add(o)
    for i, (x, y) in enumerate(((0.37, -0.22), (-0.2, 0.02))):
        root = empty(f"pizza{i}", (x, y, 0.025 + i * 0.01), (0, 0, rnd.uniform(-0.8, 0.8)))
        box("base", 0.16, 0.16, 0.02, (0, 0, 0), "#C79A63", 0.004, parent=root)
        cyl("pizza", 0.062, 0.008, (0, 0, 0.013), m("yellow"), parent=root)
        for k in range(5):
            cyl("pep", 0.011, 0.004, (0.036 * math.cos(k * 1.4), 0.036 * math.sin(k * 1.4), 0.018), m("coral"), parent=root)
        add(root)
    for i, (x, y, z) in enumerate(((0.05, -0.1, 0.155), (0.13, -0.02, 0.155), (-0.12, -0.27, 0.033), (0.28, -0.34, 0.033))):
        root = empty(f"cup{i}", (x, y, z), (math.pi / 2 if i > 1 else 0, 0, rnd.uniform(0, 6)))
        cyl("cup", 0.022, 0.055, (0, 0, 0), m(["coral", "white", "sofa", "pink"][i], 0.35), 0.004, parent=root)
        add(root)
    for i, (x, y, z, col, s) in enumerate(((-0.1, 0.28, 0.2, "pink", 0.07), (0.2, 0.26, 0.2, "dark", 0.06), (-0.36, -0.16, 0.035, "coral", 0.085), (0.38, 0.2, 0.035, "sofa", 0.07))):
        o = ball(f"clothes{i}", s, (x, y, z), m(col, 0.95), seg=24, scale=(1.25, 0.95, 0.42))
        for v in o.data.vertices:
            v.co *= rnd.uniform(0.82, 1.18)
        add(o)
    for i in range(34):
        x, y = rnd.uniform(-0.42, 0.45), rnd.uniform(-0.46, 0.14)
        add(ball(f"crumb{i}", rnd.uniform(0.005, 0.011), (x, y, 0.022), m("#7A5636", 0.9), seg=8))
    return items


def sparkle(loc, s, at, life=26):
    """four-point twinkle facing the camera"""
    pts = []
    for i in range(8):
        a = i * math.pi / 4
        r = s if i % 2 == 0 else s * 0.2
        pts.append((r * math.cos(a), 0, r * math.sin(a)))
    me = bpy.data.meshes.new("sparkle")
    me.from_pydata(pts, [], [tuple(range(8))])
    me.materials.append(hmat("spark", "#FFFFFF", glow=2.0))
    o = bpy.data.objects.new("sparkle", me)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, (math.radians(-30), 0, math.radians(45))
    for f, k, spin in ((1, 0.001, 0), (at, 0.001, 0), (at + 7, 1.25, 0.5), (at + 13, 0.85, 0.8), (at + life, 0.001, 1.4)):
        key(o, f, scale=(k, k, k))


def iso(scale0, scale1, N, target=(0, 0, 0.35), shift=(-0.17, 0.0), az=45, el=30):
    cu = bpy.data.cameras.new("iso")
    cu.type = "ORTHO"
    o = bpy.data.objects.new("iso", cu)
    bpy.context.collection.objects.link(o)
    a, e = math.radians(az), math.radians(el)
    o.location = Vector(target) + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 4
    aim(o, target)
    cu.shift_x, cu.shift_y = shift
    for f, s in ((1, scale0), (N + 16, scale1)):
        cu.ortho_scale = s
        cu.keyframe_insert("ortho_scale", frame=f)
    bpy.context.scene.camera = o
    return o


def s_messy(N, vertical, here):
    stage("#FFDFA0")
    frames = room()
    for f, tilt in zip(frames, (0.22, -0.3, 0.16)):
        f.rotation_euler = (0, tilt, 0)
    cushion(-0.14, 0.5, "cushion", 0.9)
    rnd = random.Random(1)
    for i, o in enumerate(mess()):
        if i % 3:
            continue
        loc = o.location.copy()
        at = 4 + (i % 20)
        key(o, 1, location=(loc.x, loc.y, loc.z + 0.55 + rnd.random() * 0.3))
        key(o, at, location=(loc.x, loc.y, loc.z + 0.4))
        key(o, at + 12, location=loc)
        key(o, at + 15, location=(loc.x, loc.y, loc.z + 0.03))
        key(o, at + 18, location=loc)
    iso(2.52, 2.38, N)


def s_clean(N, vertical, here):
    """junk swirls up and vanishes, frames straighten, sparkles"""
    stage("#FFE7A8")
    frames = room()
    for i, (f, tilt) in enumerate(zip(frames, (0.22, -0.3, 0.16))):
        key(f, 1, rotation_euler=(0, tilt, 0))
        key(f, 30 + i * 6, rotation_euler=(0, tilt, 0))
        key(f, 40 + i * 6, rotation_euler=(0, 0, 0))
    c = cushion(-0.14, 0.5, "cushion", 0.9)
    key(c, 28, rotation_euler=(math.radians(-14), 0.9, 0.5), location=(-0.14, 0.355, 0.222))
    key(c, 36, location=(-0.16, 0.33, 0.33))
    key(c, 44, rotation_euler=(math.radians(-14), 0, 0.12), location=(-0.17, 0.355, 0.222))
    cushion(0.22, -0.15, "coral")
    items = mess()
    order = sorted(items, key=lambda o: o.location.x - o.location.y)  # a wave from left to right
    for i, o in enumerate(order):
        at = 10 + int(i / len(order) * 40)
        p = o.location.copy()
        key(o, at, location=p, scale=o.scale.copy())
        key(o, at + 9, location=(p.x * 0.6 + 0.12, p.y * 0.6 - 0.1, p.z + 0.35), scale=tuple(v * 0.75 for v in o.scale))
        key(o, at + 18, location=(0.28, -0.22, 0.85), scale=(0.001, 0.001, 0.001))
    rnd = random.Random(5)
    for i in range(22):
        x, y = rnd.uniform(-0.4, 0.45), rnd.uniform(-0.45, 0.35)
        sparkle((x, y, rnd.uniform(0.1, 0.45)), rnd.uniform(0.025, 0.055), 18 + i * 3)
    for p in ((-0.1, -0.1, 0.5), (0.3, 0.2, 0.62), (-0.35, 0.1, 0.55)):
        sparkle(p, 0.08, N - 24, 34)
    iso(2.38, 2.3, N)


def s_home(N, vertical, here):
    """spotless, warm, the cat has the sofa back"""
    stage("#9ED8EC")
    room()
    cushion(-0.17, 0.12, "cushion")
    cushion(0.22, -0.15, "coral")
    cat(0.06, 0.28, 0.208)
    cyl("vase", 0.025, 0.07, (0.08, -0.06, 0.165), m("white", 0.3), 0.008)
    for i, (dx, dz) in enumerate(((0, 0.1), (-0.03, 0.08), (0.032, 0.075))):
        ball("bloom", 0.022, (0.08 + dx, -0.06, 0.18 + dz), m(["coral", "yellow", "pink"][i], 0.6))
        cyl("stem", 0.003, dz, (0.08 + dx * 0.6, -0.06, 0.17 + dz / 2), m("green"))
    for i, p in enumerate(((-0.15, -0.2, 0.3), (0.33, 0.1, 0.55), (-0.3, 0.3, 0.55), (0.2, -0.3, 0.2))):
        sparkle(p, 0.04, 6 + i * 11, 30)
    iso(1.82, 2.0, N, target=(-0.04, 0.1, 0.31), shift=(-0.215, 0.0), az=38, el=27)


def spray(x, y, body, lift, N):
    root = empty("spray", (x, y, 0))
    cyl("b", 0.07, 0.2, (0, 0, 0.1), m(body, 0.3), 0.03, parent=root)
    cyl("n", 0.026, 0.05, (0, 0, 0.22), m("white", 0.3), 0.006, parent=root)
    box("head", 0.1, 0.05, 0.045, (-0.02, 0, 0.265), "dark", 0.014, parent=root)
    box("trigger", 0.014, 0.02, 0.06, (-0.045, 0, 0.22), "dark", 0.006, parent=root)
    box("label", 0.09, 0.004, 0.07, (0, -0.07, 0.1), "white", 0.002, parent=root)
    hop(root, lift, N)
    return root


def hop(o, at, N):
    x, y, z = o.location
    for f, dz, s in ((1, 0.7, 1), (at, 0.7, 1), (at + 12, 0.0, 1), (at + 15, 0.0, 0.88), (at + 20, 0.05, 1.05), (at + 26, 0.0, 1)):
        key(o, f, location=(x, y, z + dz), scale=(2 - s, 2 - s, s))


def s_kit(N, vertical, here):
    """the tools hop onto a podium while the booking steps appear"""
    stage("#2F7F8F")
    cyl("podium", 0.42, 0.07, (0, 0, -0.036), m("white", 0.6), 0.02)
    bucket = empty("bucket", (0.02, 0.07, 0))
    bpy.ops.mesh.primitive_cone_add(radius1=0.12, radius2=0.155, depth=0.22, vertices=72, location=(0, 0, 0.11))
    o = bpy.context.active_object
    o.data.materials.append(m("yellow", 0.35))
    o.parent = bucket
    torus("rim", 0.155, 0.011, (0, 0, 0.22), m("yellow", 0.35), parent=bucket)
    cyl("water", 0.148, 0.004, (0, 0, 0.216), m("#8FD3F4", 0.15))
    bpy.context.active_object.parent = bucket
    torus("handle", 0.155, 0.006, (0, 0, 0.22), m("dark"), rot=(math.radians(62), 0, 0), parent=bucket)
    hop(bucket, 2, N)
    spray(-0.22, -0.07, "coral", 12, N)
    spray(0.25, -0.02, "#6FBF73", 20, N)
    sponge = empty("sponge", (0.03, -0.2, 0.035))
    box("y", 0.15, 0.09, 0.05, (0, 0, 0), "yellow", 0.018, parent=sponge)
    box("g", 0.15, 0.09, 0.018, (0, 0, 0.032), "green", 0.007, parent=sponge)
    sponge.rotation_euler = (0, 0, 0.35)
    hop(sponge, 30, N)
    rnd = random.Random(8)
    for i in range(16):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(0.01, 0.12)
        b = ball("suds", rnd.uniform(0.018, 0.038), (0.02 + r * math.cos(a), 0.07 + r * math.sin(a), 0.23), m("white", 0.25, 0.25))
        z = b.location.z
        key(b, 1, scale=(0.001,) * 3)
        key(b, 16 + i * 2, scale=(0.001,) * 3)
        key(b, 26 + i * 2, scale=(1, 1, 1), location=(b.location.x, b.location.y, z + rnd.uniform(0, 0.025)))
        key(b, N + 16, location=(b.location.x, b.location.y, z + rnd.uniform(0.02, 0.14 if i % 3 == 0 else 0.04)))
    for i, p in enumerate(((-0.3, 0.0, 0.42), (0.3, 0.05, 0.4), (0.05, -0.1, 0.5), (-0.1, -0.25, 0.2))):
        sparkle(p, 0.04, 24 + i * 12, 30)
    iso(1.55, 1.42, N, target=(0, 0, 0.16), shift=(-0.2, 0.0), az=22, el=24)


run_shots({"messy": (72, s_messy), "clean": (92, s_clean), "kit": (92, s_kit), "home": (68, s_home)},
          os.path.join(os.getcwd(), "public"))
