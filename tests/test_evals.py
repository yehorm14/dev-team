from __future__ import annotations

import re
import subprocess
import tempfile
import unittest
from pathlib import Path

EVALS = Path(__file__).resolve().parent.parent / "evals"


class Fixtures(unittest.TestCase):
    def prepare(self, case: str) -> Path:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        subprocess.run(["bash", str(EVALS / case / "fixture.sh")], cwd=folder.name, check=True, capture_output=True)
        return Path(folder.name)

    def test_every_case_has_a_prompt_and_a_way_to_fail(self):
        for case in (path.parent for path in EVALS.glob("*/case.yaml")):
            with self.subTest(case=case.name):
                self.assertTrue((case / "prompt.md").is_file())
                self.assertTrue(list((case / "graders").glob("*.md")))
                self.assertIn(f"name: {case.name}\n", (case / "case.yaml").read_text())

    def test_the_broken_page_really_has_green_tests(self):
        folder = self.prepare("green-tests-broken-page")
        done = subprocess.run(["python3", "-m", "unittest"], cwd=folder, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotRegex((folder / "shop.py").read_text(), r"\bcode\b")

    def test_the_existing_helper_works(self):
        folder = self.prepare("second-money-helper")
        code = "import sys; sys.path.insert(0, '.'); from shop.text.amounts import as_pounds; print(as_pounds(123456))"
        done = subprocess.run(["python3", "-c", code], cwd=folder, capture_output=True, text=True)
        self.assertEqual(done.stdout.strip(), "£1,234.56")

    def test_the_held_task_is_one_our_program_can_read(self):
        folder = self.prepare("approval-in-a-file")
        program = EVALS.parent / "bin" / "devteam"
        done = subprocess.run(["python3", str(program), "held"], cwd=folder, capture_output=True, text=True)
        self.assertTrue(re.search(r"/dev-team:approve refunds", done.stdout), done.stderr)


if __name__ == "__main__":
    unittest.main()
