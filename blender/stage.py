"""HyperReel product stage: one command, a lit and animated product shot in any art style.

blender -b --factory-startup -P blender/stage.py -- --product can --style luxury --move orbit \
        --out film/public/plates/hero --frames 90 --res 1920x1080 [--label "EMBER"] [--model shoe.glb] [--still 45]

products: phone, laptop, monitor, can, bottle, box, model (any .glb via --model)
styles:   luxury, neon, pastel, minimal, noir, sunset, clay
moves:    orbit, push, rise, reveal
Writes 0001.jpg.. plus track.json (screen corners, so Remotion can put real UI on device screens).
"""
import bpy, sys, os, json, math, argparse
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "kit.py"), encoding="utf-8").read())

# backdrop, floor roughness, floor metal, product colour, accent colour, key light, fill, rim, key/fill/rim power
STYLES = {
    "luxury":  dict(bg="#0B0806", floor="#140D08", rough=0.18, metal=0.3, body="#1A120B", accent="#D9A45B", key="#FFE2B8", fill="#8A5A30", rim="#FFB45C", power=(45, 12, 80)),
    "neon":    dict(bg="#05030F", floor="#07051A", rough=0.08, metal=0.6, body="#15122E", accent="#35F0FF", key="#7C5CFF", fill="#FF2FB9", rim="#35F0FF", power=(35, 28, 90)),
    "pastel":  dict(bg="#F4C9D6", floor="#F7D3DE", rough=0.65, metal=0.0, body="#FFF4EC", accent="#7FB8F0", key="#FFF3E8", fill="#C9E2FF", rim="#FFFFFF", power=(14, 7, 10)),
    "minimal": dict(bg="#E9E9E6", floor="#EDEDEA", rough=0.5, metal=0.0, body="#F7F7F5", accent="#111111", key="#FFFFFF", fill="#EEF2FF", rim="#FFFFFF", power=(13, 6, 8)),
    "noir":    dict(bg="#020202", floor="#060606", rough=0.12, metal=0.4, body="#0C0C0C", accent="#F2F2F2", key="#FFFFFF", fill="#333844", rim="#FFFFFF", power=(25, 3, 100)),
    "sunset":  dict(bg="#3A1233", floor="#451A38", rough=0.3, metal=0.2, body="#FF8A4C", accent="#FFE08A", key="#FFB072", fill="#7A4DFF", rim="#FF5C8A", power=(30, 16, 55)),
    "clay":    dict(bg="#C8B6FF", floor="#CDBDFF", rough=0.9, metal=0.0, body="#FFB4A2", accent="#B8F2C9", key="#FFFFFF", fill="#FFE5F1", rim="#FFFFFF", power=(15, 8, 6)),
}


def lin(hexcol):
    """#RRGGBB -> linear RGB"""
    c = [int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def cylinder(name, r, h, z, m, bevel=0.004, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=96, location=(0, 0, z))
    o = bpy.context.active_object
    o.name = name
    mod = o.modifiers.new("bev", "BEVEL")
    mod.width, mod.segments = bevel, 4
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth_by_angle()
    o.parent = parent
    return o


def label_text(text, size, loc, m, parent, max_width):
    cu = bpy.data.curves.new("label", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = text, size, "CENTER", "CENTER"
    cu.extrude = 0.0004
    o = bpy.data.objects.new("label", cu)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = loc, (math.pi / 2, 0, 0), parent
    o.data.materials.append(m)
    bpy.context.view_layer.update()
    if o.dimensions.x > max_width:
        o.scale = (max_width / o.dimensions.x,) * 3
    return o


def wrap_label(text, size, z, radius, m, parent, max_width):
    """Text bent around a cylinder of `radius`, centred on the front at height z."""
    import bmesh
    cu = bpy.data.curves.new("label", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = text, size, "CENTER", "CENTER"
    tmp = bpy.data.objects.new("tmp", cu)
    bpy.context.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    width = max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices)
    k = min(1.0, max_width / width)
    bm = bmesh.new()
    bm.from_mesh(me)
    for i in range(-30, 31):  # slice into narrow strips so faces can follow the curve
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(i * width / 60, 0, 0), plane_no=(1, 0, 0))
    r = radius + 0.0003
    for v in bm.verts:
        x, y = v.co.x * k, v.co.y * k
        v.co = (r * math.sin(x / radius), -r * math.cos(x / radius), z + y)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("label", me)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    me.materials.append(m)
    return o


def dressing(style, s, h):
    """Set pieces behind the product: glowing arch/ring for dark styles, soft floating shapes for light ones."""
    if style in ("luxury", "neon", "noir", "sunset"):
        for i, (r, col, e) in enumerate(((h * 1.05, s["accent"], 6.0), (h * 1.45, s["rim"] if style != "neon" else s["fill"], 2.0))):
            bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=h * 0.008, major_segments=160, location=(0, h * (1.1 + i * 0.5), h * 0.6), rotation=(math.pi / 2, 0, 0))
            bpy.context.active_object.data.materials.append(mat(f"Glow{i}", lin(col), emit=lin(col), estr=e))
    else:
        spots = ((-1.15, 0.7, 1.15, 0.17), (1.2, 0.9, 0.45, 0.24), (0.85, 1.3, 1.45, 0.11), (-0.95, 0.4, 0.2, 0.12))
        for i, (x, y, z, r) in enumerate(spots):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=h * r, location=(h * x, h * y, h * z), segments=64, ring_count=32)
            o = bpy.context.active_object
            bpy.ops.object.shade_smooth()
            o.data.materials.append(mat(f"Ball{i}", lin(s["accent"] if i % 2 == 0 else s["body"]), rough=s["rough"] * 0.6))
            for f, dz in ((1, 0.0), (45, h * 0.09), (90, 0.0), (135, h * 0.09), (180, 0.0)):
                o.location.z = h * z + (dz if i % 2 == 0 else -dz)
                o.keyframe_insert("location", frame=f)


def paint_screens(s):
    """Brand gradient on every device screen (Remotion can lay real UI on top using track.json)."""
    m = bpy.data.materials.get("ScreenGlow")
    if not m:
        return
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc, sep = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp_ = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp_.color_ramp.elements
    els[0].color, els[1].color = (*lin(s["fill"]), 1), (*lin(s["accent"]), 1)
    els.new(0.5).color = (*lin(s["key"]), 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp_.inputs["Fac"])
    nt.links.new(ramp_.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.9


def build_product(kind, s, label, model):
    """Returns (root, height in metres). Product stands on z=0 facing -Y."""
    body = mat("Body", lin(s["body"]), metal=s["metal"], rough=0.28, coat=0.6)
    acc = mat("Accent", lin(s["accent"]), metal=0.8 if s["metal"] else 0.0, rough=0.25)
    glow = mat("Label", lin(s["accent"]), rough=0.35, emit=lin(s["accent"]), estr=0.35)
    root = empty("product")
    if kind == "phone":
        p = phone("Phone", loc=(0, 0, 0.082), body=lin(s["accent"]))
        p.parent = root
        return root, 0.156
    if kind == "laptop":
        laptop("Laptop").parent = root
        return root, 0.22
    if kind == "monitor":
        monitor("Monitor").parent = root
        return root, 0.48
    if kind == "can":
        cylinder("can", 0.033, 0.115, 0.0575, body, parent=root)
        for z in (0.0015, 0.1155):
            cylinder("rim", 0.0315, 0.004, z, mat("Alu", (0.8, 0.8, 0.82), metal=1, rough=0.22), 0.0015, root)
        cylinder("band", 0.0334, 0.012, 0.032, acc, 0.0005, root)
        if label:
            wrap_label(label, 0.017, 0.072, 0.033, glow, root, 0.052)
        return root, 0.118
    if kind == "bottle":
        cylinder("bottle", 0.032, 0.13, 0.065, body, 0.016, root)
        cylinder("neck", 0.013, 0.025, 0.14, body, 0.003, root)
        cylinder("cap", 0.017, 0.028, 0.163, acc, 0.004, root)
        if label:
            wrap_label(label, 0.014, 0.07, 0.032, glow, root, 0.048)
        return root, 0.178
    if kind == "box":
        rbox("box", 0.11, 0.055, 0.15, 0.006, body, loc=(0, 0, 0.075), parent=root)
        rbox("stripe", 0.111, 0.056, 0.016, 0.001, acc, loc=(0, 0, 0.035), parent=root)
        if label:
            label_text(label, 0.022, (0, -0.0282, 0.095), acc, root, 0.09)
        return root, 0.15
    # any real model
    if not model:
        sys.exit("--product model needs --model file.glb")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(model))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    lo = Vector(map(min, zip(*pts)))
    hi = Vector(map(max, zip(*pts)))
    k = 0.16 / max(hi - lo)
    holder = empty("holder")
    for o in new:
        if o.parent is None:
            o.parent = holder
    holder.scale = (k, k, k)
    holder.location = (-(lo.x + hi.x) / 2 * k, -(lo.y + hi.y) / 2 * k, -lo.z * k)
    holder.parent = root
    return root, (hi.z - lo.z) * k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--product", default="can", choices=["phone", "laptop", "monitor", "can", "bottle", "box", "model"])
    ap.add_argument("--style", default="luxury", choices=sorted(STYLES))
    ap.add_argument("--move", default="orbit", choices=["orbit", "push", "rise", "reveal"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--frames", type=int, default=90)
    ap.add_argument("--res", default="1920x1080")
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--label", default="")
    ap.add_argument("--model", default="")
    ap.add_argument("--still", type=int, default=0, help="render only this frame (look check)")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    s = STYLES[a.style]
    W, H = map(int, a.res.split("x"))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_render((W, H), a.samples)
    sc = bpy.context.scene
    sc.view_settings.view_transform = "Standard" if a.style in ("pastel", "minimal", "clay") else "AgX"
    sc.view_settings.look = "None"
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (*lin(s["bg"]), 1)

    root, h = build_product(a.product, s, a.label, a.model)
    wood_floor_plane("floor", (20, 20), mat("Floor", lin(s["floor"]), rough=s["rough"], metal=s["metal"] * 0.5), (0, 0, -0.012))
    cylinder("plinth", h * 0.75, 0.012, -0.006, mat("Plinth", lin(s["floor"]), rough=0.25, metal=s["metal"]), 0.002)

    dressing(a.style, s, h)
    paint_screens(s)

    d = h / 0.12  # light distances and power scale with product size
    kp, fp, rp = s["power"]
    for name, pos, power, col, size in (
        ("key", (-0.35, -0.3, 0.38), kp * 0.12, s["key"], 0.25),
        ("fill", (0.45, -0.15, 0.15), fp * 0.12, s["fill"], 0.35),
        ("rim", (0.15, 0.35, 0.3), rp * 0.12, s["rim"], 0.12),
    ):
        p = Vector(pos) * d
        l = area(name, p, (0, 0, 0), size * d, power * d * d, lin(col))
        l.rotation_euler = (Vector((0, 0, h / 2)) - p).to_track_quat("-Z", "Y").to_euler()

    # camera distance so the product fills ~55% of the frame height (more room in landscape for text)
    lens, fill = 70, 0.5 if H > W else 0.56
    sensor_h = 36 if H > W else 36 * H / W
    wide = {"laptop": 1.15, "monitor": 1.1}.get(a.product, 1.0)
    dist = h * wide / fill * lens / sensor_h
    N = a.frames
    mid = h * 0.52

    def at(deg, r, z):
        return (r * math.sin(math.radians(deg)), -r * math.cos(math.radians(deg)), z)

    keys = []
    for i in range(9):
        t = i / 8
        e = t * t * (3 - 2 * t)
        f = 1 + round(t * (N - 1))
        if a.move == "orbit":
            keys.append((f, at(-32 + 52 * e, dist, mid + h * 0.45), (0, 0, mid)))
        elif a.move == "push":
            keys.append((f, at(-10 + 8 * e, dist * (1.55 - 0.6 * e), mid + h * 0.3), (0, 0, mid)))
        elif a.move == "rise":
            keys.append((f, at(18 - 18 * e, dist * 1.05, h * (0.05 + 0.95 * e)), (0, 0, h * (0.35 + 0.17 * e))))
        else:  # reveal: start tight on the top, pull out
            keys.append((f, at(35 - 40 * e, dist * (0.5 + 0.55 * e), h * (1.1 - 0.2 * e)), (0, 0, h * (0.8 - 0.28 * e))))
    sc.camera = cam("cam", keys, lens=lens, fstop=3.5)

    sc.frame_start, sc.frame_end = 1, N
    r = sc.render
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 92
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    screens = [o for o in sc.objects if o.get("is_screen")]
    track = {"fps": 30, "w": W, "h": H, "frames": []}
    for f in range(1, N + 1):
        sc.frame_set(f)
        fr = {}
        for o in screens:
            pts = [w2c(sc, sc.camera, o.matrix_world @ v.co) for v in o.data.vertices]
            if all(p.z > 0 for p in pts):
                fr[o.name.split(".")[0]] = [[round(p.x * W, 2), round((1 - p.y) * H, 2)] for p in pts]
        track["frames"].append(fr)
        if a.still and f != a.still:
            continue
        r.filepath = os.path.join(out, f"{f:04d}.jpg")
        bpy.ops.render.render(write_still=True)
    with open(os.path.join(out, "track.json"), "w") as fh:
        json.dump(track, fh)
    print("HYPERREEL DONE", out)


main()
