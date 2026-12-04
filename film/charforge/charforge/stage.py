"""Scenes, lights, cameras and render settings."""
from __future__ import annotations

import math

import bpy
import numpy as np
from mathutils import Vector

from . import shading, style
from .geom import MeshData, normalize


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    return sc


def render_settings(samples=48, res=(1920, 1080), engine="CYCLES", denoise=True, threads=0):
    sc = bpy.context.scene
    sc.render.engine = engine
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    if engine == "CYCLES":
        cy = sc.cycles
        cy.device = "CPU"
        cy.samples = samples
        cy.use_adaptive_sampling = True
        cy.adaptive_threshold = 0.03
        cy.use_denoising = denoise
        try:
            cy.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            pass
        cy.max_bounces = 6
        cy.diffuse_bounces = 3
        cy.glossy_bounces = 2
        cy.transparent_max_bounces = 24
        cy.transmission_bounces = 2
        cy.volume_bounces = 0
        cy.caustics_reflective = False
        cy.caustics_refractive = False
        cy.blur_glossy = 1.0
        cy.light_sampling_threshold = 0.01
        sc.render.threads_mode = "AUTO" if not threads else "FIXED"
        if threads:
            sc.render.threads = threads
        cy.use_auto_tile = False
    sc.render.use_persistent_data = True
    if style.LOOK != "v1" and engine == "CYCLES":
        # v2: more samples, slightly tighter pixel filter (crisper ink lines), lower noise threshold,
        # denoiser fed with albedo + normal so it keeps outlines and face lines sharp
        cy = sc.cycles
        cy.samples = int(round(samples * style.look("samples_mul", 1.0)))
        cy.adaptive_threshold = style.look("adaptive", 0.03)
        cy.filter_width = style.look("filter_width", 1.5)
        try:
            cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
            cy.denoising_prefilter = "ACCURATE"
        except Exception:
            pass


def _mat_principled(name, col, rough=0.6, spec=0.3, emission=None, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = spec
    if emission is not None:
        p.inputs["Emission Color"].default_value = (*emission, 1)
        p.inputs["Emission Strength"].default_value = strength
    return m


def _mesh(name, verts, faces, mat=None, smooth=True, col=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    (col or bpy.context.scene.collection).objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def area_light(name, loc, target, power, size, color=(1, 1, 1), shape="DISK"):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = power
    ld.size = size
    ld.shape = shape
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def studio(backdrop="#BFD3E6", floor=None, key_dir=(-0.45, -0.75, 0.6), ambient=(1, 1, 1), warm=True):
    """Cyclorama for turnarounds / QA / catalogue shots."""
    sc = bpy.context.scene
    if style.look("flat"):
        backdrop = style.look("backdrop", backdrop)
        key_dir = style.look("light_dir", key_dir)
    bc = style.color(backdrop)
    fc = style.color(floor) if floor else tuple(c * style.look("floor_k", 0.92) for c in bc)
    # cyclorama: floor + quarter-circle + wall, one smooth sheet
    W, D, Hh, r = 60.0, 30.0, 25.0, 4.0
    prof = [(0, -D)] + [(0, -D + D - r)]
    prof = [(-D, 0.0)]
    prof += [(0.0 - r + r * math.sin(a), r - r * math.cos(a)) for a in np.linspace(0, math.pi / 2, 16)]
    prof += [(0.0, Hh)]
    ys = [p[0] for p in prof]
    zs = [p[1] for p in prof]
    xs = np.linspace(-W / 2, W / 2, 3)
    verts, faces = [], []
    for i, (y, z) in enumerate(zip(ys, zs)):
        for x in xs:
            verts.append((x, y + 6.0, z))
    nx = len(xs)
    for i in range(len(ys) - 1):
        for k in range(nx - 1):
            a = i * nx + k
            faces.append([a, a + 1, a + nx + 1, a + nx])
    m = _mat_principled("cyclo", fc, rough=0.85, spec=0.15)
    # floor->wall colour gradient
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 5.0
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
    mix.inputs[6].default_value = (*fc, 1)
    mix.inputs[7].default_value = (*bc, 1)
    nt.links.new(mix.outputs[2], nt.nodes["Principled BSDF"].inputs["Base Color"])
    if style.look("flat"):
        # flat look: the backdrop is a drawn, evenly coloured card (no gradient, no cast shadows)
        m = bpy.data.materials.new("cyclo_flat"); m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*bc, 1)
        o = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(em.outputs[0], o.inputs["Surface"])
    _mesh("Cyclorama", verts, faces, m)

    kd = normalize(np.array(key_dir))
    key_pos = kd * 6.0 + np.array([0, 0, 0.6])
    ks = style.look("key_size", 3.0)
    # v2: smaller key = tighter contact shadow under the feet (same power -> same exposure)
    area_light("Key", tuple(key_pos), (0, 0, 0.9), 520, ks, (1.0, 0.96, 0.9) if warm else (1, 1, 1))
    area_light("Fill", (4.5, -3.5, 2.2), (0, 0, 0.8), 110, 4.0, (0.85, 0.9, 1.0))
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (*bc, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = style.look("world", 0.22)
    sc.world = world
    shading.set_globals(light_dir=tuple(kd), ambient=ambient)


def camera(name="Cam", loc=(0, -6, 1.2), target=(0, 0, 0.8), lens=50, dof=None, fstop=4.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36
    cd.clip_start = 0.05
    cd.clip_end = 200
    ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_distance = dof
        cd.dof.aperture_fstop = fstop
    bpy.context.scene.camera = ob
    return ob


def frame_camera(cam, bbox_min, bbox_max, yaw_deg=0.0, pitch_deg=4.0, margin=1.12, lens=50,
                 aspect=16 / 9, target_bias=0.0):
    """Place cam around the character so the bbox fits the frame. yaw 0 = front."""
    bmin, bmax = np.array(bbox_min), np.array(bbox_max)
    c = (bmin + bmax) / 2
    c[2] += target_bias
    size = bmax - bmin
    fov_v = 2 * math.atan(36 / aspect / 2 / lens)
    fov_h = 2 * math.atan(36 / 2 / lens)
    rad = 0.5 * np.linalg.norm(size[[0, 1]])
    need_v = size[2] / 2 * margin / math.tan(fov_v / 2)
    need_h = rad * margin / math.tan(fov_h / 2)
    dist = max(need_v, need_h) + rad
    yaw, pitch = math.radians(yaw_deg), math.radians(pitch_deg)
    dirv = np.array([math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)])
    loc = c + dirv * dist
    if style.look("lens_k"):          # flatter perspective, same framing
        k = style.look("lens_k")
        lens *= k
        fov_v = 2 * math.atan(36 / aspect / 2 / lens)
        fov_h = 2 * math.atan(36 / 2 / lens)
        need_v = size[2] / 2 * margin / math.tan(fov_v / 2)
        need_h = rad * margin / math.tan(fov_h / 2)
        dist = max(need_v, need_h) + rad
        loc = c + dirv * dist
    cam.data.lens = lens
    cam.data.sensor_fit = "HORIZONTAL"
    cam.location = tuple(loc)
    d = Vector(tuple(c)) - Vector(tuple(loc))
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return dist


def render(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path
