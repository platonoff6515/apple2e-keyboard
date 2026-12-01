# Apple IIe Enhanced — keyboard with MX switches

[Русская версия](README.ru.md)

An open replica of the **Apple IIe Enhanced** keyboard (without numeric keypad): a modern PCB for Cherry MX switches that connects to the Apple IIe motherboard with the standard ribbon cable (connector J17, 26 pin). KiCad 8 sources, Gerbers for ordering and 3D models are in this repository.

![Board, top view](docs/pcb_green_top.jpg)

## Overview

- 63 keys in the original layout: 62 keys plus a separate RESET. 5.5U space bar, 2.25U Shift, 1.75U Control and Return.
- Two-layer board, about 340 × 102 mm, green solder mask, gold "rainbow" logo stripes (ENIG), mounting slots as on the original.
- Passive 10 × 8 matrix without diodes, like the original keyboard. The motherboard decodes the key presses.
- Two LEDs: power and Caps Lock.
- Optional plate with cutouts for MX switches and stabilizers (outline in DXF/STEP).

![Bottom view](docs/pcb_green_bottom.jpg)

![3D view](docs/render_iso.jpg)

![Board, isometric](docs/render_iso_board.jpg)

## Schematic

The schematic matches the routed board.

![Schematic](docs/schematic.svg)

More on the matrix and pinout: [docs/matrix.md](docs/matrix.md).

## Manufacturing files

| File | What it is |
|---|---|
| [`fabrication/apple2e-keyboard-gerbers.zip`](fabrication/apple2e-keyboard-gerbers.zip) | Gerber X2 and Excellon drill files — upload to the fab as is |
| `fabrication/gerber/` | the same, unpacked |
| [`fabrication/plate-gerbers.zip`](fabrication/plate-gerbers.zip) | plate Gerbers — order separately, as a 2-layer board without copper (FR4, 1.5–1.6 mm): solder mask and silkscreen on both sides, empty drill file |
| `fabrication/plate-edge.dxf`, `fabrication/plate.step` | plate (outline, 14 × 14 mm MX cutouts, 7 × 15 mm stabilizer cutouts) |
| [`fabrication/bom.csv`](fabrication/bom.csv) | grouped BOM (including keycaps, stabilizers, cable) |
| [`fabrication/bom_detail.csv`](fabrication/bom_detail.csv) | BOM by reference designator |
| [`fabrication/positions.csv`](fabrication/positions.csv) | component positions (for assembly) |

Board order options: 2 layers, 1.6 mm, green solder mask, white silkscreen, ENIG finish (the logo is exposed copper; with HASL the stripes will be silver), minimum track and clearance 0.3 mm.

## Files for modification

- `source/kicad/` — KiCad 8 projects: the board `apple2e-keyboard.kicad_pcb` (routed, no DRC violations, no unrouted nets) and the plate `plate.kicad_pcb`. Switch models are in `source/kicad/models/`.
- `3d/` — model of the board with all components (STEP, GLB).

Exporting Gerbers from KiCad:

```
cd source
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts --subtract-soldermask -o gerber/ kicad/apple2e-keyboard.kicad_pcb
kicad-cli pcb export drill --format excellon --excellon-separate-th --drill-origin absolute --excellon-units mm --generate-map --map-format gerberx2 -o gerber/ kicad/apple2e-keyboard.kicad_pcb
```

## Status and honest caveats

This is **rev A**: the board has **not been manufactured or tested on hardware** yet. Before ordering a batch, note:

- Connector J17 goes on the **underside** of the board: the plate sits above the board, and the ribbon cable runs down, straight to the motherboard. Pin 1 is marked on the bottom silkscreen.
- The board outline, slots and J17 position were derived from photos and cross-checked against two sources; accuracy is about ±2 mm. Compare with a real keyboard.
- The matrix comes from public sources; several cells were corrected by hand, and the UP/DOWN position is not confirmed against Sather, "Understanding the Apple IIe" (pp. 7-16/7-17). See [docs/matrix.md](docs/matrix.md).
- The 5.5U space bar uses a 6.25U stabilizer (the library has no 5.5U one).
- The 7 × 15 mm stabilizer cutouts in the plate have **not been checked** against a manufacturer drawing or real parts. Print `plate-edge.dxf` at 1:1 and compare before ordering. Also measure the stem spacing of your space bar keycap: the board and plate assume about 100 mm.
- CAPS LOCK is a momentary switch; the original is latching.
- The LED circuit (+5V — R — LED — GND and CAPSLOCK) is an assumption.
- Keycaps in the 3D model are placeholders.

If you find a mistake or build the board, write to the Telegram group: [t.me/appleiirus](https://t.me/appleiirus).

## License

© 2026 Apple II RUS ([t.me/appleiirus](https://t.me/appleiirus)), author — [@Platonoff_I](https://t.me/Platonoff_I).

- Board, schematic, Gerbers, 3D models, images and documentation — [CC BY 4.0](LICENSE-CC-BY-4.0.txt): free to use, modify and manufacture, including commercially, **with mandatory attribution** and a link to this repository.

"Apple" and "Apple IIe" are trademarks of Apple Inc.; this is an independent project not affiliated with the company.
