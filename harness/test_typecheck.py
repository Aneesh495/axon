"""Exercise Axon's source checker from a detached working directory."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class SourceCheck(unittest.TestCase):
    def test_annotation_must_precede_the_body_even_if_the_next_line_has_a_colon(self):
        from typecheck import check_hack_file

        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "Fixture.hack"
            source.write_text(
                "<?hh\nnamespace Axon\\Fixture;\n"
                "function missing()\n{ // note: this is not an annotation\n}\n"
                "function annotated()\n\n  : void {}\n",
                encoding="utf-8",
            )
            errors = check_hack_file(source)
            self.assertEqual(len(errors), 1, errors)
            self.assertIn("Method 'missing' is missing", errors[0])

    def test_unreadable_source_is_reported_without_traceback(self):
        from typecheck import check_hack_file
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            invalid = root / "Invalid.hack"
            invalid.write_bytes(b"\xff")
            errors = check_hack_file(invalid)
            self.assertTrue(errors)
            self.assertIn("Invalid.hack", errors[0])
            self.assertIn("Could not read", errors[0])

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
