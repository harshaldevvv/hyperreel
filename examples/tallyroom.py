"""Tallyroom (fictional invoicing software): editorial paper-desk shots.
blender -b --factory-startup -P examples/tallyroom.py -- --out <film>/public/plates
Expects <film>/public/ui/{dashboard,invoice,phone,paper}.png (see examples/ui/shoot.mjs).
"""
import bpy, os, math, random
from mathutils import Vector

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(SKILL, "blender", "kit.py"), encoding="utf-8").read())


def ui(here, name):
    return os.path.join(here, "ui", name + ".png")


def sheet(name, w, h, m, loc, rz):
    """flat printed paper lying on the desk"""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, (0, 0, rz)
    return o


def desk():
    world("#F6EEDD", 0.55)
    sc = bpy.context.scene
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    wood_floor_plane("desk", (6, 6), hmat("Desk", "#E4D3B4", rough=0.75), (0, 0, 0))
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.color, sun.angle = 1.7, (1.0, 0.93, 0.82), math.radians(6)
    o = bpy.data.objects.new("sun", sun)
    bpy.context.collection.objects.link(o)
    o.rotation_euler = (math.radians(32), math.radians(-38), 0)
    area("soft", (0.7, -0.5, 0.8), (math.radians(40), math.radians(40), 0), 0.8, 3, (0.85, 0.9, 1.0))


def mug(loc):
    green = hmat("MugGreen", "#1E4D3D", rough=0.25, coat=0.5)
    x, y = loc
    cyl("mug", 0.043, 0.095, (x, y, 0.0475), green, 0.006)
    cyl("coffee", 0.037, 0.002, (x, y, 0.0955), hmat("Coffee", "#4A2A14", rough=0.15))
    torus("lip", 0.04, 0.003, (x, y, 0.096), green)
    torus("handle", 0.026, 0.007, (x + 0.05, y, 0.05), green, rot=(math.pi / 2, 0, 0))


def pencil(loc, rz):
    root = empty("pencil", (loc[0], loc[1], 0.0045), (0, 0, rz))
    side = (0, math.pi / 2, 0)
    cyl("wood", 0.0045, 0.16, (0, 0, 0), hmat("Tomato", "#E0562F", rough=0.35), rot=side, parent=root, verts=6)
    cyl("eraser", 0.0047, 0.014, (-0.087, 0, 0), hmat("Pink", "#F2B6A8", rough=0.7), 0.001, rot=side, parent=root)
    bpy.ops.mesh.primitive_cone_add(radius1=0.0045, radius2=0.0004, depth=0.022, location=(0.091, 0, 0), rotation=side)
    tip = bpy.context.active_object
    tip.data.materials.append(hmat("Tip", "#B98B5B", rough=0.6))
    tip.parent = root


def plant(loc, s=1.0):
    x, y = loc
    cyl("pot", 0.055 * s, 0.085 * s, (x, y, 0.0425 * s), hmat("Pot", "#D9673F", rough=0.7), 0.006)
    leaf = hmat("Leaf", "#3C7A52", rough=0.5)
    rnd = random.Random(4)
    for i in range(22):
        a, r, z = rnd.uniform(0, 6.28), rnd.uniform(0.01, 0.075) * s, rnd.uniform(0.1, 0.2) * s
        o = ball(f"leaf{i}", 0.04 * s, (x + r * math.cos(a), y + r * math.sin(a), z), leaf, scale=(1, 0.55, 0.16))
        o.rotation_euler = (rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7), a)


def paper_mat(here):
    return image_mat("paper", ui(here, "paper"), glow=0.0, rough=0.85)


def shoot(keys, vertical, lens=60, fstop=4.0, shift=(-0.2, 0.0), vshift=(0.0, 0.1), vdist=1.35):
    if vertical:
        keys = [(f, tuple(Vector(t) + (Vector(p) - Vector(t)) * vdist), t) for f, p, t in keys]
    c = cam("cam", keys, lens=lens, fstop=fstop)
    c.data.shift_x, c.data.shift_y = vshift if vertical else shift
    bpy.context.scene.camera = c


def chaos(N, vertical, here):
    """unpaid invoices rain onto the desk; the left side stays clear for the headline"""
    desk()
    m = paper_mat(here)
    rnd = random.Random(7)
    spots = [(0.12, 0.10), (0.34, -0.04), (0.02, -0.16), (0.25, 0.22), (0.44, 0.17), (0.18, -0.22),
             (-0.12, 0.25), (0.46, -0.22), (0.10, 0.02), (-0.42, -0.27), (0.31, 0.08), (-0.34, 0.3), (0.21, -0.05)]
    for i, (x, y) in enumerate(spots):
        rz = rnd.uniform(-0.7, 0.7)
        o = sheet(f"inv{i}", 0.15, 0.21, m, (x, y, 0.002 + i * 0.0012), rz)
        land = 8 + i * 4
        if i > 4:  # the first few are already there on frame 1
            key(o, 1, location=(x, y + 0.1, 1.5), rotation_euler=(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rz + 2))
            key(o, max(2, land - 14), location=(x, y + 0.05, 0.6), rotation_euler=(rnd.uniform(-.7, .7), rnd.uniform(-.7, .7), rz + 1))
            key(o, land + 6, location=(x, y, 0.002 + i * 0.0012), rotation_euler=(0, 0, rz))
    mug((0.43, 0.02))
    pencil((0.05, -0.27), 0.35)
    shoot([(1, (0.02, -0.45, 1.35), (0.02, 0, 0)), (N, (0.0, -0.3, 1.12), (0.04, 0, 0))], vertical,
          lens=55, fstop=5.6, shift=(-0.04, 0.0), vshift=(0.06, -0.02), vdist=1.2)


def reveal(N, vertical, here):
    desk()
    lap = laptop("Laptop", loc=(0, 0, 0), body=mat("LapGreen", lin("#9DB5A8"), metal=0.8, rough=0.35))
    screen_image(lap, ui(here, "dashboard"))
    mug((0.24, -0.02))
    plant((0.25, 0.2))
    pencil((0.2, -0.14), -0.5)
    sheet("done", 0.12, 0.17, paper_mat(here), (-0.25, -0.1, 0.002), 0.3)
    shoot([(1, (-0.7, -0.9, 0.58), (0, 0.02, 0.1)), (int(N * 0.65), (-0.22, -1.02, 0.42), (0, 0.02, 0.1)),
           (N, (-0.13, -0.95, 0.39), (0, 0.02, 0.1))], vertical, lens=66, fstop=4.5, shift=(-0.19, 0.02), vshift=(0, 0.12), vdist=1.45)


def invoice(N, vertical, here):
    desk()
    lap = laptop("Laptop", body=mat("LapGreen", lin("#9DB5A8"), metal=0.8, rough=0.35))
    screen_image(lap, ui(here, "invoice"))
    mug((-0.22, -0.09))
    plant((0.27, 0.16), 0.9)
    shoot([(1, (0.58, -0.86, 0.45), (0.0, 0.07, 0.11)), (N, (0.27, -0.84, 0.34), (0.0, 0.08, 0.115))], vertical,
          lens=70, fstop=4.5, shift=(-0.19, 0.0), vshift=(0, 0.1), vdist=1.5)


def nudge(N, vertical, here):
    desk()
    p = phone("Phone", loc=(0, 0, 0.0755), rot=(math.radians(-14), 0, math.radians(-12)), body=lin("#E0562F"))
    screen_image(p, ui(here, "phone"))
    rbox("stand", 0.075, 0.04, 0.014, 0.005, hmat("Wood", "#B9895A", rough=0.55), loc=(0.003, 0.008, 0.007))
    mug((0.11, 0.07))
    plant((0.2, 0.3), 1.0)
    pencil((0.09, -0.07), 0.9)
    sheet("inv", 0.12, 0.17, paper_mat(here), (-0.14, 0.02, 0.002), -0.35)
    shoot([(1, (-0.23, -0.69, 0.27), (0, 0, 0.08)), (N, (-0.07, -0.62, 0.21), (0, 0, 0.08))], vertical,
          lens=70, fstop=3.2, shift=(-0.22, 0.0), vshift=(0, 0.09), vdist=1.35)


run_shots({"chaos": (84, chaos), "reveal": (105, reveal), "invoice": (96, invoice), "nudge": (105, nudge)},
          os.path.join(os.getcwd(), "public"))
