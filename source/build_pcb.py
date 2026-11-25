#!/usr/bin/env python3
"""Генератор платы и пластины клавиатуры Apple IIe Enhanced (KiCad 8, pcbnew API).

Запуск (системный python3 с pcbnew):  python3 build_pcb.py
Результат: kicad/apple2e-keyboard.kicad_pcb (плата, цепи по matrix.md, без разводки)
           kicad/plate.kicad_pcb            (пластина: контур, вырезы под MX, пазы)
Разводка делается отдельно (route.py: Freerouting), затем DRC и экспорт.

Все размеры в мм, система координат: начало в левом верхнем углу ряда ESC, ось Y вниз,
сдвигается на (OX, OY) при записи в файл платы.
"""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout as L

OX, OY = 40.0, 40.0          # сдвиг в лист KiCad
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kicad")
FPLIB = None
for p in ("/usr/share/kicad/footprints", "/usr/local/share/kicad/footprints"):
    if os.path.isdir(p):
        FPLIB = p
        break
if FPLIB is None:
    sys.exit("не найдена библиотека футпринтов KiCad")

MM = pcbnew.FromMM
MODEL_Y_SIGN = 1.0      # знак смещения модели по Y (проверено экспортом GLB)


def pt(x, y):
    return pcbnew.VECTOR2I(MM(x + OX), MM(y + OY))


# ---------------- контур платы (мм, по фото MacEffects, ±2 мм; см. STATUS.md) ----------------
YT, YB = -3.0, 98.25          # верх/низ платы: сетка клавиш (0…95,25) + поля 3 мм
OUTLINE = [
    (-21.5, YT), (314.5, YT),
    (314.5, 13.3), (307.1, 13.3), (307.1, 16.9), (314.5, 16.9),            # правый верхний паз
    (314.5, 22.0), (303.3, 22.0), (303.3, 42.0), (297.4, 42.0), (297.4, 61.0),
    (304.4, 61.0), (304.4, 80.0), (317.0, 80.0),
    (317.0, 87.4), (309.6, 87.4), (309.6, 91.0), (317.0, 91.0),            # правый нижний паз
    (317.0, YB), (-21.5, YB),
    (-21.5, 91.5), (-13.7, 91.5), (-13.7, 88.1), (-21.5, 88.1),            # левый нижний паз
    (-21.5, 61.2), (-15.0, 61.2), (-15.0, 42.3), (-21.5, 42.3),            # выемка у SHIFT
    (-21.5, 17.2), (-13.7, 17.2), (-13.7, 13.8), (-21.5, 13.8),            # левый верхний паз
]

FP_BY_WIDTH = {1: "SW_Cherry_MX_1.00u_PCB", 1.5: "SW_Cherry_MX_1.50u_PCB",
               1.75: "SW_Cherry_MX_1.75u_PCB", 2.25: "SW_Cherry_MX_2.25u_PCB",
               5.5: "SW_Cherry_MX_6.25u_PCB"}   # пробел 5,5U: стабилизатор 6,25U (допущение!)


def load_fp(lib, name):
    fp = pcbnew.FootprintLoad(os.path.join(FPLIB, lib + ".pretty"), name)
    if fp is None:
        sys.exit("нет футпринта %s:%s" % (lib, name))
    return fp


def edge_line(board, a, b, w=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pt(*a))
    s.SetEnd(pt(*b))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(MM(w))
    board.Add(s)


def edge_poly(board, pts):
    for i, a in enumerate(pts):
        edge_line(board, a, pts[(i + 1) % len(pts)])


def edge_circle(board, c, d):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_CIRCLE)
    s.SetStart(pt(*c))
    s.SetEnd(pt(c[0] + d / 2.0, c[1]))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(MM(0.1))
    board.Add(s)


def set_rules(board):
    ds = board.GetDesignSettings()
    nc = ds.m_NetSettings.m_DefaultNetClass
    nc.SetClearance(MM(0.3))
    nc.SetTrackWidth(MM(0.4))
    nc.SetViaDiameter(MM(1.2))
    nc.SetViaDrill(MM(0.6))
    ds.m_TrackMinWidth = MM(0.3)
    ds.m_ViasMinSize = MM(1.0)
    ds.m_MinThroughDrill = MM(0.5)
    ds.SetCopperLayerCount(2)


SAFE = {"`": "GRAVE", "\\": "BSLASH", "-": "MINUS", "=": "EQUAL", "[": "LBRACKET", "]": "RBRACKET",
        ";": "SEMICOLON", "'": "QUOTE", ",": "COMMA", ".": "PERIOD", "/": "SLASH"}


def safe(name):
    """Обозначение без спецсимволов (их не принимает парсер DSN у Freerouting)."""
    return SAFE.get(name, name)


def key_centers():
    return [(n, x * L.U, y * L.U, w) for (n, x, y, w) in L.KEYS]


def build_board():
    b = pcbnew.BOARD()
    set_rules(b)
    nets = {}

    def net(name):
        if name not in nets:
            n = pcbnew.NETINFO_ITEM(b, name)
            b.Add(n)
            nets[name] = n
        return nets[name]

    # --- переключатели ---
    stab_holes = []     # для пластины: (x, y, диаметр) в координатах сетки
    for name, x, y, w in key_centers():
        fp = load_fp("Button_Switch_Keyboard", FP_BY_WIDTH[w])
        fp.SetReference("SW_" + safe(name))
        fp.SetValue(safe(name))
        # В библиотеке начало футпринта не в центре переключателя: центр = середина
        # двух отверстий 1,7 мм (±5,08 мм от центрального 4,0 мм).
        h17 = [p for p in fp.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH
               and abs(p.GetSizeX() - MM(1.7)) < 1000]
        assert len(h17) == 2, "не найдены отверстия 1,7 мм в " + FP_BY_WIDTH[w]
        cen = pcbnew.VECTOR2I((h17[0].GetPosition().x + h17[1].GetPosition().x) // 2,
                              (h17[0].GetPosition().y + h17[1].GetPosition().y) // 2)
        fp.SetPosition(pcbnew.VECTOR2I(pt(x, y).x - cen.x, pt(x, y).y - cen.y))
        # собственная 3D-модель (переключатель + колпачок), начало модели — центр переключателя
        fp.Models().clear()
        m3 = pcbnew.FP_3DMODEL()
        m3.m_Filename = "${KIPRJMOD}/models/mx_%su.step" % ("%g" % w)
        m3.m_Offset = pcbnew.VECTOR3D(cen.x / 1e6, -cen.y / 1e6 * MODEL_Y_SIGN, 0.0)
        m3.m_Scale = pcbnew.VECTOR3D(1.0, 1.0, 1.0)
        m3.m_Rotation = pcbnew.VECTOR3D(0.0, 0.0, 0.0)
        m3.m_Show = True
        fp.Add3DModel(m3)
        a, c = L.net_of(name)
        for pad in fp.Pads():
            num = pad.GetNumber()
            if num == "1":
                pad.SetNet(net(a))
            elif num == "2":
                pad.SetNet(net(c))
            elif pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH and abs(pad.GetSizeX() - MM(1.7)) >= 1000 \
                    and abs(pad.GetPosition().x - pt(x, y).x) > MM(6):
                stab_holes.append((x + (pad.GetPosition().x - pt(x, y).x) / 1e6,
                                   y + (pad.GetPosition().y - pt(x, y).y) / 1e6,
                                   pad.GetSizeX() / 1e6))
        b.Add(fp)

    # --- разъём J17: IDC 2x13 вертикальный, справа от клавиш, на НИЖНЕЙ стороне платы ---
    # сверху над платой пластина (5 мм) и рамка корпуса — шлейф уходит вниз, прямо в корпус к J17 материнской платы.
    # Снизу разъём зеркальный: пин 1 справа сверху (u 284,54), чётные пины в ряду u 282,0 — те же отверстия, что раньше.
    j = load_fp("Connector_IDC", "IDC-Header_2x13_P2.54mm_Vertical")
    j.SetReference("J17")
    j.SetPosition(pt(284.54, 28.0))
    for pad in j.Pads():
        num = int(pad.GetNumber())
        # IDC: нечётные пины в одном ряду, чётные в другом — нумерация KiCad уже такая
        pad.SetNet(net(L.J17[num]))
    b.Add(j)
    j.Flip(pt(284.54, 28.0), True)          # переворот только после добавления на плату (иначе pcbnew падает)

    # --- светодиоды в окне: питание и CapsLock (допущение: LED+R между +5V и линией CAPSLOCK) ---
    lx, ly = L.LED_WINDOW[0] * L.U, L.LED_WINDOW[1] * L.U
    for ref, dx, a, c in (("D_PWR", -3.2, "LED_P", "GND"), ("D_CAPS", 3.2, "LED_C", "CAPSLOCK")):
        d = load_fp("LED_THT", "LED_D3.0mm")
        d.SetReference(ref)
        d.SetPosition(pt(lx + dx, ly - 3.0))
        for pad in d.Pads():
            # в KiCad: пад 1 = катод, пад 2 = анод
            pad.SetNet(net(c if pad.GetNumber() == "1" else a))
        b.Add(d)
    for ref, dy, a, c in (("R_PWR", 3.5, "+5V", "LED_P"), ("R_CAPS", 7.5, "+5V", "LED_C")):
        r = load_fp("Resistor_THT", "R_Axial_DIN0204_L3.6mm_D1.6mm_P5.08mm_Horizontal")
        r.SetReference(ref)
        r.SetValue("330")
        r.SetPosition(pt(lx - 2.54, ly + dy))
        for pad in r.Pads():
            pad.SetNet(net(a if pad.GetNumber() == "1" else c))
        b.Add(r)

    # запрет трасс на F.Cu под логотипом (finish.py кладёт туда медные полосы после трассировки: x 279..299, y 64..78,4)
    ko = pcbnew.ZONE(b)
    ko.SetIsRuleArea(True)
    ko.SetDoNotAllowTracks(True); ko.SetDoNotAllowVias(True); ko.SetDoNotAllowCopperPour(False)
    ko.SetDoNotAllowPads(False); ko.SetDoNotAllowFootprints(False)
    ko.SetLayer(pcbnew.F_Cu)
    ol = ko.Outline(); ol.NewOutline()
    for x, y in ((278.0, 63.0), (300.0, 63.0), (300.0, 79.4), (278.0, 79.4)):
        ol.Append(pt(x, y))
    b.Add(ko)

    edge_poly(b, OUTLINE)
    return b, stab_holes


def build_plate(stab_holes):
    p = pcbnew.BOARD()
    edge_poly(p, OUTLINE)
    for name, x, y, w in key_centers():
        h = 7.0   # квадрат 14,0 x 14,0 под MX
        edge_poly(p, [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)])
    for (x, y, d) in stab_holes:
        edge_circle(p, (x, y), d)
    return p


def main():
    os.makedirs(OUT, exist_ok=True)
    board, stabs = build_board()
    plate = build_plate(stabs)
    pcbnew.SaveBoard(os.path.join(OUT, "apple2e-keyboard.kicad_pcb"), board)
    pcbnew.SaveBoard(os.path.join(OUT, "plate.kicad_pcb"), plate)
    print("клавиш:", len(L.KEYS), " отверстий под стабилизаторы:", len(stabs))


if __name__ == "__main__":
    main()
