# Apple IIe Enhanced — клавиатура на переключателях MX

[English](README.md)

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

Схема соответствует разведённой плате.

![Схема](docs/schematic.svg)

Подробнее о матрице и распиновке: [docs/matrix.ru.md](docs/matrix.ru.md).

## Файлы для производства

| Файл | Что это |
|---|---|
| [`fabrication/apple2e-keyboard-gerbers.zip`](fabrication/apple2e-keyboard-gerbers.zip) | Gerber X2 и сверловка Excellon — загружается на фабрику как есть |
| `fabrication/gerber/` | то же в распакованном виде |
| [`fabrication/plate-gerbers.zip`](fabrication/plate-gerbers.zip) | Gerber пластины — заказывается отдельно, как плата без меди (FR4, 1,5–1,6 мм) |
| `fabrication/plate-edge.dxf`, `fabrication/plate.step` | пластина (контур, окна 14 × 14 мм под MX, окна 7 × 15 мм под стабилизаторы) |
| [`fabrication/bom.csv`](fabrication/bom.csv) | BOM по группам (в том числе колпачки, стабилизаторы, кабель) |
| [`fabrication/bom_detail.csv`](fabrication/bom_detail.csv) | BOM по обозначениям |
| [`fabrication/positions.csv`](fabrication/positions.csv) | координаты компонентов (для сборки) |

Параметры заказа платы: 2 слоя, 1,6 мм, зелёная маска, белая шелкография, финиш ENIG (логотип из открытой меди; при HASL полосы будут серебристыми), минимальная дорожка и зазор 0,3 мм.

## Файлы для доработки

- `source/kicad/` — проекты KiCad 8: плата `apple2e-keyboard.kicad_pcb` (разведена, DRC без нарушений, неразведённых цепей нет) и пластина `plate.kicad_pcb`. Модели переключателей — в `source/kicad/models/`.
- `3d/` — модель платы со всеми компонентами (STEP, GLB).

Экспорт Gerber из KiCad:

```
cd source
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts --subtract-soldermask -o gerber/ kicad/apple2e-keyboard.kicad_pcb
kicad-cli pcb export drill --format excellon --excellon-separate-th --drill-origin absolute --excellon-units mm --generate-map --map-format gerberx2 -o gerber/ kicad/apple2e-keyboard.kicad_pcb
```

## Статус и честные оговорки

Это ревизия **rev A**: плата ещё **не изготавливалась и не проверялась на железе**. Прежде чем заказывать тираж, учтите:

- Разъём J17 ставится на **нижнюю сторону** платы: сверху над платой лежит пластина, а шлейф уходит вниз, прямо к материнской плате. Метка первого пина есть на нижней шелкографии.
- Контур платы, пазы и положение разъёма J17 получены по фотографиям и сверены по двум источникам, погрешность около ±2 мм. Сверьте с живой клавиатурой.
- Матрица взята из открытых источников; несколько клеток исправлены вручную, а положение UP/DOWN не подтверждено по Sather, «Understanding the Apple IIe» (стр. 7-16/7-17). См. [docs/matrix.ru.md](docs/matrix.ru.md).
- Для пробела 5,5U взят стабилизатор 6,25U (5,5U в библиотеке нет).
- Окна 7 × 15 мм под стабилизаторы в пластине **не проверены** по чертежу производителя и на реальных деталях. Перед заказом распечатайте `plate-edge.dxf` в масштабе 1:1 и сравните. Измерьте также расстояние между гнёздами на колпачке пробела: плата и пластина рассчитаны примерно на 100 мм.
- CAPS LOCK — обычная кнопка, в оригинале с фиксацией.
- Схема светодиодов (+5V — R — LED — GND и CAPSLOCK) — допущение.
- Колпачки в 3D условные.

Если вы нашли ошибку или собрали плату — напишите в Telegram-группе: [t.me/appleiirus](https://t.me/appleiirus).

## Лицензия

© 2026 Apple II RUS ([t.me/appleiirus](https://t.me/appleiirus)), автор — [@Platonoff_I](https://t.me/Platonoff_I).

- Плата, схема, Gerber, 3D-модели, картинки и документация — [CC BY 4.0](LICENSE-CC-BY-4.0.txt): можно свободно использовать, изменять и производить в том числе в коммерческих целях, **при обязательном указании авторства** и ссылки на этот репозиторий.

«Apple» и «Apple IIe» — товарные знаки Apple Inc.; проект независимый и с компанией не связан.
