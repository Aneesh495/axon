"""Exercise Axon's source checker from a detached working directory."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class SourceCheck(unittest.TestCase):
    def test_missing_sources_cannot_report_success(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "harness").mkdir()
            checkout_tool = Path(__file__).with_name("typecheck.py")
            tool = root / "harness" / checkout_tool.name
            shutil.copyfile(checkout_tool, tool)
            result = subprocess.run([sys.executable, str(tool)], cwd=root, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("No Hack source files found", result.stderr)
            self.assertNotIn("SUCCESS", result.stdout)


if __name__ == "__main__":
    unittest.main()
