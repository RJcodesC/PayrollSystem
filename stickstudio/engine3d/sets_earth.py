"""What If the Earth Stopped Spinning - sets.

Built for a premium look on CPU Cycles: physically based sky (multiple-scattering Sky Texture) with a matched
sun lamp, procedural materials with bump everywhere, window facades driven by world position (so every
building has correctly sized floors and windows), atmosphere rim + cloud shell on the planet.

Axes: z up, EAST = +x (the Earth spins west -> east, so when it stops everything flies toward +x).

Sets
  space      planet Earth (object "earth" = ground + clouds, spun with the move spec), atmosphere, stars
  city       sunrise city: our rooftop (roof at z=30, x,y in [-8, 8]) with props that can fly
             (chair1, chair2, table, tank, ac1), skyline all around, a street at y=120 (cars car1..car3,
             trees tree1..tree4, bins bin1, bin2), flying debris for the flash-forward (deb1..deb4)
  coast      beach town looking west at the sea; the giant wave is object "wave" (moves +x)
  pole       the South Pole: snow plateau, ceremonial pole, flags, a research station
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import mat, box, cyl, sphere, light, R  # noqa: E402


# ================================================================== materials
def _nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]


def pbr(name, c1, c2=None, scale=4.0, rough=0.7, bump=0.15, detail=8.0, metal=0.0, coord="Object"):
    """Principled material with a noise colour variation and matching bump (no flat CG look)."""
    m, nt, b = _nodes(name)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    nt.links.new(tc.outputs[coord], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].color = (*(c2 or c1), 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    if bump:
        bn = nt.nodes.new("ShaderNodeBump")
        bn.inputs["Strength"].default_value = bump
        nt.links.new(nz.outputs["Fac"], bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    return m


def facade(name, wall, glass=(0.08, 0.13, 0.2), floor_h=3.4, bay=2.6, lit=0.0, frame=0.26):
    """Office/apartment facade from world position: (x + y, z) -> brick texture = window grid.
    Glass is glossy (reflects the sky), the frame is rough concrete; some windows can glow (lit)."""
    m, nt, b = _nodes(name)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(sep.outputs["X"], add.inputs[0])
    nt.links.new(sep.outputs["Y"], add.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add.outputs[0], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = bay
    br.inputs["Row Height"].default_value = floor_h
    br.inputs["Mortar Size"].default_value = frame
    br.inputs["Mortar Smooth"].default_value = 0.05
    br.inputs["Color1"].default_value = (*glass, 1)
    br.inputs["Color2"].default_value = (glass[0] * 1.4, glass[1] * 1.3, glass[2] * 1.2, 1)
    br.inputs["Mortar"].default_value = (*wall, 1)
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    # glass: smooth + a little metallic; frame: rough
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.08
    rr.inputs["To Max"].default_value = 0.85
    nt.links.new(br.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    mm = nt.nodes.new("ShaderNodeMapRange")
    mm.inputs["To Min"].default_value = 0.55
    mm.inputs["To Max"].default_value = 0.0
    nt.links.new(br.outputs["Fac"], mm.inputs["Value"])
    nt.links.new(mm.outputs["Result"], b.inputs["Metallic"])
    if lit:  # a random scatter of warm lit windows
        wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
        wn.noise_dimensions = "3D"
        flo = nt.nodes.new("ShaderNodeVectorMath")
        flo.operation = "SNAP"
        flo.inputs[1].default_value = (bay, floor_h, 1.0)
        nt.links.new(comb.outputs["Vector"], flo.inputs[0])
        nt.links.new(flo.outputs[0], wn.inputs["Vector"])
        gt = nt.nodes.new("ShaderNodeMath")
        gt.operation = "GREATER_THAN"
        gt.inputs[1].default_value = 1 - lit
        nt.links.new(wn.outputs["Value"], gt.inputs[0])
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        nt.links.new(br.outputs["Fac"], inv.inputs[1])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        nt.links.new(gt.outputs[0], mul.inputs[0])
        nt.links.new(inv.outputs[0], mul.inputs[1])
        mul2 = nt.nodes.new("ShaderNodeMath")
        mul2.operation = "MULTIPLY"
        mul2.inputs[1].default_value = 0.9
        nt.links.new(mul.outputs[0], mul2.inputs[0])
        b.inputs["Emission Color"].default_value = (1.0, 0.72, 0.4, 1)
        nt.links.new(mul2.outputs[0], b.inputs["Emission Strength"])
    return m


def stripes(name, c1, c2, scale=6.0, axis="Z"):
    m, nt, b = _nodes(name)
    b.inputs["Roughness"].default_value = 0.3
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    sm = nt.nodes.new("ShaderNodeMath")
    sm.operation = "SINE"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = scale
    nt.links.new(sep.outputs[axis], mul.inputs[0])
    nt.links.new(mul.outputs[0], sm.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].position = 0.5
    ramp.color_ramp.elements[1].color = (*c2, 1)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1
    nt.links.new(sm.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def ground(o):
    o["ground"] = True
    return o


def plane(loc, size, m, name=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    if name:
        o.name = name
    return o


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    for o in objs:  # bake modifiers so the joined object keeps bevels
        bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=md.name)
            except RuntimeError:
                pass
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    return o


def pivot_to(o, p):
    """Move an object's origin to world point p (so it spins around it when flown)."""
    sc = bpy.context.scene
    cur = sc.cursor.location.copy()
    sc.cursor.location = p
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    sc.cursor.location = cur
    return o


# ================================================================== sky + light rigs
def sky(sun_elev, sun_az, strength=0.35, air=1.0, dust=1.0, sun_lamp=4.0, warm=(1.0, 0.78, 0.55), ozone=1.0):
    """Physical sky + a sun lamp pointing the same way. sun_az: 0 = sun in the east (+x), 90 = north (+y)."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    sk = nt.nodes.new("ShaderNodeTexSky")
    sk.sky_type = "MULTIPLE_SCATTERING"
    sk.sun_elevation = R(sun_elev)
    sk.sun_rotation = R(90 - sun_az)  # Blender: rotation 0 -> sun toward +y
    sk.air_density = air
    sk.aerosol_density = dust
    sk.ozone_density = ozone
    sk.sun_disc = True
    sk.sun_size = R(1.2)
    nt.links.new(sk.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    sc.world = w
    # sun lamp: direction from the sun toward the scene
    d = Vector((math.cos(R(sun_elev)) * math.cos(R(sun_az)), math.cos(R(sun_elev)) * math.sin(R(sun_az)),
                math.sin(R(sun_elev))))
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 50))
    L = bpy.context.object
    L.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    L.data.energy = sun_lamp
    L.data.color = warm
    L.data.angle = R(1.5)
    return sk


def starfield(strength=1.0):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("space")
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 260
    nt.links.new(tc.outputs["Generated"], vo.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
    ramp.color_ramp.elements[1].position = 0.035
    ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
    nt.links.new(vo.outputs["Distance"], ramp.inputs["Fac"])
    # vary brightness per star
    mul = nt.nodes.new("ShaderNodeMixRGB")
    mul.blend_type = "MULTIPLY"
    mul.inputs["Fac"].default_value = 1.0
    nt.links.new(ramp.outputs["Color"], mul.inputs[1])
    nt.links.new(vo.outputs["Color"], mul.inputs[2])
    # faint blue nebula glow
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.6
    nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])
    nr = nt.nodes.new("ShaderNodeValToRGB")
    nr.color_ramp.elements[0].position = 0.5
    nr.color_ramp.elements[0].color = (0, 0, 0, 1)
    nr.color_ramp.elements[1].color = (0.02, 0.03, 0.08, 1)
    nt.links.new(nz.outputs["Fac"], nr.inputs["Fac"])
    add = nt.nodes.new("ShaderNodeMixRGB")
    add.blend_type = "ADD"
    add.inputs["Fac"].default_value = 1.0
    nt.links.new(mul.outputs["Color"], add.inputs[1])
    nt.links.new(nr.outputs["Color"], add.inputs[2])
    nt.links.new(add.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    sc.world = w


# ================================================================== SPACE
def earth_mats():
    # ground: oceans / land (green-brown-desert) / ice caps, with relief bump
    m, nt, b = _nodes("earth_ground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.32
    nz.inputs["Detail"].default_value = 12
    nz.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    land = nt.nodes.new("ShaderNodeMapRange")  # sharp coastline
    land.inputs["From Min"].default_value = 0.5
    land.inputs["From Max"].default_value = 0.515
    nt.links.new(nz.outputs["Fac"], land.inputs["Value"])
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 1.4
    nz2.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    lc = nt.nodes.new("ShaderNodeValToRGB")
    lc.color_ramp.elements[0].color = (0.05, 0.16, 0.04, 1)
    lc.color_ramp.elements[1].position = 0.75
    lc.color_ramp.elements[1].color = (0.42, 0.3, 0.14, 1)
    e = lc.color_ramp.elements.new(0.45)
    e.color = (0.15, 0.22, 0.07, 1)
    nt.links.new(nz2.outputs["Fac"], lc.inputs["Fac"])
    oc = nt.nodes.new("ShaderNodeValToRGB")  # ocean: deeper away from coasts
    oc.color_ramp.elements[0].color = (0.004, 0.02, 0.09, 1)
    oc.color_ramp.elements[1].position = 0.5
    oc.color_ramp.elements[1].color = (0.01, 0.08, 0.2, 1)
    nt.links.new(nz.outputs["Fac"], oc.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(land.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(oc.outputs["Color"], mix.inputs[6])
    nt.links.new(lc.outputs["Color"], mix.inputs[7])
    # ice caps by |z|
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    nt.links.new(sep.outputs["Z"], ab.inputs[0])
    ice = nt.nodes.new("ShaderNodeMapRange")
    ice.inputs["From Min"].default_value = 5.2
    ice.inputs["From Max"].default_value = 5.35
    nt.links.new(ab.outputs[0], ice.inputs["Value"])
    mix2 = nt.nodes.new("ShaderNodeMix")
    mix2.data_type = "RGBA"
    nt.links.new(ice.outputs["Result"], mix2.inputs["Factor"])
    nt.links.new(mix.outputs[2], mix2.inputs[6])
    mix2.inputs[7].default_value = (0.85, 0.9, 0.95, 1)
    nt.links.new(mix2.outputs[2], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange")  # water is glossy (sun glint), land rough
    rr.inputs["To Min"].default_value = 0.22
    rr.inputs["To Max"].default_value = 0.9
    nt.links.new(land.outputs["Result"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    bn = nt.nodes.new("ShaderNodeBump")
    bn.inputs["Strength"].default_value = 0.25
    nt.links.new(nz2.outputs["Fac"], bn.inputs["Height"])
    nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    # clouds: white with alpha from noise
    c, cnt, cb = _nodes("earth_clouds")
    cb.inputs["Base Color"].default_value = (1, 1, 1, 1)
    cb.inputs["Roughness"].default_value = 1.0
    ctc = cnt.nodes.new("ShaderNodeTexCoord")
    cn = cnt.nodes.new("ShaderNodeTexNoise")
    cn.inputs["Scale"].default_value = 0.9
    cn.inputs["Detail"].default_value = 14
    cn.inputs["Roughness"].default_value = 0.66
    cnt.links.new(ctc.outputs["Object"], cn.inputs["Vector"])
    cr = cnt.nodes.new("ShaderNodeMapRange")
    cr.inputs["From Min"].default_value = 0.52
    cr.inputs["From Max"].default_value = 0.68
    cnt.links.new(cn.outputs["Fac"], cr.inputs["Value"])
    cnt.links.new(cr.outputs["Result"], cb.inputs["Alpha"])
    # atmosphere: blue rim glow, transparent in the middle
    a = bpy.data.materials.new("atmo")
    a.use_nodes = True
    ant = a.node_tree
    for n in list(ant.nodes):
        ant.nodes.remove(n)
    lw = ant.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    pw = ant.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 2.6
    ant.links.new(lw.outputs["Facing"], pw.inputs[0])
    em = ant.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.25, 0.55, 1.0, 1)
    em.inputs["Strength"].default_value = 2.2
    tr = ant.nodes.new("ShaderNodeBsdfTransparent")
    mx = ant.nodes.new("ShaderNodeMixShader")
    ant.links.new(pw.outputs[0], mx.inputs["Fac"])
    ant.links.new(tr.outputs[0], mx.inputs[1])
    ant.links.new(em.outputs[0], mx.inputs[2])
    out = ant.nodes.new("ShaderNodeOutputMaterial")
    ant.links.new(mx.outputs[0], out.inputs["Surface"])
    return m, c, a


def build_space(sc):
    starfield(1.0)
    gm, cm, am = earth_mats()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=6.0, segments=160, ring_count=80)
    e = bpy.context.object
    e.data.materials.append(gm)
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=6.07, segments=160, ring_count=80)
    cl = bpy.context.object
    cl.data.materials.append(cm)
    bpy.ops.object.shade_smooth()
    earth = join([e, cl], "earth")
    bpy.ops.mesh.primitive_uv_sphere_add(radius=6.32, segments=128, ring_count=64)
    at = bpy.context.object
    at.data.materials.append(am)
    bpy.ops.object.shade_smooth()
    at.visible_shadow = False
    # moon, small and far
    moon = pbr("moon", (0.35, 0.34, 0.33), (0.62, 0.6, 0.58), scale=3, bump=0.5)
    sphere((-40, 70, 14), 1.6, moon)
    return earth


# ================================================================== CITY
def tree(loc, h=6.0, seed=0, name=None):
    rnd = random.Random(seed)
    bark = pbr(f"bark{seed}", (0.18, 0.12, 0.07), (0.3, 0.2, 0.12), 6)
    leaf = pbr(f"leaf{seed}", (0.08, 0.2, 0.05), (0.22, 0.38, 0.1), 3, bump=0.4)
    x, y, z = loc
    parts = [cyl((x, y, z + h * 0.3), 0.18, h * 0.6, bark, verts=10)]
    for i in range(6):
        a = rnd.uniform(0, 6.28)
        r = rnd.uniform(0.3, 1.0)
        parts.append(sphere((x + math.cos(a) * r, y + math.sin(a) * r, z + h * rnd.uniform(0.6, 0.85)),
                            rnd.uniform(1.0, 1.6), leaf, scale=(1, 1, 0.85)))
    o = join(parts, name or f"tree{seed}")
    return pivot_to(o, (x, y, z))


def car(loc, color, name, rot=0.0):
    paint = bpy.data.materials.new(f"paint_{name}")
    paint.use_nodes = True
    b = paint.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.28
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.05
    glass = mat("carglass", (0.02, 0.03, 0.04), 0.05, metal=0.3)
    tyre = mat("tyre", (0.02, 0.02, 0.02), 0.8)
    rim = mat("rim", (0.7, 0.7, 0.72), 0.25, metal=1.0)
    lamp = mat("headlamp", (1, 1, 1), 0.1, emit=((1, 0.95, 0.85), 3.0))
    tail = mat("taillamp", (0.6, 0.02, 0.02), 0.2, emit=((1, 0.05, 0.02), 1.5))
    x, y, z = loc
    parts = [box((x, y, z + 0.62), (4.3, 1.8, 0.72), paint, bevel=0.14),
             box((x - 0.25, y, z + 1.22), (2.3, 1.6, 0.62), glass, bevel=0.16)]
    for dx in (-1.35, 1.35):
        for dy in (-0.86, 0.86):
            parts.append(cyl((x + dx, y + dy, z + 0.38), 0.38, 0.26, tyre, rot=(R(90), 0, 0), verts=20))
            parts.append(cyl((x + dx, y + dy * 1.03, z + 0.38), 0.24, 0.24, rim, rot=(R(90), 0, 0), verts=12))
    for dy in (-0.6, 0.6):
        parts.append(box((x + 2.14, y + dy, z + 0.72), (0.06, 0.34, 0.16), lamp, bevel=0.02))
        parts.append(box((x - 2.14, y + dy, z + 0.75), (0.06, 0.32, 0.14), tail, bevel=0.02))
    o = join(parts, name)
    pivot_to(o, (x, y, z + 0.6))
    o.rotation_euler = (0, 0, rot)
    return o


def lamp_post(x, y):
    steel = mat("lampsteel", (0.12, 0.13, 0.14), 0.4, metal=0.8)
    cyl((x, y, 3.0), 0.08, 6.0, steel, verts=10)
    box((x + 0.6, y, 6.0), (1.3, 0.14, 0.1), steel, bevel=0.03)


def building(x, y, w, d, h, m, roof):
    o = box((x, y, h / 2), (w, d, h), m, bevel=0.0)
    box((x, y, h + 0.25), (w + 0.3, d + 0.3, 0.5), roof, bevel=0.05)
    return o


def build_city(sc, light_preset="sunrise"):
    rnd = random.Random(7)
    asphalt = pbr("asphalt", (0.05, 0.05, 0.055), (0.1, 0.1, 0.1), 30, rough=0.85, bump=0.3)
    pave = pbr("pavement", (0.42, 0.4, 0.37), (0.55, 0.52, 0.48), 12, rough=0.9, bump=0.2)
    roofm = pbr("rooftar", (0.22, 0.21, 0.2), (0.32, 0.3, 0.28), 8, rough=0.95, bump=0.3)
    concrete = pbr("concrete", (0.55, 0.53, 0.5), (0.68, 0.66, 0.62), 5, rough=0.9, bump=0.2)
    facades = [facade("fac_a", (0.62, 0.6, 0.56), lit=0.03), facade("fac_b", (0.72, 0.5, 0.38), (0.06, 0.1, 0.14),
                                                                      lit=0.03, floor_h=3.1, bay=1.9),
               facade("fac_c", (0.2, 0.22, 0.25), (0.1, 0.16, 0.24), lit=0.02, frame=0.12, bay=1.6),
               facade("fac_d", (0.85, 0.82, 0.74), (0.07, 0.12, 0.17), lit=0.03, floor_h=3.0, bay=3.2)]
    ground(plane((0, 60, 0), (900, 900), pave, "groundplane"))
    # ---- our building (roof at z=30)
    building(0, 0, 16, 16, 29.5, facades[3], roofm)
    ground(plane((0, 0, 30.01), (15.6, 15.6), roofm, "roof"))
    for sx, sy, ln, ax in ((0, 7.9, 16, "x"), (0, -7.9, 16, "x"), (7.9, 0, 16, "y"), (-7.9, 0, 16, "y")):
        box((sx, sy, 30.5), (ln, 0.3, 1.0) if ax == "x" else (0.3, ln, 1.0), concrete, bevel=0.03)
    deck = mat("deck", (0.4, 0.25, 0.13), 0.6, brick=((0.42, 0.26, 0.13), (0.5, 0.32, 0.17), (0.12, 0.07, 0.04), 14))
    ground(plane((1.5, 1.5, 30.03), (7.5, 7.5), deck, "deck"))
    # rooftop props that will fly (origins at their centres)
    wood = pbr("teak", (0.35, 0.2, 0.1), (0.5, 0.3, 0.15), 14, rough=0.6)
    metal = mat("galv", (0.6, 0.62, 0.64), 0.35, metal=0.9)
    white = pbr("whitepaint", (0.85, 0.85, 0.83), (0.92, 0.92, 0.9), 6, rough=0.5)
    t = join([box((2.2, 1.6, 30.75), (1.2, 1.2, 0.06), wood), cyl((2.2, 1.6, 30.38), 0.05, 0.72, metal)], "table")
    pivot_to(t, (2.2, 1.6, 30.5))
    for i, (cx, cy) in enumerate(((1.0, 1.4), (3.4, 1.9))):
        c = join([box((cx, cy, 30.45), (0.5, 0.5, 0.05), wood), box((cx - 0.23, cy, 30.75), (0.05, 0.5, 0.6), wood),
                  cyl((cx, cy, 30.22), 0.03, 0.44, metal)], f"chair{i + 1}")
        pivot_to(c, (cx, cy, 30.45))
    tank = join([cyl((-4.5, 4.5, 33.0), 1.4, 2.6, wood, verts=24)] +
                [cyl((-4.5 + dx, 4.5 + dy, 31.0), 0.08, 2.0, metal) for dx in (-1, 1) for dy in (-1, 1)] +
                [cyl((-4.5, 4.5, 34.45), 1.5, 0.3, metal, verts=24)], "tank")
    pivot_to(tank, (-4.5, 4.5, 32.5))
    ac = join([box((-3.5, -4.5, 30.6), (1.6, 1.0, 1.1), white, bevel=0.05),
               cyl((-3.5, -4.0, 30.7), 0.38, 0.06, metal, rot=(R(90), 0, 0))], "ac1")
    pivot_to(ac, (-3.5, -4.5, 30.6))
    cyl((5.5, -5.5, 33.0), 0.05, 6.0, metal, verts=8)  # antenna
    # string lights over the terrace
    bulb = mat("bulb", (1, 0.9, 0.7), 0.2, emit=((1, 0.75, 0.4), 2.5))
    cable = mat("cable", (0.02, 0.02, 0.02), 0.6)
    for i in range(14):
        p = i / 13
        x, y, z = -1.0 + p * 6.5, -2.0 + p * 7.0, 32.6 - math.sin(p * math.pi) * 0.5
        sphere((x, y, z), 0.035, bulb)
        cyl((x, y, z + 0.04), 0.008, 0.06, cable, verts=6)
    for i, (px, py) in enumerate(((-3, -5.5), (5.5, 5.0), (-6.5, 1.0))):
        cyl((px, py, 30.35), 0.35, 0.7, pbr(f"pot{i}", (0.45, 0.2, 0.1), (0.55, 0.28, 0.15), 6), verts=16)
        sphere((px, py, 31.0), 0.55, pbr(f"bush{i}", (0.08, 0.25, 0.06), (0.2, 0.4, 0.1), 4, bump=0.4))
    # ---- skyline (keep the street corridor y in [104, 136] and our block clear)
    for i in range(170):
        x, y = rnd.uniform(-180, 320), rnd.uniform(-200, 320)
        if abs(x) < 16 and abs(y) < 16:
            continue
        if 100 < y < 140 and -120 < x < 140:
            continue
        if x > 16 and -45 < y < 45:  # keep the sunrise corridor open: sun reaches our roof
            continue
        dist = math.hypot(x, y)
        h = rnd.uniform(12, 26) if dist < 70 else rnd.uniform(25, 110)
        w, d = rnd.uniform(10, 22), rnd.uniform(10, 22)
        building(x, y, w, d, h, facades[i % 4], roofm)
    # a couple of landmark towers to the east (in the sunrise)
    building(150, 95, 26, 26, 160, facades[2], roofm)
    building(175, -85, 22, 22, 120, facades[0], roofm)
    # ---- the street (runs along x at y=120)
    ground(plane((0, 120, 0.02), (320, 12), asphalt, "road"))
    line = mat("roadline", (0.9, 0.85, 0.6), 0.6)
    for i in range(-40, 40):
        ground(plane((i * 4.0, 120, 0.03), (2.0, 0.15), line))
    for sy in (113.0, 127.0):
        box((0, sy, 0.1), (320, 2.0, 0.2), pave, bevel=0.02)
    for i in range(-12, 13):  # street-facing buildings
        building(i * 14.0, 136.0 + (i % 3), 13.0, 14.0, 18 + (i * 7) % 22, facades[(i + 4) % 4], roofm)
        building(i * 14.0 + 5, 102.0 - (i % 2), 13.0, 12.0, 16 + (i * 5) % 20, facades[(i + 1) % 4], roofm)
    for i, x in enumerate((-30, -15, 0, 15, 30)):
        lamp_post(x, 127.4)
    for i, x in enumerate((-22, -6, 10, 24)):
        tree((x, 127.6, 0.2), 6.5, seed=i, name=f"tree{i + 1}")
    cols = [(0.6, 0.03, 0.03), (0.02, 0.15, 0.45), (0.85, 0.85, 0.82), (0.05, 0.05, 0.05)]
    for i, x in enumerate((-12, 4, 18)):
        car((x, 117.2 if i != 1 else 122.8, 0.0), cols[i], f"car{i + 1}")
    bin_m = mat("binm", (0.1, 0.3, 0.12), 0.5)
    for i, x in enumerate((-9, 12)):
        b = cyl((x, 126.6, 0.65), 0.35, 1.1, bin_m, verts=16)
        b.name = f"bin{i + 1}"
    # flash-forward debris (flies with you at z~24, y~-14 .. off the street side of the camera)
    debris = [car((0, 0, 0), (0.9, 0.55, 0.05), "deb1"),
              join([box((0, 0, 0), (0.5, 0.5, 0.05), wood), box((-0.23, 0, 0.3), (0.05, 0.5, 0.6), wood)], "deb2"),
              join([box((0, 0, 0), (1.6, 1.0, 1.1), white, bevel=0.05)], "deb3"),
              tree((0, 0, 0), 5.0, seed=11, name="deb4")]
    for i, o in enumerate(debris):
        o.location = (-300 - i * 10, -300, -50)  # parked out of view unless the shot moves them
    return None


# ================================================================== COAST
def palm(loc, h=7, seed=0):
    rnd = random.Random(seed)
    bark = pbr(f"palmbark{seed}", (0.35, 0.27, 0.18), (0.5, 0.4, 0.28), 10)
    leaf = pbr(f"palmleaf{seed}", (0.1, 0.3, 0.06), (0.2, 0.45, 0.1), 3)
    x, y, z = loc
    lean = rnd.uniform(-0.6, 0.6)
    parts = []
    for i in range(8):
        p = i / 8
        parts.append(cyl((x + lean * p * p * 2, y, z + h * (p + 0.0625)), 0.2 - p * 0.06, h / 8 + 0.05, bark, verts=10))
    top = (x + lean * 2, y, z + h)
    for k in range(8):
        a = k / 8 * 6.28 + rnd.uniform(-0.2, 0.2)
        bpy.ops.mesh.primitive_plane_add(size=1, location=(top[0] + math.cos(a) * 1.4, top[1] + math.sin(a) * 1.4,
                                                          top[2] - 0.3))
        f = bpy.context.object
        f.scale = (2.8, 0.55, 1)
        f.rotation_euler = (0, R(25), a)
        f.data.materials.append(leaf)
        parts.append(f)
    return join(parts, f"palm{seed}")


def wave_mesh(length=420.0, height=60.0, seg=64):
    """Breaking wave crest: a profile in x-z (water climbing from behind, a curling lip hanging toward +x),
    extruded along y. Built at the origin; front face at x ~ 0."""
    prof = []
    for i in range(seg + 1):
        u = i / seg
        if u < 0.7:  # back slope up to the top
            v = u / 0.7
            prof.append((-60 + 58 * v - 6 * math.sin(v * math.pi), height * (v ** 1.6)))
        else:  # the lip curls forward and down
            v = (u - 0.7) / 0.3
            a = v * math.pi * 1.1
            prof.append((-2 + 9 * math.sin(a), height - 9 + 9 * math.cos(a)))
    bm = bmesh.new()
    rows = []
    ny = 60
    for j in range(ny + 1):
        y = -length / 2 + length * j / ny
        wob = math.sin(j * 0.7) * 2.5 + math.sin(j * 0.23) * 4
        rows.append([bm.verts.new((px + wob * (pz / height), y, pz * (1 + 0.06 * math.sin(j * 0.5))))
                     for px, pz in prof])
    for j in range(ny):
        for i in range(seg):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    me = bpy.data.meshes.new("wave")
    bm.to_mesh(me)
    o = bpy.data.objects.new("wave", me)
    bpy.context.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    # water: deep teal, glossy, lit from within near the lip, white foam on the crest
    m, nt, b = _nodes("wavewater")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    zr = nt.nodes.new("ShaderNodeMapRange")
    zr.inputs["From Min"].default_value = 0
    zr.inputs["From Max"].default_value = height
    nt.links.new(sep.outputs["Z"], zr.inputs["Value"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.25
    nz.inputs["Detail"].default_value = 10
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    foam = nt.nodes.new("ShaderNodeMath")
    foam.operation = "ADD"
    nt.links.new(zr.outputs["Result"], foam.inputs[0])
    sc_ = nt.nodes.new("ShaderNodeMath")
    sc_.operation = "MULTIPLY"
    sc_.inputs[1].default_value = 0.35
    nt.links.new(nz.outputs["Fac"], sc_.inputs[0])
    nt.links.new(sc_.outputs[0], foam.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.0, 0.05, 0.07, 1)
    ramp.color_ramp.elements[1].position = 1.12
    ramp.color_ramp.elements[1].color = (0.95, 0.97, 1.0, 1)
    e = ramp.color_ramp.elements.new(0.7)
    e.color = (0.02, 0.3, 0.32, 1)
    e2 = ramp.color_ramp.elements.new(1.0)
    e2.color = (0.75, 0.9, 0.9, 1)
    nt.links.new(foam.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["Emission Color"].default_value = (0.02, 0.45, 0.42, 1)  # light through the thin lip
    em = nt.nodes.new("ShaderNodeMapRange")
    em.inputs["From Min"].default_value = 0.55
    em.inputs["From Max"].default_value = 0.95
    em.inputs["To Max"].default_value = 0.9
    nt.links.new(zr.outputs["Result"], em.inputs["Value"])
    nt.links.new(em.outputs["Result"], b.inputs["Emission Strength"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 0.08
    wv.inputs["Distortion"].default_value = 8
    wv.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    bn = nt.nodes.new("ShaderNodeBump")
    bn.inputs["Strength"].default_value = 0.35
    nt.links.new(wv.outputs["Fac"], bn.inputs["Height"])
    nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    me.materials.append(m)
    return o


def house(x, y, col, seed):
    rnd = random.Random(seed)
    wall = pbr(f"hwall{seed}", col, tuple(min(1, c * 1.12) for c in col), 6, rough=0.85)
    roof = pbr(f"hroof{seed}", (0.45, 0.14, 0.08), (0.6, 0.22, 0.12), 10, rough=0.7, bump=0.3)
    w, d, h = rnd.uniform(6, 8), rnd.uniform(6, 8), rnd.uniform(3.2, 4.2)
    box((x, y, h / 2), (w, d, h), wall, bevel=0.05)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=max(w, d) * 0.78, depth=2.4, location=(x, y, h + 1.2),
                                    rotation=(0, 0, R(45)))
    r = bpy.context.object
    r.data.materials.append(roof)
    glass = mat("hglass", (0.05, 0.08, 0.1), 0.05, metal=0.4)
    for k in (-1, 1):
        box((x - w / 2 - 0.01, y + k * d * 0.25, h * 0.55), (0.06, 1.1, 1.0), glass, bevel=0.0)


def build_coast(sc):
    sand = pbr("sand", (0.78, 0.66, 0.46), (0.9, 0.8, 0.6), 4, rough=0.95, bump=0.25)
    grass = pbr("coastgrass", (0.2, 0.35, 0.1), (0.35, 0.45, 0.15), 2, rough=0.95, bump=0.2)
    sea_m, nt, b = _nodes("sea")
    b.inputs["Base Color"].default_value = (0.0, 0.07, 0.1, 1)
    b.inputs["Roughness"].default_value = 0.06
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 0.05
    wv.inputs["Distortion"].default_value = 10
    wv.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    bn = nt.nodes.new("ShaderNodeBump")
    bn.inputs["Strength"].default_value = 0.25
    nt.links.new(wv.outputs["Fac"], bn.inputs["Height"])
    nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    ground(plane((-400, 0, -0.3), (800, 1600), sea_m, "sea"))
    ground(plane((25, 0, 0.0), (50, 1600), sand, "beach"))
    ground(plane((350, 0, 0.6), (600, 1600), grass, "land"))
    # boardwalk + town (x > 50, houses facing the sea)
    wood = pbr("boards", (0.4, 0.28, 0.16), (0.55, 0.4, 0.25), 18, rough=0.8)
    box((48, 0, 0.8), (4, 400, 0.3), wood, bevel=0.02)
    rnd = random.Random(3)
    cols = [(0.9, 0.85, 0.75), (0.55, 0.75, 0.85), (0.95, 0.75, 0.5), (0.85, 0.55, 0.55), (0.7, 0.85, 0.65)]
    for i in range(90):
        x, y = rnd.uniform(56, 150), rnd.uniform(-120, 120)
        if (x > 135 and abs(y + 25) < 14) or (x > 100 and abs(y + 21) < 9):
            continue
        house(x, y, cols[i % 5], i)
    for i in range(22):
        palm((rnd.uniform(36, 56), rnd.uniform(-120, 120), 0.6), rnd.uniform(6, 9), seed=i)
    tower = facade("coastfac", (0.85, 0.85, 0.8), lit=0.0)
    for i, (x, y, h) in enumerate(((120, -95, 40), (140, 70, 55), (95, 110, 32))):
        building(x, y, 18, 18, h, tower, mat("crt", (0.3, 0.3, 0.3), 0.8))
    wave = wave_mesh()
    wave.location = (-260, 0, -1.0)
    return wave


# ================================================================== POLE
def build_pole(sc):
    snow, nt, b = _nodes("snow")
    b.inputs["Base Color"].default_value = (0.6, 0.67, 0.78, 1)
    b.inputs["Roughness"].default_value = 0.55
    b.inputs["Subsurface Weight"].default_value = 0.15
    b.inputs["Subsurface Radius"].default_value = (0.4, 0.6, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.25, 2.5, 1.0)  # stretched: wind-carved sastrugi
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.2
    nz.inputs["Detail"].default_value = 10
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    bn = nt.nodes.new("ShaderNodeBump")
    bn.inputs["Strength"].default_value = 0.5
    nt.links.new(nz.outputs["Fac"], bn.inputs["Height"])
    nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    bpy.ops.mesh.primitive_plane_add(size=1200, location=(0, 0, 0))
    g = bpy.context.object
    g.data.materials.append(snow)
    ground(g)
    # gentle snow drifts
    rnd = random.Random(5)
    for i in range(40):
        x, y = rnd.uniform(-120, 120), rnd.uniform(10, 300)
        sphere((x, y, -0.6), rnd.uniform(2, 6), snow, scale=(2.5, 1.0, 0.25))
    # the ceremonial pole: striped post + mirror ball, ring of flag poles
    pole = stripes("barber", (0.75, 0.04, 0.04), (0.95, 0.95, 0.95), scale=9.0)
    cyl((0, 0, 0.6), 0.07, 1.2, pole, verts=20)
    chrome = mat("chrome", (0.9, 0.9, 0.92), 0.02, metal=1.0)
    sphere((0, 0, 1.35), 0.17, chrome)
    cyl((0, 0, 0.04), 0.35, 0.08, mat("plinth", (0.2, 0.2, 0.22), 0.5), verts=24)
    flag_cols = [((0.75, 0.05, 0.1), (0.95, 0.95, 0.95)), ((0.05, 0.15, 0.55), (0.95, 0.95, 0.95)),
                 ((0.95, 0.75, 0.05), (0.1, 0.45, 0.2)), ((0.8, 0.1, 0.05), (0.95, 0.8, 0.1)),
                 ((0.05, 0.35, 0.65), (0.95, 0.95, 0.95)), ((0.1, 0.5, 0.25), (0.95, 0.95, 0.95)),
                 ((0.95, 0.95, 0.95), (0.75, 0.05, 0.1)), ((0.05, 0.05, 0.4), (0.9, 0.1, 0.1)),
                 ((0.95, 0.5, 0.05), (0.1, 0.5, 0.2)), ((0.75, 0.05, 0.1), (0.05, 0.15, 0.55)),
                 ((0.1, 0.4, 0.7), (0.95, 0.85, 0.1)), ((0.5, 0.05, 0.1), (0.95, 0.95, 0.95))]
    steel = mat("flagsteel", (0.75, 0.75, 0.78), 0.3, metal=0.9)
    for i, (c1, c2) in enumerate(flag_cols):
        a = i / len(flag_cols) * 2 * math.pi + 0.2
        x, y = math.cos(a) * 5.5, math.sin(a) * 5.5 + 1.0
        cyl((x, y, 1.6), 0.03, 3.2, steel, verts=8)
        fm = stripes(f"flag{i}", c1, c2, scale=8.0, axis="Y")
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x + 0.5, y, 2.85))
        f = bpy.context.object
        f.scale = (1.0, 1, 0.62)
        f.rotation_euler = (R(90), 0, 0)
        sub = f.modifiers.new("sub", "SUBSURF")
        sub.subdivision_type = "SIMPLE"
        sub.levels = 4
        sub.render_levels = 4
        dsp = f.modifiers.new("ripple", "WAVE")
        dsp.height = 0.06
        dsp.width = 0.35
        f.data.materials.append(fm)
    # research station on stilts in the distance + a few markers
    stn = pbr("station", (0.35, 0.38, 0.42), (0.45, 0.48, 0.52), 4, rough=0.5)
    for k in range(3):
        box((-40 + k * 26, 120, 6.5), (24, 14, 7), stn, bevel=0.3)
    for k in range(10):
        cyl((-52 + k * 10.4, 120, 1.5), 0.35, 3.0, steel, verts=8)
    box((60, 160, 9), (12, 12, 14), pbr("dome", (0.6, 0.62, 0.65), (0.7, 0.72, 0.75), 4), bevel=0.8)
    sphere((60, 160, 18), 6.5, pbr("radome", (0.92, 0.92, 0.9), (0.97, 0.97, 0.95), 5), scale=(1, 1, 0.9))
    orange = mat("marker", (0.95, 0.35, 0.05), 0.5)
    for k in range(12):
        cyl((-18 + k * 3.2, 30 + (k % 2), 0.6), 0.05, 1.2, orange, verts=6)
    return None


# ================================================================== light rigs: preset -> (haze, haze_colour)
def _space():
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 50))
    L = bpy.context.object
    L.rotation_euler = (Vector((-0.85, 0.45, -0.1))).to_track_quat("-Z", "Y").to_euler()
    L.data.energy = 5.5
    L.data.color = (1.0, 0.96, 0.9)
    L.data.angle = R(0.6)
    return 0.0, (0, 0, 0)


def _sunrise():
    sky(sun_elev=10, sun_az=12, strength=0.38, dust=3.0, sun_lamp=4.8, warm=(1.0, 0.58, 0.32))
    return 0.32, (1.0, 0.78, 0.62)


def _storm():  # one second after the stop: dust everywhere, light gone brown
    sky(sun_elev=24, sun_az=-40, strength=0.32, air=2.5, dust=6.0, sun_lamp=3.4, warm=(1.0, 0.62, 0.38))
    return 0.5, (0.72, 0.5, 0.34)


def _coast():
    sky(sun_elev=9, sun_az=192, strength=0.3, air=1.6, dust=4.0, sun_lamp=3.6, warm=(1.0, 0.7, 0.5))
    return 0.35, (0.7, 0.78, 0.85)


def _polar():
    sky(sun_elev=9, sun_az=150, strength=0.28, air=0.8, dust=0.3, sun_lamp=3.2, warm=(1.0, 0.82, 0.62),
        ozone=3.0)
    return 0.22, (0.82, 0.88, 1.0)


LIGHTS = {"space": _space, "sunrise": _sunrise, "storm": _storm, "coast": _coast, "polar": _polar}

SETS = {
    "space": build_space,
    "city": build_city,
    "coast": build_coast,
    "pole": build_pole,
}
