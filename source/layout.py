"""Единый источник данных для платы и пластины Apple IIe Enhanced.

Геометрия: STATUS.md (раздел «Геометрия по фото MacEffects»), матрица: matrix.md.
Координаты клавиш: центры в U (1U = 19,05 мм) от левого края ряда ESC (x) и верха ряда 1 (y).
"""
U = 19.05

# --- Разъём J17 (26 pin): номер пина -> цепь (matrix.md) ---
J17 = {1: "Y0", 2: "Y1", 3: "+5V", 4: "Y2", 5: "SW1", 6: "Y3", 7: "SW0", 8: "Y4",
       9: "CAPSLOCK", 10: "Y5", 11: "CNTL", 12: "Y8", 13: "GND", 14: "X0", 15: "RESET",
       16: "X2", 17: "X7", 18: "X1", 19: "X5", 20: "X3", 21: "X4", 22: "Y9", 23: "Y6",
       24: "SHIFT", 25: "Y7", 26: "X6"}

# --- Матрица (Y, X) из matrix.md; клетки со звёздочкой и UP/DOWN под вопросом ---
_M = {
 "Y0": ["ESC", "TAB", "A", "Z"],
 "Y1": ["1", "Q", "D", "X"],
 "Y2": ["2", "W", "S", "C"],
 "Y3": ["3", "E", "H", "V"],
 "Y4": ["4", "R", "F", "B"],
 "Y5": ["6", "Y", "G", "N"],
 "Y6": ["5", "T", "J", "M", "\\", "`", "RETURN", "DELETE"],
 "Y7": ["7", "U", "K", ",", "=", "P", "UP", "DOWN"],
 "Y8": ["8", "I", ";", ".", "0", "[", "SPACE", "LEFT"],
 "Y9": ["9", "O", "L", "/", "-", "]", "'", "RIGHT"],
}
MATRIX = {}
for y, keys in _M.items():
    for x, k in enumerate(keys):
        MATRIX[k] = (y, "X%d" % x)

# Отдельные цепи: клавиша -> цепь (вторая ножка на GND)
SPECIAL = {"SHIFT_L": "SHIFT", "SHIFT_R": "SHIFT", "CONTROL": "CNTL", "CAPS": "CAPSLOCK",
           "OPEN_APPLE": "SW0", "CLOSED_APPLE": "SW1", "RESET": "RESET"}

# --- Раскладка: (имя, x центра U, ширина U); ряд r -> y центра = r + 0.5 ---
ROWS = [
 [("ESC", .5, 1)] + [(str(d), 1.5 + i, 1) for i, d in enumerate("1234567890")] +
 [("-", 11.5, 1), ("=", 12.5, 1), ("DELETE", 13.75, 1.5), ("RESET", 15.25, 1)],
 [("TAB", .75, 1.5)] + [(c, 2.0 + i, 1) for i, c in enumerate("QWERTYUIOP[]")] + [("\\", 14.0, 1)],
 [("CONTROL", .875, 1.75)] + [(c, 2.25 + i, 1) for i, c in enumerate("ASDFGHJKL;'")] + [("RETURN", 13.625, 1.75)],
 [("SHIFT_L", 1.125, 2.25)] + [(c, 2.75 + i, 1) for i, c in enumerate("ZXCVBNM,./")] + [("SHIFT_R", 13.375, 2.25)],
 [("CAPS", .5, 1), ("`", 1.5, 1), ("OPEN_APPLE", 3.5, 1), ("SPACE", 6.75, 5.5),
  ("CLOSED_APPLE", 10.0, 1), ("LEFT", 11.0, 1), ("RIGHT", 12.0, 1), ("DOWN", 13.0, 1), ("UP", 14.0, 1)],
]
KEYS = [(n, x, r + .5, w) for r, row in enumerate(ROWS) for (n, x, w) in row]

# Светодиоды в окне между ` и Open Apple (x=2.5U, y=4.5U)
LED_WINDOW = (2.5, 4.5)

def net_of(name):
    """Возвращает (цепь_1, цепь_2) для клавиши."""
    if name in SPECIAL:
        return SPECIAL[name], "GND"
    y, x = MATRIX[name]
    return y, x

if __name__ == "__main__":
    print(len(KEYS), "клавиш, матричных:", sum(1 for k in KEYS if k[0] in MATRIX))
    miss = [k[0] for k in KEYS if k[0] not in MATRIX and k[0] not in SPECIAL]
    unused = [k for k in MATRIX if k not in [q[0] for q in KEYS]]
    print("без цепи:", miss, "лишние в матрице:", unused)
