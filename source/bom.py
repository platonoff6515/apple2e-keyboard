#!/usr/bin/env python3
"""BOM из платы: out/bom.csv (по группам) и out/bom_detail.csv (по обозначениям) + out/positions.csv (координаты для сборки).
Запуск: PYTHONPATH=/usr/lib/python3.8/site-packages python3 bom.py   (нужны pcbnew и kicad-cli)"""
import csv
import os
import subprocess
from collections import OrderedDict

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PCB = os.path.join(HERE, "kicad", "apple2e-keyboard.kicad_pcb")

DESC = {
    "SW_": ("Переключатель Cherry MX-совместимый, PCB 3/5 pin", "MX"),
    "J": ("Разъём IDC-header 2×13, шаг 2,54 мм, вертикальный, на нижней стороне платы (J17)", "IDC 2x13"),
    "D_": ("Светодиод 3 мм, THT", "LED 3mm"),
    "R_": ("Резистор 330 Ом, 0,25 Вт, THT", "330R"),
}


def kind(ref):
    for p in ("SW_", "D_", "R_", "J"):
        if ref.startswith(p):
            return p
    return ""


def main():
    os.makedirs(OUT, exist_ok=True)
    b = pcbnew.LoadBoard(PCB)
    groups = OrderedDict()
    detail = []
    for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
        ref, fpid = fp.GetReference(), str(fp.GetFPID().GetLibItemName())
        k = kind(ref)
        value = {"SW_": "MX", "J": "IDC 2x13", "D_": "LED 3mm", "R_": "330R"}.get(k, fp.GetValue())
        detail.append((ref, value, fpid, DESC.get(k, ("", ""))[0]))
        key = (k, value, fpid)
        groups.setdefault(key, []).append(ref)
    rows = [("Позиции", "Кол-во", "Значение", "Футпринт", "Описание")]
    for (k, value, fpid), refs in groups.items():
        rows.append((", ".join(refs) if len(refs) <= 6 else "%s … %s" % (refs[0], refs[-1]), len(refs), value, fpid,
                     DESC.get(k, ("", ""))[0]))
    # детали вне платы
    n_sw = sum(len(r) for (k, _, _), r in groups.items() if k == "SW_")
    two25 = sum(1 for (k, _, f), r in groups.items() if "2.25u" in f for _ in r)
    rows.append(("—", n_sw, "Колпачки MX", "—", "по раскладке Apple IIe, профиль на выбор (в плату не входят)"))
    rows.append(("—", two25, "Стабилизатор Cherry 2U (PCB mount)", "—", "под SHIFT 2,25U (отдельная деталь)"))
    rows.append(("—", 1, "Стабилизатор Cherry 6.25U (PCB mount)", "—", "под пробел 5,5U"))
    rows.append(("—", 1, "Кабель IDC 26 pin", "—", "к материнской плате Apple IIe (J17)"))
    for name, data in (("bom.csv", rows), ("bom_detail.csv", [("Обозначение", "Значение", "Футпринт", "Описание")] + detail)):
        with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerows(data)
    subprocess.run(["kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--use-drill-file-origin",
                    "-o", os.path.join(OUT, "positions.csv"), PCB], check=True, capture_output=True)
    print("позиций: %d, групп: %d" % (len(detail), len(rows) - 1))


if __name__ == "__main__":
    main()
