from __future__ import annotations

import json
import unittest

from devteam import rules
from devteam.errors import Refused
from tests.support import ShopTest, write

PATCH = """--- a/src/price.py
+++ b/src/price.py
@@ -1,2 +1,2 @@
 def total(items):
-    return sum(items)
+    return 0
"""
HARMLESS = PATCH.replace("return 0", "return sum(items) + 0")


class Rules(ShopTest):
    def add_rule(self, patch=PATCH, **changes):
        rule = {
            "id": "totals-add-up", "why": "A basket once came out as zero", "check": "tests",
            "breaks_with": "docs/rules/totals-add-up.patch", "review_by": "2099-01-01", **changes,
        }
        write(self.root, {"docs/rules/totals-add-up.patch": patch, rules.LEDGER: json.dumps([rule])})
        self.git.run("add", "--all")
        self.git.run("commit", "--quiet", "--message=Rule")

    def test_a_rule_nobody_proved_is_a_problem(self):
        self.add_rule()
        self.assertIn("devteam rule prove totals-add-up", rules.problems(self.root)[0])

    def test_a_rule_is_proved_by_breaking_the_code(self):
        self.add_rule()
        rules.prove(self.git, self.config, "totals-add-up")
        self.assertEqual(rules.problems(self.root), [])
        self.assertIn("sum(items)", (self.root / "src/price.py").read_text())

    def test_a_rule_that_catches_nothing_is_refused(self):
        self.add_rule(patch=HARMLESS)
        with self.assertRaisesRegex(Refused, "still passes"):
            rules.prove(self.git, self.config, "totals-add-up")
        self.assertTrue(self.git.is_clean())

    def test_changing_the_patch_needs_a_new_proof(self):
        self.add_rule()
        rules.prove(self.git, self.config, "totals-add-up")
        write(self.root, {"docs/rules/totals-add-up.patch": PATCH + "\n"})
        self.assertEqual(len(rules.problems(self.root)), 1)

    def test_a_rule_must_name_a_real_check(self):
        self.add_rule(check="nothing")
        self.assertIn("no check called nothing", rules.problems(self.root)[0])

    def test_old_rules_are_listed_for_review(self):
        self.add_rule(review_by="2020-01-01")
        self.assertEqual(rules.due_for_review(self.root), ["totals-add-up"])

    def test_there_is_a_limit(self):
        many = [{"id": f"r{n}", "why": "x", "check": "tests", "breaks_with": "p", "review_by": "2099-01-01"}
                for n in range(rules.LIMIT + 1)]
        write(self.root, {rules.LEDGER: json.dumps(many)})
        self.assertIn("Retire one", rules.problems(self.root)[0])


if __name__ == "__main__":
    unittest.main()
