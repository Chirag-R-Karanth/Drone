# UnoShield prototype

This is a 34 x 54 mm partial-width Uno R3 daughterboard. It integrates the Uno, IMU module, radio and motor signal harness using removable connectors. The Uno remains the processor. The IMU is on a separate vibration-isolated mount. The original UnoHub is an alternative harness.

Top view with USB at left. All headers use 2.54 mm spacing. Install J1 through J3 facing down, with extra clearance for the Uno ICSP pins. Check row spacing (48.26 mm), alignment and polarity on a 1:1 print against your actual board before fabrication. Use the [Uno reference drawings](https://docs.arduino.cc/hardware/uno-rev3/).

| Connector | From square pin to last |
|---|---|
| J1 | D5, D4, D3, D2, unused D1, D0 |
| J2 | 5V, adjacent GND |
| J3 | A4, A5 |
| J4 | IMU VIN, GND, SDA, SCL |
| J5 | Receiver +, GND, signal |
| J6 to J9 from left | M4, M3, M2, M1. Top pin signal and lower pin GND |

Only logic signals and regulated 5V pass through this board. No battery pads. Remove RX for programming. Route power sensor leads directly to Uno A0 and A1. Do not connect both shield and UnoHub. Rebuild with python design.py from this directory. Pin labels in the schematic define net connections. The unused TX pin has no outgoing trace. Check footprint orientation and socket clearance manually. Native ERC, DRC, stack fit and hardware testing are still required.
