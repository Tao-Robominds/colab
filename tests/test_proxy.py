from dataclasses import replace
import unittest

from rsi4tun.proxy import DevelopmentRow, FrozenProxy, fit_proxy


def training_rows():
    rows = []
    for case in ("train-a", "train-b"):
        for index, (x, y) in enumerate(((0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0))):
            rows.append(
                DevelopmentRow(
                    case,
                    case + "-group",
                    case + str(index),
                    (("x", x), ("y", y)),
                    0.2 + 0.5 * x + 0.3 * y,
                    index == 0,
                )
            )
    return tuple(rows)


class ProxyTests(unittest.TestCase):
    def setUp(self):
        self.training = training_rows()
        self.proxy = fit_proxy(
            self.training,
            ("x", "y"),
            proxy_id="p1",
            evidence_contract_digest="contract-v1",
            backend="synthetic",
        )

    def test_fit_remains_unusable_until_released(self):
        with self.assertRaisesRegex(ValueError, "unvalidated_proxy"):
            self.proxy.score({"x": 0.5, "y": 1.0}, "contract-v1", "synthetic")

    def test_predict_ranks_higher_feature_values_higher(self):
        high = self.proxy.predict({"x": 0.6, "y": 1.0}, "contract-v1", "synthetic")
        low = self.proxy.predict({"x": 0.8, "y": 0.0}, "contract-v1", "synthetic")
        self.assertGreater(high, low)

    def test_duplicate_feature_names_are_rejected(self):
        duplicate = replace(self.training[0], features=(("x", 0.1), ("x", 0.9)))
        with self.assertRaisesRegex(ValueError, "invalid_development_features"):
            fit_proxy(
                (duplicate,) + self.training[1:],
                ("x",),
                proxy_id="bad",
                evidence_contract_digest="contract-v1",
                backend="synthetic",
            )

    def test_duplicate_run_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate_development_run"):
            fit_proxy(
                self.training + (self.training[0],),
                ("x",),
                proxy_id="bad",
                evidence_contract_digest="contract-v1",
                backend="synthetic",
            )

    def test_overflow_is_not_clipped_into_a_perfect_score(self):
        proxy = FrozenProxy(
            "overflow",
            ("x",),
            (0.0,),
            (1.0,),
            (1e308,),
            0.0,
            "contract-v1",
            "fixture",
            "synthetic",
        )
        with self.assertRaisesRegex(ValueError, "non_finite_measurement"):
            proxy.predict({"x": 1e308}, "contract-v1", "synthetic")


if __name__ == "__main__":
    unittest.main()
