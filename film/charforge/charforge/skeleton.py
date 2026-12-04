"""Body layout (joint positions from proportions), armature and skin weights."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from . import style
from .geom import smoothstep, superellipsoid_side_x


@dataclass
class Body:
    H: float
    p: dict
    j: dict = field(default_factory=dict)    # joint positions (np arrays, metres)
    d: dict = field(default_factory=dict)    # derived dimensions (metres)

    # torso superellipsoid parameters (shared by skin torso and garments)
    TORSO_EV = 0.42
    TORSO_EH = 0.52

    def torso_taper(self, extra=0.0):
        wt = self.p["waist_taper"]

        def taper(zn):
            # zn in [-1,1]; narrower around waist (zn ~ -0.4), slightly flared hip at the very bottom
            k = 1 - wt * np.exp(-((zn + 0.35) / 0.45) ** 2) + extra * 0
            return k, 1 - 0.5 * wt * np.exp(-((zn + 0.35) / 0.45) ** 2)
        return taper

    def torso_dims(self, grow=0.0):
        """(a, b, c, center) of torso superellipsoid grown by `grow` metres."""
        d = self.d
        return (d["torso_w"] / 2 + grow, d["torso_d"] / 2 + grow, d["torso_h"] / 2 + grow * 0.6,
                np.array([0.0, 0.0, d["torso_cz"]]))

    def torso_half_width_at(self, z, grow=0.0):
        a, b, c, ctr = self.torso_dims(grow)
        return float(superellipsoid_side_x(0.0, z - ctr[2], a, b, c, self.TORSO_EV, self.TORSO_EH,
                                           self.torso_taper()))


def resolve_proportions(body_spec: dict) -> dict:
    p = {k: v[0] for k, v in style.PROPORTIONS.items()}
    build = style.BUILDS.get(body_spec.get("build", "average"), {})
    for k, m in build.items():
        if k == "waist_taper":
            p[k] = p[k] * m
        else:
            p[k] = p[k] * m
    for k, v in body_spec.items():
        if k in p:
            p[k] = float(v)
    # clamp to the allowed style ranges (keeps every character inside the universe)
    for k, (dflt, lo, hi) in style.PROPORTIONS.items():
        p[k] = float(min(hi, max(lo, p[k])))
    return p


def make_body(body_spec: dict) -> Body:
    H = style.HEAD_D * float(body_spec.get("head_scale", 1.0))
    p = resolve_proportions(body_spec)
    b = Body(H=H, p=p)
    shape = dict(style.BUILD_SHAPES.get(body_spec.get("build", "average"), {}))
    if "torso_eh" in body_spec:
        shape["torso_eh"] = body_spec["torso_eh"]
    if "torso_eh" in shape:                       # per-character cross-section (instance attr, class default kept)
        b.TORSO_EH = float(shape["torso_eh"])
    d = b.d
    d["head_w"] = p["head_w"] * H
    d["head_h"] = p["head_h"] * H
    d["head_r"] = d["head_w"] / 2
    d["neck_r"] = p["neck_r"] * H
    d["torso_w"] = p["torso_w"] * H
    d["torso_d"] = p["torso_d"] * H
    d["torso_h"] = p["torso_h"] * H
    d["arm_r"] = p["arm_r"] * H
    d["arm_len"] = p["arm_len"] * H
    d["hand_s"] = p["hand_s"] * H
    d["leg_r"] = p["leg_r"] * H
    d["shoe_l"] = p["shoe_l"] * H
    d["shoe_w"] = max(0.19 * H, d["leg_r"] * 2.0)
    d["shoe_h"] = 0.13 * H
    d["outline"] = style.OUTLINE_WIDTH * H * style.look("outline_k", 1.0)

    total = p["height_heads"] * H
    ankle_z = 0.10 * H
    below = 0.12 * H  # torso extends below hip joints
    leg_len = total - (ankle_z - below + d["torso_h"] + p["neck_vis"] * H + d["head_h"])
    d["leg_len"] = leg_len
    hip_z = ankle_z + leg_len
    torso_bot = hip_z - below
    torso_top = torso_bot + d["torso_h"]
    d["torso_bot"], d["torso_top"] = torso_bot, torso_top
    d["torso_cz"] = (torso_bot + torso_top) / 2
    head_bot = torso_top + p["neck_vis"] * H
    head_c = head_bot + d["head_h"] / 2
    d["head_bot"], d["head_cz"], d["head_top"] = head_bot, head_c, head_c + d["head_h"] / 2
    d["total"] = total
    d["ankle_z"] = ankle_z
    d["hip_z"] = hip_z

    j = b.j
    j["root"] = np.array([0, 0, 0.0])
    j["hips"] = np.array([0, 0, hip_z])
    j["spine"] = np.array([0, 0, torso_bot + d["torso_h"] * 0.45])
    j["chest"] = np.array([0, 0, torso_bot + d["torso_h"] * 0.70])
    j["neck"] = np.array([0, 0, torso_top - 0.05 * H])
    j["head"] = np.array([0, 0, head_bot + 0.08 * H])
    j["head_tip"] = np.array([0, 0, d["head_top"]])

    sh_z = torso_top - d["arm_r"] * 1.05
    # sleeve (up to `sleeve_allow` x arm radius) touches the torso side instead of sinking into it
    allow = float(body_spec.get("sleeve_allow", 1.16))
    # garments are boxier than the skin torso (e_v 0.30) -> measure that shape
    from .geom import superellipsoid_side_x
    a_, b_, c_, ctr_ = b.torso_dims()
    box_hw = float(superellipsoid_side_x(0.0, sh_z - ctr_[2], a_, b_, c_, 0.30, b.TORSO_EH, b.torso_taper()))
    sh_x = max(b.torso_half_width_at(sh_z), box_hw) + d["arm_r"] * allow * 0.88
    # angle: the cuff must clear the hem band (+0.026H) at wrist height
    hem_hw = d["torso_w"] / 2 + 0.03 * H
    need = hem_hw + d["arm_r"] * allow * 1.08 + 0.022 * H - sh_x
    ang = max(math.radians(3.5), math.asin(max(-0.5, min(0.5, need / d["arm_len"]))))
    # round/broad torsos bulge below the shoulder: the sleeve line must clear the garment
    # silhouette all the way down the upper arm (armpit zone excluded)
    r_sl = d["arm_r"] * allow
    for zz in np.linspace(sh_z - 0.26 * H, sh_z - d["arm_len"] * 0.9, 14):
        hw = float(superellipsoid_side_x(0.0, zz - ctr_[2], a_ * 1.03, b_, c_, 0.30, b.TORSO_EH,
                                         b.torso_taper()))
        dz = sh_z - zz
        req = hw + r_sl + 0.012 * H - sh_x
        if req > 0:
            ang = max(ang, math.atan2(req, dz))
    for side, sx in (("L", 1), ("R", -1)):
        sh = np.array([sx * sh_x, 0.0, sh_z])
        dirv = np.array([sx * math.sin(ang), 0.0, -math.cos(ang)])
        j[f"shoulder.{side}"] = sh
        j[f"elbow.{side}"] = sh + dirv * d["arm_len"] * 0.5
        j[f"wrist.{side}"] = sh + dirv * d["arm_len"]
        j[f"hand_tip.{side}"] = sh + dirv * (d["arm_len"] + d["hand_s"] * 0.95)
        hx = sx * (d["leg_r"] + p["leg_gap"] * H / 2)
        j[f"hip.{side}"] = np.array([hx, 0.0, hip_z])
        j[f"knee.{side}"] = np.array([hx, 0.0, (hip_z + ankle_z) / 2])
        j[f"ankle.{side}"] = np.array([hx, 0.0, ankle_z])
        j[f"toe.{side}"] = np.array([hx, -d["shoe_l"] * 0.58, 0.035 * H])
    d["arm_dir_angle"] = ang
    return b


# ---------------------------------------------------------------------------
# Bone list: name -> (head joint, tail joint, parent)
# ---------------------------------------------------------------------------
def bone_table(b: Body):
    j = b.j
    t = {
        "root": (j["root"], j["root"] + np.array([0, 0.25 * b.H, 0]), None),
        "hips": (j["hips"], j["spine"], "root"),
        "spine": (j["spine"], j["chest"], "hips"),
        "chest": (j["chest"], j["neck"], "spine"),
        "neck": (j["neck"], j["head"], "chest"),
        "head": (j["head"], j["head_tip"], "neck"),
    }
    for s in ("L", "R"):
        t[f"upper_arm.{s}"] = (j[f"shoulder.{s}"], j[f"elbow.{s}"], "chest")
        t[f"forearm.{s}"] = (j[f"elbow.{s}"], j[f"wrist.{s}"], f"upper_arm.{s}")
        t[f"hand.{s}"] = (j[f"wrist.{s}"], j[f"hand_tip.{s}"], f"forearm.{s}")
        t[f"thigh.{s}"] = (j[f"hip.{s}"], j[f"knee.{s}"], "hips")
        t[f"shin.{s}"] = (j[f"knee.{s}"], j[f"ankle.{s}"], f"thigh.{s}")
        t[f"foot.{s}"] = (j[f"ankle.{s}"], j[f"toe.{s}"], f"shin.{s}")
    return t


# ---------------------------------------------------------------------------
# Skin weights (analytic, deterministic). Every mesh piece declares its region.
# ---------------------------------------------------------------------------

def _proj_t(verts, a, b):
    ab = b - a
    return np.clip(((verts - a) @ ab) / max(ab @ ab, 1e-12), -0.5, 1.5)


def weights_rigid(md, bone):
    md.groups[bone] = np.ones(md.nv)
    return md


def weights_arm(md, b: Body, side, blend=0.2, include_hand=False):
    j = b.j
    t = _proj_t(md.verts, j[f"shoulder.{side}"], j[f"wrist.{side}"])
    fw = smoothstep(0.5 - blend, 0.5 + blend, t)
    md.groups[f"upper_arm.{side}"] = 1 - fw
    md.groups[f"forearm.{side}"] = fw
    if include_hand:
        hw = smoothstep(0.98, 1.06, t)
        md.groups[f"forearm.{side}"] = fw * (1 - hw)
        md.groups[f"hand.{side}"] = hw
    return md


def weights_leg(md, b: Body, side, blend=0.2, hip_blend=True):
    j = b.j
    t = _proj_t(md.verts, j[f"hip.{side}"], j[f"ankle.{side}"])
    sw = smoothstep(0.5 - blend, 0.5 + blend, t)
    md.groups[f"thigh.{side}"] = 1 - sw
    md.groups[f"shin.{side}"] = sw
    return md


def weights_torso(md, b: Body):
    z = md.verts[:, 2]
    d = b.d
    zb, zt = d["torso_bot"], d["torso_top"]
    h = zt - zb
    w_hips = 1 - smoothstep(zb + 0.25 * h, zb + 0.45 * h, z)
    w_chest = smoothstep(zb + 0.55 * h, zb + 0.75 * h, z)
    w_spine = np.clip(1 - w_hips - w_chest, 0, 1)
    md.groups["hips"] = w_hips
    md.groups["spine"] = w_spine
    md.groups["chest"] = w_chest
    return md


def weights_lower_body(md, b: Body):
    """Pelvis block of trousers / skirts: hips, blending into thighs below the crotch."""
    z = md.verts[:, 2]
    d = b.d
    crotch = d["hip_z"] - 0.10 * b.H
    leg = 1 - smoothstep(crotch - 0.08 * b.H, crotch + 0.06 * b.H, z)
    md.groups["hips"] = 1 - leg
    for s, sx in (("L", 1), ("R", -1)):
        side = (np.sign(md.verts[:, 0]) == sx).astype(float)
        md.groups[f"thigh.{s}"] = leg * side
    return md


# ---------------------------------------------------------------------------
# bpy side
# ---------------------------------------------------------------------------

def build_armature(b: Body, name="Rig"):
    import bpy
    arm = bpy.data.armatures.new(name)
    obj = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    table = bone_table(b)
    for bn, (h, t, par) in table.items():
        eb = arm.edit_bones.new(bn)
        eb.head = tuple(h)
        eb.tail = tuple(t)
        eb.roll = 0.0
        eb.use_deform = bn != "root"
    for bn, (h, t, par) in table.items():
        if par:
            arm.edit_bones[bn].parent = arm.edit_bones[par]
            arm.edit_bones[bn].use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.display_type = "STICK"
    obj.show_in_front = True
    return obj


def apply_pose(rig, pose: dict):
    """pose: {bone: [rx, ry, rz] degrees in armature-space axes, relative to rest},
    optional 'root_loc': [x,y,z] metres."""
    from mathutils import Euler, Matrix, Vector
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
    for bn, rot in pose.items():
        if bn == "root_loc":
            rig.pose.bones["root"].location = Vector(rig.data.bones["root"].matrix_local.to_3x3().inverted() @ Vector(rot))
            continue
        if bn not in rig.pose.bones:
            continue
        pb = rig.pose.bones[bn]
        B = pb.bone.matrix_local.to_3x3()
        R = Euler([math.radians(a) for a in rot], "XYZ").to_matrix()
        local = B.inverted() @ R @ B
        pb.rotation_quaternion = local.to_quaternion()
    import bpy
    bpy.context.view_layer.update()
