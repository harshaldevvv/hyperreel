"""Driftwell (fictional sleep app): a phone floating in a soft night sky.
blender -b --factory-startup -P examples/driftwell.py -- --out <film>/public/plates [--res 720x1280]
Expects <film>/public/ui/{home,breathe,sounds,story,timer,glow}.png
"""
import bpy, os, math, random
from mathutils import Vector

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(SKILL, "blender", "kit.py"), encoding="utf-8").read())


def ui(here, name):
    return os.path.join(here, "ui", name + ".png")


def sky():
    sc = bpy.context.scene
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    w = world("#000000")
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    tc, sep, rng, ramp = (nt.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeValToRGB"))
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], rng.inputs["Value"])
    rng.inputs["From Min"].default_value, rng.inputs["From Max"].default_value = -0.25, 0.35
    nt.links.new(rng.outputs[0], ramp.inputs["Fac"])
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (*lin("#5B3F86"), 1)
    els[1].position, els[1].color = 1.0, (*lin("#070A22"), 1)
    els.new(0.42).color = (*lin("#252463"), 1)
    nt.links.new(ramp.outputs["Color"], bg.inputs[0])
    area("key", (0.6, -0.5, 0.5), (math.radians(50), math.radians(45), 0), 0.5, 4, lin("#FFE2C4"))
    area("fill", (-0.7, -0.4, -0.1), (math.radians(90), math.radians(-60), 0), 0.8, 3, lin("#8E7CFF"))
    area("rim", (0.1, 0.6, 0.5), (math.radians(-55), 0, 0), 0.3, 6, lin("#C9B6FF"))


def stars(n=260, seed=3):
    rnd = random.Random(seed)
    m = hmat("Star", "#FFF2E0", glow=2.5)
    for i in range(n):
        loc = (rnd.uniform(-3.5, 3.5), rnd.uniform(3.5, 6), rnd.uniform(-0.5, 2.4))
        o = ball(f"star{i}", rnd.choice((0.004, 0.006, 0.006, 0.009, 0.014)), loc, m, seg=8)
        if i % 4 == 0:  # twinkle
            off = rnd.randint(0, 30)
            for f in range(1, 140, 18):
                s = 1.5 if (f // 18) % 2 else 0.5
                key(o, f + off, scale=(s, s, s))


def glow(here, loc, size, color, strength=1.0, alpha=1.0):
    """soft light halo: a camera-facing card using the radial sprite"""
    m = bpy.data.materials.new("halo" + color)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    nt = m.node_tree
    nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(ui(here, "glow"))
    tex.extension = "CLIP"
    em, tr, mix, out, mul = (nt.nodes.new(t) for t in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial", "ShaderNodeMath"))
    em.inputs[0].default_value = (*lin(color), 1)
    em.inputs[1].default_value = strength
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = alpha
    nt.links.new(tex.outputs["Alpha"], mul.inputs[0])
    nt.links.new(mul.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=(math.pi / 2, 0, 0))
    o = bpy.context.active_object
    o.data.materials.append(m)
    return o


def moon(here, loc, r):
    m = bpy.data.materials.new("Moon")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tc, noise, ramp, em, out = (nt.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
    noise.inputs["Scale"].default_value = 3.2
    noise.inputs["Detail"].default_value = 5
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    noise.inputs["Scale"].default_value = 2.4 / r
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.4, (*lin("#E9AE9A"), 1)
    els[1].position, els[1].color = 0.62, (*lin("#FFEBD0"), 1)
    nt.links.new(ramp.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    o = ball("moon", r, loc, m, seg=96)
    glow(here, (loc[0], loc[1] + r * 1.1, loc[2]), r * 7, "#FFC9A8", 0.9, 0.75)
    return o


def cloud_mat(color):
    """painted-looking volume: moonlit tops, deep undersides"""
    m = bpy.data.materials.get("cloud" + color)
    if m:
        return m
    m = bpy.data.materials.new("cloud" + color)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tc, sep, ramp, em, out, fres, mix = (nt.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB", "ShaderNodeEmission", "ShaderNodeOutputMaterial", "ShaderNodeLayerWeight", "ShaderNodeMix"))
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    base = lin(color)
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.15, (base[0] * 0.35, base[1] * 0.35, base[2] * 0.55, 1)
    els[1].position, els[1].color = 1.0, (min(1, base[0] * 2.3 + 0.06), min(1, base[1] * 2.1 + 0.05), min(1, base[2] * 1.7 + 0.08), 1)
    els.new(0.6).color = (*base, 1)
    mix.data_type = "RGBA"
    fres.inputs["Blend"].default_value = 0.22
    nt.links.new(fres.outputs["Facing"], mix.inputs["Factor"])
    nt.links.new(ramp.outputs[0], mix.inputs["A"])
    mix.inputs["B"].default_value = (*lin("#8F7BD8"), 1)
    nt.links.new(mix.outputs["Result"], em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def cloud(name, loc, s, seed, drift=0.06, color="#4B418F", N=120):
    rnd = random.Random(seed)
    bm = bmesh.new()
    for i in range(11):
        t = (i / 10 - 0.5) * 2
        r = s * rnd.uniform(0.25, 0.42) * (1 - 0.55 * abs(t))
        mtx = Matrix.Translation((t * s + rnd.uniform(-.08, .08) * s, rnd.uniform(-.18, .18) * s, r * 0.45 + rnd.uniform(-.05, .05) * s))
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r, matrix=mtx)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    rm = o.modifiers.new("remesh", "REMESH")
    rm.mode, rm.voxel_size, rm.use_smooth_shade = "VOXEL", s * 0.04, True
    sm = o.modifiers.new("smooth", "SMOOTH")
    sm.iterations, sm.factor = 12, 0.7
    me.materials.append(cloud_mat(color))
    key(o, 1, location=loc)
    key(o, N, location=(loc[0] + drift, loc[1], loc[2]))
    return o


def cloud_bed(N, z=-0.2):
    cloud("c1", (-0.32, 0.12, z), 0.22, 1, 0.05, "#4B418F", N)
    cloud("c2", (0.36, 0.2, z - 0.01), 0.26, 2, -0.05, "#5B4A98", N)
    cloud("c3", (0.02, -0.04, z - 0.07), 0.2, 3, 0.03, "#6A549F", N)
    cloud("c4", (-0.8, 1.1, z - 0.05), 0.55, 4, 0.08, "#332E72", N)
    cloud("c5", (0.85, 1.5, z), 0.65, 5, -0.08, "#2E2A6A", N)


def floating_phone(name, here, screen, loc, rz=0.0, ry=0.0):
    p = phone(name, body=lin("#B7A8F0"), loc=loc, rot=(0, math.radians(ry), math.radians(rz)))
    screen_image(p, ui(here, screen))
    return p


def shoot(keys, vertical, lens=60, fstop=4.0, shift=(0.0, 0.0), vshift=(0.0, 0.0), vdist=1.0):
    if vertical:
        keys = [(f, tuple(Vector(t) + (Vector(p) - Vector(t)) * vdist), t) for f, p, t in keys]
    c = cam("cam", keys, lens=lens, fstop=fstop)
    c.data.shift_x, c.data.shift_y = vshift if vertical else shift
    bpy.context.scene.camera = c


def s_moon(N, vertical, here):
    """tilt up from the clouds to a big moon"""
    sky()
    stars()
    moon(here, (0.0 if vertical else 0.52, 2.6, 0.18 if vertical else 0.16), 0.26 if vertical else 0.3)
    cloud_bed(N, -0.28)
    shoot([(1, (0, -1.25, 0.0), (0, 0, -0.14)), (N, (0, -1.12, 0.02), (0, 0, 0.03))], vertical, lens=55, fstop=11, vdist=1.25)


def s_rise(N, vertical, here):
    sky()
    stars(seed=5)
    moon(here, (-0.62 if not vertical else -0.42, 3.0, 0.55 if not vertical else 0.12), 0.17)
    cloud_bed(N, -0.17)
    p = floating_phone("Phone", here, "home", (0, 0, -0.2))
    key(p, 1, location=(0, 0, -0.23), rotation_euler=(math.radians(8), math.radians(-14), math.radians(55)))
    key(p, 46, location=(0, 0, 0.012), rotation_euler=(0, math.radians(3), math.radians(-12)))
    key(p, N, location=(0, 0, 0.022), rotation_euler=(0, math.radians(1), math.radians(-20)))
    glow(here, (0, 0.16, 0.0), 0.55, "#9F86FF", 1.0, 0.55)
    shoot([(1, (0, -0.66, 0.02), (0, 0, -0.005)), (N, (0, -0.57, 0.02), (0, 0, 0.008))], vertical,
          lens=62, shift=(-0.2, 0.0), vshift=(0, 0.14), vdist=1.02)


def s_breathe(N, vertical, here):
    sky()
    stars(seed=8)
    cloud_bed(N, -0.24)
    p = floating_phone("Phone", here, "breathe", (0, 0, 0.01), rz=8)
    key(p, 1, location=(0, 0, 0.004))
    key(p, N, location=(0, 0, 0.02))
    for i, (r, col, e) in enumerate((((0.095), "#E9DEFF", 1.1), (0.125, "#B9A8FF", 0.8), (0.158, "#8E7CFF", 0.65))):
        t = torus(f"ring{i}", r, 0.0011, (0, 0.04 + i * 0.012, 0.012), hmat(f"ring{i}", col, glow=e), rot=(math.pi / 2, 0, 0))
        # breathe in (expand), hold, breathe out
        for f, s in ((1, 0.72), (38 + i * 4, 1.18), (52 + i * 4, 1.18), (N + 16, 0.8)):
            key(t, f, scale=(s, s, s))
    glow(here, (0, 0.1, 0.012), 0.52, "#A58CFF", 1.0, 0.65)
    shoot([(1, (0.07, -0.66, 0.012), (0, 0, 0.012)), (N, (-0.02, -0.55, 0.012), (0, 0, 0.012))], vertical,
          lens=62, shift=(-0.21, 0.0), vshift=(0, 0.11), vdist=1.18)


def s_sounds(N, vertical, here):
    sky()
    stars(seed=11)
    moon(here, (0.95, 3.0, 0.62), 0.15)
    cloud_bed(N, -0.22)
    spread = 0.074 if vertical else 0.094
    for name, scr, x, y, z, rz, ry, at in (("PhoneL", "sounds", -spread, 0.035, -0.008, 22, -7, 4),
                                           ("PhoneM", "story", 0, -0.012, 0.012, -3, 0, 22),
                                           ("PhoneR", "timer", spread, 0.035, -0.008, -26, 7, 40)):
        p = floating_phone(name, here, scr, (x, y, z), rz, ry)
        key(p, 1, location=(x * 0.5, y + 0.05, z - 0.26))
        key(p, at, location=(x * 0.5, y + 0.05, z - 0.26))
        key(p, at + 28, location=(x, y, z))
        key(p, N + 16, location=(x, y, z + 0.012))
    glow(here, (0, 0.2, 0.0), 0.7, "#9F86FF", 1.0, 0.5)
    shoot([(1, (-0.08, -0.82, 0.04), (0, 0, -0.008)), (N, (0.06, -0.75, 0.025), (0, 0, -0.004))], vertical,
          lens=60, fstop=5.6, shift=(-0.215, 0.0), vshift=(0, 0.11), vdist=1.2)


def s_night(N, vertical, here):
    """end card backdrop: crescent of cloud at the bottom, open sky above"""
    sky()
    stars(320, seed=21)
    cloud_bed(N, -0.36 if vertical else -0.31)
    glow(here, (0, 1.2, 0.05), 1.7, "#7F68E8", 1.0, 0.45)
    shoot([(1, (0, -1.2, 0.02), (0, 0, 0.0)), (N, (0, -1.08, 0.02), (0, 0, 0.0))], vertical, lens=55, fstop=11, vdist=1.2)


from mathutils import Matrix

run_shots({"moon": (80, s_moon), "rise": (110, s_rise), "breathe": (100, s_breathe), "sounds": (130, s_sounds), "night": (100, s_night)},
          os.path.join(os.getcwd(), "public"))
