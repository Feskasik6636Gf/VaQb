"""Character production run: spec -> build -> geometry QA -> renders -> image QA -> report.

  blender -b --factory-startup -P cli/make_character.py -- presets/characters/mira.json [more.json ...]
  blender -b --factory-startup -P cli/make_character.py -- --random 5 --seed 100
options:
  --out DIR        output folder (default out/)
  --quality Q      preview | final   (default preview)
  --no-post        skip the film post-process
  --no-expr        skip the expression sheet
  --poses a,b,c    extra poses to QA (geometry only), default: rest
  --look v1|v2|v2s visual quality profile (default v1 = original look; v2s = v2 + render-time smoothing)

Per character it writes  DIR/<name>/turnaround.png, closeup.png, expressions.png,
qa_report.json, qa_report.md   and exits with code 1 if any character fails QA.
"""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from charforge import builder, post, qa, stage, style  # noqa: E402
from charforge.randomize import random_spec  # noqa: E402

QUALITY = {
    "preview": dict(samples=14, panel=(420, 640), close=(420, 420), expr=(300, 300)),
    "final": dict(samples=48, panel=(900, 1350), close=(900, 900), expr=(560, 560)),
}
VIEWS = [("front", 0), ("3/4", 35), ("side", 90), ("back", 180), ("3/4 back", 225)]
EXPRESSION_SHEET = ["neutral", "happy", "laughing", "sad", "angry", "surprised", "nervous", "smug",
                    "embarrassed", "sleepy", "determined", "crying"]


def _font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _sheet(paths, labels, cols, title=None):
    ims = [Image.open(p).convert("RGB") for p in paths]
    w, h = ims[0].size
    rows = math.ceil(len(ims) / cols)
    top = int(h * 0.09) if title else 0
    lab = max(16, int(w * 0.055))
    s = Image.new("RGB", (w * cols, h * rows + top), (236, 238, 242))
    d = ImageDraw.Draw(s)
    if title:
        d.text((int(w * 0.05), int(top * 0.2)), title, fill=(28, 24, 56), font=_font(int(top * 0.55)))
    f = _font(lab)
    for i, (im, t) in enumerate(zip(ims, labels)):
        x, y = (i % cols) * w, top + (i // cols) * h
        s.paste(im, (x, y))
        d.text((x + int(w * 0.04), y + int(h * 0.02)), t, fill=(28, 24, 56), font=f)
    return s


def _head_box(ch):
    """Box around the posed head (follows head turns / nods)."""
    b = ch.body
    R = b.d["head_r"]
    pb = ch.rig.pose.bones["head"]
    h = np.array(ch.rig.matrix_world @ pb.head)
    t = np.array(ch.rig.matrix_world @ pb.tail)
    jh, jt = b.j["head"][2], b.j["head_tip"][2]
    c = h + (t - h) * ((b.d["head_cz"] - jh) / (jt - jh))
    return c - [R * 1.45, R * 1.45, R * 1.3], c + [R * 1.45, R * 1.45, R * 1.2]


def render_set(ch, outdir, q, do_post=True, do_expr=True):
    cfg = QUALITY[q]
    results, files = [], {}
    cam = stage.camera()
    mn, mx = ch.bbox()
    # turnaround
    stage.render_settings(samples=cfg["samples"], res=cfg["panel"])
    paths = []
    for label, yaw in VIEWS:
        ch.rig.rotation_euler.z = math.radians(yaw)
        bpy.context.view_layer.update()
        mn, mx = ch.bbox()
        stage.frame_camera(cam, mn, mx, pitch_deg=5, aspect=cfg["panel"][0] / cfg["panel"][1], margin=1.08)
        p = os.path.join(outdir, f"view_{yaw:03d}.png")
        stage.render(p)
        results += qa.image_checks(p)
        if label == "front":
            results.append(qa.frame_check(ch, cam))
        if do_post:
            post.process(p)
        paths.append(p)
    ch.rig.rotation_euler.z = 0
    bpy.context.view_layer.update()
    sheet = _sheet(paths, [v[0] for v in VIEWS], cols=len(VIEWS), title=ch.spec.get("name", "Character"))
    files["turnaround"] = os.path.join(outdir, "turnaround.png")
    sheet.save(files["turnaround"])
    for p in paths:
        os.remove(p)

    # close-up (3/4) of the head
    stage.render_settings(samples=cfg["samples"], res=cfg["close"])
    ch.rig.rotation_euler.z = math.radians(20)
    bpy.context.view_layer.update()
    hmn, hmx = _head_box(ch)
    stage.frame_camera(cam, hmn, hmx, pitch_deg=3, aspect=1, margin=1.0, lens=70)
    files["closeup"] = os.path.join(outdir, "closeup.png")
    stage.render(files["closeup"])
    results += qa.image_checks(files["closeup"])
    if do_post:
        post.process(files["closeup"], bloom=0.15)

    # expression sheet (face decal swapped in place, same camera)
    if do_expr:
        stage.render_settings(samples=max(8, cfg["samples"] // 2), res=cfg["expr"])
        ch.rig.rotation_euler.z = math.radians(10)
        bpy.context.view_layer.update()
        hmn, hmx = _head_box(ch)
        stage.frame_camera(cam, hmn, hmx, pitch_deg=2, aspect=1, margin=1.0, lens=70)
        eps = []
        base_expr = ch.meta["expression"]
        for e in EXPRESSION_SHEET:
            builder.set_expression(ch, e)
            p = os.path.join(outdir, f"expr_{e}.png")
            stage.render(p)
            eps.append(p)
        builder.set_expression(ch, base_expr)
        files["expressions"] = os.path.join(outdir, "expressions.png")
        _sheet(eps, EXPRESSION_SHEET, cols=6, title=f"{ch.spec.get('name')} — expressions").save(files["expressions"])
        for p in eps:
            os.remove(p)
    ch.rig.rotation_euler.z = 0
    return results, files


def write_report(outdir, spec, geo, img, files, extra, elapsed):
    allr = geo + img + [r for _, rr in extra for r in rr]
    s = qa.summarize(allr)
    verdict = "PASS" if s["fail"] == 0 else "FAIL"
    rep = dict(name=spec.get("name"), verdict=verdict, summary={k: s[k] for k in ("total", "pass", "warn", "fail")},
               failed=s["failed"], warnings=s["warnings"], geometry=geo, images=img,
               extra_poses={p: rr for p, rr in extra}, files=files, seconds=round(elapsed, 1), spec=spec)
    with open(os.path.join(outdir, "qa_report.json"), "w") as f:
        json.dump(rep, f, indent=1, default=float)
    L = [f"# QA — {spec.get('name')}: **{verdict}**", "",
         f"{s['pass']} pass · {s['warn']} warn · {s['fail']} fail · {elapsed:.0f}s", ""]
    if s["failed"] or s["warnings"]:
        L += ["## Problems", "", "| status | check | part | value | limit | note |", "|---|---|---|---|---|---|"]
        for r in s["failed"] + s["warnings"]:
            L.append(f"| {r['status']} | {r['check']} | {r['part']} | {r['value']} | {r['limit']} | {r['note']} |")
        L.append("")
    L += ["## All checks (main pose)", "", "| check | part | status | value | limit |", "|---|---|---|---|---|"]
    for r in geo + img:
        L.append(f"| {r['check']} | {r['part']} | {r['status']} | {r['value']} | {r['limit']} |")
    for p, rr in extra:
        ss = qa.summarize(rr)
        L += ["", f"## Pose `{p}`: {ss['pass']} pass · {ss['warn']} warn · {ss['fail']} fail"]
        for r in ss["failed"] + ss["warnings"]:
            L.append(f"- {r['status']} {r['check']} {r['part']} {r['value']} {r['limit']} {r['note']}")
    L += ["", "## Files", ""] + [f"- {k}: `{os.path.basename(v)}`" for k, v in files.items()]
    with open(os.path.join(outdir, "qa_report.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    return verdict, s


def main(argv):
    out = "out"
    q = "preview"
    do_post, do_expr = True, True
    extra_poses = ["rest"]
    specs = []
    i = 0
    n_random, seed0 = 0, 1
    while i < len(argv):
        a = argv[i]
        if a == "--out":
            out = argv[i + 1]; i += 1
        elif a == "--quality":
            q = argv[i + 1]; i += 1
        elif a == "--no-post":
            do_post = False
        elif a == "--no-expr":
            do_expr = False
        elif a == "--poses":
            extra_poses = [p for p in argv[i + 1].split(",") if p]; i += 1
        elif a == "--random":
            n_random = int(argv[i + 1]); i += 1
        elif a == "--seed":
            seed0 = int(argv[i + 1]); i += 1
        elif a == "--look":
            style.set_look(argv[i + 1]); i += 1
        else:
            d = builder.load_spec(a)
            specs += d if isinstance(d, list) else [d]
        i += 1
    specs += [random_spec(seed0 + k) for k in range(n_random)]
    if not specs:
        print(__doc__)
        return 2
    os.makedirs(out, exist_ok=True)
    table = []
    for spec in specs:
        t0 = time.time()
        name = spec.get("name", "Character")
        od = os.path.join(out, name.replace(" ", "_"))
        os.makedirs(od, exist_ok=True)
        pose = spec.get("pose", "idle")
        pose_name = pose if isinstance(pose, str) else pose.get("preset", "")
        extra = []
        for p in extra_poses:          # geometry QA in additional poses (fresh build each)
            if p == pose_name:
                continue
            stage.reset_scene()
            chp = builder.build(dict(spec, pose=p), workdir=od)
            extra.append((p, qa.run(chp, pose_name=p)))
        stage.reset_scene()
        stage.studio()
        ch = builder.build(spec, workdir=od)
        geo = qa.run(ch, pose_name=pose_name)
        img, files = render_set(ch, od, q, do_post, do_expr)
        with open(os.path.join(od, "spec.json"), "w") as f:
            json.dump(spec, f, indent=1)
        verdict, s = write_report(od, spec, geo, img, files, extra, time.time() - t0)
        for fn in os.listdir(od):
            if fn.endswith(".png") and "_face" in fn:
                os.remove(os.path.join(od, fn))
        table.append((name, verdict, s))
        print(f"== {name}: {verdict}  {s['pass']} pass / {s['warn']} warn / {s['fail']} fail  ({time.time() - t0:.0f}s)")
        for r in s["failed"]:
            print("    FAIL", r["check"], r["part"], r["value"], r["limit"], r["note"])
    nfail = sum(1 for _, v, _ in table if v != "PASS")
    print(f"TOTAL: {len(table) - nfail}/{len(table)} characters passed QA")
    return 1 if nfail else 0


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    code = main(argv)
    sys.exit(code)
