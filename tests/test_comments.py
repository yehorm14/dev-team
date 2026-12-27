from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from devteam import comments
from devteam.git import Git
from tests.support import ShopTest


def found_in(name: str, text: str):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / name
        path.write_text(text)
        return [comment.text for comment in comments.comments_in(path) if not comments.is_allowed(comment.text)]


class Reading(unittest.TestCase):
    def test_python(self):
        text = '#!/usr/bin/env python3\nurl = "a # b"\nx = 1  # add one\ny = 2  # noqa: E501\n'
        self.assertEqual(found_in("a.py", text), ["add one"])

    def test_javascript(self):
        text = (
            'const url = "https://example.com"; // call it\n'
            "/* explain\n more */\n/** Public. */\nconst s = `// not ${1} a comment`;\n"
            "// eslint-disable-next-line\n// see https://bugs.example.com/1\nconst r = /ab/;\n"
        )
        self.assertEqual(found_in("a.ts", text), ["call it", "explain\n more"])

    def test_slashes_in_a_pattern_are_not_a_comment(self):
        self.assertEqual(found_in("a.ts", 'const safe = text.replace(/\\//g, "_");\n'), [])

    def test_shell(self):
        self.assertEqual(found_in("a.sh", '#!/bin/bash\necho "$#" ${x#y} "# no"\n# tidy up\n'), ["tidy up"])

    def test_text_inside_a_heredoc_is_not_a_comment(self):
        text = "cat > a.md <<'MD'\n# Title\nMD\n# tidy up\n"
        self.assertEqual(found_in("a.sh", text), ["tidy up"])

    def test_sql(self):
        self.assertEqual(found_in("a.sql", "select 1; -- one\n"), ["one"])

    def test_line_numbers_survive_strings_and_blocks(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "a.js"
            path.write_text("const a = `x\ny`;\n/* one\ntwo */\n// here\n")
            self.assertEqual([comment.line for comment in comments.comments_in(path)], [3, 5])

    def test_licences_stay(self):
        self.assertEqual(found_in("a.go", "// Copyright 2026 Someone\n// SPDX-License-Identifier: MIT\n"), [])

    def test_unknown_languages_are_left_alone(self):
        self.assertEqual(found_in("a.yaml", "# why\n"), [])


class OnlyNewOnes(ShopTest):
    def problems(self, task):
        return comments.problems(Git(self.worktree(task)), "dev", self.config)

    def test_a_new_comment_is_reported_with_its_place(self):
        task = self.new_task("Discount")
        self.build(task, {"src/price.py": "def total(items):\n    # add them up\n    return sum(items)\n"})
        self.assertEqual(self.problems(task), ["src/price.py:2: add them up"])

    def test_old_comments_are_left_alone(self):
        first = self.new_task("First")
        self.build(first, {"src/price.py": "def total(items):\n    # add them up\n    return sum(items)\n"})
        self.git.run("update-ref", "refs/heads/dev", first.branch)
        second = self.new_task("Second")
        self.build(second, {"src/price.py": "def total(items):\n    # add them up\n    return sum(items) + 0\n"})
        self.assertEqual(self.problems(second), [])


if __name__ == "__main__":
    unittest.main()
