#!/usr/bin/env python3
"""Финиш платы: заливка GND, шелкография, «радужный» логотип в маске, правила маски.

Запускать ПОСЛЕ route.py (build_pcb.py стирает разводку, а этот скрипт — нет).
Идемпотентен: сначала удаляет всё, что нарисовал сам (зоны, текст/графика на SilkS и логотип).
    PYTHONPATH=/usr/lib/python3.8/site-packages python3 finish.py
"""
import os
import sys
import datetime

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout as L
from build_pcb import OX, OY, OUTLINE, MM, pt

PCB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kicad", "apple2e-keyboard.kicad_pcb")
REV = "rev A"

# подписи на клавишах (остальные — как есть)
LEGEND = {"SHIFT_L": "SHIFT", "SHIFT_R": "SHIFT", "CONTROL": "CTRL", "OPEN_APPLE": "OA",
          "CLOSED_APPLE": "CA", "DELETE": "DEL", "RETURN": "RETURN", "SPACE": "", "CAPS": "CAPS",
          "LEFT": "<", "RIGHT": ">", "UP": "^", "DOWN": "v", "RESET": "RESET", "`": "~"}

# цвета логотипа Apple сверху вниз: зелёный, жёлтый, оранжевый, красный, фиолетовый, синий
STRIPES = 6


def clear_old(b):
    for z in list(b.Zones()):
        b.Remove(z)
    for d in list(b.GetDrawings()):
        if d.GetLayer() != pcbnew.Edge_Cuts:
            b.Remove(d)


def text(b, s, x, y, h, layer, th=None, justify=pcbnew.GR_TEXT_H_ALIGN_CENTER, mirror=False, bold=False):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s)
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(MM(h), MM(h)))
    t.SetTextThickness(MM(th or max(0.15, h * 0.15)))
    t.SetHorizJustify(justify)
    t.SetMirrored(mirror)
    t.SetBold(bold)
    t.SetPosition(pt(x, y))
    b.Add(t)
    return t


def line(b, a, c, layer, w=0.15):
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pt(*a))
    s.SetEnd(pt(*c))
    s.SetLayer(layer)
    s.SetWidth(MM(w))
    b.Add(s)


def key_outline(b, x, y, w):
    """Контур колпачка: скруглённый прямоугольник, 0,5U зазор между соседними."""
    hw, hh = w * L.U / 2 - 0.5, L.U / 2 - 0.5
    r = 1.2
    S = pcbnew.F_SilkS
    line(b, (x - hw + r, y - hh), (x + hw - r, y - hh), S)
    line(b, (x - hw + r, y + hh), (x + hw - r, y + hh), S)
    line(b, (x - hw, y - hh + r), (x - hw, y + hh - r), S)
    line(b, (x + hw, y - hh + r), (x + hw, y + hh - r), S)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        a = pcbnew.PCB_SHAPE(b)
        a.SetShape(pcbnew.SHAPE_T_ARC)
        cx, cy = x + sx * (hw - r), y + sy * (hh - r)
        k = 0.70710678 * r
        a.SetArcGeometry(pt(cx + sx * r, cy), pt(cx + sx * k, cy + sy * k), pt(cx, cy + sy * r))
        a.SetLayer(S)
        a.SetWidth(MM(0.15))
        b.Add(a)


def rect_copper_open(b, x0, y0, x1, y1):
    """Голая медь без цепи + раскрытие маски (позолота ENIG)."""
    for layer in (pcbnew.F_Cu, pcbnew.F_Mask):
        s = pcbnew.PCB_SHAPE(b)
        s.SetShape(pcbnew.SHAPE_T_RECT)
        s.SetStart(pt(x0, y0))
        s.SetEnd(pt(x1, y1))
        s.SetFilled(True)
        s.SetWidth(0)
        s.SetLayer(layer)
        b.Add(s)


def add_zone(b, layer, net):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer)
    z.SetNet(net)
    z.SetIsRuleArea(False)
    xs = [p[0] for p in OUTLINE]
    ys = [p[1] for p in OUTLINE]
    ol = z.Outline()
    ol.NewOutline()
    for px, py in ((min(xs), min(ys)), (max(xs), min(ys)), (max(xs), max(ys)), (min(xs), max(ys))):
        ol.Append(pt(px, py).x, pt(px, py).y)
    z.SetMinThickness(MM(0.25))
    z.SetLocalClearance(MM(0.3))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.3))
    z.SetThermalReliefSpokeWidth(MM(0.4))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetAssignedPriority(0)
    b.Add(z)


def main():
    b = pcbnew.LoadBoard(PCB)
    clear_old(b)
    ds = b.GetDesignSettings()
    ds.m_SolderMaskExpansion = MM(0.05)
    ds.m_SolderMaskMinWidth = MM(0.1)
    ds.m_CopperEdgeClearance = MM(0.5)

    # --- шелкография: ссылки скрыты у клавиш, у остальных (J17, LED, R) остаются ---
    for fp in b.GetFootprints():
        if fp.GetReference().startswith("SW_"):
            fp.Reference().SetVisible(False)
            fp.Value().SetVisible(False)
            for g in list(fp.GraphicalItems()):          # штатная шелкография MX заменена своими контурами
                if g.GetLayer() == pcbnew.F_SilkS:
                    fp.Remove(g)
        else:
            fp.Reference().SetTextSize(pcbnew.VECTOR2I(MM(1.0), MM(1.0)))
            fp.Reference().SetTextThickness(MM(0.15))
            fp.Value().SetVisible(False)

    # --- контуры и подписи клавиш ---
    for name, x, y, w in L.KEYS:
        gx, gy = x * L.U, y * L.U
        key_outline(b, gx, gy, w)
        s = LEGEND.get(name, name)
        if s:
            text(b, s, gx, gy + 6.6, 1.0, pcbnew.F_SilkS, 0.15)

    # --- логотип: радужные полосы, голая медь под маской ---
    lx0, ly0, lw, sh, gap = 279.0, 64.0, 20.0, 1.8, 0.6
    for i in range(STRIPES):
        y0 = ly0 + i * (sh + gap)
        rect_copper_open(b, lx0, y0, lx0 + lw, y0 + sh)
    ty = ly0 + STRIPES * (sh + gap) + 3.0
    text(b, "APPLE IIe", lx0 + lw / 2, ty, 3.2, pcbnew.F_SilkS, 0.4, bold=True)
    text(b, "ENHANCED KEYBOARD", lx0 + lw / 2, ty + 4.0, 1.6, pcbnew.F_SilkS, 0.25)
    text(b, "%s  %s" % (REV, datetime.date.today().isoformat()), lx0 + lw / 2, ty + 7.0, 1.2, pcbnew.F_SilkS, 0.2)

    text(b, "(C) 2026 Apple II RUS", lx0 + lw / 2, ty + 10.5, 1.1, pcbnew.F_SilkS, 0.18)
    text(b, "t.me/appleiirus", lx0 + lw / 2, ty + 13.0, 1.2, pcbnew.F_SilkS, 0.2)
    text(b, "@Platonoff_I", lx0 + lw / 2, ty + 15.4, 1.1, pcbnew.F_SilkS, 0.18)

    # --- обратная сторона (зеркальный текст) ---
    cx, cy = 150.0, 88.0
    text(b, "APPLE IIe ENHANCED KEYBOARD REPLICA", cx, cy, 2.4, pcbnew.B_SilkS, 0.35, mirror=True, bold=True)
    text(b, "MX-compatible, J17 26-pin IDC, passive matrix 10x8  |  %s" % REV, cx, cy + 4.0, 1.4,
         pcbnew.B_SilkS, 0.2, mirror=True)
    text(b, "Y0..Y9 / X0..X7  -  see matrix.md", cx, cy + 7.0, 1.2, pcbnew.B_SilkS, 0.18, mirror=True)

    text(b, "(C) 2026 Apple II RUS", 262.0, cy - 2.0, 1.4, pcbnew.B_SilkS, 0.2, mirror=True)
    text(b, "https://t.me/appleiirus", 262.0, cy + 1.0, 1.4, pcbnew.B_SilkS, 0.2, mirror=True)
    text(b, "@Platonoff_I", 262.0, cy + 4.0, 1.4, pcbnew.B_SilkS, 0.2, mirror=True)

    # --- заливка GND с обеих сторон ---
    gnd = b.FindNet("GND")
    add_zone(b, pcbnew.F_Cu, gnd)
    add_zone(b, pcbnew.B_Cu, gnd)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())

    pcbnew.SaveBoard(PCB, b)
    print("готово: зон %d, рисунков %d" % (b.Zones().size(), len(list(b.GetDrawings()))))


if __name__ == "__main__":
    main()
