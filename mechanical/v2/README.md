# Custom 450 mm concept frame

Open frame.scad in OpenSCAD. Change part to arm, plate, skid or cover, render with F6 and export in millimetres. Assembly is the default. The center block indicates the board envelope. Test connector clearance including the proposed shield, the sensor and all cables separately.

| Part | Count | Fit check |
|---|---|---|
| Arm | 4 | Verify the 16 and 19 mm opposing motor hole spacings and center clearance |
| Plate | 2 | 136 mm square, battery slots and center cable access |
| Skid | 2 | 60 mm tall, 50 mm attachment pitch |
| Cover | 1 | USB cutout toward left, 100 mm square mounting centers |

Dry fit the two plates around the arm roots. The two holes per arm align at radii 38 and 55 mm. Skids attach under the lower plate before closing it. Mount electronics on insulated spacers on the upper plate. Fit cover with separate spacers inside at all four corners. Check the power distribution board, battery retention, wiring bend radii and antenna exits on a physical mockup. The earlier deck is for the commercial frame only.

Run python -m lab.fea from the repository root for an idealized arm study. The model uses a 170 mm cantilever from the outer bolt to motor center with a solid 20 x 12 mm section, a 70 g tip mass and 6 N tip load. Material assumptions are 2 GPa and 1240 kg/m3. Compare mesh refinement and the analytical tip check. This omits holes, joint slip, fatigue, landing impact, print anisotropy and motor excitation. Treat these as fit models. No structural approval for flight.

## Additional design evidence

- [Interactive models for both designs](../viewer/README.md)
- [Custom frame assembly animation](../animation/README.md)
- [3D continuum stress, virtual wind tunnel and ANSYS handoff](../studies/README.md)
