"""Analytic two-bone IK for arms + anatomical landmark targets.

Rotations follow the apply_pose convention: a child's world rotation relative to
rest is R_parent @ R_child, both expressed in armature axes.
"""
from __future__ import annotations

import math

import numpy as np

from .geom import normalize


def rot_between(a, b):
    a, b = normalize(np.asarray(a, float)), normalize(np.asarray(b, float))
    v = np.cross(a, b)
    c = float(np.dot(a, b))
    if c < -0.9999:
        axis = normalize(np.cross(a, [1, 0, 0] if abs(a[0]) < 0.9 else [0, 1, 0]))
        return axis_angle(axis, math.pi)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx * (1 / (1 + c))


def axis_angle(axis, ang):
    axis = normalize(np.asarray(axis, float))
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K


def to_euler_deg(R):
    from mathutils import Matrix
    e = Matrix([list(r) for r in R]).to_euler("XYZ")
    return [math.degrees(e.x), math.degrees(e.y), math.degrees(e.z)]


def solve_arm(b, side, hand_target, pole, chest_R=np.eye(3)):
    """Returns pose entries {upper_arm.S: euler, forearm.S: euler} placing the HAND CENTER at target."""
    j = b.j
    S0 = j[f"shoulder.{side}"]
    chest_c = j["chest"]
    S = chest_c + chest_R @ (S0 - chest_c)
    L1 = np.linalg.norm(j[f"elbow.{side}"] - S0)
    L2 = np.linalg.norm(j[f"wrist.{side}"] - j[f"elbow.{side}"])
    hand_off = 0.45 * b.d["hand_s"] + 0.02 * b.H
    T = np.asarray(hand_target, float)
    W = T.copy()
    for _ in range(3):  # wrist = hand center pulled back along the forearm
        d = W - S
        dist = min(np.linalg.norm(d), (L1 + L2) * 0.999)
        u = normalize(d)
        cos_a = np.clip((L1 ** 2 + dist ** 2 - L2 ** 2) / (2 * L1 * dist), -1, 1)
        a = math.acos(cos_a)
        pv = np.asarray(pole, float) - np.dot(pole, u) * u
        v = normalize(pv) if np.linalg.norm(pv) > 1e-6 else normalize(np.cross(u, [0, 1, 0]))
        E = S + L1 * (math.cos(a) * u + math.sin(a) * v)
        Wd = S + u * dist
        fdir = normalize(Wd - E)
        W = T - fdir * hand_off
    up_rest = normalize(j[f"elbow.{side}"] - S0)
    fo_rest = normalize(j[f"wrist.{side}"] - j[f"elbow.{side}"])
    # world rotation of upper arm (includes chest rotation) -> local relative to chest
    R_up_world = rot_between(chest_R @ up_rest, E - S) @ chest_R
    R_up = chest_R.T @ R_up_world
    R_fo = rot_between(fo_rest, R_up_world.T @ fdir)
    return {f"upper_arm.{side}": to_euler_deg(R_up), f"forearm.{side}": to_euler_deg(R_fo)}


def landmark(b, shell, name, side):
    """World-space hand-center targets around the body (rest pose)."""
    H = b.H
    d = b.d
    sx = 1 if side == "L" else -1
    hs = b.d["hand_s"]
    R = d["head_r"]
    if name == "hip":
        z = d["hip_z"] + 0.12 * H
        x = sx * (shell.half_width(min(z, shell.top - 1e-3)) + 0.40 * hs + 0.012 * H)
        return np.array([x, 0.02 * H, z])
    def clear_torso(y, z):
        # round / broad chests can stick out further than the face: keep the hand in front of them
        zz = min(z - 0.9 * hs, shell.top - 1e-3)
        if zz <= shell.hem:
            return y
        return min(y, float(shell.front_y(0.0, zz)) - 0.55 * hs - 0.03 * H)
    if name == "chin":
        z = d["head_cz"] - 0.78 * R
        return np.array([sx * 0.10 * R, clear_torso(-(R * 0.86 + 0.40 * hs), z), z])
    if name == "mouth_front":
        z = d["head_cz"] - 0.55 * R
        return np.array([sx * 0.05 * R, clear_torso(-(R + 0.55 * hs + 0.10 * H), z - 0.06 * H), z])
    if name == "chest_front":
        z = d["torso_top"] - 0.40 * d["torso_h"]
        return np.array([sx * 0.08 * H, float(shell.front_y(0.0, z)) - 0.30 * H, z])
    if name == "face":
        return np.array([sx * 0.15 * R, -(R * 0.95 + 0.30 * hs), d["head_cz"] - 0.05 * R])
    if name == "above_head":
        return np.array([sx * 0.55 * R, -0.05 * H, d["head_top"] + 0.15 * H])
    if name == "wave":
        return np.array([sx * (R + 0.45 * H), -0.10 * H, d["head_cz"] + 0.15 * H])
    raise ValueError(name)
