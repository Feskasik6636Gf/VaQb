# -*- coding: utf-8 -*-
"""Новый персонаж в фирменном облике (те же модели, что Тоби/Санни/Хейл/Финн) — из описания JSON.

  python tools/make_character.py chars/lena.json [chars/max.json ...]   # свои описания (формат: references/CHARACTERS.md)
  python tools/make_character.py --preset toby                         # перевыпустить готового героя (charforge/presets)
  python tools/make_character.py --random 6 --seed 11                  # случайные для толпы: crowd_r11_01 …
  python tools/make_character.py --check chars/lena.json               # только проверить описание (без Blender)

Что делает: Blender (charforge) строит модель → GLB со скелетом + лица по 15 эмоциям → сжатие meshopt →
public/characters/<id>/ и public/characters/index.json. В сцене: <Person look={{...LOOKS.hero, model: '<id>'}} … />.
Нужен Blender 4.2+ (blender.org → Download → 4.2 LTS). Путь: переменная BLENDER или blender в PATH;
на Windows/Mac ищется в стандартных папках сам. Pillow в Python Blender ставится сам при первом запуске.
"""
import glob
import json
import os
import random
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CF = os.path.join(PROJ, "charforge")
PUB = os.path.join(PROJ, "public", "characters")
TMP = os.path.join(PROJ, ".tmp", "chars")
WIN = os.name == "nt"

ALLOWED = {
    "hair.style": ["feather", "zigzag", "side_part", "messy", "swept", "spiky", "quiff", "curtains", "long", "long_wavy",
                   "bob", "ponytail", "bun", "pigtails", "buzz", "balding", "curly", "bald"],
    "top.type": ["tshirt", "hoodie", "sweater", "shirt", "polo"],
    "outer.type": ["vest", "jacket"],
    "bottom.type": ["pants", "jeans", "wide_pants", "joggers", "shorts", "skirt"],
    "shoes.type": ["sneaker", "boot"],
    "accessories.type": ["glasses", "beanie", "cap", "headphones", "hair_clip", "watch", "backpack", "scarf", "necklace"],
}


def check(spec, name):
    err = []
    def need(path, val):
        if val is not None and val not in ALLOWED[path]:
            err.append(f"{name}: {path} = «{val}» — нет такого. Можно: {', '.join(ALLOWED[path])}")
    need("hair.style", spec.get("hair", {}).get("style"))
    o = spec.get("outfit", {})
    if "top" not in o:
        err.append(f"{name}: нет outfit.top")
    for k in ("top", "outer", "bottom", "shoes"):
        if k in o:
            need(f"{k}.type", o[k].get("type"))
    for a in spec.get("accessories", []):
        need("accessories.type", a.get("type"))
    if sum(a.get("type") in ("beanie", "cap") for a in spec.get("accessories", [])) > 1:
        err.append(f"{name}: больше одного головного убора")
    if spec.get("body", {}).get("build", "lanky") != "lanky":
        err.append(f"{name}: body.build должен быть «lanky» (фирменное телосложение)")
    return err


def normalize(spec):
    """Фирменный облик: телосложение lanky, белая кожа, поза покоя ставится при экспорте."""
    spec = dict(spec)
    spec["body"] = dict(spec.get("body", {}), build="lanky")
    spec.setdefault("skin", "porcelain")
    spec.setdefault("face", {"blush": False})
    spec.setdefault("accessories", [])
    spec.setdefault("seed", random.Random(spec.get("name", "x")).randint(1, 9999))
    return spec


def find_blender():
    cands = [os.environ.get("BLENDER"), shutil.which("blender")]
    if WIN:
        cands += sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender*\blender.exe"), reverse=True)
    elif sys.platform == "darwin":
        cands += ["/Applications/Blender.app/Contents/MacOS/Blender"]
    else:
        cands += sorted(glob.glob("/opt/blender*/blender"), reverse=True)
    for c in cands:
        if c and os.path.exists(c):
            return c
    return None


def blender_python(bl):
    r = subprocess.run([bl, "-b", "--factory-startup", "--python-expr", "import sys;print('PY='+sys.executable)"],
                       capture_output=True, text=True)
    for line in r.stdout.splitlines():
        if line.startswith("PY="):
            return line[3:].strip()
    return None


def ensure_pillow(bl):
    r = subprocess.run([bl, "-b", "--factory-startup", "--python-expr", "import PIL"], capture_output=True, text=True)
    if "ModuleNotFoundError" not in (r.stdout + r.stderr):
        return True
    py = blender_python(bl)
    if not py:
        return False
    print("Ставлю Pillow в Python Blender (один раз) …")
    subprocess.run([py, "-m", "ensurepip"], capture_output=True)
    r = subprocess.run([py, "-m", "pip", "install", "-q", "pillow"])
    if r.returncode:     # нет прав на папку Blender → в пользовательскую
        r = subprocess.run([py, "-m", "pip", "install", "-q", "--user", "pillow"])
    return r.returncode == 0


def main():
    argv = sys.argv[1:]
    if not argv:
        print(__doc__); sys.exit(1)
    os.makedirs(TMP, exist_ok=True)
    specs = []           # (id, path)
    only_check = "--check" in argv
    argv = [a for a in argv if a != "--check"]
    if "--preset" in argv:
        i = argv.index("--preset")
        for name in argv[i + 1].split(","):
            hits = glob.glob(os.path.join(CF, "presets", "*", name + ".json"))
            if not hits:
                print("Нет пресета", name); sys.exit(1)
            specs.append((name, hits[0]))
    elif "--random" in argv:
        sys.path.insert(0, os.path.join(CF, "cli"))
        import make_crowd
        n = int(argv[argv.index("--random") + 1])
        seed = int(argv[argv.index("--seed") + 1]) if "--seed" in argv else random.randint(1, 999)
        rng = random.Random(seed)
        for k in range(n):
            cid = f"crowd_r{seed}_{k + 1:02d}"
            p = os.path.join(TMP, cid + ".json")
            json.dump(make_crowd.make(k, rng), open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            specs.append((cid, p))
    else:
        for p in argv:
            cid = os.path.splitext(os.path.basename(p))[0].lower().replace(" ", "_")
            specs.append((cid, p))

    errs, ready = [], []
    for cid, p in specs:
        spec = json.load(open(p, encoding="utf-8"))
        errs += check(spec, cid)
        out = os.path.join(TMP, cid + ".json")
        if os.path.abspath(out) != os.path.abspath(p):
            json.dump(normalize(spec), open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        ready.append((cid, out))
    if errs:
        print("Описание с ошибками:"); [print(" -", e) for e in errs]; sys.exit(1)
    if only_check:
        print("Описания в порядке:", ", ".join(c for c, _ in ready)); return

    bl = find_blender()
    if not bl:
        print("Не найден Blender. Поставь Blender 4.2 LTS (blender.org/download/lts/4-2) и запусти ещё раз;"
              " если стоит не в стандартной папке — задай путь: set BLENDER=C:\\путь\\blender.exe"); sys.exit(1)
    if not ensure_pillow(bl):
        print("Не удалось поставить Pillow в Python Blender."); sys.exit(1)
    exp = os.path.join(TMP, "export")
    cmd = [bl, "-b", "--factory-startup", "-P", os.path.join(CF, "cli", "export_web.py"), "--", exp] + \
          [p for _, p in ready] + ["--subdiv", "0", "--face", "512"]
    print(f"Blender строит {len(ready)} перс. (≈15 с на каждого) …")
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    done = [l for l in r.stdout.splitlines() if l.startswith("[export_web]")]
    for l in done:
        print(" ", l)
    if r.returncode or len(done) < len(ready):
        print(r.stdout[-3000:], r.stderr[-3000:]); print("Blender не собрал всех персонажей — см. ошибку выше."); sys.exit(1)

    os.makedirs(PUB, exist_ok=True)
    for cid, _ in ready:
        src, dst = os.path.join(exp, cid), os.path.join(PUB, cid)
        if os.path.isdir(dst):
            shutil.rmtree(dst)
        os.makedirs(dst)
        shutil.copytree(os.path.join(src, "face"), os.path.join(dst, "face"))
        shutil.copy(os.path.join(src, "char.json"), dst)
        z = subprocess.run(["npx", "gltf-transform", "meshopt", os.path.join(src, "model.glb"), os.path.join(dst, "model.glb")],
                           cwd=PROJ, capture_output=True, text=True, shell=WIN)
        if z.returncode:      # без сжатия тоже работает, просто файл в ~5 раз больше
            shutil.copy(os.path.join(src, "model.glb"), dst)
            print(f"  {cid}: сжатие не удалось ({z.stderr.strip()[-200:]}), положил без сжатия")
    idx = os.path.join(PUB, "index.json")
    ids = json.load(open(idx)) if os.path.exists(idx) else []
    ids = sorted(set(ids) | {c for c, _ in ready})
    json.dump(ids, open(idx, "w"), indent=1)
    print("Готово:", ", ".join(c for c, _ in ready))
    print("В сцене: <Person look={{...LOOKS.hero, model: '%s'}} … />   Проверка: node tools/stills.mjs Gallery 13 out/chars 0.5" % ready[0][0])


if __name__ == "__main__":
    main()
