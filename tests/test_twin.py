import unittest
import csv
import tempfile
from pathlib import Path
from lab.twin import parse, Twin, demo, replay, FIELDS


class Stream(unittest.TestCase):
    def test_optional(self):
        row = parse("B,500,0,0,0,0,1,0,0,0,31,,")
        self.assertEqual(row[0],.5)
        self.assertIsNone(row[-1])
        self.assertTrue(Twin().step(row)[-1])
        with self.assertRaises(ValueError):
            parse("B,500,0")

    def test_record(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"test.csv"
            row = next(demo())
            with open(path,"w",newline="") as f:
                csv.writer(f).writerows([FIELDS,row])
            self.assertEqual(list(replay(path)),[row])

    def test_energy(self):
        twin = Twin()
        for n in range(51):
            twin.step([n/50,0,0,0,0,1,0,0,0,25,12,2])
        self.assertAlmostEqual(twin.energy.wh,24/3600)
        self.assertAlmostEqual(twin.energy.mah,2/3.6)
