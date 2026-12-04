from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents"))

from calibration_agent.campaign import load_pack, write_pack
from calibration_agent.config import FAMILY_SPECS, pack_dir
from calibration_agent.sampler import support_for_anchor


class PackTests(unittest.TestCase):
    def test_anchor_packs_load_and_have_support(self):
        for family in FAMILY_SPECS:
            path = pack_dir(ROOT, family)
            self.assertTrue(path.is_dir(), family)
            pack = load_pack(path)
            self.assertIn("parameters_denoising.json", pack)
            support = support_for_anchor(family, pack)
            self.assertGreaterEqual(len(support), 3, family)

    def test_write_pack_roundtrip(self):
        path = pack_dir(ROOT, "staggered")
        pack = load_pack(path)
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "pack"
            write_pack(dest, pack)
            again = load_pack(dest)
            self.assertEqual(
                again["parameters_denoising.json"]["mask_r_low"],
                pack["parameters_denoising.json"]["mask_r_low"],
            )
            self.assertTrue((dest / "parameters_sam.json").is_file())


if __name__ == "__main__":
    unittest.main()
