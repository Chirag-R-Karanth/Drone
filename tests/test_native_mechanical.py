"""Checks the reproducible native case generator and committed solver evidence."""
import csv
import json
import tempfile
import unittest
from pathlib import Path
import numpy as np
from mechanical.solvers.openfoam import prepare

BASE=Path(__file__).resolve().parents[1]/"mechanical"/"solvers"
RESULTS=BASE/"results"

class NativeMechanicalTests(unittest.TestCase):
    def test_native_case_reproduction(self):
        with tempfile.TemporaryDirectory() as tmp:
            case=prepare.prepare(Path(tmp)/"case",speed=5,iterations=350)
            self.assertIn("(5 0 0)",(case/"0/U").read_text())
            self.assertIn("endTime 350;",(case/"system/controlDict").read_text())
            self.assertIn("writeInterval 50;",(case/"system/controlDict").read_text())
            self.assertNotIn("@LEVEL@",(case/"system/snappyHexMeshDict").read_text())
            original=next(l.split()[1:] for l in prepare.CAD.read_text().splitlines() if l.strip().startswith("vertex "))
            scaled=next(l.split()[1:] for l in (case/"constant/triSurface/drone.stl").read_text().splitlines() if l.strip().startswith("vertex "))
            np.testing.assert_allclose(np.array(original,dtype=float)/1000,np.array(scaled,dtype=float),atol=1e-10)
            with self.assertRaises(FileExistsError):prepare.prepare(case)

    def test_calculix_evidence(self):
        root=RESULTS/"calculix"
        with (root/"mesh_summary.csv").open() as f: runs=list(csv.DictReader(f))
        self.assertEqual(len(runs),3)
        for row in runs:
            self.assertAlmostEqual(float(row["vertical_reaction_N"]),float(row["load_N"]),places=4)
            self.assertGreater(float(row["peak_integration_vm_MPa"]),0)
            self.assertGreater(float(row["gmsh_min_SICN"]),0)
            self.assertIn("Job finished",(root/f'h{float(row["mesh_target_mm"]):g}'/"solver.log").read_text())
        coarse,medium,fine=runs
        self.assertLess(int(coarse["elements"]),int(medium["elements"]))
        self.assertLess(int(medium["elements"]),int(fine["elements"]))
        self.assertLess(abs(float(medium["mean_motor_displacement_mm"])/float(fine["mean_motor_displacement_mm"])-1),.001)

    def test_openfoam_evidence(self):
        root=RESULTS/"openfoam"
        summary=json.loads((root/"summary.json").read_text())
        self.assertEqual(summary["iteration"],350)
        self.assertGreater(summary["cells"],100000)
        self.assertTrue(summary["standard_mesh_check_passed"])
        self.assertFalse(summary["extended_mesh_check_passed"])
        with np.load(root/"sampled_fields.npz") as data:
            for plane in ("xy","xz"):
                valid=data[f"{plane}_valid"]
                self.assertTrue(valid.any() and (~valid).any())
                self.assertTrue(np.isfinite(data[f"{plane}_u"][valid]).all())
        with (root/"residuals.csv").open() as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),350)
        self.assertLess(abs(float(rows[-1]["continuity_global"])),.001)
