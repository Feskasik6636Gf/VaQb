"""ШАБЛОН новой локации (пример — кухня, утро). Скопируй в worldforge/rooms/<id>.py, поменяй и запеки:
    python tools/make_world.py <id> --preview     # кадры-проверка
    python tools/make_world.py <id>               # запекание → public/worlds/<id>/

Координаты как в сцене (Three.js): x вправо, y вверх, z к камере, метры. Камера обычно стоит у z = D1 и смотрит в -z.
Правила стиля (references/WORLDS.md): ≥12 предметов в общем плане; есть источник света (окно с солнцем / лампы);
детали на всех видимых стенах (постеры, полки, часы); 3 плана глубины; тёплые насыщенные цвета; мягкие фаски.
Места, где стоят персонажи, оставляй пустыми и пиши их в docstring.
"""
import math
import random

from .. import kit as K
from ..kit import box, cyl, mat, plane, sphere, tube
from . import common as C

W, D0, D1, H = 8.0, -6.0, 3.0, 3.2                      # ширина, задняя стена, передняя стена, высота
WIN = {"wall": "back", "at": 1.5, "w": 1.6, "y0": 1.2, "y1": 2.5}   # окно: стена back|front|left|right, центр, размер


def counter(x0, x1, z):
    """Кухонный гарнитур вдоль задней стены: тумбы, столешница, шкафчики сверху."""
    body = mat("#F4F1EA", 0.5, name="kitchen_white")
    top = mat("#C9A06A", 0.45, var=0.08, var_scale=4, name="worktop")
    handle = mat("#3A3D46", 0.4, metal=0.6, name="handle_dark")
    n = int((x1 - x0) / 0.6)
    for i in range(n):
        x = x0 + 0.3 + i * 0.6
        box("cab", (x, 0.45, z), (0.58, 0.9, 0.6), body, bevel=0.01)
        box("cab_handle", (x, 0.78, z + 0.31), (0.3, 0.02, 0.02), handle, bevel=0.005)
        if i % 3 != 1:   # верхние шкафчики (над окном — нет)
            box("cab_top", (x, 2.1, D0 + 0.18), (0.58, 0.7, 0.34), mat("#9FD1B8", 0.5, name="kitchen_mint"), bevel=0.01)
    box("worktop", ((x0 + x1) / 2, 0.92, z + 0.02), (x1 - x0, 0.04, 0.64), top, bevel=0.008)
    # плита, мойка, чайник, посуда
    box("stove", (x0 + 0.9, 0.95, z), (0.56, 0.02, 0.5), mat("#2E3350", 0.3, name="stove"), bevel=0.004)
    for dx, dz in ((-0.13, -0.1), (0.13, -0.1), (-0.13, 0.12), (0.13, 0.12)):
        cyl("burner", (x0 + 0.9 + dx, 0.965, z + dz), 0.08, 0.01, mat("#4A4E5A", 0.4, name="burner"), seg=20, bevel=0)
    cyl("pot", (x0 + 0.77, 1.05, z - 0.1), 0.12, 0.18, mat("#E8574A", 0.3, name="pot_red"), seg=24)
    box("sink", (x0 + 2.1, 0.935, z), (0.5, 0.01, 0.4), mat("#D9DCE2", 0.2, metal=0.8, name="steel"), bevel=0.004)
    tube("tap", [(x0 + 2.1, 0.94, z - 0.25), (x0 + 2.1, 1.25, z - 0.25), (x0 + 2.1, 1.25, z - 0.08)], 0.018, mat("#D9DCE2", 0.2, metal=0.8, name="steel"))
    sphere("kettle", (x0 + 3.0, 1.06, z), 0.13, mat("#3F7FD9", 0.3, name="kettle"), scale=(1, 0.9, 1), seg=20)


def build(tex_dir):
    K.reset()
    rnd = random.Random(1)
    # 1) коробка комнаты: стены (с проёмами окон), пол с досками/плиткой, потолок
    wall = mat("#F6E3C8", 0.85, var=0.04, var_scale=1.5, name="wall")
    floor = K.tiles_mat("#E8D9C0", "#D9C7A8", "#B8A88C", size=0.4, name="floor")
    xa, xb = C.shell(W, D0, D1, H, wall, floor, mat("#FBF5EC", 0.9, name="ceiling"), windows=[WIN])
    C.wainscot(xa, xb, D0, D1, 0.9, mat("#E9C99A", 0.6, name="wainscot"), walls=("left", "right", "front"))
    wi = C.window_frames(WIN, xa, xb, D0, D1, curtains="#F2B233")
    # 2) крупная мебель — задаёт планы глубины
    counter(xa + 0.2, xa + 4.4, D0 + 0.32)
    box("fridge", (xb - 0.5, 0.95, D0 + 0.4), (0.75, 1.9, 0.7), mat("#F4F1EA", 0.35, name="fridge"), bevel=0.04, seg=3)
    box("fridge_handle", (xb - 0.8, 1.2, D0 + 0.77), (0.03, 0.5, 0.04), mat("#B8BDC8", 0.3, metal=0.7, name="steel2"), bevel=0.01)
    wood = mat("#B9874F", 0.5, var=0.08, var_scale=3, name="table_wood")
    box("table", (0.5, 0.74, -2.6), (1.6, 0.05, 1.0), wood, bevel=0.015)
    for sx in (-1, 1):
        for sz in (-1, 1):
            box("table_leg", (0.5 + sx * 0.7, 0.36, -2.6 + sz * 0.4), (0.06, 0.72, 0.06), wood, bevel=0.008)
    C.chair_wood(0.0, -3.4, rot=math.pi, color="#8C5E3C", seat="#E8574A")
    C.chair_wood(1.0, -3.4, rot=math.pi, color="#8C5E3C", seat="#3F7FD9")
    # 3) мелочи — «жизнь»: посуда, фрукты, цветы, магниты, коврик
    cyl("bowl", (0.4, 0.8, -2.6), 0.18, 0.08, mat("#F2B233", 0.35, name="bowl"), r2=0.12, seg=24)
    for k in range(4):
        sphere("fruit", (0.33 + (k % 2) * 0.13, 0.86 + 0.03 * (k // 2), -2.6 + (k // 2) * 0.06), 0.06, mat(["#E8574A", "#7ED17A"][k % 2], 0.4), seg=14)
    C.mug((0.95, 0.77, -2.4), "#46B37B")
    for k in range(4):
        box("magnet", (xb - 0.6 + (k % 2) * 0.15, 1.4 + (k // 2) * 0.2, D0 + 0.76), (0.08, 0.08, 0.01), mat(C.PALETTE[k], 0.5), bevel=0)
    C.rug((0.5, 0, -2.6), 2.4, 1.8, "#9B6BD3", border="#F2B233")
    C.plant((WIN["at"] - 0.5, 1.2, D0 + 0.12), 0.45)
    C.plant((xb - 0.4, 0, -1.2), 1.2, big=True)
    # 4) стены: постеры (рисуются кодом через PIL), часы, полка
    def recipe(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(255, 247, 232))
        d.text((30, 30), "БЛИНЫ", font=font(70, "Nunito"), fill=(232, 87, 74), stroke_width=2, stroke_fill=(232, 87, 74))
        for i in range(5):
            d.line([30, 140 + i * 40, img.width - 30, 140 + i * 40], fill=(180, 170, 150), width=4)
    C.poster("recipe", (xa + 0.02, 1.8, -2.4), 0.6, 0.8, recipe, tex_dir, facing="x", frame="#8C5E3C")
    C.clock((xa + 0.01, 2.6, -1.0), facing="x", r=0.2)
    C.door((xb, 0, 1.4), facing="-x", w=0.95, color="#B97A4E")
    lamp = C.pendant(0.5, H, -2.6, drop=0.8, shade="#E8574A")
    # 5) свет: солнце (направление полёта лучей), небо, лампы. outside — вид за окном в ролике.
    return {
        "name": "_template", "tone": {"exposure": -0.2, "contrast": 1.1, "sat": 1.12}, "bounds": [xa, 0, D0, xb, H, D1],
        "sun": {"dir": [-0.3, -0.45, 0.84], "color": "#FFC98E", "strength": 7.0, "angle": 2.5},
        "sky": {"color": "#F2D9C4", "strength": 0.8},
        "windows": [wi], "lamps": [], "outside": "morning",
        "points": [{"p": [lamp[0], lamp[1], lamp[2]], "w": 40, "color": "#FFD9A0", "r": 0.1}],
        "areas": [{"p": [0, H - 0.1, -1.0], "target": [0, 0, -1.0], "size": [2.0, 2.0], "w": 80, "color": "#FFF1DC"}],
    }
