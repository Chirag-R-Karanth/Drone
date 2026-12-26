# Mechanical fit study

Open quad.scad in OpenSCAD and use F5 for the assembly view. The nose is +Y. Change part to "deck", "bridge" or "tray" and render with F6. The individual STL files are provided in millimetres. View assembly.stl on GitHub as a spatial reference only. The large discs show the swept prop areas. The frame and boards are simplified envelopes.

| Part | Quantity | Dimensions in mm |
|---|---|---|
| deck | 1 | 104 x 104 x 3 with 70 mm square nominal frame spacing |
| bridge | 2 | 96 x 8 x 3 with 88 and 32 mm hole spacing |
| tray | 1 | 44 x 38 x 2 with 32 x 26 mm mounting pattern |

1. Measure the frame before printing. Edit boltSquare and deckSize to suit the actual frame. Verify all slots clear the frame, wires and each other. Print a paper template at actual size first.
2. Mount the deck on four 11 mm insulating spacers. Use the 14 mm slots for two straps around the Uno over a nonconductive backing. Route straps away from headers, reset and components. Leave clearance underneath for solder pins.
3. Fit four 28 mm M3 standoffs at x = +/-44 and y = +/-13. Fit one bridge across each pair at constant y. Check USB and cable access.
4. Bolt the tray to the inner holes of both bridges. Center the IMU with a thin insulating mounting pad. Keep its X arrow forward. Confirm the sensor fits between fasteners.
5. Check for flex and interference on the bench with props removed. The board, antenna, ESCs and cable harness need separate clearance checks. This is a prototype electronics mount for a purchased frame. It has no structural or flight qualification.

## CAD visualization and simulations

- [Offline interactive viewer](viewer/README.md) — both designs and individual parts.
- [Exploded-to-assembled custom frame animation](animation/README.md) — MP4 and GIF.
- [Native Gmsh, CalculiX and OpenFOAM solver results](solvers/README.md) — 3D structural and airflow simulation, mesh checks, plots and reproducible cases.
- [Structural analysis and virtual wind tunnel](studies/README.md) — executed
  Python continuum FEA and reduced-Re LBM, plots, raw results, APDL deck and
  Fluent geometry handoff. ANSYS execution remains pending.

![Custom frame animation](animation/assembly.gif)
