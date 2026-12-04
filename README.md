# charforge — система производства стилизованных 3D-персонажей

![lineup](docs/img/lineup.png)

Персонаж описывается JSON-файлом, система строит его в Blender (геометрия, одежда, причёска,
аксессуары, риг, поза, лицо, материалы), **сама проверяет** на типичные дефекты и рендерит
листы ракурсов и эмоций. Все персонажи разные, стиль — единый.

## Быстрый старт

Нужно: Blender 4.2 LTS (`blender` в PATH), numpy, Pillow в Python Blender'а.

```bash
# готовый персонаж: лист ракурсов + крупный план + 12 эмоций + QA-отчёт
blender -b --factory-startup -P cli/make_character.py -- presets/characters/ivy.json --out out/

# 5 случайных персонажей в рамках стиля
blender -b --factory-startup -P cli/make_character.py -- --random 5 --seed 100 --out out/

# финальное качество и проверка в дополнительных позах
blender -b --factory-startup -P cli/make_character.py -- my.json --quality final --poses rest,walk,sit

# только геометрический QA (быстро, без рендера) — для матриц «персонажи × позы»
blender -b --factory-startup -P cli/qa_run.py -- specs.json

# групповой кадр
blender -b --factory-startup -P cli/lineup.py -- lineup.png presets/characters/*.json

# юнит-тесты генераторов геометрии (без Blender)
python3 -m unittest discover -s tests
```

На выходе для каждого персонажа (`out/<name>/`): `turnaround.png` (5 ракурсов), `closeup.png`,
`expressions.png`, `qa_report.md` / `qa_report.json`, `spec.json`. Код возврата 1, если QA нашёл брак.

## Экспорт для веба / скила what-if-world
```bash
# модель GLB со скелетом + лица по 15 эмоциям + char.json (материалы, контур) для Three.js
blender -b --factory-startup -P cli/export_web.py -- out/web presets/flat/toby.json --subdiv 0
python3 cli/make_crowd.py 12 7          # массовка в flat-облике → presets/flat/crowd/
```
Готовый скил с 29 персонажами и генератором новых: `deliverables/what-if-world.skill` (персонажи — `references/CHARACTERS.md` внутри).
Роли для скила (мама, учитель, босс, бабушка…) — `presets/flat/roles/`.

## Локации с запечённым светом (worldforge)

`worldforge/` строит локации для скила what-if-world: комната из деталей (`worldforge/rooms/*.py`, общие части — `rooms/common.py`), Cycles запекает свет в одну текстуру, на выходе `model.glb` + `lightmap.jpg` + `world.json`.

```bash
blender -b --factory-startup -P cli/world_preview.py -- bedroom out.png 24 auto front   # кадр-проверка
blender -b --factory-startup -P cli/build_world.py -- bedroom out/worlds --size 4096 --spp 48   # запекание (~6–15 мин)
blender -b --factory-startup -P cli/retone_world.py -- out/worlds bedroom --exposure -0.2   # тон без перезапекания
```

Готовые: bedroom, classroom, corridor, market, stadium, office, office_interview, dining, hall. Шаблон новой — `rooms/_template.py`.

## Пример результата

Лист ракурсов (выход `make_character.py`, QA: PASS — [отчёт](docs/img/ivy_qa_report.md)):

![turnaround](docs/img/ivy_turnaround.png)

Лист эмоций (лицо меняется без пересборки модели):

![expressions](docs/img/juno_expressions.png)

## Что внутри

- **Тела:** 5 телосложений, рост 3.3–4.4 головы, 7 тонов кожи, 7 форм кисти.
- **Одежда:** 9 верхов (худи, футболка, лонгслив, свитер, рубашка с галстуком, поло, майка, куртка, жилет), 6 низов (брюки, джинсы, широкие, джоггеры, шорты, юбка), 2 вида обуви, узоры.
- **Причёски:** 16 стилей, 10 цветов + любой HEX.
- **Аксессуары:** шапка, кепка, очки, наушники, заколка, часы, рюкзак, шарф, цепочка, реквизит.
- **Позы:** 14, кисти попадают к телу через IK по ориентирам. **Эмоции:** 17 пресетов + ручные параметры.
- **QA:** 60–90 геометрических проверок на позу + проверки картинки (см. `docs/03_architecture.md`).

## Документация

1. `docs/01_reference_analysis.md` — разбор видеореференса (голова, анатомия, одежда, качество, чего в стиле нет).
2. `docs/02_style_spec.md` — техническая спецификация стиля и выбор стека.
3. `docs/03_architecture.md` — архитектура, защита от дефектов, QA, формат спецификации, как расширять.

`presets/characters/` — 8 оригинальных персонажей. `reference/sheets` — контактные листы кадров референса
(исходное видео в репозиторий не входит).
