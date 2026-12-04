"""Pose library. Rotations in degrees, armature-space XYZ euler, relative to rest.

Axes: +X = character's left, -Y = forward, +Z = up.
  arm forward   : rot X negative      | left arm out  : rot Y negative | right arm out: rot Y positive
  elbow forward : forearm rot X neg.  | head turn left: rot Z positive | nod down     : head rot X positive
  lean forward  : spine rot X positive| thigh forward : rot X negative | knee bend    : shin rot X positive
"""

POSES = {
    "rest": dict(bones={}, hands=("relaxed", "relaxed")),
    # flat-cartoon catalogue stance: arms hang close to the body, feet turned out
    # bind pose for web export (no bone rotations): poses are applied by the web player
    "rest": dict(bones={}, hands=("relaxed", "relaxed")),
    "stand": dict(bones={
        "upper_arm.L": [0, 7, 0], "upper_arm.R": [0, -7, 0],
        "forearm.L": [-4, 0, 0], "forearm.R": [-4, 0, 0],
        "thigh.L": [0, 0, 55], "thigh.R": [0, 0, -55],
    }, hands=("relaxed", "relaxed")),
    "idle": dict(bones={
        "head": [3, 0, 4], "neck": [2, 0, 0],
        "upper_arm.L": [2, -3, 0], "forearm.L": [-10, 0, 0], "hand.L": [0, 0, 6],
        "upper_arm.R": [0, 3, 0], "forearm.R": [-8, 0, 0], "hand.R": [0, 0, -6],
        "thigh.L": [0, -1.5, 0], "thigh.R": [0, 1.5, 0],
    }, hands=("relaxed", "relaxed")),
    "wave": dict(bones={
        "head": [-2, 0, -8], "spine": [0, 3, 0],
        "upper_arm.R": [-10, 105, 0], "forearm.R": [0, 48, 0], "hand.R": [0, 10, 0],
        "upper_arm.L": [0, -3, 0], "forearm.L": [-10, 0, 0],
    }, hands=("relaxed", "open"), expression="joy"),
    "point": dict(bones={
        "head": [0, 0, -10],
        "upper_arm.R": [-78, 0, -8], "forearm.R": [-8, 0, 0], "hand.R": [-8, 0, 0],
        "upper_arm.L": [0, -3, 0], "forearm.L": [-12, 0, 0],
    }, hands=("relaxed", "point"), expression="determined"),
    "cheer": dict(bones={
        "head": [-10, 0, 0], "chest": [-5, 0, 0],
        "upper_arm.L": [0, -138, 0], "forearm.L": [0, -14, 0],
        "upper_arm.R": [0, 138, 0], "forearm.R": [0, 14, 0],
    }, hands=("fist", "fist"), expression="laughing"),
    "think": dict(bones={
        "head": [-6, 0, 10], "neck": [0, 6, 0], "hand.R": [-25, 0, 0],
    }, ik={"R": dict(target="chin", pole=[-1, 0.4, -0.6]),
           "L": dict(target="chest_front", offset=[0.12, 0.04, -0.12], pole=[1, 0.5, -0.5])},
        hands=("relaxed", "fist"), expression="thinking"),
    "shrug": dict(bones={
        "head": [0, 10, 0], "chest": [0, 0, 0],
        "upper_arm.L": [-10, -28, 0], "forearm.L": [-70, 0, 35],
        "upper_arm.R": [-10, 28, 0], "forearm.R": [-70, 0, -35],
        "hand.L": [0, -40, 0], "hand.R": [0, 40, 0],
    }, hands=("open", "open"), expression="smug"),
    "hands_hips": dict(bones={
        "head": [-4, 0, 0], "thigh.L": [0, -4, 0], "thigh.R": [0, 4, 0],
        "hand.L": [0, 25, 0], "hand.R": [0, -25, 0],
    }, ik={"L": dict(target="hip", pole=[1, 0.6, 0.2]), "R": dict(target="hip", pole=[-1, 0.6, 0.2])},
        hands=("fist", "fist"), expression="determined"),
    "walk": dict(bones={
        "head": [2, 0, 0], "spine": [3, 0, 0],
        "thigh.L": [-24, 0, 0], "shin.L": [12, 0, 0], "foot.L": [8, 0, 0],
        "thigh.R": [16, 0, 0], "shin.R": [26, 0, 0], "foot.R": [-14, 0, 0],
        "upper_arm.L": [18, -3, 0], "forearm.L": [-14, 0, 0],
        "upper_arm.R": [-20, 3, 0], "forearm.R": [-24, 0, 0],
        "root_loc": [0, 0, -0.012],
    }, hands=("relaxed", "relaxed"), expression="happy"),
    "run": dict(bones={
        "head": [-4, 0, 0], "spine": [12, 0, 0],
        "thigh.L": [-55, 0, 0], "shin.L": [70, 0, 0], "foot.L": [0, 0, 0],
        "thigh.R": [28, 0, 0], "shin.R": [60, 0, 0], "foot.R": [20, 0, 0],
        "upper_arm.L": [40, -5, 0], "forearm.L": [-70, 0, 0],
        "upper_arm.R": [-50, 5, 0], "forearm.R": [-80, 0, 0],
        "root_loc": [0, 0, -0.03],
    }, hands=("fist", "fist"), expression="determined"),
    "sit": dict(bones={
        "head": [4, 0, 0], "spine": [4, 0, 0],
        "thigh.L": [-88, -3, 0], "shin.L": [86, 0, 0], "foot.L": [2, 0, 0],
        "thigh.R": [-88, 3, 0], "shin.R": [86, 0, 0], "foot.R": [2, 0, 0],
        "upper_arm.L": [-28, -4, 0], "forearm.L": [-48, 0, 0],
        "upper_arm.R": [-28, 4, 0], "forearm.R": [-48, 0, 0],
        "root_loc": "sit",
    }, hands=("relaxed", "relaxed"), expression="neutral"),
    "sad": dict(bones={
        "head": [20, 0, 0], "neck": [8, 0, 0], "chest": [6, 0, 0],
        "upper_arm.L": [4, -1, 0], "forearm.L": [-4, 0, 0],
        "upper_arm.R": [4, 1, 0], "forearm.R": [-4, 0, 0],
    }, hands=("relaxed", "relaxed"), expression="sad"),
    "phone": dict(bones={
        "head": [22, 0, 0], "neck": [8, 0, 0], "hand.R": [-24, 0, 8],
        "upper_arm.L": [0, -3, 0], "forearm.L": [-10, 0, 0],
    }, ik={"R": dict(target="chest_front", offset=[0.0, 0.05, 0.06], pole=[-1, 0.5, -0.6])},
        hands=("relaxed", "grip"), expression="neutral", prop=("phone", "R")),
    "sing": dict(bones={
        "head": [-8, 0, 0], "hand.R": [-22, 0, 0],
        "upper_arm.L": [-10, -40, 0], "forearm.L": [-20, 0, 0],
    }, ik={"R": dict(target="mouth_front", offset=[0.0, 0.0, -0.06], pole=[-1, 0.3, -0.8])},
        hands=("open", "grip"), expression="singing", prop=("mic", "R")),
}


def resolve_pose(name_or_dict):
    if isinstance(name_or_dict, dict):
        base = dict(POSES.get(name_or_dict.get("preset", "idle")))
        bones = dict(base.get("bones", {}))
        bones.update(name_or_dict.get("bones", {}))
        base["bones"] = bones
        for k in ("hands", "expression", "prop", "ik"):
            if k in name_or_dict:
                base[k] = name_or_dict[k]
        return base
    return dict(POSES.get(name_or_dict, POSES["idle"]))
