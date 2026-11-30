"""Smoke tests for the report entry point using the bundled JGF samples."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ReportTests(unittest.TestCase):
    def test_optional_null_models(self):
        for use_null in (False, True):
            with self.subTest(use_null=use_null), tempfile.TemporaryDirectory() as directory:
                working = Path(directory)
                (working / "template").symlink_to(ROOT / "template", target_is_directory=True)
                config = {"network": str(ROOT / "data/network.json.gz")}
                if use_null:
                    config["nullmodels"] = str(ROOT / "data_nullmodel/network.json.gz")
                (working / "config.json").write_text(json.dumps(config))
                run = subprocess.run(
                    [sys.executable, str(ROOT / "main.py"), "config.json"],
                    cwd=working,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                html = (working / "output/index.html").read_text()
                self.assertEqual("Null-model (avg" in html, use_null)
                self.assertTrue(list((working / "output/figures").glob("*.png")))
