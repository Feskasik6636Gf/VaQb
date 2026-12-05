"""Декорации. Камера смотрит вдоль +Y, персонажи стоят на y≈2..9. Каждая функция строит мир и возвращает dict с опорными точками."""
import math, bpy
import engine as E
from engine import box, cyl, sphere, plane, sign

C = dict(grass=(0.36, 0.62, 0.26), grass2=(0.30, 0.52, 0.22), brick=(0.78, 0.38, 0.28), brick2=(0.88, 0.55, 0.38), concrete=(0.62, 0.62, 0.66),
         asphalt=(0.26, 0.27, 0.31), wood=(0.78, 0.55, 0.32), wood2=(0.55, 0.36, 0.2), white=(0.95, 0.94, 0.9), red=(0.8, 0.18, 0.15),
         blue=(0.2, 0.35, 0.75), orange=(1.0, 0.5, 0.05), yellow=(0.95, 0.8, 0.2), dark=(0.12, 0.12, 0.16), track=(0.72, 0.28, 0.2),
         hay=(0.9, 0.78, 0.35), mud=(0.33, 0.22, 0.12), sky=(0.5, 0.74, 0.95), glass=(0.6, 0.8, 0.9), green=(0.2, 0.55, 0.3), teal=(0.2, 0.6, 0.6))

def day(strength=0.7, sunE=2.4, top=(0.35, 0.6, 0.95), bot=(0.85, 0.9, 0.95), rot=(0.9, 0.2, 0.6)):
    E.world(top, bot, strength); E.sun(rot, sunE)

def night():
    E.world((0.03, 0.04, 0.12), (0.08, 0.09, 0.2), 0.7); E.sun((0.7, 0.2, 0.6), 0.5, (0.5, 0.6, 1.0))

def ground(color=None, size=200, y=40):
    return plane((0, y, 0), (size, size), color or C['grass'])

def tree(x, y, h=4, c=None):
    cyl((x, y, h * 0.3), 0.22, h * 0.6, C['wood2'], ol=0.02)
    sphere((x, y, h * 0.8), h * 0.38, c or C['green'], ol=0.04, sq=(1, 1, 0.9))
    return x, y

def house(x, y, w=8, d=6, h=4, wall=None, roof=None, door_x=0, sign_txt=None):
    wall = wall or C['brick2']; roof = roof or C['red']
    box((x, y, h / 2), (w, d, h), wall)
    box((x, y, h + 0.6), (w + 0.8, d + 0.8, 1.2), roof, ol=0.03)
    box((x + door_x, y - d / 2 - 0.02, 1.1), (1.2, 0.1, 2.2), C['wood2'], ol=0.02)
    for sx in (-w / 3, w / 3):
        box((x + sx, y - d / 2 - 0.02, 2.4), (1.3, 0.1, 1.2), C['glass'], ol=0.02)
    if sign_txt: sign(sign_txt, (x, y - d / 2 - 0.1, h - 0.5), 4.0, 0.7)

def fence(x0, x1, y, h=1.4, c=None):
    n = int(abs(x1 - x0) / 0.4)
    for i in range(n + 1):
        box((x0 + (x1 - x0) * i / n, y, h / 2), (0.1, 0.1, h), c or C['white'], ol=0.015)
    box(((x0 + x1) / 2, y, h * 0.8), (abs(x1 - x0), 0.06, 0.1), c or C['white'], ol=0.015)
    box(((x0 + x1) / 2, y, h * 0.35), (abs(x1 - x0), 0.06, 0.1), c or C['white'], ol=0.015)

def bleachers(x, y, w=18, rows=6, c=None):
    for r in range(rows):
        box((x, y + r * 0.9, 0.35 + r * 0.55), (w, 0.9, 0.7 + r * 0.55), c or (0.55, 0.57, 0.62) if r % 2 else (0.62, 0.64, 0.7), ol=0.025)

def hay(x, y, s=0.9):
    box((x, y, s / 2), (s * 1.6, s, s), C['hay'], ol=0.03); box((x, y - s * 0.51, s * .5), (s * 1.62, 0.02, 0.06), C['wood2'], ol=0)

def hoop(x, y, z=3.05):
    box((x, y, z + 0.5), (1.8, 0.08, 1.1), C['white'], ol=0.025)
    cyl((x, y - 0.4, z), 0.23, 0.04, C['orange'], rot=(0, 0, 0), seg=14, ol=0.01)
    cyl((x, y + 0.1, z / 2), 0.07, z, C['dark'], ol=0.02)

# ---------------- миры ----------------
def yard():
    """школьный двор: газон, школа, дорожка, склон справа (стартовая горка тележки)"""
    day(); ground()
    house(0, 20, 26, 8, 7, C['brick'], (0.5, 0.5, 0.55), sign_txt='LINCOLN MIDDLE')
    box((0, 6, 0.03), (40, 3.2, 0.06), C['concrete'], ol=0)                       # бетонная дорожка
    box((15, 14, 1.1), (13, 16, 2.2), C['grass2'], ol=0.02)                       # холм-платформа (верх z=2.2, x от 8.5)
    box((5.7, 8, 1.1), (6.96, 6, 0.1), C['concrete'], rot=(0, -0.322, 0), ol=0.02)  # бетонный спуск: x 2.4→9, z 0→2.2
    box((5.7, 8, 0.55), (6.96, 5.8, 1.0), C['grass2'], rot=(0, -0.322, 0), ol=0) if False else None
    for x in (-12, -7, 12, 17): tree(x, 14 + (x % 3), 5)
    fence(-20, -4, 11)
    return {}

def gym():
    """спортзал: паркет, стены, кольцо, скамья"""
    day(0.55, 1.2, (0.5, 0.55, 0.65), (0.7, 0.7, 0.75), (0.8, 0, 0.4))
    plane((0, 14, 0), (40, 34), C['wood'])
    for i in range(-8, 9): box((i * 2.2, 14, 0.015), (0.03, 34, 0.01), C['wood2'], ol=0)
    box((0, 26, 4.5), (40, 0.5, 9), (0.86, 0.82, 0.7)); box((-20, 14, 4.5), (0.5, 34, 9), (0.86, 0.82, 0.7)); box((20, 14, 4.5), (0.5, 34, 9), (0.86, 0.82, 0.7))
    box((0, 25.7, 1.0), (40, 0.1, 2), C['blue'], ol=0)
    box((0, -4, 9.2), (40, 40, 0.4), (0.55, 0.55, 0.6), ol=0)
    for x in (-12, 0, 12): box((x, 25.5, 7), (4, 0.2, 1.4), (0.95, 0.95, 0.85), emit=0.6, ol=0)
    hoop(-6, 25, 3.05); hoop(8, 25, 3.05)
    sign('GO LIONS', (0, 25.4, 6.4), 7, 1.1, C['red'], (1, 1, 1))
    E.point((0, 10, 8.5), 4000, (1, 0.95, 0.85), 1.5)
    return {}

def bench(x, y, c=None):
    box((x, y, 0.45), (2.4, 0.5, 0.1), c or C['wood2'], ol=0.02)
    for dx in (-1, 1): box((x + dx, y, 0.22), (0.12, 0.45, 0.44), C['dark'], ol=0.015)

def stairs_front(n=12):
    """школьное крыльцо: 12 ступеней вдоль y, подъём к зданию"""
    day(); ground()
    house(0, 26, 30, 10, 9, C['brick'], (0.45, 0.45, 0.5), sign_txt='LINCOLN MIDDLE')
    for i in range(n): box((0, 6 + i * 0.7, 0.09 * (i + 1) * 1 + 0.09), (14, 0.7, 0.18 * (i + 1) + 0.18), C['concrete'], ol=0.02)
    box((0, 14.6 + 0.8, 2.3), (14, 2.2, 0.2), C['concrete'], ol=0.02)
    for sx in (-7.4, 7.4): box((sx, 10.2, 1.2), (0.25, 9, 0.2), C['dark'], rot=(0.25, 0, 0), ol=0.02)
    for x in (-12, 12): tree(x, 12, 5)
    return {}

def kitchen(night_=False):
    if night_: night()
    else: day(0.6, 1.5, (0.9, 0.9, 0.95), (1, 0.95, 0.85))
    plane((0, 8, 0), (30, 20), (0.8, 0.72, 0.55))
    box((0, 17, 3), (30, 0.4, 6), (0.95, 0.9, 0.7)); box((-15, 8, 3), (0.4, 20, 6), (0.95, 0.9, 0.7)); box((15, 8, 3), (0.4, 20, 6), (0.95, 0.9, 0.7))
    box((-4, 15.5, 0.55), (7, 1.6, 1.1), C['wood2']); box((-4, 15.5, 1.15), (7.2, 1.7, 0.1), (0.85, 0.85, 0.85))
    box((4.5, 15.7, 1.4), (2.0, 1.6, 2.8), C['white'])                                  # холодильник
    box((1.4, 15.7, 0.55), (1.6, 1.6, 1.1), C['wood2'])
    box((0, 12, 0.5), (3.0, 1.8, 0.1), C['wood2']); [box((x, y, 0.25), (0.12, 0.12, 0.5), C['wood2'], ol=0.01) for x in (-1.3, 1.3) for y in (11.2, 12.8)]
    cyl((0, 12, 4.8), 0.02, 2.4, C['dark'], ol=0); sphere((0, 12, 3.6), 0.5, C['yellow'], sq=(1, 1, 0.7))
    E.point((0, 12, 3.4), 900 if not night_ else 250, (1, 0.85, 0.55), 0.3)
    return {'lamp': (0, 12, 3.6)}

def park():
    day(0.8, 3.0); ground(C['grass'])
    plane((0, 8, 0.01), (14, 8), (0.55, 0.4, 0.25))
    for x in (-14, -9, 10, 15, 20): tree(x, 14 + x % 5, 5)
    fence(-20, 20, 20, 1.6, C['wood2'])
    return {}

def lawn(rain=False):
    """дом, газон, крыльцо; rain — тёмное небо, грязь"""
    if rain: E.world((0.25, 0.28, 0.35), (0.45, 0.48, 0.55), 0.8); E.sun((0.9, 0.2, 0.6), 0.8, (0.7, 0.75, 0.9))
    else: day()
    ground(C['grass'] if not rain else (0.2, 0.36, 0.18))
    house(0, 22, 12, 8, 5, C['brick2'], C['red'])
    box((0, 17.5, 0.2), (5, 3, 0.4), C['concrete'], ol=0.02)
    for i in range(3): box((0, 16.2 - i * 0.6, 0.1 + 0.05 * (2 - i)), (4, 0.6, 0.2 + 0.1 * (2 - i)), C['concrete'], ol=0.015)
    cyl((-2, 16.5, 1.1), 0.1, 2.2, C['wood2'], ol=0.02)   # столб крыльца
    box((0, 6, 0.04), (40, 2.5, 0.08), C['concrete'], ol=0)
    for x in (-14, 13): tree(x, 20, 5)
    if rain:
        plane((5, 9, 0.02), (6, 5), C['mud'])
    return {}

def cafeteria():
    day(0.5, 1.2, (0.8, 0.85, 0.9), (0.95, 0.95, 0.9))
    plane((0, 10, 0), (40, 30), (0.75, 0.78, 0.82))
    box((0, 24, 3.5), (40, 0.4, 7), (0.95, 0.88, 0.65)); box((0, 24, 1.2), (40, 0.5, 2.4), C['teal'], ol=0)
    for x in (-10, 0, 10):
        box((x, 12, 0.8), (5, 1.6, 0.12), (0.85, 0.85, 0.8)); box((x, 12, 0.4), (4.6, 1.2, 0.8), C['teal'], ol=0.02)
    E.point((0, 10, 6), 3500, (1, 0.97, 0.9), 1.0)
    return {}

def hall_fence():
    """школьный двор у забора (мяч в заборе)"""
    day(); ground()
    house(0, 28, 36, 8, 7, C['brick'], (0.45, 0.45, 0.5))
    box((0, 8, 0.03), (60, 14, 0.06), C['concrete'], ol=0)
    fence(-14, 14, 14, 2.2, (0.5, 0.52, 0.58))
    for x in (-18, 18): tree(x, 20, 5)
    return {}

def driveway():
    """улица в горку: дома, подъём вдоль x"""
    day(); ground(C['grass'])
    box((0, 7, 0.02), (60, 6, 0.04), C['asphalt'], ol=0); box((0, 7, 0.05), (60, 0.15, 0.01), C['yellow'], ol=0)
    for i, x in enumerate((-18, -6, 6, 18)): house(x, 18, 8, 6, 4, [C['brick2'], C['teal'], (0.8, 0.8, 0.6), (0.7, 0.5, 0.7)][i], C['red'])
    for x in (-12, 0, 12, 24): tree(x, 13, 4)
    return {}

def lockers():
    E.world((0.6, 0.6, 0.65), (0.7, 0.7, 0.72), 0.7); E.sun((0.8, 0.1, 0.5), 1.0)
    plane((0, 8, 0), (30, 20), (0.7, 0.7, 0.72))
    box((0, 17, 3.5), (30, 0.4, 7), (0.85, 0.85, 0.8))
    for i in range(-7, 8):
        box((i * 1.8, 16.5, 2.0), (1.7, 0.6, 4.0), [C['blue'], (0.15, 0.3, 0.65)][i % 2]); box((i * 1.8, 16.15, 3.1), (1.2, 0.05, 0.4), C['dark'], ol=0)
        sign(str(40 + i + 8), (i * 1.8, 16.1, 3.5), 0.8, 0.3, C['white'])
    bench(0, 9)
    box((-4, 15, 0.5), (0.6, 0.6, 1.0), C['wood2'])
    E.point((0, 8, 6), 2500, (1, 1, 0.95), 1.0)
    return {}

def stadium(dusk=False):
    day(0.9, 3.4)
    ground(C['grass'], 400, 60)
    # дорожка: прямая вдоль x (беговой путь), далее изгиб имитируем плоскостью
    for l in range(5): box((0, 6 + l * 1.4, 0.02), (90, 1.3, 0.03), C['track'], ol=0); box((0, 5.3 + l * 1.4, 0.04), (90, 0.06, 0.01), C['white'], ol=0)
    bleachers(0, 14, 40, 7)
    box((-36, 14, 1.5), (0.4, 10, 3), C['white'])
    clock = box((20, 13, 6), (8, 0.5, 3), (0.1, 0.1, 0.15)); sign('3:00', (20, 12.7, 6), 7.4, 2.4, (0.05, 0.05, 0.08), (1, 0.15, 0.1))
    for x in (-25, -10, 5, 22): E.sphere((x, 40, 4), 0.01, C['white'], ol=0)
    for x in (-28, 28): tree(x, 30, 6)
    return {}

# ---------------- реквизит ----------------
def shoe_big(x, y, z, heavy=True, scale=1.0):
    """ботинок крупным планом: подошва вольфрам, манжета оранжевая, защёлка"""
    s = scale
    box((x, y, z + 0.1 * s), (1.6 * s, 0.7 * s, 0.22 * s), (0.2, 0.2, 0.24), ol=0.02 * s)
    box((x - 0.25 * s, y, z + 0.4 * s), (1.0 * s, 0.6 * s, 0.4 * s), (0.9, 0.9, 0.92), ol=0.02 * s)
    cyl((x - 0.5 * s, y, z + 0.95 * s), 0.34 * s, 0.5 * s, C['orange'], ol=0.02 * s)
    box((x - 0.5 * s, y - 0.31 * s, z + 0.95 * s), (0.22 * s, 0.05 * s, 0.3 * s), (0.85, 0.85, 0.9), ol=0.01)

def cart(x, y, z=0.0, c=None):
    """тележка с мячами"""
    parts = []
    parts.append(box((x, y, z + 0.55), (1.6, 0.9, 0.7), c or C['blue'], ol=0.025))
    for dx in (-0.6, 0.6):
        for dy in (-0.35, 0.35): parts.append(cyl((x + dx, y + dy, z + 0.15), 0.15, 0.08, C['dark'], rot=(1.5708, 0, 0), ol=0.01))
    for i in range(5): parts.append(sphere((x - 0.55 + i * 0.28, y, z + 1.0 + 0.05 * (i % 2)), 0.14, (0.95, 0.5, 0.15), ol=0.015))
    root = bpy.data.objects.new('cartroot', None); bpy.context.scene.collection.objects.link(root); root.location = (x, y, z)
    for p in parts: p.parent = root; p.matrix_parent_inverse = root.matrix_world.inverted()
    return root

def mv(o, t, loc=None, rot=None, scale=None):
    f = round(t * E.FPS)
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None: o.scale = scale; o.keyframe_insert('scale', frame=f)
