import unittest
from pathlib import Path

import super_neuron_core


ROOT = Path(__file__).parents[1]


class PackageBoundaryTests(unittest.TestCase):
    def test_import_root_and_version(self):
        self.assertEqual(super_neuron_core.__version__, "1.0.0")

    def test_package_has_no_research_artifacts(self):
        names = {path.name for path in ROOT.rglob("*") if path.is_file()}
        forbidden = {
            "EventQueue.py",
            "SpikeRouter.py",
            "phase48",
            "phase49",
            "phase50",
            "phase51",
        }
        self.assertFalse(names & forbidden)
        self.assertFalse(
            any("phase-4" in str(path).lower() for path in ROOT.rglob("*"))
        )


if __name__ == "__main__":
    unittest.main()
