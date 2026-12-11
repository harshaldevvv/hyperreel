import bpy, bmesh, math, os
from mathutils import Vector

def mat(name, color=(0.5,0.5,0.5), metal=0.0, rough=0.4, emit=None, estr=0.0, coat=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if coat: b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    return m

def rbox(name, w, d, h, r, mat_, seg=6, loc=(0,0,0), parent=None):
    """rounded box: w=x, d=y, h=z, bevel r on all edges"""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.name = name
    o.scale = (w, d, h); bpy.ops.object.transform_apply(scale=True)
    mod = o.modifiers.new("bev", "BEVEL"); mod.width = r; mod.segments = seg; mod.limit_method = 'NONE'
    o.data.materials.append(mat_)
    bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o

def screen(name, w, h, loc, parent, rot=(0,0,0)):
    """screen quad facing -Y in parent space; vertices ordered TL,TR,BR,BL for tracking"""
    me = bpy.data.meshes.new(name)
    vs = [(-w/2,0,h/2),(w/2,0,h/2),(w/2,0,-h/2),(-w/2,0,-h/2)]
    me.from_pydata(vs, [], [(3,2,1,0)])
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.parent = parent; o.location = loc; o.rotation_euler = rot
    o.data.materials.append(mat("ScreenGlow", (0.02,0.03,0.06), rough=0.15, emit=(0.55,0.62,0.95), estr=1.2))
    o["is_screen"] = 1
    return o

def empty(name, loc=(0,0,0), rot=(0,0,0)):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.empty_display_size = 0.05
    return o

ALU = lambda: mat("Alu", (0.78,0.79,0.81), metal=1, rough=0.28)
SPACE = lambda: mat("SpaceGray", (0.16,0.17,0.19), metal=1, rough=0.32)
BLACKGLASS = lambda: mat("BlackGlass", (0.005,0.005,0.007), rough=0.05, coat=1)

def phone(name, body=(0.12,0.13,0.15), loc=(0,0,0), rot=(0,0,0), w=0.0715, h=0.147, t=0.0082):
    """phone standing upright facing -Y (screen toward -Y). Rotate to lay flat."""
    root = empty(name, loc, rot)
    rbox(name+"_body", w, t, h, 0.0095, mat(name+"_frame", body, metal=1, rough=0.25), seg=8, parent=root)
    rbox(name+"_glass", w-0.0012, t*0.25, h-0.0012, 0.009, BLACKGLASS(), seg=8, loc=(0,-t/2,0), parent=root)
    screen("SCR_"+name, w-0.006, h-0.006, (0,-t/2-t*0.13-0.0002,0), root)
    # camera bump on back
    rbox(name+"_cam", 0.026, 0.0025, 0.026, 0.006, mat(name+"_frame", body), loc=(-w/2+0.019,t/2+0.001,h/2-0.019), parent=root)
    return root

def monitor(name, sw=0.597, sh=0.336, loc=(0,0,0), rot=(0,0,0), body=None, stand=True):
    body = body or SPACE()
    root = empty(name, loc, rot)
    bez = 0.008
    zc = 0.13 + sh/2 + bez
    rbox(name+"_panel", sw+2*bez, 0.012, sh+2*bez+0.02, 0.004, body, loc=(0,0,zc-0.01), parent=root)
    rbox(name+"_front", sw+2*bez-0.001, 0.002, sh+2*bez-0.001, 0.003, BLACKGLASS(), loc=(0,-0.006,zc), parent=root)
    screen("SCR_"+name, sw, sh, (0,-0.0072,zc), root)
    if stand:
        rbox(name+"_neck", 0.06, 0.02, 0.15, 0.006, body, loc=(0,0.03,0.09), parent=root)
        rbox(name+"_foot", 0.22, 0.17, 0.008, 0.004, body, loc=(0,0.02,0.004), parent=root)
    return root

def laptop(name, w=0.304, d=0.215, open_deg=105, loc=(0,0,0), rot=(0,0,0), body=None):
    body = body or SPACE()
    root = empty(name, loc, rot)
    rbox(name+"_base", w, d, 0.011, 0.005, body, loc=(0,0,0.0055), parent=root)
    rbox(name+"_kb", w*0.86, d*0.42, 0.0006, 0.002, mat("KeysDark",(0.02,0.02,0.022),rough=0.6), loc=(0,0.02,0.0112), parent=root)
    rbox(name+"_pad", w*0.4, d*0.3, 0.0004, 0.004, mat("Trackpad",(0.2,0.21,0.23),metal=0.6,rough=0.3), loc=(0,-d*0.3,0.0112), parent=root)
    hinge = empty(name+"_hinge", (0,d/2,0.011)); hinge.parent = root
    hinge.rotation_euler = (math.radians(-(open_deg-90)),0,0)
    rbox(name+"_lid", w, 0.006, d, 0.005, body, loc=(0,0.003,d/2), parent=hinge)
    rbox(name+"_lidglass", w-0.002, 0.001, d-0.002, 0.005, BLACKGLASS(), loc=(0,-0.0005,d/2), parent=hinge)
    screen("SCR_"+name, w-0.016, d-0.03, (0,-0.0012,d/2+0.003), hinge)
    return root

def keyboard(name, loc=(0,0,0), rot=(0,0,0), body=None):
    body = body or SPACE()
    root = empty(name, loc, rot)
    rbox(name+"_b", 0.42, 0.13, 0.012, 0.004, body, loc=(0,0,0.006), parent=root)
    km = mat("KeyCap",(0.03,0.03,0.035),rough=0.55)
    for r in range(5):
        for c in range(14):
            rbox(f"{name}_k{r}_{c}", 0.0255, 0.0255, 0.006, 0.003, km, seg=2, loc=(-0.188+c*0.029, 0.052-r*0.029, 0.014), parent=root)
    return root

def tower(name, loc=(0,0,0), rot=(0,0,0)):
    root = empty(name, loc, rot)
    rbox(name+"_case", 0.2, 0.42, 0.44, 0.006, mat("TowerBlack",(0.02,0.02,0.024),metal=0.5,rough=0.35), loc=(0,0,0.22), parent=root)
    rbox(name+"_glass", 0.002, 0.38, 0.40, 0.003, mat("TowerGlass",(0.05,0.05,0.07),rough=0.05,coat=1), loc=(-0.101,0,0.22), parent=root)
    rbox(name+"_led", 0.003, 0.36, 0.006, 0.002, mat("LedBlue",(0.1,0.2,1),emit=(0.25,0.4,1),estr=12), loc=(-0.1,0,0.42), parent=root)
    return root

def area(name, loc, rot, size, power, color=(1,1,1), sx=None):
    l = bpy.data.lights.new(name, "AREA"); l.energy = power; l.color = color
    l.shape = 'RECTANGLE'; l.size = size; l.size_y = sx or size
    o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    return o

def point(name, loc, power, color=(1,1,1), r=0.05):
    l = bpy.data.lights.new(name, "POINT"); l.energy = power; l.color = color; l.shadow_soft_size = r
    o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o); o.location = loc
    return o

def cam(name, keys, lens=50, fstop=2.8, focus=None):
    """keys: list of (frame, loc, target)"""
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_width = 36
    o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o)
    tgt = empty(name+"_tgt")
    con = o.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
    for f, loc, t in keys:
        o.location = loc; o.keyframe_insert("location", frame=f)
        tgt.location = t; tgt.keyframe_insert("location", frame=f)
    for ob in (o, tgt):
        for fc in ob.animation_data.action.fcurves if hasattr(ob.animation_data.action,'fcurves') else []:
            for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.easing='AUTO'
    c.dof.use_dof = True; c.dof.aperture_fstop = fstop
    c.dof.focus_object = bpy.data.objects.get(focus) if focus else tgt
    return o

def wood_floor_plane(name, size, mat_, loc=(0,0,0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat_)
    return o

def setup_render(res=(1920,1080), samples=48):
    s = bpy.context.scene
    s.render.engine = 'BLENDER_EEVEE_NEXT'
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    s.eevee.taa_render_samples = samples
    s.eevee.use_raytracing = True
    s.eevee.use_shadows = True
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [i.identifier for i in s.view_settings.bl_rna.properties['look'].enum_items_static] else 'None'
    s.render.fps = 30

# ---------------------------------------------------------------- helpers for custom shot scripts (see examples/*.py)

def lin(hexcol):
    """#RRGGBB -> linear RGB"""
    c = [int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def hmat(name, hexcol, rough=0.5, metal=0.0, glow=0.0, coat=0.0):
    """material from a hex colour; glow > 0 makes it emit its own colour"""
    c = lin(hexcol)
    return mat(name, c, metal=metal, rough=rough, emit=c if glow else None, estr=glow, coat=coat)

def cyl(name, r, h, loc, m, bevel=0.0, rot=(0, 0, 0), parent=None, verts=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    if bevel:
        mod = o.modifiers.new("bev", "BEVEL"); mod.width = bevel; mod.segments = 4; mod.limit_method = 'ANGLE'
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth_by_angle()
    if parent: o.parent = parent
    return o

def ball(name, r, loc, m, parent=None, scale=(1, 1, 1), seg=48):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.scale = scale; o.parent = parent
    return o

def torus(name, R, r, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=160, minor_segments=32, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o

def image_mat(name, path, glow=1.0, rough=0.4, alpha=False, coords="UV"):
    """Image as a material. glow=1: shows exactly the picture (screens, printed signs); glow=0: lit like paint.
    coords="Screen" maps a kit.screen() quad."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(os.path.abspath(path)); tex.extension = "CLIP"
    if coords == "Screen":
        tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); com = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs["X"], com.inputs["X"]); nt.links.new(sep.outputs["Z"], com.inputs["Y"])
        nt.links.new(com.outputs[0], tex.inputs["Vector"])
    b.inputs["Roughness"].default_value = rough
    if glow:
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        b.inputs["Specular IOR Level"].default_value = 0.0
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = glow
    else:
        nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    if alpha:
        nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    return m

def screen_image(device, path, glow=1.0):
    """Put a screenshot on every screen under a phone()/laptop()/monitor() root."""
    m = image_mat("ui_" + os.path.basename(path), path, glow=glow, coords="Screen")
    for o in [device, *device.children_recursive]:
        if o.get("is_screen"):
            o.data.materials[0] = m
            o["is_screen"] = 0  # painted in Blender, so Remotion must not draw over it

def world(hexcol, strength=1.0):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (*lin(hexcol), 1); bg.inputs[1].default_value = strength
    return w

def aim(light_or_obj, target):
    light_or_obj.rotation_euler = (Vector(target) - Vector(light_or_obj.location)).to_track_quat("-Z", "Y").to_euler()
    return light_or_obj

def key(o, frame, **values):
    """key(obj, 10, location=(0,0,1), scale=(1,1,1))"""
    for attr, v in values.items():
        setattr(o, attr, v); o.keyframe_insert(attr, frame=frame)

def run_shots(shots, here):
    """Entry point of a shot script: shots = {name: (frames, build(frames, vertical, here))}.
    blender -b --factory-startup -P my_shots.py -- --out film/public/plates [--shot a,b] [--res 1280x720] [--still 1,45]
    Each build() creates the whole scene including bpy.context.scene.camera."""
    import argparse, json, sys
    from bpy_extras.object_utils import world_to_camera_view
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--shot", default="")
    ap.add_argument("--res", default="1280x720")
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--still", default="", help="comma list of frames to render instead of the whole shot")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    W, H = map(int, a.res.split("x"))
    stills = [int(x) for x in a.still.split(",") if x]
    for name, (frames, build) in shots.items():
        if a.shot and name not in a.shot.split(","):
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        setup_render((W, H), a.samples)
        sc = bpy.context.scene
        sc.frame_start, sc.frame_end = 1, frames
        build(frames, H > W, here)
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 93
        out = os.path.join(os.path.abspath(a.out), name)
        os.makedirs(out, exist_ok=True)
        track = {"fps": 30, "w": W, "h": H, "frames": []}
        for f in range(1, frames + 1):
            sc.frame_set(f)
            fr = {}
            for o in sc.objects:
                if o.get("is_screen"):
                    pts = [world_to_camera_view(sc, sc.camera, o.matrix_world @ v.co) for v in o.data.vertices]
                    if all(p.z > 0 for p in pts):
                        fr[o.name.split(".")[0]] = [[round(p.x * W, 2), round((1 - p.y) * H, 2)] for p in pts]
            track["frames"].append(fr)
            if stills and f not in stills:
                continue
            sc.render.filepath = os.path.join(out, f"{f:04d}.jpg")
            bpy.ops.render.render(write_still=True)
        with open(os.path.join(out, "track.json"), "w") as fh:
            json.dump(track, fh)
        print("HYPERREEL SHOT DONE", out, flush=True)
