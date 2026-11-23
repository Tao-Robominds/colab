import unittest
from pathlib import Path


class EnvironmentBoundaryTests(unittest.TestCase):
    def test_scans_live_once_under_data_scans_with_six_fields(self):
        root = Path(__file__).resolve().parents[1]
        names = ("sample.txt", "1-1.txt", "3-1.txt", "5-1.txt")
        for name in names:
            scan = root / "data" / "scans" / name
            self.assertTrue(scan.is_file(), name)
            with scan.open() as stream:
                fields = len(stream.readline().split())
            self.assertEqual(fields, 6, name)
        self.assertTrue((root / "data" / "deployment").is_dir())
        self.assertFalse(any((root / "data" / "deployment").rglob("*.txt")))
        self.assertFalse((root / "data" / "development" / "scans").exists())


if __name__ == "__main__":
    unittest.main()
