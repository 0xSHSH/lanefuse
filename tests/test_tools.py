import tempfile
import unittest
from pathlib import Path
from lanefuse.tools import estimate, digest


class Planner(unittest.TestCase):
    def test_equal(self):
        self.assertEqual(estimate(3, 15, 15, 3), (1600, 800, 1.5))

    def test_cap(self):
        self.assertEqual(estimate(10, 10, 30, 2), (8000, 6400, 2))

    def test_invalid(self):
        for n in [0, -1, float("nan"), float("inf")]:
            with self.assertRaises(ValueError):
                estimate(2, n, 3, 1)

    def test_checksum(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "example"
            path.write_bytes(b"abc")
            self.assertEqual(digest(path), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")

    def test_invalid_settings(self):
        from unittest.mock import patch
        from lanefuse import settings
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "settings.json"
            path.write_text(r'{"folder":"bad\u0000name","limit_gb":true,"total_gb":true}')
            with patch.object(settings, "downloads_folder", return_value=tmp):
                saved = settings.load(str(path))
            self.assertEqual((saved.folder, saved.limit_gb, saved.total_gb), (tmp, 2, 10))
