#!/usr/bin/env python3
"""Трассировка платы: экспорт DSN -> Freerouting -> импорт SES.
Нужен freerouting.jar (путь в переменной FREEROUTING), Java и xvfb (Freerouting требует экран);
-da отключает отправку статистики.
Запуск: PYTHONPATH=/usr/lib/python3.8/site-packages python3 route.py
"""
import os
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "kicad", "apple2e-keyboard.kicad_pcb")
DSN = os.path.join(HERE, "kicad", "apple2e-keyboard.dsn")
SES = os.path.join(HERE, "kicad", "apple2e-keyboard.ses")
JAR = os.environ.get("FREEROUTING", "/tmp/freerouting.jar")

b = pcbnew.LoadBoard(PCB)
REUSE = os.environ.get("REUSE_SES") == "1" and os.path.exists(SES)   # только импортировать готовый SES
if not REUSE:
    if not pcbnew.ExportSpecctraDSN(b, DSN):
        sys.exit("не удалось экспортировать DSN")
    if os.path.exists(SES):
        os.remove(SES)
r = None if REUSE else subprocess.run(["xvfb-run", "-a", "java", "-jar", JAR, "-da", "-de", DSN, "-do", SES, "-mp", "40"],
                   capture_output=True, text=True, timeout=1500)
if r is not None:
    print(r.stdout[-1500:], r.stderr[-1500:])
if not os.path.exists(SES):
    sys.exit("Freerouting не создал SES")
if not pcbnew.ImportSpecctraSES(b, SES):
    sys.exit("не удалось импортировать SES")
pcbnew.SaveBoard(PCB, b)
print("трассы импортированы")
