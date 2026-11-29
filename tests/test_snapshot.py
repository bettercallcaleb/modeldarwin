import hashlib
import json
import sys
import unittest
from pathlib import Path

import numpy as np
from snapshot import Snapshot

ROOT = Path(__file__).resolve().parents[1]

class SnapshotTests(unittest.TestCase):
    def test_known_views(self):
        expected = json.loads((ROOT / "tests/golden.json").read_text())
        for filename, angles in expected.items():
            state = Snapshot(ROOT / "snapshots" / filename)
            for angle, digest in angles.items():
                with self.subTest(snapshot=filename, angle=angle):
                    _, _, (rgb, depth, labels), paint = state.render(state.orbit(float(angle)))
                    self.assertEqual(rgb.shape, (256, 256, 3))
                    self.assertEqual(hashlib.sha256(rgb.tobytes()).hexdigest(), digest)
                    self.assertTrue(np.all(labels[paint] == 1))
                    self.assertTrue(np.all(rgb[labels == 255] == 105))
        self.assertNotIn("torch", sys.modules)

    def test_orbit_bounds(self):
        state = Snapshot(ROOT / "snapshots/world-794-239.npz")
        with self.assertRaises(AssertionError):
            state.orbit(elevation=100)

if __name__ == "__main__":
    unittest.main()
