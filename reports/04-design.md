# 04 / Electrical and structural design

## Board review

The proposed 34 x 54 mm UnoShield gathers radio, IMU and four ESC signal headers on a partial Uno R3 shield. The board assumes a 48.26 mm row spacing. It reuses the Uno and an isolated sensor module. Battery power distribution remains external. This is a connector carrier, not a standalone MCU board.

The connectivity test walks the segment endpoints for each declared net. It reached the expected three supply pads, seven ground pads and both ends of each of seven signal nets. The single unused TX pad remains separate. The test will not identify a bad schematic assumption, unintended copper intersection or reversed connector. Inspect against the [Arduino reference](https://docs.arduino.cc/hardware/uno-rev3/), open the [design](../electronics/v2/README.md) in KiCad and run ERC and DRC before ordering.

## Frame concept

The custom 450 mm concept uses four arms between two plates, two skids and a vented cover. OpenSCAD produced a complete assembly and the four unique component meshes. Each individual mesh edge occurred twice. That checks closure only. Check fastener access, prop clearance, sensor placement, wire exits and mass distribution on a non-powered mockup.

## Arm bending

Model the 170 mm span from the outer mounting bolt to the motor as a clamped beam. The assumed 20 x 12 mm solid cross-section gives second moment of area I = width times height cubed / 12. Assume E = 2 GPa, density = 1240 kg/m3, a 70 g tip mass and a static end load of 6 N. Assemble the Euler-Bernoulli element stiffness and consistent mass matrices. Remove both root degrees of freedom, solve K u = f and obtain natural frequencies from the eigenvalues of K relative to M.

| Elements | First mode Hz | Second mode Hz | Third mode Hz |
|---|---:|---:|---:|
| 4 | 32.967 | 388.87 | 1234.76 |
| 8 | 32.967 | 388.64 | 1227.69 |
| 16 | 32.967 | 388.63 | 1227.21 |

All three meshes predict 1.706 mm static deflection, consistent with F L cubed / (3 E I). Nominal bending stress at the root is 2.125 MPa. Convergence confirms numerical consistency under the chosen assumptions. Actual printed material, joints and the hole pattern could substantially change these results.

The first predicted resonance exceeds the 25 Hz Nyquist limit of the dashboard stream. Use separate higher-rate instrumentation to check it. Do not infer structural safety from this model.
