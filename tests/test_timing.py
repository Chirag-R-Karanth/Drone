import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from lab.twin import FIELDS, replay
from lab.timing import summarize, demo


class Timing(unittest.TestCase):
    def test_recording(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "capture.csv"
            rows = list(demo())[:4]
            with path.open("w", newline="") as stream:
                csv.writer(stream).writerows([FIELDS, rows[0], rows[1], rows[3]])
            self.assertEqual(summarize(replay(path))["interval_ms"], {20: 1, 40: 1})

    def test_demo(self):
        self.assertEqual(summarize(demo())["interval_ms"], {20: 1499})

    def test_gap(self):
        report = summarize([[1], [1.03], [1.07], [1.13]])
        self.assertEqual(report["gaps_over_30_ms"], 2)
        self.assertEqual(report["first_gap_ends_at"], 3)

    def test_invalid(self):
        for times in ([], [0], [1, 1], [2, 1], [None, 1], [0, float("nan")]):
            with self.subTest(times=times), self.assertRaises(ValueError):
                summarize([[t] for t in times])
