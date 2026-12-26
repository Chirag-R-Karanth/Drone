# Open-source mechanical simulation

**Executed native engineering solvers, not ANSYS output.** This is a
simulation screening study of the repository's custom frame, not a certified
airworthy design. The earlier [Python studies](../studies/README.md) are retained
as independently formulated, lower-fidelity comparators. The [assembly animation](../animation/README.md)
and [CAD viewer](../viewer/README.md) remain available.

| Stage | Open-source tool used | Purpose |
|---|---|---|
| 3D solid meshing | Gmsh 4.13.1 (OpenCASCADE) | Curved geometry, second-order tetrahedra |
| Static structural analysis | CalculiX 2.20 | Linear elasticity, stress and deflection |
| 3D airflow | OpenFOAM ESI v1912 | snappyHexMesh and steady simpleFoam RANS |
| Field visualization | VTK 9.3 + Matplotlib | Native output sampling, stress plots, residual history; compatible with ParaView |

## 1. Structural analysis — custom arm

![Native CalculiX stress solution](results/calculix/stress.png)

The bar, round motor pad, and seven bores are reconstructed from
[`frame.scad`](../v2/frame.scad) using curved OCC solids. The study fixes
all three translations in the arm's root region (x ≤ 55 mm), and applies
6 N downward distributed on the upper motor-pad strip (x ≥ 210 mm).
Units are N, mm and MPa. The assumed isotropic, homogeneous material has
E = 2,000 MPa and Poisson's ratio 0.35. These are placeholder elastic
properties, **not measured properties of a printed part**. The load is
a chosen screening load, not a measured propeller thrust.

Results extracted directly from native CalculiX DAT tables:

| Gmsh target size | Quadratic elements | Nodes | Mean motor-pad deflection | Peak integration-point von Mises |
|---:|---:|---:|---:|---:|
| 5 mm | 10,222 | 17,962 | 1.75329 mm | 4.70864 MPa |
| 3.5 mm | 23,748 | 39,238 | 1.75470 mm | 4.79088 MPa |
| 2.5 mm | 37,987 | 61,097 | 1.75526 mm | 4.79890 MPa |

The finest mesh gives maximum displacement 2.04136 mm and vertical
support reaction 5.9999999 N (equilibrium). Mean displacement changed by
0.032% between the two finest meshes; peak integration-point stress changed
by 0.17%. This is an encouraging mesh sensitivity check for this idealized
load/support model, not proof of stress convergence at all local features.
The plot colors element-average integration-point von Mises and exaggerates
deformation 10×; its legend does not represent the peak integration-point
stress in the table. No yield strength, safety factor or pass/fail is inferred.

- [Mesh sweep CSV](results/calculix/mesh_summary.csv) and per-run JSON/logs.
- [Coarse full solution VTK (gzip)](results/calculix/h5/arm_solution.vtk.gz)
  contains quadratic cells, nodal displacements and mean integration stresses.
- [Coarse native input deck (gzip)](results/calculix/h5/arm.inp.gz).
- Native generator and solver script: [calculix/arm.py](calculix/arm.py).
  Full fine-resolution fields and solver inputs can be regenerated.

## 2. External airflow — assembled stationary frame

The case uses the original [assembly STL](../v2/assembly.stl) converted from mm
to m, in a 1.80 × 1.00 × 0.80 m 3D domain. Air enters along +x at 5 m/s;
kinematic viscosity is 1.5e-5 m²/s; density used for pressure conversion is
1.225 kg/m³. Inlet turbulence intensity is assumed 5%; wall condition is
no-slip, outlet gauge pressure zero, outer sides symmetry planes.
Steady incompressible RANS uses the k-omega SST model, SIMPLE pressure/velocity
coupling and a snappyHexMesh body-fitted mesh. The geometry is static: there
are no resolved spinning blades, propeller slipstream, control response,
or motion. No boundary-layer prism stack was generated.

The mesh has 122,905 cells, 140,267 points and 7,753 drone-wall faces.
Standard checkMesh passed (maximum nonorthogonality 57.39°; maximum skewness
3.9825). **The extended geometry audit failed**, identifying 5,171 concave
cells, as well as 159 concave faces and 11 warped faces. The source STL
surface check reported two closed disconnected parts and very short edges.
The case is a preliminary qualitative airflow screening, not a
mesh-independent aerodynamic design or a validated drag estimate.

![OpenFOAM sampled velocity and pressure](results/openfoam/wind_tunnel.png)

The actual native solver reached the specified 350 SIMPLE iterations and
reported normal completion. Final first-corrector initial residuals were
Ux = 9.25e-5, Uy = 7.87e-4, Uz = 8.89e-4, p = 2.98e-3, k = 2.62e-4,
omega = 2.62e-5. The final global continuity error was 5.92e-7.
This is **not a demonstration of strict convergence**: pressure residual
remains above 1e-3, and no independent turbulence/mesh study has been run.

The sampled horizontal and vertical sections show velocities up to
5.75 and 5.91 m/s respectively, and gauge pressure spanning about
-11.57 to +15.29 Pa across the two sections. These are sampled-field
extrema, not whole-domain extremes. The streamlines are projected
in-plane flow directions, not 3D pathlines or particle tracks.
No drag, lift or flight performance is claimed.

![OpenFOAM residual history](results/openfoam/residuals.png)

- [Numerical summary](results/openfoam/summary.json), [residual history CSV](results/openfoam/residuals.csv),
  and [sampled field arrays](results/openfoam/sampled_fields.npz): SI units, actual
  sampled solver vectors, pressure and masks (invalid points = NaN).
- [Complete compressed native solver log](results/openfoam/log.simpleFoam.gz)
  and [mesh quality audit](results/openfoam/log.checkMesh.extended).
- [Case generator](openfoam/prepare.py), [native dictionaries](openfoam/template)
  and [runner](openfoam/run.sh). All inputs are included or generated from existing CAD.
- Full native volume fields are intentionally not committed; reproduce the
  case to inspect them with ParaView. In the execution environment, the
  first attempt failed in OpenFOAM's function-object SHA1 machinery;
  the successful run disabled optional function objects. The checked-in
  case does not rely on them.

## Reproduce on Linux (or WSL2)

Use an OpenFOAM installation whose shell environment exposes
`blockMesh`, `snappyHexMesh`, `checkMesh`, and `simpleFoam`.
The provided dictionaries target the ESI v1912 distribution; later releases
may require syntax changes. Install CalculiX (`ccx`), Gmsh with its Python
API, Python NumPy/Matplotlib, and VTK with Python bindings. For example on
a Debian version carrying these packages:

```sh
sudo apt install gmsh python3-gmsh calculix-ccx python3-vtk9 python3-numpy python3-matplotlib openfoam
# Source your OpenFOAM distribution's etc/bashrc if necessary.
# Run from the root of the cloned Drone repo:
python3 mechanical/solvers/calculix/arm.py --out /tmp/drone-ccx --meshes 5 3.5 2.5
bash mechanical/solvers/openfoam/run.sh /tmp/drone-cfd --speed 5 --iterations 350 --level 3
```

Both output directories must be new/empty. The structural script emits
native Gmsh meshes, CCX decks, DAT/FRD and VTK output. The CFD runner
retains native fields, mesh audits and sampled visualization outputs.
Open `/tmp/drone-cfd/case.foam` in ParaView; choose the last saved
iteration, apply a Slice or Stream Tracer and color by U magnitude or p
(the native p field is kinematic pressure, m²/s²). For the committed
coarse FEA model, decompress the VTK and open it in ParaView, then choose
Warp By Vector (displacement_mm) or the mean integration stress scalar.

## Next validation steps

1. Measure arm material properties and bench deflection under known loads.
2. Model bolt and plate contact, motor mass, load combinations, fatigue and
   actual print orientation.
3. Repair/clean triangulation, resolve extended mesh quality failures, refine
   mesh/wall layers, assess y+ and repeat CFD at independent mesh sizes.
4. Add measured thrust/rotor boundary models and compare against wind-tunnel
   or tethered measurements. Do not select flight hardware from this study.
