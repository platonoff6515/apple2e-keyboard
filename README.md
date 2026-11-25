# Apple IIe Enhanced — клавиатура на переключателях MX

Открытая реплика клавиатуры **Apple IIe Enhanced** (без цифрового блока): современная печатная плата под переключатели Cherry MX, которая подключается к материнской плате Apple IIe штатным ленточным кабелем (разъём J17, 26 pin). Исходные файлы KiCad 8, Gerber для заказа и 3D-модели — в репозитории.

![Плата, вид сверху](docs/pcb_green_top.jpg)

## Что это

- 63 клавиши в оригинальной раскладке: 62 клавиши и отдельная RESET. Пробел 5,5U, Shift 2,25U, Control и Return 1,75U.
- Плата двухслойная, около 340 × 102 мм, зелёная маска, золочёные полосы-логотип «радуга» (ENIG), пазы крепления как у оригинала.
- Пассивная матрица 10 × 8 без диодов, как у оригинальной клавиатуры. Декодирует нажатия материнская плата.
- Два светодиода: питание и Caps Lock.
- Опционально — пластина с вырезами под MX и стабилизаторы (контур в DXF/STEP).

![Вид снизу](docs/pcb_green_bottom.jpg)

![3D-вид](docs/render_iso.jpg)

![Плата, изометрия](docs/render_iso_board.jpg)

## Схема

Схема собрана скриптом из тех же данных, по которым разведена плата (`source/layout.py`).

![Схема](docs/schematic.svg)

Подробнее о матрице и распиновке: [docs/matrix.md](docs/matrix.md).

## Файлы для производства

| Файл | Что это |
|---|---|
| [`fabrication/apple2e-keyboard-gerbers.zip`](fabrication/apple2e-keyboard-gerbers.zip) | Gerber X2 и сверловка Excellon — загружается на фабрику как есть |
| `fabrication/gerber/` | то же в распакованном виде |
| `fabrication/plate-edge.dxf`, `fabrication/plate.step` | пластина (контур, вырезы 14 × 14 под MX, отверстия стабилизаторов) |
| [`fabrication/bom.csv`](fabrication/bom.csv) | BOM по группам (в том числе колпачки, стабилизаторы, кабель) |
| [`fabrication/bom_detail.csv`](fabrication/bom_detail.csv) | BOM по обозначениям |
| [`fabrication/positions.csv`](fabrication/positions.csv) | координаты компонентов (для сборки) |

Параметры заказа платы: 2 слоя, 1,6 мм, зелёная маска, белая шелкография, финиш ENIG (логотип из открытой меди; при HASL полосы будут серебристыми), минимальная дорожка и зазор 0,3 мм.

## Файлы для доработки

- `source/kicad/` — проекты KiCad 8: плата `apple2e-keyboard.kicad_pcb` (разведена, DRC без нарушений, неразведённых цепей нет) и пластина `plate.kicad_pcb`. Модели переключателей — в `source/kicad/models/`.
- `source/*.py` — генераторы. Раскладка и цепи задаются в `layout.py`, контур платы — в `build_pcb.py`. Хотите другую раскладку или размер — правьте их и пересобирайте.
- `3d/` — модель платы со всеми компонентами (STEP, GLB).

Пересборка (нужен KiCad 8 с Python-модулем `pcbnew`, для разводки — Freerouting, Java и xvfb):

```
cd source
python3 gen_models.py   # 3D-модели переключателей
python3 build_pcb.py    # плата и пластина (стирает разводку!)
python3 route.py        # автотрассировка
python3 finish.py       # заливка GND, шелкография, логотип
python3 render.py && python3 mask_render.py && python3 schematic.py   # картинки
```

Gerber:

```
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts --subtract-soldermask -o gerber/ kicad/apple2e-keyboard.kicad_pcb
kicad-cli pcb export drill --format excellon --excellon-separate-th --drill-origin absolute --excellon-units mm --generate-map --map-format gerberx2 -o gerber/ kicad/apple2e-keyboard.kicad_pcb
```

## Статус и честные оговорки

Это ревизия **rev A**: плата ещё **не изготавливалась и не проверялась на железе**. Прежде чем заказывать тираж, учтите:

- Разъём J17 ставится на **нижнюю сторону** платы: сверху над платой лежит пластина, а шлейф уходит вниз, прямо к материнской плате. Метка первого пина есть на нижней шелкографии.
- Контур платы, пазы и положение разъёма J17 получены по фотографиям и сверены по двум источникам, погрешность около ±2 мм. Сверьте с живой клавиатурой.
- Матрица взята из открытых источников; несколько клеток исправлены вручную, а положение UP/DOWN не подтверждено по Sather, «Understanding the Apple IIe» (стр. 7-16/7-17). См. [docs/matrix.md](docs/matrix.md).
- Для пробела 5,5U взят стабилизатор 6,25U (5,5U в библиотеке нет).
- CAPS LOCK — обычная кнопка, в оригинале с фиксацией.
- Схема светодиодов (+5V — R — LED — GND и CAPSLOCK) — допущение.
- Колпачки в 3D условные.

Если вы нашли ошибку или собрали плату — напишите в Telegram-группе: [t.me/appleiirus](https://t.me/appleiirus).

## Лицензия

© 2026 Apple II RUS ([t.me/appleiirus](https://t.me/appleiirus)), автор — [@Platonoff_I](https://t.me/Platonoff_I).

- Плата, схема, Gerber, 3D-модели, картинки и документация — [CC BY 4.0](LICENSE-CC-BY-4.0.txt): можно свободно использовать, изменять и производить в том числе в коммерческих целях, **при обязательном указании авторства** и ссылки на этот репозиторий.
- Скрипты-генераторы в `source/` — [MIT](source/LICENSE) (копирайт нужно сохранять).

«Apple» и «Apple IIe» — товарные знаки Apple Inc.; проект независимый и с компанией не связан.

---
Рабочий репозиторий с историей и справочными материалами: `apple2e-keyboard-dev`.
