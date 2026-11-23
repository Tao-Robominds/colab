import json
import shutil
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

from rsi4tun.quality_proxy import (
    FEATURE_IDS,
    SAFEGUARD_IDS,
    features_from_arrays,
    iter_tune_roots,
    leave_one_arm_out_mae,
    load_quality_measurements,
    load_quality_rows,
    maybe_write_quality_proxy,
    measure_from_arrays,
    measure_from_final_csv,
    quality_proxy_record,
)


def _tiny_cloud(*, radius_offset: float = 0.0):
    pred = np.array([1, 1, 0, 2, 1, 1], dtype=int)
    radius = np.array([2.75, 2.76, 2.74, 2.80, 2.753, 2.755], dtype=float) + radius_offset
    h = np.linspace(0, 1, 6)
    theta = np.linspace(0, 1, 6)
    rings = np.array([0, 0, -1, 1, 0, 0])
    intensity = np.array([-1000.0, -1500.0, -100.0, -900.0, -1050.0, -980.0])
    return pred, radius, h, theta, rings, intensity


class QualityResponseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tune = ROOT / "data/development/1-1/grok/tune"
        cls.quality_path = ROOT / "dikw/wisdom/staggered_quality_proxy.json"
        cls.experience_path = ROOT / "dikw/wisdom/staggered_tune_experience_grok.md"
        cls.quality_bytes = (
            cls.quality_path.read_bytes() if cls.quality_path.is_file() else b""
        )

    def tearDown(self):
        if self.quality_bytes:
            self.quality_path.write_bytes(self.quality_bytes)

    def test_measurement_returns_features_and_safeguards(self):
        pred, radius, h, theta, rings, intensity = _tiny_cloud()
        measured = measure_from_arrays(
            pred, radius, h=h, theta=theta, rings=rings, intensity=intensity
        )
        self.assertEqual(set(measured["features"]), set(FEATURE_IDS))
        self.assertEqual(set(measured["safeguards"]), set(SAFEGUARD_IDS))
        self.assertIn("intensity_floor", measured)
        self.assertIsInstance(measured["intensity_floor"], float)
        self.assertNotIn("background_frac", measured["features"])
        self.assertNotIn("lining_r_p50", measured["features"])
        self.assertNotIn("dark_lining_frac", measured["features"])
        features = features_from_arrays(
            pred, radius, h=h, theta=theta, rings=rings, intensity=intensity
        )
        self.assertEqual(features, measured["features"])

    def test_uniform_radius_offset_leaves_residual_unchanged(self):
        pred, radius, h, theta, rings, intensity = _tiny_cloud()
        base = measure_from_arrays(
            pred, radius, h=h, theta=theta, rings=rings, intensity=intensity
        )
        shifted = measure_from_arrays(
            pred,
            radius + 0.01,
            h=h,
            theta=theta,
            rings=rings,
            intensity=intensity,
        )
        self.assertAlmostEqual(
            base["features"]["lining_r_residual"],
            shifted["features"]["lining_r_residual"],
            places=5,
        )
        self.assertNotAlmostEqual(float(np.median(radius[pred >= 1])), float(np.median((radius + 0.01)[pred >= 1])), places=5)

    def test_low_intensity_frac_is_not_forced_to_predicted_p10(self):
        # Surface band around 2.75; half the lining is proud at 2.82 with dark intensity.
        pred = np.array([1, 1, 1, 1, 1, 1, 1, 1, 1, 1], dtype=int)
        radius = np.array([2.75, 2.75, 2.75, 2.75, 2.75, 2.82, 2.82, 2.82, 2.82, 2.82])
        h = np.linspace(0, 1, 10)
        theta = np.linspace(0, 1, 10)
        rings = np.zeros(10, dtype=int)
        intensity = np.array(
            [-1000.0, -1010.0, -990.0, -1005.0, -995.0, -1800.0, -1850.0, -1900.0, -1750.0, -1820.0]
        )
        measured = measure_from_arrays(
            pred, radius, h=h, theta=theta, rings=rings, intensity=intensity
        )
        predicted_p10_frac = float(
            (intensity[pred >= 1] < np.percentile(intensity[pred >= 1], 10)).mean()
        )
        self.assertAlmostEqual(predicted_p10_frac, 0.1, places=5)
        self.assertGreater(measured["features"]["low_intensity_frac"], 0.3)
        self.assertNotAlmostEqual(
            measured["features"]["low_intensity_frac"],
            predicted_p10_frac,
            places=5,
        )

    def test_quality_proxy_file_lists_arm_safeguards(self):
        record = json.loads(self.quality_path.read_text())
        self.assertEqual(record["status"], "development_fit_pending")
        self.assertEqual(set(record["feature_ids"]), set(FEATURE_IDS))
        self.assertEqual(set(record["safeguard_ids"]), set(SAFEGUARD_IDS))
        self.assertEqual(len(record["arms"]), record["n_rows"])
        self.assertGreater(record["n_rows"], 10)
        rows = load_quality_rows(
            tune_roots=iter_tune_roots(ROOT / "data/development/1-1")
        )
        loo = leave_one_arm_out_mae(rows)
        self.assertAlmostEqual(loo, record["leave_one_arm_out_mae"], places=5)
        measurements = load_quality_measurements(
            tune_roots=iter_tune_roots(ROOT / "data/development/1-1")
        )
        by_id = {item["run_id"]: item for item in measurements}
        for arm in record["arms"]:
            self.assertEqual(set(arm["features"]), set(FEATURE_IDS))
            self.assertEqual(set(arm["safeguards"]), set(SAFEGUARD_IDS))
            self.assertEqual(arm["safeguards"], by_id[arm["run_id"]]["safeguards"])

    def test_grok_experience_page_records_a45_stack(self):
        text = self.experience_path.read_text()
        self.assertTrue(self.experience_path.is_file())
        self.assertIn("## a45_a44_intensity_m1400", text)
        self.assertIn("dark_lining_below", text)
        self.assertIn("-1400", text)
        self.assertIn("12.4", text)
        self.assertIn('"2": 1', text)
        a45 = text.split("## a45_a44_intensity_m1400", 1)[1].split("## ", 1)[0]
        self.assertNotIn("overrides `{}`", a45)
        self.assertNotIn("+1 lining cycle", text.lower())

    def test_refit_writes_only_when_digest_changes(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            development = tmp / "data/development/1-1"
            model_tune = development / "probe" / "tune"
            model_tune.mkdir(parents=True)
            for index, miou in enumerate((0.80, 0.82, 0.84), start=1):
                arm = model_tune / f"a{index:02d}"
                arm.mkdir()
                pd.DataFrame(
                    {
                        "h": np.linspace(0, 1, 8),
                        "theta": np.linspace(0, 1, 8),
                        "r": np.array([2.75, 2.76, 2.74, 2.80, 2.753, 2.755, 2.752, 2.758]),
                        "pred": [1, 1, 0, 2, 1, 1, 1, 0],
                        "pred_ring": [0, 0, -1, 1, 0, 0, 0, -1],
                        "intensity": [-1000.0, -1500.0, -100.0, -900.0, -1050.0, -980.0, -1100.0, -120.0],
                    }
                ).to_csv(arm / "final.csv", index=False)
                eval_dir = arm / "evaluation"
                eval_dir.mkdir()
                (eval_dir / "performance.md").write_text(
                    f"- Mean IoU (mIoU): {miou:.3f}\n"
                )
            out = tmp / "staggered_quality_proxy.json"
            path, written = maybe_write_quality_proxy(path=out, development_case=development)
            self.assertTrue(written)
            first = json.loads(path.read_text())
            self.assertEqual(set(first["feature_ids"]), set(FEATURE_IDS))
            self.assertEqual(set(first["safeguard_ids"]), set(SAFEGUARD_IDS))
            self.assertEqual(len(first["arms"]), 3)
            for arm in first["arms"]:
                self.assertEqual(set(arm["features"]), set(FEATURE_IDS))
                self.assertEqual(set(arm["safeguards"]), set(SAFEGUARD_IDS))
            path_again, written_again = maybe_write_quality_proxy(
                path=out, development_case=development
            )
            self.assertFalse(written_again)
            self.assertEqual(json.loads(path_again.read_text()), first)
        finally:
            shutil.rmtree(tmp)

    def test_final_csv_roundtrip_on_tiny_cloud(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            path = tmp / "final.csv"
            pd.DataFrame(
                {
                    "h": [0.0, 0.1, 0.2, 0.3],
                    "theta": [0.0, 0.2, 0.4, 0.6],
                    "r": [2.75, 2.76, 2.74, 2.80],
                    "pred": [1, 1, 0, 2],
                    "pred_ring": [0, 0, -1, 1],
                    "intensity": [-1000.0, -1500.0, -100.0, -900.0],
                }
            ).to_csv(path, index=False)
            measured = measure_from_final_csv(path)
            self.assertEqual(set(measured["features"]), set(FEATURE_IDS))
            self.assertEqual(set(measured["safeguards"]), set(SAFEGUARD_IDS))
            self.assertGreater(measured["features"]["lining_frac"], 0.0)
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
