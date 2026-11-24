#!/usr/bin/env python3
"""JPG-визуализации платы и пластины (без внешних 3D-рендереров).

out/render_top.jpg   — вид сверху: пластина, колпачки с легендами
out/render_iso.jpg   — изометрия: плата, пластина, переключатели, колпачки
out/pcb_top.jpg, out/pcb_bottom.jpg — медь, разъём, светодиоды (из SVG KiCad)
Запуск: python3 render.py   (нужны Pillow, cairosvg, kicad-cli в PATH)
"""
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L
import gen_models as G
import build_pcb as B

OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CAP = (219, 211, 184)
CAP_TOP = (232, 225, 200)

SHIFTED = {"1": "!", "2": "@", "3": "#", "4": "$", "5": "%", "6": "^", "7": "&", "8": "*", "9": "(",
           "0": ")", "-": "_", "=": "+", "[": "{", "]": "}", "\\": "|", ";": ":", "'": '"', ",": "<",
           ".": ">", "/": "?", "`": "~"}
TEXT = {"CONTROL": "CTRL", "SHIFT_L": "SHIFT", "SHIFT_R": "SHIFT", "CAPS": "CAPS\nLOCK",
        "OPEN_APPLE": "OPEN\nAPPLE", "CLOSED_APPLE": "CLOSED\nAPPLE", "LEFT": "←", "RIGHT": "→",
        "UP": "↑", "DOWN": "↓", "SPACE": "", "RETURN": "RETURN", "DELETE": "DELETE"}


def board_holes():
    """Сквозные отверстия платы (PTH и NPTH) в координатах сетки клавиш: (x, y, диаметр)."""
    import pcbnew
    b = pcbnew.LoadBoard(os.path.join(HERE, "kicad", "apple2e-keyboard.kicad_pcb"))
    return [(p.GetPosition().x / 1e6 - B.OX, p.GetPosition().y / 1e6 - B.OY, p.GetDrillSize().x / 1e6)
            for p in b.GetPads() if p.GetDrillSize().x > 0]


def font(sz):
    return ImageFont.truetype(FONT, sz)


# ---------------------------------------------------------------- вид сверху
def render_top(scale=7.0):
    pad = 12
    x0, x1, y0, y1 = -23.0, 319.0, B.YT - 2, B.YB + 2
    W, H = int((x1 - x0) * scale), int((y1 - y0) * scale)
    img = Image.new("RGB", (W, H), (245, 245, 245))
    d = ImageDraw.Draw(img)

    def P(x, y):
        return ((x - x0) * scale, (y - y0) * scale)

    d.polygon([P(*p) for p in B.OUTLINE], fill=(38, 38, 42), outline=(10, 10, 10))
    for hx, hy, hd in board_holes():                           # отверстия платы
        cx, cy = P(hx, hy)
        r = hd / 2.0 * scale
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(245, 245, 245))
    for name, x, y, w in B.key_centers():                      # вырезы пластины 14x14
        h = 7.0
        d.rectangle([P(x - h, y - h), P(x + h, y + h)], fill=(18, 18, 20))
    for name, x, y, w in B.key_centers():                      # колпачки
        hw, hh = (w * L.U - 0.9) / 2.0, (L.U - 0.9) / 2.0
        d.rounded_rectangle([P(x - hw, y - hh), P(x + hw, y + hh)], radius=int(1.8 * scale), fill=CAP,
                            outline=(170, 162, 138), width=2)
        t = 2.6
        d.rounded_rectangle([P(x - hw + t, y - hh + 1.4), P(x + hw - t, y + hh - 1.6)], radius=int(1.4 * scale),
                            fill=CAP_TOP)
        label = TEXT.get(name, name)
        cx, cy = P(x, y)
        if name in SHIFTED:
            d.text((cx, cy - 2.6 * scale), SHIFTED[name], font=font(int(4.6 * scale)), fill=(40, 40, 40), anchor="mm")
            d.text((cx, cy + 2.6 * scale), label, font=font(int(4.6 * scale)), fill=(40, 40, 40), anchor="mm")
        elif label:
            fs = int((3.4 if len(label) > 3 else 4.6) * scale)
            if "\n" in label:
                d.multiline_text((cx, cy), label, font=font(int(3.0 * scale)), fill=(40, 40, 40), anchor="mm",
                                 align="center")
            else:
                d.text((cx, cy), label, font=font(fs), fill=(40, 40, 40), anchor="mm")
    # окно светодиодов и J17
    lx, ly = L.LED_WINDOW[0] * L.U, L.LED_WINDOW[1] * L.U
    for dx, col in ((-3.2, (60, 200, 80)), (3.2, (230, 50, 40))):
        cx, cy = P(lx + dx, ly - 3.0)
        r = 1.6 * scale
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=(0, 0, 0))
    jx, jy = P(282.0 + 1.27, 28.0 + 15.2)
    d.rectangle([jx - 5.5 * scale, jy - 17.0 * scale, jx + 5.5 * scale, jy + 17.0 * scale], fill=(40, 40, 120),
                outline=(150, 150, 220), width=2)
    d.text((jx, jy), "J17", font=font(int(3.2 * scale)), fill=(230, 230, 255), anchor="mm")
    img.save(os.path.join(OUT, "render_top.jpg"), quality=92)


# ---------------------------------------------------------------- изометрия
def box_faces(pts, faces):
    return [[pts[i] for i in f] for f in faces]


def render_iso(az_deg=-18.0, el_deg=42.0, W=2600, H=1100, ss=2, bare=False, name="render_iso.jpg"):
    az, el = math.radians(az_deg), math.radians(el_deg)
    ca, sa, ce, se = math.cos(az), math.sin(az), math.cos(el), math.sin(el)

    def rot(p):                      # мир -> (Xr, Yr, Z); мир: X вправо, Y вверх по плате (= -y платы)
        X, Y, Z = p
        return (X * ca + Y * sa, -X * sa + Y * ca, Z)

    def scr(p):
        Xr, Yr, Z = p
        return (Xr, -(Z * ce + Yr * se))

    def depth(p):
        return p[1] * ce - p[2] * se

    polys = []                       # (глубина-ключ, слой, 2D-точки, цвет)

    def add(face3, base, layer):
        r = [rot(p) for p in face3]
        # нормаль в повёрнутой системе
        nx = ny = nz = 0.0              # метод Ньюэлла (устойчив к невыпуклым контурам)
        for i in range(len(r)):
            p0, p1 = r[i], r[(i + 1) % len(r)]
            nx += (p0[1] - p1[1]) * (p0[2] + p1[2])
            ny += (p0[2] - p1[2]) * (p0[0] + p1[0])
            nz += (p0[0] - p1[0]) * (p0[1] + p1[1])
        n = (nx, ny, nz)
        ln = math.sqrt(sum(v * v for v in n)) or 1.0
        n = tuple(v / ln for v in n)
        to_cam = (0.0, -ce, se)
        if sum(n[k] * to_cam[k] for k in range(3)) <= 1e-6:
            return
        lt = (-0.35, -0.45, 0.82)
        ll = math.sqrt(sum(v * v for v in lt))
        lam = max(0.0, sum(n[k] * lt[k] / ll for k in range(3)))
        k = 0.55 + 0.45 * lam
        col = tuple(int(min(255, c * k)) for c in base)
        cx = sum(p[0] for p in r) / len(r)
        cy = sum(p[1] for p in r) / len(r)
        cz = sum(p[2] for p in r) / len(r)
        polys.append((layer, -depth((cx, cy, cz)), [scr(p) for p in r], col))

    def w3(x, y, z):
        return (x, -y, z)            # координаты платы (y вниз) -> мир

    def prism(poly, z0, z1, top, side, layer):
        n = len(poly)
        # обход: платы заданы по часовой (y вниз) -> после y-инверсии против часовой
        for i in range(n):
            a, b = poly[i], poly[(i + 1) % n]
            add([w3(a[0], a[1], z0), w3(b[0], b[1], z0), w3(b[0], b[1], z1), w3(a[0], a[1], z1)], side, layer)
        add([w3(x, y, z1) for (x, y) in poly], top, layer)

    # плата и пластина
    prism(B.OUTLINE[::-1], -1.6, 0.0, (30, 120, 70), (20, 80, 50), 0)
    for hx, hy, hd in board_holes():                           # отверстия платы (видны сквозь окна)
        poly = [(hx + hd / 2 * math.cos(a * math.pi / 8), hy + hd / 2 * math.sin(a * math.pi / 8)) for a in range(16)]
        add([w3(px, py, 0.01) for (px, py) in poly[::-1]], (236, 238, 242), 0.5)
    # пластина: боковины и верх с отверстиями (отверстия дорисуем тёмным)
    if not bare:
        prism(B.OUTLINE[::-1], 3.4, 5.0, (70, 70, 76), (45, 45, 50), 1)
    for name_, x, y, w in ([] if bare else B.key_centers()):
        h = 7.0
        sq = [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]
        add([w3(px, py, 5.0) for (px, py) in sq[::-1]], (14, 14, 16), 2)
    # переключатели и колпачки
    for name_, x, y, w in ([] if bare else B.key_centers()):
        for si, (pts, faces, rgb) in enumerate(G.model(w)):
            base = tuple(int(c * 255) for c in rgb)
            for f in box_faces(pts, faces):
                add([w3(x + p[0], y - p[1], p[2]) for p in f], base, 3)
    polys.sort(key=lambda t: (t[0], t[1]))
    allp = [p for t in polys for p in t[2]]
    mnx, mxx = min(p[0] for p in allp), max(p[0] for p in allp)
    mny, mxy = min(p[1] for p in allp), max(p[1] for p in allp)
    s = min((W * ss - 80 * ss) / (mxx - mnx), (H * ss - 80 * ss) / (mxy - mny))
    ox = (W * ss - (mxx - mnx) * s) / 2 - mnx * s
    oy = (H * ss - (mxy - mny) * s) / 2 - mny * s
    img = Image.new("RGB", (W * ss, H * ss), (236, 238, 242))
    d = ImageDraw.Draw(img)
    for layer, _, pts, col in polys:
        d.polygon([(x * s + ox, y * s + oy) for (x, y) in pts], fill=col)
    img = img.resize((W, H), Image.LANCZOS)
    img.save(os.path.join(OUT, name), quality=92)


# ---------------------------------------------------------------- медь из SVG KiCad
def render_pcb():
    import cairosvg
    pcb = os.path.join(HERE, "kicad", "apple2e-keyboard.kicad_pcb")
    for side, layers in (("top", "F.Cu,F.Silkscreen,Edge.Cuts"), ("bottom", "B.Cu,B.Silkscreen,Edge.Cuts")):
        svg = os.path.join(OUT, "_pcb_%s.svg" % side)
        cmd = ["kicad-cli", "pcb", "export", "svg", "--layers", layers, "--exclude-drawing-sheet",
               "--page-size-mode", "2", "-o", svg, pcb]
        if side == "bottom":
            cmd.insert(-1, "--mirror")
        subprocess.run(cmd, check=True, capture_output=True)
        png = os.path.join(OUT, "_pcb_%s.png" % side)
        cairosvg.svg2png(url=svg, write_to=png, output_width=3200, background_color="white")
        Image.open(png).convert("RGB").save(os.path.join(OUT, "pcb_%s.jpg" % side), quality=92)
        os.remove(svg)
        os.remove(png)


if __name__ == "__main__":
    render_top()
    render_iso()
    render_iso(az_deg=-12.0, el_deg=55.0, H=1000, bare=True, name="render_iso_board.jpg")
    render_pcb()
    print("готово:", sorted(f for f in os.listdir(OUT) if f.endswith(".jpg")))
