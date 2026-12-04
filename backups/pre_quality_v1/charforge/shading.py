"""Toon materials that work in Cycles and EEVEE (no Shader-to-RGB).

Character surfaces are *drawn*: camera rays see an emission colour computed from a
scene-wide key-light direction (cel step + soft gradient + rim), all other rays see a
plain diffuse so characters still cast shadows and bounce light but never glow.
"""
from __future__ import annotations

import bpy

from . import style

GLOBALS = "CF_Globals"
TOON = "CF_Toon"


def _socket(ng, name, io, stype, default=None):
    s = ng.interface.new_socket(name, in_out=io, socket_type=stype)
    if default is not None and hasattr(s, "default_value"):
        s.default_value = default
    return s


def globals_group():
    ng = bpy.data.node_groups.get(GLOBALS)
    if ng:
        return ng
    ng = bpy.data.node_groups.new(GLOBALS, "ShaderNodeTree")
    _socket(ng, "LightDir", "OUTPUT", "NodeSocketVector")
    _socket(ng, "Ambient", "OUTPUT", "NodeSocketColor")
    _socket(ng, "RimStrength", "OUTPUT", "NodeSocketFloat")
    out = ng.nodes.new("NodeGroupOutput")
    v = ng.nodes.new("ShaderNodeCombineXYZ")
    v.name = "light"
    v.inputs[0].default_value, v.inputs[1].default_value, v.inputs[2].default_value = (-0.45, -0.75, 0.55)
    a = ng.nodes.new("ShaderNodeRGB")
    a.name = "ambient"
    a.outputs[0].default_value = (1, 1, 1, 1)
    r = ng.nodes.new("ShaderNodeValue")
    r.name = "rim"
    r.outputs[0].default_value = 1.0
    ng.links.new(v.outputs[0], out.inputs[0])
    ng.links.new(a.outputs[0], out.inputs[1])
    ng.links.new(r.outputs[0], out.inputs[2])
    return ng


def set_globals(light_dir=None, ambient=None, rim=None):
    ng = globals_group()
    if light_dir is not None:
        n = ng.nodes["light"]
        for i in range(3):
            n.inputs[i].default_value = light_dir[i]
    if ambient is not None:
        ng.nodes["ambient"].outputs[0].default_value = (*ambient[:3], 1)
    if rim is not None:
        ng.nodes["rim"].outputs[0].default_value = rim


def toon_group():
    ng = bpy.data.node_groups.get(TOON)
    if ng:
        return ng
    ng = bpy.data.node_groups.new(TOON, "ShaderNodeTree")
    _socket(ng, "Base", "INPUT", "NodeSocketColor", (0.8, 0.8, 0.8, 1))
    _socket(ng, "ShadowTint", "INPUT", "NodeSocketColor", (*style.SHADOW_TINT, 1))
    _socket(ng, "Rim", "INPUT", "NodeSocketFloat", 1.0)
    _socket(ng, "Shader", "OUTPUT", "NodeSocketShader")
    N = ng.nodes
    L = ng.links
    gi = N.new("NodeGroupInput")
    go = N.new("NodeGroupOutput")
    glob = N.new("ShaderNodeGroup")
    glob.node_tree = globals_group()

    geo = N.new("ShaderNodeNewGeometry")
    nrm = N.new("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"
    L.new(glob.outputs["LightDir"], nrm.inputs[0])
    dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    L.new(geo.outputs["Normal"], dot.inputs[0])
    L.new(nrm.outputs[0], dot.inputs[1])

    step = N.new("ShaderNodeMapRange"); step.interpolation_type = "SMOOTHSTEP"
    step.inputs["From Min"].default_value = style.SHADE_THRESHOLD - style.SHADE_SOFT
    step.inputs["From Max"].default_value = style.SHADE_THRESHOLD + style.SHADE_SOFT
    L.new(dot.outputs["Value"], step.inputs["Value"])

    grad = N.new("ShaderNodeMapRange")
    grad.inputs["From Min"].default_value = 0.0
    grad.inputs["From Max"].default_value = 1.0
    grad.inputs["To Min"].default_value = 1.0 - style.LIGHT_GRADIENT
    grad.inputs["To Max"].default_value = 1.0
    L.new(dot.outputs["Value"], grad.inputs["Value"])

    lit = N.new("ShaderNodeMix"); lit.data_type = "RGBA"; lit.blend_type = "MULTIPLY"
    lit.inputs["Factor"].default_value = 1.0
    L.new(gi.outputs["Base"], lit.inputs[6])
    gcol = N.new("ShaderNodeCombineColor")
    for i in range(3):
        L.new(grad.outputs["Result"], gcol.inputs[i])
    L.new(gcol.outputs[0], lit.inputs[7])

    shd = N.new("ShaderNodeMix"); shd.data_type = "RGBA"; shd.blend_type = "MULTIPLY"
    shd.inputs["Factor"].default_value = 1.0
    L.new(gi.outputs["Base"], shd.inputs[6])
    L.new(gi.outputs["ShadowTint"], shd.inputs[7])

    cel = N.new("ShaderNodeMix"); cel.data_type = "RGBA"
    L.new(step.outputs["Result"], cel.inputs["Factor"])
    L.new(shd.outputs[2], cel.inputs[6])
    L.new(lit.outputs[2], cel.inputs[7])

    # rim light on the lit side near the silhouette
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    rimr = N.new("ShaderNodeMapRange"); rimr.interpolation_type = "SMOOTHSTEP"
    rimr.inputs["From Min"].default_value = 0.72
    rimr.inputs["From Max"].default_value = 0.86
    L.new(lw.outputs["Facing"], rimr.inputs["Value"])
    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
    L.new(rimr.outputs["Result"], m1.inputs[0])
    L.new(step.outputs["Result"], m1.inputs[1])
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
    L.new(m1.outputs[0], m2.inputs[0])
    L.new(gi.outputs["Rim"], m2.inputs[1])
    m3 = N.new("ShaderNodeMath"); m3.operation = "MULTIPLY"
    L.new(m2.outputs[0], m3.inputs[0])
    L.new(glob.outputs["RimStrength"], m3.inputs[1])
    rimc = N.new("ShaderNodeMix"); rimc.data_type = "RGBA"; rimc.blend_type = "MULTIPLY"
    rimc.inputs["Factor"].default_value = 1.0
    L.new(cel.outputs[2], rimc.inputs[6])
    rimc.inputs[7].default_value = (style.RIM_GAIN, style.RIM_GAIN, style.RIM_GAIN * 1.02, 1)
    rim = N.new("ShaderNodeMix"); rim.data_type = "RGBA"
    L.new(m3.outputs[0], rim.inputs["Factor"])
    L.new(cel.outputs[2], rim.inputs[6])
    L.new(rimc.outputs[2], rim.inputs[7])

    amb = N.new("ShaderNodeMix"); amb.data_type = "RGBA"; amb.blend_type = "MULTIPLY"
    amb.inputs["Factor"].default_value = 1.0
    L.new(rim.outputs[2], amb.inputs[6])
    L.new(glob.outputs["Ambient"], amb.inputs[7])

    em = N.new("ShaderNodeEmission")
    L.new(amb.outputs[2], em.inputs["Color"])
    dif = N.new("ShaderNodeBsdfDiffuse")
    L.new(gi.outputs["Base"], dif.inputs["Color"])
    lp = N.new("ShaderNodeLightPath")
    mix = N.new("ShaderNodeMixShader")
    L.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    L.new(dif.outputs[0], mix.inputs[1])
    L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], go.inputs["Shader"])
    return ng


def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return m, nt, out


def toon(name, base, shadow_tint=None, rim=1.0, base_socket_fn=None):
    """base: linear rgb. base_socket_fn(nt) -> output socket that replaces base colour."""
    m, nt, out = _new_mat(name)
    g = nt.nodes.new("ShaderNodeGroup")
    g.node_tree = toon_group()
    g.inputs["Base"].default_value = (*base[:3], 1)
    g.inputs["ShadowTint"].default_value = (*(shadow_tint or style.SHADOW_TINT), 1)
    g.inputs["Rim"].default_value = rim
    if base_socket_fn is not None:
        sock = base_socket_fn(nt)
        nt.links.new(sock, g.inputs["Base"])
    nt.links.new(g.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (*base[:3], 1)
    return m


def outline_material(name="CF_Outline", col=None):
    m = bpy.data.materials.get(name)
    if m:
        return m
    col = col or style.color(style.OUTLINE)
    m, nt, out = _new_mat(name)
    N, L = nt.nodes, nt.links
    em = N.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    tr = N.new("ShaderNodeBsdfTransparent")
    geo = N.new("ShaderNodeNewGeometry")
    lp = N.new("ShaderNodeLightPath")
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    L.new(lp.outputs["Is Camera Ray"], inv.inputs[1])
    mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    L.new(geo.outputs["Backfacing"], mx.inputs[0])
    L.new(inv.outputs[0], mx.inputs[1])
    mix = N.new("ShaderNodeMixShader")
    L.new(mx.outputs[0], mix.inputs[0])
    L.new(em.outputs[0], mix.inputs[1])
    L.new(tr.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs["Surface"])
    m.use_backface_culling = True
    m.blend_method = "HASHED" if hasattr(m, "blend_method") else None
    m.diffuse_color = (*col, 1)
    return m


def ink_material(name="CF_Ink"):
    """Flat ink for drawn geometry details (finger creases, seams)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    col = style.color(style.OUTLINE)
    m, nt, out = _new_mat(name)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    dif.inputs["Color"].default_value = (*col, 1)
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(dif.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (*col, 1)
    return m


# ---------------------------------------------------------------------------
# Base-colour generators (patterns) — all driven by UV or rest-pose coordinates,
# so patterns stick to the cloth when the rig deforms it.
# ---------------------------------------------------------------------------

def stripes_fn(c1, c2, freq=7.0, width=0.5, axis="Z"):
    def fn(nt):
        N, L = nt.nodes, nt.links
        tc = N.new("ShaderNodeTexCoord")
        sep = N.new("ShaderNodeSeparateXYZ")
        L.new(tc.outputs["Generated"], sep.inputs[0])
        mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = freq
        L.new(sep.outputs[axis], mul.inputs[0])
        fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"
        L.new(mul.outputs[0], fr.inputs[0])
        st = N.new("ShaderNodeMath"); st.operation = "GREATER_THAN"; st.inputs[1].default_value = width
        L.new(fr.outputs[0], st.inputs[0])
        mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
        L.new(st.outputs[0], mix.inputs["Factor"])
        mix.inputs[6].default_value = (*c1, 1)
        mix.inputs[7].default_value = (*c2, 1)
        return mix.outputs[2]
    return fn


def strand_fn(base, dark, light=None, density=9.0, uv_axis="X", sharp=0.955, seed=0.0):
    """Hand-drawn hair strokes: thin darker lines running along the clump (UV based)."""
    def fn(nt):
        N, L = nt.nodes, nt.links
        uv = N.new("ShaderNodeUVMap")
        wave = N.new("ShaderNodeTexWave")
        wave.wave_type = "BANDS"
        wave.bands_direction = uv_axis
        wave.inputs["Scale"].default_value = density
        wave.inputs["Distortion"].default_value = 1.2
        wave.inputs["Detail"].default_value = 1.5
        wave.inputs["Detail Scale"].default_value = 1.2
        wave.inputs["Phase Offset"].default_value = seed
        mapn = N.new("ShaderNodeMapping")
        L.new(uv.outputs[0], mapn.inputs[0])
        mapn.inputs["Scale"].default_value = (1.0, 0.25, 1.0) if uv_axis == "X" else (0.25, 1.0, 1.0)
        L.new(mapn.outputs[0], wave.inputs["Vector"])
        st = N.new("ShaderNodeMapRange"); st.interpolation_type = "SMOOTHSTEP"
        st.inputs["From Min"].default_value = sharp
        st.inputs["From Max"].default_value = min(0.999, sharp + 0.06)
        L.new(wave.outputs["Color"], st.inputs["Value"])
        mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
        L.new(st.outputs["Result"], mix.inputs["Factor"])
        mix.inputs[6].default_value = (*base, 1)
        mix.inputs[7].default_value = (*dark, 1)
        return mix.outputs[2]
    return fn


def ribs_fn(base, dark, count=36.0, axis="X", width=0.12):
    """Knit ribs (beanie, cuffs, hems): thin darker lines along a UV axis."""
    def fn(nt):
        N, L = nt.nodes, nt.links
        uv = N.new("ShaderNodeUVMap")
        sep = N.new("ShaderNodeSeparateXYZ")
        L.new(uv.outputs[0], sep.inputs[0])
        mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = count
        L.new(sep.outputs[axis], mul.inputs[0])
        fr = N.new("ShaderNodeMath"); fr.operation = "PINGPONG"; fr.inputs[1].default_value = 0.5
        L.new(mul.outputs[0], fr.inputs[0])
        st = N.new("ShaderNodeMapRange"); st.interpolation_type = "SMOOTHSTEP"
        st.inputs["From Min"].default_value = width
        st.inputs["From Max"].default_value = width * 0.4
        L.new(fr.outputs[0], st.inputs["Value"])
        mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
        L.new(st.outputs["Result"], mix.inputs["Factor"])
        mix.inputs[6].default_value = (*base, 1)
        mix.inputs[7].default_value = (*dark, 1)
        return mix.outputs[2]
    return fn


def image_over_fn(base, image, uv_name="UVMap"):
    """Alpha-composite an image (face decal) over a flat base colour."""
    def fn(nt):
        N, L = nt.nodes, nt.links
        uv = N.new("ShaderNodeUVMap"); uv.uv_map = uv_name
        tex = N.new("ShaderNodeTexImage")
        tex.image = image
        tex.extension = "CLIP"
        tex.interpolation = "Cubic"
        L.new(uv.outputs[0], tex.inputs[0])
        mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
        L.new(tex.outputs["Alpha"], mix.inputs["Factor"])
        mix.inputs[6].default_value = (*base, 1)
        L.new(tex.outputs["Color"], mix.inputs[7])
        return mix.outputs[2]
    return fn
