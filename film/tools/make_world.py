# -*- coding: utf-8 -*-
"""Новая локация в фирменном «запечённом» стиле (как класс, спальня, коридор …): Blender строит комнату из
деталей worldforge, Cycles запекает мягкий свет (тени, отражённый свет, солнечные пятна) в одну текстуру.

  python tools/make_world.py cafe --preview            # быстрый кадр-проверка (≈1–3 мин): out/worlds/cafe_*.png
  python tools/make_world.py cafe --preview --cam 0,1.7,3 0,1.2,-4 46   # свой ракурс (позиция, куда смотрит, угол)
  python tools/make_world.py cafe                      # запечь (≈8–15 мин на 4 ядрах) → public/worlds/cafe/
  python tools/make_world.py cafe --quick              # черновое запекание 2048/16 (≈2–4 мин) — для проверки света
  python tools/make_world.py cafe --retone --exposure -0.1 --contrast 1.08 --sat 1.1   # ярче/темнее без перезапекания
  python tools/make_world.py --list                    # какие локации есть
  python tools/make_world.py bedroom --mood night      # та же комната в другом свете → public/worlds/bedroom_night/
        время суток: day | morning | sunset | evening | night (луна + ночник, потолочные лампы выключены)
        в сцене: <Bedroom mood="night"/> или <BakedWorld id="bedroom" mood="night"/>; персонажам — Stage light из moodLight
После запекания сам запускается tools/world_grade.py: подгоняет яркость/насыщенность мира под планку эталона
(без «молочной дымки» и пересвета). Проверить все локации: python tools/world_grade.py --check

Описание локации — файл worldforge/rooms/<id>.py с функцией build(tex_dir) (шаблон: worldforge/rooms/_template.py,
правила и детали — references/WORLDS.md). В сцене: <BakedWorld id="cafe" /> (src/engine/Baked.tsx).
Нужен Blender 4.2+ (как для персонажей). Pillow в Python Blender ставится сам.
"""
import json
import os
import shutil
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJ, "tools"))
from make_character import WIN, ensure_pillow, find_blender  # noqa: E402

WF = os.path.join(PROJ, "worldforge")
PUB = os.path.join(PROJ, "public", "worlds")
TMP = os.path.join(PROJ, ".tmp", "worlds")
OUT = os.path.join(PROJ, "out", "worlds")


def opt(argv, k, default, cast=str):
    if k in argv:
        i = argv.index(k)
        v = cast(argv[i + 1])
        del argv[i:i + 2]
        return v
    return default


def rooms():
    return sorted(f[:-3] for f in os.listdir(os.path.join(WF, "rooms")) if f.endswith(".py") and not f.startswith("_") and f != "common.py")


def run(cmd, tag):
    t = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    ok = tag in r.stdout
    if not ok:
        tail = "\n".join(l for l in (r.stdout + r.stderr).splitlines() if "Fra:" not in l)[-3000:]
        print(tail)
    return ok, time.time() - t


def grade(rid):
    """Автокалибровка яркости по кадрам (tools/world_grade.py): мир не должен выходить пересвеченным и блёклым."""
    print("Калибровка яркости (world_grade) …")
    r = subprocess.run([sys.executable, os.path.join(PROJ, "tools", "world_grade.py"), rid], cwd=PROJ, shell=False)
    if r.returncode:
        print("  ВНИМАНИЕ: локация не попала в планку яркости даже после поправки — уменьши солнце/лампы или "
              "затемни светлые материалы (пол, стены) в worldforge/rooms/%s.py и перепеки." % rid)



def to_webp(d):
    """Карта света в WebP (качество 88, то же разрешение): в 2–2,5 раза легче JPG — скил и проект укладываются в лимит."""
    j = os.path.join(d, "lightmap.jpg")
    try:
        from PIL import Image
        Image.open(j).save(os.path.join(d, "lightmap.webp"), "WEBP", quality=88, method=6)
    except Exception as e:
        print("WebP не получился, остаётся JPG:", e); return
    wj = os.path.join(d, "world.json"); i = json.load(open(wj, encoding="utf-8")); i["lightmap"] = "lightmap.webp"
    json.dump(i, open(wj, "w", encoding="utf-8"), indent=1, ensure_ascii=False); os.remove(j)

def main():
    argv = sys.argv[1:]
    if not argv:
        print(__doc__); sys.exit(1)
    if "--list" in argv:
        have = json.load(open(os.path.join(PUB, "index.json"))) if os.path.exists(os.path.join(PUB, "index.json")) else []
        for r in rooms():
            print(f"  {r:18s} {'запечена' if r in have else 'не запечена (python tools/make_world.py ' + r + ')'}")
        return
    preview, quick, retone = "--preview" in argv, "--quick" in argv, "--retone" in argv
    argv = [a for a in argv if a not in ("--preview", "--quick", "--retone")]
    mood = opt(argv, "--mood", None)
    mood_args = ["--mood", mood] if mood else []
    cam = None
    if "--cam" in argv:
        i = argv.index("--cam"); cam = argv[i + 1:i + 4]; del argv[i:i + 4]
    spp = opt(argv, "--spp", 16 if quick else 48, int)
    size = opt(argv, "--size", 2048 if quick else 4096, int)
    tone = {k: opt(argv, "--" + k, None, float) for k in ("exposure", "contrast", "sat")}   # None = из файла локации ("tone")
    tone_args = [a for k, v in tone.items() if v is not None for a in ("--" + k, str(v))]
    rid = argv[0]
    if rid not in rooms():
        print(f"Нет локации «{rid}». Создай worldforge/rooms/{rid}.py по шаблону _template.py. Есть: {', '.join(rooms())}"); sys.exit(1)

    bl = find_blender()
    if not bl:
        print("Не найден Blender. Поставь Blender 4.2 LTS (blender.org/download/lts/4-2); путь можно задать в BLENDER."); sys.exit(1)
    if not ensure_pillow(bl):
        print("Не удалось поставить Pillow в Python Blender."); sys.exit(1)
    cli = os.path.join(WF, "cli")

    if preview:
        os.makedirs(OUT, exist_ok=True)
        if cam:
            cams = [cam]
        else:   # два стандартных ракурса: от зрителя вглубь и из угла
            cams = ["front", "corner"]
        for k, c in enumerate(cams):
            out = os.path.join(OUT, f"{rid}{'_' + mood if mood else ''}_{k + 1}.png")
            extra = c if isinstance(c, list) else ["auto", c]
            ok, dt = run([bl, "-b", "--factory-startup", "-P", os.path.join(cli, "world_preview.py"), "--", rid, out, str(min(spp, 24))] + extra + mood_args, "PREVIEW_OK")
            if not ok:
                print("Ошибка в описании локации — см. выше (строка в worldforge/rooms/%s.py)." % rid); sys.exit(1)
            print(f"  кадр {out}  ({dt:.0f} с)")
        print("Посмотри кадры: ≥12 предметов в общем плане, источник света (окно/лампа), детали на стенах, 3 плана глубины.")
        return

    base = rid
    if mood and mood != "day":
        rid = f"{rid}_{mood}"
    work = os.path.join(TMP, rid)
    if retone:
        if not os.path.exists(os.path.join(TMP, "_work_" + rid, "lightmap_dn.exr")):
            print("Сначала запеки локацию (без --retone)."); sys.exit(1)
        cur = json.load(open(os.path.join(work, "world.json"))).get("tone", {})
        t = {k: (tone[k] if tone[k] is not None else cur.get(k, d)) for k, d in (("exposure", -0.2), ("contrast", 1.1), ("sat", 1.12))}
        ok, _ = run([bl, "-b", "--factory-startup", "-P", os.path.join(cli, "retone_world.py"), "--", TMP, rid] +
                    [a for k, v in t.items() for a in ("--" + k, str(v))], "RETONE_OK")
        if not ok:
            sys.exit(1)
        os.makedirs(os.path.join(PUB, rid), exist_ok=True)
        for f in ("lightmap.jpg", "world.json"):
            shutil.copy(os.path.join(work, f), os.path.join(PUB, rid, f))
        to_webp(os.path.join(PUB, rid))
        print("Перетонировано:", os.path.join(PUB, rid))
        grade(rid); return

    print(f"Blender строит и запекает «{rid}» ({size}px, {spp} проходов; на 4 ядрах ≈ {'2–4' if quick else '8–15'} мин) …")
    ok, dt = run([bl, "-b", "--factory-startup", "-P", os.path.join(cli, "build_world.py"), "--", base, TMP,
                  "--size", str(size), "--spp", str(spp)] + tone_args + mood_args, "WORLD_OK")
    if not ok:
        print("Запекание не удалось — см. ошибку выше."); sys.exit(1)
    dst = os.path.join(PUB, rid)
    shutil.rmtree(dst, ignore_errors=True)
    os.makedirs(dst)
    for f in ("lightmap.jpg", "world.json"):
        shutil.copy(os.path.join(work, f), dst)
    to_webp(dst)
    z = subprocess.run(["npx", "gltf-transform", "meshopt", os.path.join(work, "model.glb"), os.path.join(dst, "model.glb")],
                       cwd=PROJ, capture_output=True, text=True, shell=WIN)
    if z.returncode:
        shutil.copy(os.path.join(work, "model.glb"), dst)
        print("  сжатие не удалось, положил без сжатия")
    idx = os.path.join(PUB, "index.json")
    ids = json.load(open(idx)) if os.path.exists(idx) else []
    json.dump(sorted(set(ids) | {rid}), open(idx, "w"), indent=1)
    grade(rid)
    mb = sum(os.path.getsize(os.path.join(dst, f)) for f in os.listdir(dst)) / 1e6
    print(f"Готово за {dt / 60:.1f} мин: public/worlds/{rid}/ ({mb:.1f} МБ)")
    print(f'В сцене: <BakedWorld id="{rid}" />   Проверка: node tools/stills.mjs Gallery 2 out/w 0.5 (или кадр фильма с этой локацией)')


if __name__ == "__main__":
    main()
