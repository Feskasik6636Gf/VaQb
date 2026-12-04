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
    if style.LOOK == "flat":
        return toon_group_flat()
    if style.LOOK != "v1":
        return toon_group_v2()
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


TOON2 = "CF_Toon_v2"


def _hsv(N, L, col_socket, sat=1.0, val=1.0):
    h = N.new("ShaderNodeHueSaturation")
    h.inputs["Saturation"].default_value = sat
    h.inputs["Value"].default_value = val
    L.new(col_socket, h.inputs["Color"])
    return h.outputs["Color"]


def _mul_rgb(N, L, a, b=None, b_val=None):
    m = N.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = "MULTIPLY"
    m.inputs["Factor"].default_value = 1.0
    L.new(a, m.inputs[6])
    if b is not None:
        L.new(b, m.inputs[7])
    else:
        m.inputs[7].default_value = b_val
    return m.outputs[2]


def _mix_rgb(N, L, fac, a, b):
    m = N.new("ShaderNodeMix"); m.data_type = "RGBA"
    L.new(fac, m.inputs["Factor"])
    L.new(a, m.inputs[6])
    L.new(b, m.inputs[7])
    return m.outputs[2]


def _math(N, L, op, a, b=None, b_val=None, clamp=False):
    m = N.new("ShaderNodeMath"); m.operation = op; m.use_clamp = clamp
    if isinstance(a, (int, float)):
        m.inputs[0].default_value = a
    else:
        L.new(a, m.inputs[0])
    if b is not None:
        L.new(b, m.inputs[1])
    elif b_val is not None:
        m.inputs[1].default_value = b_val
    return m.outputs[0]


def _madd(N, L, a, mul, add):
    m = N.new("ShaderNodeMath"); m.operation = "MULTIPLY_ADD"
    L.new(a, m.inputs[0]); m.inputs[1].default_value = mul; m.inputs[2].default_value = add
    return m.outputs[0]


def _smooth(N, L, val, lo, hi):
    r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"
    r.inputs["From Min"].default_value = lo
    r.inputs["From Max"].default_value = hi
    L.new(val, r.inputs["Value"])
    return r.outputs["Result"]


def toon_group_v2():
    """Same drawn cel look as v1, plus: saturated hue-kept shadows, warm terminator band,
    baked contact shading (vertex attribute `cf_ao`), soft highlight (hair), fabric micro-grain."""
    ng = bpy.data.node_groups.get(TOON2)
    if ng:
        return ng
    lk = style.LOOKS["v2"]
    ng = bpy.data.node_groups.new(TOON2, "ShaderNodeTree")
    _socket(ng, "Base", "INPUT", "NodeSocketColor", (0.8, 0.8, 0.8, 1))
    _socket(ng, "ShadowTint", "INPUT", "NodeSocketColor", (*style.SHADOW_TINT, 1))
    _socket(ng, "Rim", "INPUT", "NodeSocketFloat", 1.0)
    _socket(ng, "Spec", "INPUT", "NodeSocketFloat", 0.0)
    _socket(ng, "Grain", "INPUT", "NodeSocketFloat", 0.0)
    _socket(ng, "Term", "INPUT", "NodeSocketFloat", lk["term_cloth"])
    _socket(ng, "AO", "INPUT", "NodeSocketFloat", 1.0)
    _socket(ng, "Shader", "OUTPUT", "NodeSocketShader")
    N, L = ng.nodes, ng.links
    gi = N.new("NodeGroupInput")
    go = N.new("NodeGroupOutput")
    glob = N.new("ShaderNodeGroup"); glob.node_tree = globals_group()
    geo = N.new("ShaderNodeNewGeometry")
    ldir = N.new("ShaderNodeVectorMath"); ldir.operation = "NORMALIZE"
    L.new(glob.outputs["LightDir"], ldir.inputs[0])
    dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    L.new(geo.outputs["Normal"], dot.inputs[0]); L.new(ldir.outputs[0], dot.inputs[1])
    ndl = dot.outputs["Value"]

    # fabric micro-grain on the base colour (rest-pose coordinates -> sticks to the cloth)
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 140.0
    nz.inputs["Detail"].default_value = 3.0
    nz.inputs["Roughness"].default_value = 0.6
    L.new(tc.outputs["Generated"], nz.inputs["Vector"])
    g0 = _math(N, L, "SUBTRACT", nz.outputs["Fac"], b_val=0.5)
    g1 = _math(N, L, "MULTIPLY", g0, gi.outputs["Grain"])
    m_add = N.new("ShaderNodeMath"); m_add.operation = "MULTIPLY_ADD"
    L.new(g1, m_add.inputs[0]); m_add.inputs[1].default_value = 2.0; m_add.inputs[2].default_value = 1.0
    gcol = N.new("ShaderNodeCombineColor")
    for i in range(3):
        L.new(m_add.outputs[0], gcol.inputs[i])
    base = _mul_rgb(N, L, gi.outputs["Base"], gcol.outputs[0])

    # lit side: soft gradient + slight vibrance
    grad = N.new("ShaderNodeMapRange")
    grad.inputs["To Min"].default_value = 1.0 - style.LIGHT_GRADIENT
    L.new(ndl, grad.inputs["Value"])
    gg = N.new("ShaderNodeCombineColor")
    for i in range(3):
        L.new(grad.outputs["Result"], gg.inputs[i])
    lit = _hsv(N, L, _mul_rgb(N, L, base, gg.outputs[0]), sat=lk["lit_sat"])
    lit = _mul_rgb(N, L, lit, b_val=(*lk["key_tint"], 1))     # lit side takes the warm key colour
    # shadow side: tint, then win back the saturation the cool multiply removes
    shd = _hsv(N, L, _mul_rgb(N, L, base, gi.outputs["ShadowTint"]), sat=lk["shadow_sat"], val=lk["shadow_val"])

    # baked contact shading: occl = (1 - ao) * alpha   (alpha = 0 when the attribute is absent)
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "cf_ao"
    sep = N.new("ShaderNodeSeparateColor")
    L.new(at.outputs["Color"], sep.inputs[0])
    occl = _math(N, L, "MULTIPLY", _math(N, L, "SUBTRACT", 1.0, sep.outputs["Red"]), at.outputs["Alpha"])
    occl = _math(N, L, "MULTIPLY", _smooth(N, L, occl, 0.18, 0.92), gi.outputs["AO"])

    step = _smooth(N, L, ndl, style.SHADE_THRESHOLD - style.SHADE_SOFT, style.SHADE_THRESHOLD + style.SHADE_SOFT)
    lightf = _math(N, L, "MULTIPLY", step, _math(N, L, "SUBTRACT", 1.0, _math(N, L, "MULTIPLY", occl,
                                                                                b_val=lk["ao_shade"])))
    cel = _mix_rgb(N, L, lightf, shd, lit)
    dark = N.new("ShaderNodeCombineColor")
    dk = _math(N, L, "SUBTRACT", 1.0, _math(N, L, "MULTIPLY", occl, b_val=lk["ao_dark"]))
    for i in range(3):
        L.new(dk, dark.inputs[i])
    cel = _mul_rgb(N, L, cel, dark.outputs[0])

    # terminator: narrow warm, saturated band where light turns to shadow
    dist = _math(N, L, "ABSOLUTE", _math(N, L, "SUBTRACT", ndl, b_val=style.SHADE_THRESHOLD))
    band = _math(N, L, "SUBTRACT", 1.0, _smooth(N, L, dist, 0.0, lk["term_width"]))
    bandf = _math(N, L, "MULTIPLY", _math(N, L, "MULTIPLY", band, gi.outputs["Term"]), b_val=0.55)
    warm = _hsv(N, L, _mul_rgb(N, L, base, b_val=(1.0, 0.80, 0.74, 1)), sat=1.35)
    cel = _mix_rgb(N, L, bandf, cel, warm)

    # soft highlight (hair, glossy bits): N.H with H = normalize(L + V)
    hv = N.new("ShaderNodeVectorMath"); hv.operation = "ADD"
    L.new(ldir.outputs[0], hv.inputs[0]); L.new(geo.outputs["Incoming"], hv.inputs[1])
    hn = N.new("ShaderNodeVectorMath"); hn.operation = "NORMALIZE"
    L.new(hv.outputs[0], hn.inputs[0])
    ndh = N.new("ShaderNodeVectorMath"); ndh.operation = "DOT_PRODUCT"
    L.new(geo.outputs["Normal"], ndh.inputs[0]); L.new(hn.outputs[0], ndh.inputs[1])
    sp = _math(N, L, "MULTIPLY", _smooth(N, L, ndh.outputs["Value"], 0.80, 0.93), gi.outputs["Spec"])
    sp = _math(N, L, "MULTIPLY", sp, lightf)
    hi = _hsv(N, L, _mul_rgb(N, L, cel, b_val=(1.45, 1.42, 1.36, 1)), sat=0.9)
    cel = _mix_rgb(N, L, sp, cel, hi)

    # rim (as v1) + ambient
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    rimf = _smooth(N, L, lw.outputs["Facing"], 0.72, 0.86)
    rimf = _math(N, L, "MULTIPLY", _math(N, L, "MULTIPLY", _math(N, L, "MULTIPLY", rimf, lightf),
                                         gi.outputs["Rim"]), glob.outputs["RimStrength"])
    rimc = _mul_rgb(N, L, cel, b_val=(style.RIM_GAIN, style.RIM_GAIN, style.RIM_GAIN * 1.02, 1))
    col = _mix_rgb(N, L, rimf, cel, rimc)
    col = _mul_rgb(N, L, col, glob.outputs["Ambient"])

    em = N.new("ShaderNodeEmission")
    L.new(col, em.inputs["Color"])
    dif = N.new("ShaderNodeBsdfDiffuse")
    L.new(gi.outputs["Base"], dif.inputs["Color"])
    lp = N.new("ShaderNodeLightPath")
    mix = N.new("ShaderNodeMixShader")
    L.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    L.new(dif.outputs[0], mix.inputs[1])
    L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], go.inputs["Shader"])
    return ng


TOONF = "CF_Toon_flat"


def toon_group_flat():
    """Vector-cartoon cel: two flat tones of the same hue (shadow = darker, slightly richer),
    a thin white gloss line running parallel to the lit silhouette (arms, legs, head, hair), no rim/AO/grain."""
    ng = bpy.data.node_groups.get(TOONF)
    if ng:
        return ng
    lk = style.LOOKS["flat"]
    ng = bpy.data.node_groups.new(TOONF, "ShaderNodeTree")
    _socket(ng, "Base", "INPUT", "NodeSocketColor", (0.8, 0.8, 0.8, 1))
    _socket(ng, "ShadowTint", "INPUT", "NodeSocketColor", (*style.SHADOW_TINT, 1))
    _socket(ng, "Rim", "INPUT", "NodeSocketFloat", 1.0)
    _socket(ng, "Gloss", "INPUT", "NodeSocketFloat", lk["gloss"])
    _socket(ng, "Thr", "INPUT", "NodeSocketFloat", lk["shade_thr"])
    _socket(ng, "Shader", "OUTPUT", "NodeSocketShader")
    N, L = ng.nodes, ng.links
    gi = N.new("NodeGroupInput")
    go = N.new("NodeGroupOutput")
    glob = N.new("ShaderNodeGroup"); glob.node_tree = globals_group()
    geo = N.new("ShaderNodeNewGeometry")
    ldir = N.new("ShaderNodeVectorMath"); ldir.operation = "NORMALIZE"
    L.new(glob.outputs["LightDir"], ldir.inputs[0])
    dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    L.new(geo.outputs["Normal"], dot.inputs[0]); L.new(ldir.outputs[0], dot.inputs[1])
    # cel step around a per-material threshold (skin keeps a smaller shadow crescent than cloth)
    rel = _math(N, L, "SUBTRACT", dot.outputs["Value"], gi.outputs["Thr"])
    step = _smooth(N, L, rel, -lk["shade_soft"], lk["shade_soft"])

    base = gi.outputs["Base"]
    tint = N.new("ShaderNodeMix"); tint.data_type = "RGBA"
    tint.inputs["Factor"].default_value = lk["shadow_tint_k"]
    tint.inputs[6].default_value = (1, 1, 1, 1)
    L.new(gi.outputs["ShadowTint"], tint.inputs[7])
    shd = _hsv(N, L, _mul_rgb(N, L, base, tint.outputs[2]), sat=lk["shadow_sat"], val=lk["shadow_val"])
    cel = _mix_rgb(N, L, step, shd, base)

    # gloss line: band of the facing ratio (parallel to the silhouette), only on the upper-left lit side
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    f = lw.outputs["Facing"]
    a0, a1 = lk["gloss_band"]; w = lk["gloss_soft"]
    band = _math(N, L, "MULTIPLY", _smooth(N, L, f, a0, a0 + w),
                 _math(N, L, "SUBTRACT", 1.0, _smooth(N, L, f, a1, a1 + w)))
    gd = N.new("ShaderNodeVectorMath"); gd.operation = "NORMALIZE"
    gd.inputs[0].default_value = lk["gloss_dir"]
    side = N.new("ShaderNodeVectorMath"); side.operation = "DOT_PRODUCT"
    L.new(geo.outputs["Normal"], side.inputs[0]); L.new(gd.outputs[0], side.inputs[1])
    sidef = _smooth(N, L, side.outputs["Value"], 0.20, 0.50)
    gl = _math(N, L, "MULTIPLY", _math(N, L, "MULTIPLY", band, sidef), _math(N, L, "MULTIPLY", step, gi.outputs["Gloss"]))
    white = N.new("ShaderNodeRGB"); white.outputs[0].default_value = (1, 1, 1, 1)
    glc = N.new("ShaderNodeMix"); glc.data_type = "RGBA"; glc.inputs["Factor"].default_value = lk.get("gloss_white", 0.72)
    L.new(base, glc.inputs[6]); L.new(white.outputs[0], glc.inputs[7])     # pale tint of the base, not pure white
    # dark cloth gets a subtle sheen, light surfaces the full pale line
    lum = N.new("ShaderNodeRGBToBW"); L.new(base, lum.inputs[0])
    if lk.get("gloss_dark", True):
        gl = _math(N, L, "MULTIPLY", gl, _math(N, L, "MINIMUM", _madd(N, L, lum.outputs[0], 2.5, 0.25), b_val=1.0))
    col = _mix_rgb(N, L, gl, cel, glc.outputs[2])
    col = _mul_rgb(N, L, col, glob.outputs["Ambient"])

    em = N.new("ShaderNodeEmission")
    L.new(col, em.inputs["Color"])
    dif = N.new("ShaderNodeBsdfDiffuse")
    L.new(base, dif.inputs["Color"])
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


def toon(name, base, shadow_tint=None, rim=1.0, base_socket_fn=None, role="cloth"):
    """base: linear rgb. base_socket_fn(nt) -> output socket that replaces base colour.
    role (v2 look only): skin | face | hair | cloth -> highlight / grain / terminator strength."""
    m, nt, out = _new_mat(name)
    g = nt.nodes.new("ShaderNodeGroup")
    g.node_tree = toon_group()
    g.inputs["Base"].default_value = (*base[:3], 1)
    g.inputs["ShadowTint"].default_value = (*(shadow_tint or style.SHADOW_TINT), 1)
    g.inputs["Rim"].default_value = rim
    if "Spec" in g.inputs:
        lk = style.LOOKS["v2"]
        g.inputs["Spec"].default_value = lk["spec_hair"] if role == "hair" else 0.0
        g.inputs["Grain"].default_value = lk["grain_cloth"] if role == "cloth" else 0.0
        g.inputs["Term"].default_value = {"skin": lk["term_skin"], "face": lk["term_face"]}.get(role, lk["term_cloth"])
        g.inputs["AO"].default_value = lk["ao_hair"] if role == "hair" else 1.0
    if "Gloss" in g.inputs:
        g.inputs["Gloss"].default_value = style.look("gloss", 0.7) * (0.8 if role == "hair" else 1.0)
        g.inputs["Thr"].default_value = style.look("shade_thr_skin" if role in ("skin", "face") else "shade_thr", 0.1)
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
    col = col or style.color(style.look("outline_col") or style.OUTLINE)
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
