"""Zest Pop (fictional sparkling soda): flat pop-colour studio, printed cans, flying citrus, bubbles and ice.
blender -b --factory-startup -P examples/zest-pop.py -- --out <film>/public/plates
Expects <film>/public/ui/{lemon,blood,lime,slice-lemon,slice-blood,slice-lime}.png (examples/ui/zest.html).
"""
import bpy, bmesh, os, math, random
from mathutils import Vector

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(SKILL, "blender", "kit.py"), encoding="utf-8").read())

RIND = {"lemon": "#F5B800", "blood": "#F4701F", "lime": "#2F8F1C"}


def ui(here, name):
    return os.path.join(here, "ui", name + ".png")


def pop_world(inner, outer):
    """camera sees a radial colour backdrop; objects are lit by soft neutral light so colours stay true"""
    sc = bpy.context.scene
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    w = world("#000000")
    nt = w.node_tree
    nt.nodes.clear()
    tc, sub, length, ramp, back, soft, path, mix, out = (nt.nodes.new(t) for t in (
        "ShaderNodeTexCoord", "ShaderNodeVectorMath", "ShaderNodeVectorMath", "ShaderNodeValToRGB",
        "ShaderNodeBackground", "ShaderNodeBackground", "ShaderNodeLightPath", "ShaderNodeMixShader", "ShaderNodeOutputWorld"))
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (0.58, 0.52, 0)
    nt.links.new(tc.outputs["Window"], sub.inputs[0])
    length.operation = "LENGTH"
    nt.links.new(sub.outputs[0], length.inputs[0])
    nt.links.new(length.outputs["Value"], ramp.inputs["Fac"])
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (*lin(inner), 1)
    els[1].position, els[1].color = 0.75, (*lin(outer), 1)
    nt.links.new(ramp.outputs[0], back.inputs[0])
    soft.inputs[0].default_value = (0.36, 0.34, 0.33, 1)
    nt.links.new(path.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(soft.outputs[0], mix.inputs[1])
    nt.links.new(back.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    t = (0, 0, 0.06)
    aim(area("key", (-0.35, -0.4, 0.35), (0, 0, 0), 0.2, 2.2, (1, 0.98, 0.95)), t)
    aim(area("strip", (0.34, -0.22, 0.12), (0, 0, 0), 0.03, 1.1, (1, 1, 1), sx=0.5), t)
    aim(area("rim", (0.15, 0.3, 0.3), (0, 0, 0), 0.15, 3.0, (1, 0.9, 0.75)), t)


def lathe(name, profile, m, parent, seg=128, uv=False):
    """revolve (r, z) pairs around Z. uv=True wraps one image around it, image centre facing -Y."""
    verts, faces, uvs = [], [], []
    zmin, zmax = profile[0][1], profile[-1][1]
    for r, z in profile:
        for i in range(seg + 1):
            a = 2 * math.pi * (i / seg - 0.5)
            verts.append((r * math.sin(a), -r * math.cos(a), z))
            uvs.append((i / seg, (z - zmin) / (zmax - zmin)))
    n = seg + 1
    for k in range(len(profile) - 1):
        for i in range(seg):
            faces.append((k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if uv:
        layer = me.uv_layers.new()
        for poly in me.polygons:
            for li in poly.loop_indices:
                layer.data[li].uv = uvs[me.loops[li].vertex_index]
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    return o


def label_mat(here, flavour):
    name = "label_" + flavour
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = image_mat(name, ui(here, flavour), glow=0.0, rough=0.26)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    b.inputs["Metallic"].default_value = 0.25
    b.inputs["Coat Weight"].default_value = 0.6
    nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.16
    return m


def can(here, flavour, loc=(0, 0, 0), droplets=70, seed=1):
    """330 ml can, centred on its middle so it can tumble"""
    root = empty("can_" + flavour, loc)
    body = empty("body", (0, 0, -0.0575))
    body.parent = root
    alu = hmat("CanAlu", "#D9DCE2", rough=0.24, metal=1.0)
    R = 0.033
    lathe("label", [(R, 0.010), (R, 0.104)], label_mat(here, flavour), body, uv=True)
    lathe("shoulder", [(R, 0.104), (0.0318, 0.1085), (0.0282, 0.114), (0.0272, 0.1155), (0.0286, 0.117), (0.0272, 0.118), (0.0255, 0.1155), (0.024, 0.1135), (0.001, 0.1135)], alu, body)
    lathe("base", [(0.001, 0.006), (0.018, 0.004), (0.026, 0.0), (0.029, 0.001), (0.0315, 0.0055), (R, 0.010)], alu, body)
    torus("tabring", 0.0062, 0.0014, (0, 0.006, 0.1148), alu, parent=body)
    rbox("tab", 0.008, 0.014, 0.0012, 0.0005, alu, loc=(0, -0.003, 0.1148), parent=body)
    if droplets:
        rnd = random.Random(seed)
        water = bpy.data.materials.get("Water") or hmat("Water", "#FFFFFF", rough=0.03)
        water.surface_render_method = "BLENDED"
        b = next(n for n in water.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Alpha"].default_value = 0.42
        proto = None
        for i in range(droplets):
            a, z = rnd.uniform(-math.pi, math.pi), rnd.uniform(0.012, 0.102)
            s = rnd.choice((0.0006, 0.0008, 0.001, 0.001, 0.0014, 0.0019))
            p = (R * math.sin(a), -R * math.cos(a), z)
            if proto is None:
                proto = ball("drop", 1.0, p, water, parent=body, seg=16)
                o = proto
            else:
                o = bpy.data.objects.new("drop", proto.data)
                bpy.context.collection.objects.link(o)
                o.parent, o.location = body, p
            o.scale = (s, s * 0.55, s * rnd.uniform(1.0, 1.7))
            o.rotation_euler = (0, 0, a)
    return root


def citrus(here, flavour, r, loc, rot=(math.pi / 2, 0, 0)):
    """a thick citrus wheel; faces along local Z"""
    root = empty("slice", loc, rot)
    face = image_mat("slice_" + flavour + str(len(bpy.data.materials)), ui(here, "slice-" + flavour), glow=0.0, rough=0.2)
    b = next(n for n in face.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    tex = next(n for n in face.node_tree.nodes if n.type == "TEX_IMAGE")
    face.node_tree.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.3
    t = r * 0.22
    for z, flip in ((t / 2, 1), (-t / 2, -1)):
        n = 72
        verts = [(r * 0.97 * math.cos(2 * math.pi * i / n), r * 0.97 * math.sin(2 * math.pi * i / n), z) for i in range(n)]
        me = bpy.data.meshes.new("face")
        me.from_pydata(verts, [], [tuple(range(n))[::flip]])
        uv = me.uv_layers.new()
        for li, loop in enumerate(me.loops):
            v = me.vertices[loop.vertex_index].co
            uv.data[li].uv = (0.5 + v.x / (2 * r), 0.5 + v.y / (2 * r))
        me.materials.append(face)
        o = bpy.data.objects.new("face", me)
        bpy.context.collection.objects.link(o)
        o.parent = root
    rind = hmat("rind" + flavour, RIND[flavour], rough=0.45, glow=0.15)
    side = cyl("side", r * 0.97, t, (0, 0, 0), rind, parent=root)
    bm = bmesh.new()
    bm.from_mesh(side.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context="FACES_ONLY")
    bm.to_mesh(side.data)
    bm.free()
    torus("lipA", r * 0.965, r * 0.04, (0, 0, t / 2 - r * 0.02), rind, parent=root)
    torus("lipB", r * 0.965, r * 0.04, (0, 0, -t / 2 + r * 0.02), rind, parent=root)
    return root


def bubble_mat():
    m = bpy.data.materials.get("Bubble")
    if m:
        return m
    m = bpy.data.materials.new("Bubble")
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    nt = m.node_tree
    nt.nodes.clear()
    lw, ramp, em, tr, mix, out = (nt.nodes.new(t) for t in ("ShaderNodeLayerWeight", "ShaderNodeValToRGB", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    lw.inputs["Blend"].default_value = 0.35
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.25, (0.03, 0.03, 0.03, 1)
    els[1].position, els[1].color = 0.95, (0.8, 0.8, 0.8, 1)
    em.inputs[0].default_value = (1, 1, 1, 1)
    nt.links.new(ramp.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


def bubbles(N, n=46, seed=2, spread=(0.3, 0.2)):
    rnd = random.Random(seed)
    for i in range(n):
        x, y, z = rnd.uniform(-spread[0], spread[0]), rnd.uniform(-0.1, spread[1]), rnd.uniform(-0.2, 0.17)
        r = rnd.choice((0.002, 0.003, 0.004, 0.006, 0.009))
        if y < 0:
            x = math.copysign(0.07 + abs(x) * 0.6, x)  # keep the front of the product clear
        o = ball(f"bubble{i}", r, (x, y, z), bubble_mat(), seg=24)
        rise = rnd.uniform(0.06, 0.2)
        key(o, 1, location=(x, y, z))
        key(o, (N + 16) // 2, location=(x + rnd.uniform(-.012, .012), y, z + rise / 2))
        key(o, N + 16, location=(x, y, z + rise))


def tumble(o, frames):
    """frames: (frame, location, (rx, ry, rz) in degrees)"""
    for f, loc, r in frames:
        key(o, f, location=loc, rotation_euler=tuple(math.radians(a) for a in r))


def shoot(keys, lens=70, fstop=5.0, shift=(0.0, 0.0)):
    c = cam("cam", keys, lens=lens, fstop=fstop)
    c.data.shift_x, c.data.shift_y = shift
    bpy.context.scene.camera = c


def s_drop(N, vertical, here):
    """can drops in, squashes, citrus bursts out"""
    pop_world("#FF9A3D", "#F4521E")
    c = can(here, "lemon")
    for f, z, rz, s in ((1, 0.11, -170, (1, 1, 1)), (11, -0.008, -30, (1.16, 1.16, 0.8)), (17, 0.022, -8, (0.93, 0.93, 1.1)),
                        (24, 0.0, 6, (1.03, 1.03, 0.97)), (31, 0.0, 10, (1, 1, 1)), (N + 16, 0.004, 28, (1, 1, 1))):
        key(c, f, location=(0, 0, z), rotation_euler=(0, math.radians(-8), math.radians(rz)), scale=s)
    rnd = random.Random(9)
    for i, (x, z, r, fl) in enumerate(((-0.105, 0.05, 0.03, "lemon"), (0.1, 0.045, 0.026, "blood"), (-0.085, -0.055, 0.022, "lime"),
                                       (0.095, -0.048, 0.033, "lemon"), (-0.03, 0.095, 0.017, "blood"), (0.045, 0.092, 0.014, "lime"))):
        s = citrus(here, fl, r, (0, 0.03, 0))
        y = 0.03 if i % 2 else -0.015
        tumble(s, ((10, (0, 0.06, -0.02), (90, 0, 0)), (24, (x, y, z), (65, rnd.randint(-40, 40), rnd.randint(-60, 60))),
                   (N + 16, (x * 1.15, y, z * 1.12), (110, rnd.randint(-60, 60), rnd.randint(-90, 90)))))
        key(s, 9, scale=(0.01, 0.01, 0.01))
        key(s, 22, scale=(1, 1, 1))
    bubbles(N)
    shoot([(1, (0, -0.56, 0.03), (0, 0, 0.004)), (N + 16, (0, -0.48, 0.02), (0, 0, 0.004))], shift=(-0.2, 0.0))


def s_spin(N, vertical, here):
    pop_world("#33C6E8", "#1561D8")
    c = can(here, "lemon", droplets=90)
    for i in range(9):
        t = i / 8
        key(c, 1 + round(t * (N + 15)), rotation_euler=(math.radians(6), math.radians(14 - 4 * t), math.radians(-200 + 215 * (1 - (1 - t) ** 3))), location=(0, 0, 0.004 * math.sin(t * 6.28)))
    ring = empty("orbit", (0, 0, 0))
    for i in range(7):
        a = i / 7 * 2 * math.pi
        s = citrus(here, "lemon", 0.022 if i % 2 else 0.016, (0.105 * math.cos(a), 0.105 * math.sin(a), 0.028 * math.sin(a * 2)), (math.radians(70), math.radians(i * 40), a))
        s.parent = ring
    key(ring, 1, rotation_euler=(math.radians(12), math.radians(-10), 0))
    key(ring, N + 16, rotation_euler=(math.radians(12), math.radians(-10), math.radians(150)))
    bubbles(N, 60, 4)
    shoot([(1, (0, -0.6, 0.06), (0, 0, 0)), (N + 16, (0, -0.52, 0.02), (0, 0, 0))], shift=(-0.2, 0.0))


def s_trio(N, vertical, here):
    """three flavours pop up on the beat of their names"""
    pop_world("#FF86B5", "#E8307A")
    for fl, x, at, tilt, y in (("lemon", -0.086, 3, -9, 0.0), ("blood", 0.0, 21, 0, -0.025), ("lime", 0.086, 44, 9, 0.0)):
        c = can(here, fl, droplets=45, seed=at)
        for f, z, s, rz in ((1, -0.28, 0.9, -190), (at, -0.28, 0.9, -190), (at + 10, 0.014, 1.08, -20), (at + 17, -0.014, 0.97, 4), (at + 23, -0.008, 1.0, 0), (N + 16, 0.0, 1.0, 12)):
            key(c, f, location=(x, y, z), scale=(s, s, s), rotation_euler=(0, math.radians(tilt), math.radians(rz)))
        sl = citrus(here, fl, 0.024, (x * 1.25, 0.03, -0.3))
        tumble(sl, ((at + 2, (x, 0.03, -0.1), (90, 0, 0)), (at + 18, (x * 1.15, 0.03, 0.083), (70, 30, 20)), (N + 16, (x * 1.2, 0.03, 0.095), (100, 80, 40))))
        key(sl, at, scale=(0.01, 0.01, 0.01))
        key(sl, at + 12, scale=(1, 1, 1))
    bubbles(N, 50, 7, (0.34, 0.2))
    shoot([(1, (0, -0.78, 0.028), (0, 0, 0.012)), (N + 16, (0, -0.72, 0.015), (0, 0, 0.012))], fstop=7.0, shift=(0.0, 0.065))


def ice(name, size, loc, rot):
    """glassy cube: clear faces, bright rim"""
    m = bpy.data.materials.get("Ice")
    if not m:
        m = bpy.data.materials.new("Ice")
        m.use_nodes = True
        m.surface_render_method = "BLENDED"
        nt = m.node_tree
        nt.nodes.clear()
        lw, ramp, glass, tr, mix, out = (nt.nodes.new(t) for t in ("ShaderNodeLayerWeight", "ShaderNodeValToRGB", "ShaderNodeBsdfPrincipled", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
        lw.inputs["Blend"].default_value = 0.4
        nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
        els = ramp.color_ramp.elements
        els[0].position, els[0].color = 0.02, (0.28, 0.28, 0.28, 1)
        els[1].position, els[1].color = 0.42, (0.95, 0.95, 0.95, 1)
        glass.inputs["Base Color"].default_value = (0.75, 0.93, 1.0, 1)
        glass.inputs["Roughness"].default_value = 0.06
        glass.inputs["Emission Color"].default_value = (0.65, 0.9, 1.0, 1)
        glass.inputs["Emission Strength"].default_value = 0.28
        nt.links.new(ramp.outputs[0], mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(glass.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
    o = rbox(name, size, size, size, size * 0.2, m, seg=5, loc=loc)
    o.rotation_euler = rot
    return o


def s_ice(N, vertical, here):
    pop_world("#8BE04A", "#1E9E5A")
    c = can(here, "lime", droplets=150, seed=11)
    tumble(c, ((1, (0, 0, -0.016), (8, 38, -50)), (N + 16, (0, 0, 0.008), (4, 24, 14))))
    rnd = random.Random(12)
    for i, (x, y, z) in enumerate(((-0.064, -0.02, -0.044), (0.062, -0.03, -0.048), (0.066, -0.02, 0.012), (-0.05, 0.0, 0.056),
                                   (0.008, -0.055, -0.066), (-0.1, 0.03, 0.004), (0.045, -0.04, -0.062))):
        o = ice(f"ice{i}", rnd.uniform(0.026, 0.034), (x, y, z), (rnd.random() * 3, rnd.random() * 3, rnd.random() * 3))
        r = o.rotation_euler
        key(o, 1, location=(x * 0.6, y, z - 0.02), rotation_euler=tuple(r))
        key(o, N + 16, location=(x * 1.12, y, z + 0.012), rotation_euler=(r[0] + 0.7, r[1] + 0.5, r[2] + 0.6))
    for i, (x, z, r) in enumerate(((-0.11, 0.065, 0.024), (0.11, -0.005, 0.02))):
        s = citrus(here, "lime", r, (x, 0.02, z))
        tumble(s, ((1, (x, 0.02, z), (70, 20, i * 40)), (N + 16, (x * 1.06, 0.02, z + 0.018), (100, 60, i * 40 + 50))))
    bubbles(N, 70, 13)
    shoot([(1, (0, -0.46, 0.01), (0, 0, 0)), (N + 16, (0, -0.6, 0.02), (0, 0, 0))], fstop=28.0, shift=(-0.2, 0.0))


def s_end(N, vertical, here):
    pop_world("#FFE24B", "#FFAE00")
    for fl, x, y, z, tilt, rz, at in (("lime", -0.052, 0.045, -0.004, -16, 22, 8), ("blood", 0.056, 0.04, -0.002, 15, -24, 12), ("lemon", 0.0, -0.02, 0.0, -3, 0, 2)):
        c = can(here, fl, droplets=50, seed=at + 3)
        for f, zz, s, spin in ((1, z - 0.24, 0.9, rz - 160), (at, z - 0.24, 0.9, rz - 160), (at + 14, z + 0.008, 1.05, rz - 8), (at + 22, z, 1.0, rz), (N + 16, z + 0.003, 1.0, rz + 10)):
            key(c, f, location=(x, y, zz), scale=(s, s, s), rotation_euler=(0, math.radians(tilt), math.radians(spin)))
    for i, (x, z, r, fl) in enumerate(((-0.12, 0.062, 0.02, "blood"), (0.118, 0.058, 0.025, "lemon"), (0.12, -0.062, 0.017, "lime"), (-0.105, -0.058, 0.023, "lemon"))):
        s = citrus(here, fl, r, (x, 0.03, z))
        tumble(s, ((1, (x, 0.03, z - 0.012), (70, i * 30, i * 50)), (N + 16, (x, 0.03, z + 0.014), (105, i * 30 + 40, i * 50 + 45))))
    bubbles(N, 36, 17)
    shoot([(1, (0, -0.64, 0.035), (0, 0, 0)), (N + 16, (0, -0.58, 0.025), (0, 0, 0))], fstop=6.0, shift=(-0.21, 0.0))


run_shots({"drop": (62, s_drop), "spin": (92, s_spin), "trio": (80, s_trio), "ice": (64, s_ice), "end": (96, s_end)},
          os.path.join(os.getcwd(), "public"))
