# Apple IIe Enhanced (не Platinum) — матрица клавиатуры

Источник: gist papodaca (копия wiki.apple2.org/Pinouts), 2026-11-13. Исправления ошибок распознавания помечены (*).
Сверить с Sather, "Understanding the Apple IIe", стр. 7-16/7-17.

## Разъём J17 (26 pin, ленточный кабель), pin -> сигнал
1 Y0   | 2 Y1   | 3 +5V      | 4 Y2   | 5 SW1/CLOSED-APPLE | 6 Y3
7 SW0/OPEN-APPLE | 8 Y4 | 9 CAPSLOCK* | 10 Y5 | 11 CNTL* | 12 Y8
13 GND | 14 X0  | 15 RESET*  | 16 X2  | 17 X7 | 18 X1
19 X5  | 20 X3  | 21 X4      | 22 Y9  | 23 Y6 | 24 SHIFT*
25 Y7  | 26 X6
(* = активный низкий, замыкает пин на GND)

## Матрица (строка Y, столбец X)
| | X0 | X1 | X2 | X3 | X4 | X5 | X6 | X7 |
|---|---|---|---|---|---|---|---|---|
| Y0 | ESC | TAB | A | Z | | | | |
| Y1 | 1 | Q | D | X | | | | |
| Y2 | 2 (*) | W | S | C | | | | |
| Y3 | 3 (*) | E | H | V | | | | |
| Y4 | 4 | R | F (*) | B (*) | | | | |
| Y5 | 6 (*) | Y | G | N | | | | |
| Y6 | 5 | T | J | M | \ | ` | RETURN | DELETE |
| Y7 | 7 | U | K | , | = | P | UP? | DOWN? |
| Y8 | 8 | I | ; | . | 0 | [ | SPACE | LEFT |
| Y9 | 9 | O | L | / | - | ] | ' | RIGHT |

Отдельные цепи (не в матрице): SHIFT, CTRL, CAPS LOCK, RESET (через CTRL), OPEN APPLE (SW0), CLOSED APPLE (SW1), +5V для светодиода.

## Открытые вопросы
- Y0..Y5 x X4..X7 заняты цифровым блоком Platinum (J16) — у Enhanced не нужны.
- Стрелки/ESC: у ПЗУ B и C раскладка этих клавиш различается — проверить по Sather, где именно стоят UP/DOWN на Enhanced.
- Ячейки с (*) исправлены по стандартной QWERTY — проверить.
