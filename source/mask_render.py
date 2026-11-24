#!/usr/bin/env python3
"""JPG платы с зелёной паяльной маской, обе стороны: out/pcb_green_top.jpg, out/pcb_green_bottom.jpg.
Слои выгружаются kicad-cli в SVG и композитятся (медь под маской, открытая медь — золото, шелкография — белая).
Запуск: PYTHONPATH=/usr/lib/python3.8/site-packages python3 mask_render.py   (нужны numpy, Pillow, cairosvg, kicad-cli)"""
import os
import subprocess

import cairosvg
import sys
import numpy as np
from PIL import Image
from PIL import ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
import pcbnew
from build_pcb import OUTLINE, OX as B_OX, OY as B_OY
PCB = os.path.join(HERE, "kicad", "apple2e-keyboard.kicad_pcb")
W = 3200
BOARD = pcbnew.LoadBoard(PCB)
BASE = np.array([0, 90, 45], float)       # маска над подложкой
COPPER = np.array([20, 130, 60], float)   # медь под маской (светлее)
GOLD = np.array([212, 175, 82], float)    # открытая медь (HASL/ENIG)
SILK = np.array([245, 245, 240], float)
BG = np.array([235, 235, 235], float)


def layer(name, mirror):
    svg = os.path.join(OUT, "_l.svg")
    cmd = ["kicad-cli", "pcb", "export", "svg", "--layers", name, "--exclude-drawing-sheet",
           "--page-size-mode", "2", "--black-and-white", "-o", svg, PCB]
    if mirror:
        cmd.insert(-1, "--mirror")
    subprocess.run(cmd, check=True, capture_output=True)
    png = os.path.join(OUT, "_l.png")
    cairosvg.svg2png(url=svg, write_to=png, output_width=W, background_color="white")
    a = np.array(Image.open(png).convert("L")) < 128
    os.remove(svg), os.remove(png)
    return a


def render(side):
    p, mirror = ("F", False) if side == "top" else ("B", True)
    edge = layer("Edge.Cuts", mirror)
    cu, mask, silk = layer(p + ".Cu", mirror), layer(p + ".Mask", mirror), layer(p + ".Silkscreen", mirror)
    xs_, ys_ = [p[0] for p in OUTLINE], [p[1] for p in OUTLINE]
    h_, w_ = edge.shape
    sx, sy = (w_ - 1) / (max(xs_) - min(xs_)), (h_ - 1) / (max(ys_) - min(ys_))
    if mirror:
        poly = [((max(xs_) - x) * sx, (y - min(ys_)) * sy) for x, y in OUTLINE]
    else:
        poly = [((x - min(xs_)) * sx, (y - min(ys_)) * sy) for x, y in OUTLINE]
    t = Image.new("L", (w_, h_), 0)
    ImageDraw.Draw(t).polygon(poly, fill=255)         # плата = полигон контура (линия Edge.Cuts на краю кадра обрезана)
    inside = np.array(t) > 0
    # сквозные отверстия (PTH/NPTH, переходные) — насквозь видно фон
    hm = Image.new("L", (w_, h_), 0)
    hd = ImageDraw.Draw(hm)
    ox, oy = min(xs_), min(ys_)
    for pad in BOARD.GetPads():
        dx, dy = pad.GetDrillSize().x / 1e6, pad.GetDrillSize().y / 1e6
        if dx <= 0:
            continue
        px, py = pad.GetPosition().x / 1e6 - B_OX, pad.GetPosition().y / 1e6 - B_OY
        cx = ((max(xs_) - px) if mirror else (px - ox)) * sx
        cy = (py - oy) * sy
        hd.ellipse([cx - dx / 2 * sx, cy - dy / 2 * sy, cx + dx / 2 * sx, cy + dy / 2 * sy], fill=255)
    holes = np.array(hm) > 0
    # дырки (сверловка) — фон: сквозные отверстия видны в Edge/Cu как круги, считаем отверстием пустоту внутри меди-кольца
    img = np.empty(edge.shape + (3,), float)
    img[:] = BG
    img[inside] = BASE
    img[inside & cu] = COPPER
    img[inside & mask & cu] = GOLD
    img[inside & mask & ~cu] = BASE + 25      # вырез маски без меди (логотип по подложке)
    img[inside & silk] = SILK
    ring = np.array(hm.filter(ImageFilter.MaxFilter(5))) > 0
    img[ring & ~holes & inside] = (20, 60, 35)    # тонкий контур отверстия
    img[holes] = BG
    img[edge & ~holes] = (20, 60, 35)
    im = Image.fromarray(img.clip(0, 255).astype("uint8"))
    ys, xs = np.where(inside)
    pad = 40
    im = im.crop((max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, im.width), min(ys.max() + pad, im.height)))
    im.save(os.path.join(OUT, "pcb_green_%s.jpg" % side), quality=92)


if __name__ == "__main__":
    for s in ("top", "bottom"):
        render(s)
    print("готово")
