from pathlib import Path
import re
import unittest
import numpy as np


class Evidence(unittest.TestCase):
    def test_links(self):
        for file in [Path("README.md"),*Path("reports").glob("*.md")]:
            for target in re.findall(r"\]\(([^)]+)\)",file.read_text(encoding="utf8")):
                if not target.startswith(("http","#")):
                    self.assertTrue((file.parent/target).exists(),target)

    def test_trials(self):
        trials = np.loadtxt("reports/data/trials.csv",delimiter=",")
        self.assertEqual(trials.shape,(40,3))
        np.testing.assert_allclose(np.percentile(trials[:,1:],[50,95],axis=0),
                                   [[.23405,.11529],[.56524,.14857]],atol=.00001)
