#!/usr/bin/env python3
"""Принципиальная схема клавиатуры (SVG): разъём J17, матрица 10x8, отдельные клавиши, светодиоды.
Данные берёт из layout.py.   Запуск: python3 schematic.py  ->  out/schematic.svg"""
import os
import cairosvg
import layout as L

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
CY, CX = "#1f6feb", "#d9730d"        # строки Y — синий, столбцы X — оранжевый
SHORT = {"DELETE": "DEL", "RETURN": "RET", "SPACE": "SPACE", "UP": "↑", "DOWN": "↓", "LEFT": "←", "RIGHT": "→",
         "ESC": "ESC", "TAB": "TAB"}
ROW0, DR, COL0, DC = 190, 58, 420, 112
W = COL0 + 8 * DC + 60
H = 1090
o = []


def add(s):
    o.append(s)


def txt(x, y, s, size=14, fill="#222", anchor="middle", weight="normal", family="DejaVu Sans"):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    add('<text x="%g" y="%g" font-size="%d" fill="%s" text-anchor="%s" font-weight="%s" font-family="%s">%s</text>'
        % (x, y, size, fill, anchor, weight, family, s))


def key(x, y, name, w=62):
    add('<rect x="%g" y="%g" width="%d" height="26" rx="6" fill="#fff" stroke="#444" stroke-width="1.6"/>' % (x - w / 2, y - 13, w))
    txt(x, y + 5, SHORT.get(name, name), 13, weight="bold")


add('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (W, H, W, H))
add('<rect width="100%" height="100%" fill="#fafafa"/>')
txt(W / 2, 46, "Apple IIe Enhanced keyboard replica — принципиальная схема", 26, weight="bold")
txt(W / 2, 74, "63 переключателя MX, пассивная матрица 10 × 8 без диодов, разъём J17 (IDC 2×13). Декодер — на материнской плате Apple IIe.", 14, fill="#555")

# --- разъём J17 ---
bx, by = 30, 120
add('<rect x="%d" y="%d" width="190" height="%d" rx="10" fill="#fff" stroke="#222" stroke-width="2"/>' % (bx, by, 26 * 17 + 50))
txt(bx + 95, by + 28, "J17  IDC 2×13", 16, weight="bold")
for n in range(1, 27):
    y = by + 56 + (n - 1) * 17
    net = L.J17[n]
    col = CY if net.startswith("Y") else CX if net.startswith("X") else "#2a7d2e" if net in ("+5V", "GND") else "#7a3fb0"
    add('<circle cx="%d" cy="%g" r="4" fill="%s"/>' % (bx + 30, y - 4, col))
    txt(bx + 44, y, "%d" % n, 12, anchor="start", fill="#777")
    txt(bx + 76, y, net, 13, anchor="start", fill=col, weight="bold")
txt(bx + 95, by + 26 * 17 + 70, "* линии SHIFT, CNTL, RESET, CAPSLOCK,", 11, fill="#777")
txt(bx + 95, by + 26 * 17 + 86, "SW0, SW1 — активный низкий (на GND)", 11, fill="#777")

# --- матрица ---
txt(COL0 + 3.5 * DC, 126, "Матрица клавиш (строка Y × столбец X)", 18, weight="bold")
for j in range(8):
    x = COL0 + j * DC
    add('<line x1="%d" y1="150" x2="%d" y2="%d" stroke="%s" stroke-width="2.4"/>' % (x, x, ROW0 + 9 * DR + 36, CX))
    txt(x, 146, "X%d" % j, 15, fill=CX, weight="bold")
for i in range(10):
    y = ROW0 + i * DR
    add('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2.4"/>' % (COL0 - 90, y, COL0 + 7 * DC + 56, y, CY))
    txt(COL0 - 100, y + 5, "Y%d" % i, 15, fill=CY, anchor="end", weight="bold")
by_pos = {}
for k, (y, x) in L.MATRIX.items():
    by_pos[(int(y[1:]), int(x[1:]))] = k
for (i, j), k in sorted(by_pos.items()):
    cx, cy = COL0 + j * DC, ROW0 + i * DR
    add('<circle cx="%d" cy="%d" r="4.5" fill="%s"/>' % (cx, cy - 22 if False else cy, "#222"))
    key(cx + 34, cy + DR / 2 - 4 if False else cy, k)
    add('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#222" stroke-width="1.6"/>' % (cx, cy, cx + 3, cy))

# --- отдельные клавиши ---
sy = ROW0 + 9 * DR + 90
txt(COL0 - 90, sy - 30, "Клавиши вне матрицы (замыкают линию на GND)", 18, weight="bold", anchor="start")
singles = [("SHIFT", "SHIFT_L, SHIFT_R"), ("CNTL", "CONTROL"), ("CAPSLOCK", "CAPS"), ("RESET", "RESET (с CNTL)"),
           ("SW0", "OPEN APPLE"), ("SW1", "CLOSED APPLE")]
for n, (net, kn) in enumerate(singles):
    x = COL0 - 90 + n * 170
    txt(x, sy + 6, net, 14, fill="#7a3fb0", anchor="start", weight="bold")
    add('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#7a3fb0" stroke-width="2.4"/>' % (x, sy + 18, x, sy + 52))
    key(x, sy + 66, kn.split(",")[0].split(" (")[0].replace("CONTROL", "CTRL").replace("OPEN APPLE", "OA").replace("CLOSED APPLE", "CA"), 70)
    add('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#2a7d2e" stroke-width="2.4"/>' % (x, sy + 80, x, sy + 104))
    add('<path d="M%d %d h18 M%d %d h12 M%d %d h6" stroke="#2a7d2e" stroke-width="2.4"/>' % (x - 9, sy + 104, x - 6, sy + 111, x - 3, sy + 118))
    txt(x, sy + 138, kn, 11, fill="#666")

# --- светодиоды ---
ly = sy + 190
txt(COL0 - 90, ly, "Индикация (в окне между ` и Open Apple)", 18, weight="bold", anchor="start")
for n, (nm, tail) in enumerate((("D_PWR", "GND"), ("D_CAPS", "CAPSLOCK"))):
    x0 = COL0 - 90 + n * 470
    yy = ly + 44
    txt(x0, yy - 14, "+5V", 13, fill="#2a7d2e", anchor="start", weight="bold")
    add('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#222" stroke-width="2"/>' % (x0 + 36, yy - 18, x0 + 70, yy - 18))
    add('<rect x="%d" y="%d" width="64" height="24" fill="#fff" stroke="#222" stroke-width="2"/>' % (x0 + 70, yy - 30))
    txt(x0 + 102, yy - 13, "330 Ω", 12, weight="bold")
    add('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#222" stroke-width="2"/>' % (x0 + 134, yy - 18, x0 + 190, yy - 18))
    add('<polygon points="%d,%d %d,%d %d,%d" fill="#fff" stroke="#222" stroke-width="2"/>' % (x0 + 190, yy - 32, x0 + 190, yy - 4, x0 + 214, yy - 18))
    add('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#222" stroke-width="2.4"/>' % (x0 + 214, yy - 34, x0 + 214, yy - 2))
    add('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#222" stroke-width="2"/>' % (x0 + 214, yy - 18, x0 + 262, yy - 18))
    txt(x0 + 202, yy + 22, nm, 12, fill="#666")
    txt(x0 + 270, yy - 13, tail, 13, fill="#2a7d2e" if tail == "GND" else "#7a3fb0", anchor="start", weight="bold")
add('</svg>')
os.makedirs(OUT, exist_ok=True)
svg = os.path.join(OUT, "schematic.svg")
open(svg, "w").write("\n".join(o))
cairosvg.svg2png(url=svg, write_to=os.path.join(OUT, "schematic.png"), output_width=2200, background_color="white")
print("готово", svg)
