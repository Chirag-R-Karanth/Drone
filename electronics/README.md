# UnoHub signal breakout

Open UnoHub.kicad_sch and UnoHub.kicad_pcb separately in KiCad 7 or later. design.py regenerates both files from the connector table with Python 3. The local connector symbols are embedded. Use the PCB layout for pin order. The drawings in ../docs show the wider system.

This 50 x 56 mm two-layer board connects seven vertical 2.54 mm male headers. Use matching insulated female leads. The square pad marks pin 1. Fit one 1x9, one 1x4, one 1x3 and four 1x2 headers.

| Connector | Pins from 1 downward | Other end |
|---|---|---|
| J1 | 5V, GND, A4, A5, D0, D2, D3, D4, D5 | Separate jumper wires to Uno labels |
| J2 | 5V, GND, SDA, SCL | Adafruit IMU VIN, GND, SDA, SCL |
| J3 | 5V, GND, RX | Receiver +, ground, i-BUS SERVO signal |
| J4 to J7 | Signal, GND | M1 through M4 ESC thin leads |

**Use individual jumpers.** The order on J3 may differ from the receiver plug. Insulate ESC power contacts. Disconnect RX for uploads. Only the Uno's regulated 5V and logic signals belong here. Battery, motor and UBEC input current stay off this board.

Prototype layout, no mounting holes. Use insulated supports and secure the harness separately. Native KiCad opening, footprint checks, ERC and DRC are pending. Before fabrication, run both checks against the manufacturer's rules, verify drill sizes and connector fit, and inspect Gerbers. Before connecting devices, continuity-test each net and confirm isolation from its neighbors.
