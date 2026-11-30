"""Executable source migration checks. No provider, worker or database calls."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]

class DeliveryMigrationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.project = Path(self.directory.name) / "project"
        self.project.mkdir()
        for name in (".agents", ".specify", "adws", "third_party"):
            source = ROOT / name
            if source.exists():
                shutil.copytree(source, self.project / name,
                                ignore=shutil.ignore_patterns("__pycache__", ".backup", "runs"))
        for name in ("scripts/verify-delivery.py", "scripts/delivery-integration-baseline.json",
                     "docs/spec-kit-sssf-delivery.md"):
            source = ROOT / name
            if source.exists():
                target = self.project / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)

    def verify(self):
        return subprocess.run([sys.executable, "-B", "scripts/verify-delivery.py"],
                              cwd=self.project, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
                              capture_output=True, text=True, timeout=40)

    def test_clean_delivery_without_installed_ringer(self):
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_factory_drift_is_rejected(self):
        path = self.project / "adws/adw_modules/permissions.py"
        path.write_text(path.read_text() + "\n# drift\n")
        result = self.verify()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("modified", result.stderr)

    def test_retired_hook_is_rejected(self):
        path = self.project / ".specify/extensions.yml"
        path.write_text(path.read_text() + "\n# ringer-delivery restored\n")
        result = self.verify()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("hook remains", result.stderr)

    def test_core_customization_drift_is_rejected(self):
        path = self.project / ".specify/templates/plan-template.md"
        path.write_text(path.read_text() + "\nUnreviewed customization\n")
        result = self.verify()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("core integration change", result.stderr)

if __name__ == "__main__":
    unittest.main()
