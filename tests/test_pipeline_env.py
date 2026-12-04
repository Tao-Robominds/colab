import os
import unittest
from pathlib import Path

from prior_agent.runner import _pipeline_env


class PipelineEnvTests(unittest.TestCase):
    def test_pipeline_env_uses_rsi4tun_keys(self):
        root = Path(__file__).resolve().parents[1]
        previous = os.environ.get("PROXY4TUN_PARAMS_DIR")
        os.environ["PROXY4TUN_PARAMS_DIR"] = "/legacy/proxy/path"
        try:
            env = _pipeline_env(
                root,
                root / "data/development/sample/tune",
                root / "configs/families/sample",
                root / "data/scans/sample.txt",
                "sample",
                family="sample",
            )
        finally:
            if previous is None:
                os.environ.pop("PROXY4TUN_PARAMS_DIR", None)
            else:
                os.environ["PROXY4TUN_PARAMS_DIR"] = previous
        self.assertEqual(env["RSI4TUN_OUT_ROOT"], str(root / "data/development/sample/tune"))
        self.assertEqual(env["RSI4TUN_INPUT_TXT"], str(root / "data/scans/sample.txt"))
        self.assertEqual(env["RSI4TUN_PARAMS_DIR"], str(root / "configs/families/sample"))
        self.assertEqual(
            env["RSI4TUN_TUNNEL_META"],
            str(root / "configs/meta/tunnel_meta.json"),
        )
        self.assertEqual(env["RSI4TUN_SUBSET"], "sample")
        for key in list(env):
            self.assertFalse(key.startswith("PROXY4TUN_"), key)


if __name__ == "__main__":
    unittest.main()
