from __future__ import annotations

import json
import unittest

from devteam import models, tlc
from devteam.errors import Refused
from tests.support import ShopTest, write

COUNTER = """---- MODULE Counter ----
EXTENDS Naturals
CONSTANT Stops
VARIABLE stock
Init == stock = 2
Sell == /\\ (Stops => stock > 0)
        /\\ stock' = stock - 1
Next == Sell
Spec == Init /\\ [][Next]_stock
NeverOversold == stock \\in 0..2
====
"""
SETTINGS = "SPECIFICATION Spec\nCONSTANT Stops = {}\nINVARIANT NeverOversold\nCHECK_DEADLOCK FALSE\n"


class ModelTest(ShopTest):
    def add_model(self, breaks=None, **changes):
        about = {
            "rule": "We never sell more than we have", "module": "Counter.tla", "config": "Counter.cfg",
            "breaks": {"break-stop.cfg": "selling without looking at the stock"} if breaks is None else breaks,
            "code": ["src/price.py#total"], **changes,
        }
        write(self.root / models.FOLDER / "stock", {
            "Counter.tla": COUNTER, "Counter.cfg": SETTINGS.format("TRUE"),
            "break-stop.cfg": SETTINGS.format("FALSE"), "model.json": json.dumps(about),
        })


class Models(ModelTest):
    def test_a_repo_without_models_is_fine(self):
        self.assertEqual(models.problems(self.root), [])

    def test_a_model_that_was_never_run_is_a_problem(self):
        self.add_model()
        self.assertIn("devteam model run stock", models.problems(self.root)[0])

    def test_a_model_without_a_way_to_fail_is_a_problem(self):
        self.add_model(breaks={})
        self.assertIn("can't fail", " ".join(models.problems(self.root)))

    def test_a_model_must_point_at_real_code(self):
        self.add_model(code=["src/price.py#gone"])
        self.assertIn("gone is not defined", " ".join(models.problems(self.root)))


@unittest.skipUnless(tlc.java_problem() is None, "needs Java")
class RunningModels(ModelTest):
    def test_a_true_rule_passes_and_is_remembered(self):
        self.add_model()
        report = models.run(self.root, "stock", "")
        self.assertIn("holds", report)
        self.assertEqual(models.problems(self.root), [])

    def test_changed_code_makes_the_model_old(self):
        self.add_model()
        models.run(self.root, "stock", "")
        write(self.root, {"src/price.py": "def total(items):\n    return max(items)\n"})
        self.assertIn("src/price.py#total changed", models.problems(self.root)[0])
        with self.assertRaisesRegex(Refused, "--still-true"):
            models.run(self.root, "stock", "")
        models.run(self.root, "stock", "Totals are still read before selling")
        self.assertEqual(models.problems(self.root), [])

    def test_a_false_rule_is_refused_with_the_steps_that_break_it(self):
        self.add_model()
        write(self.root / models.FOLDER / "stock", {"Counter.cfg": SETTINGS.format("FALSE")})
        with self.assertRaisesRegex(Refused, "stock = -1"):
            models.run(self.root, "stock", "")

    def test_a_break_that_breaks_nothing_is_refused(self):
        self.add_model()
        write(self.root / models.FOLDER / "stock", {"break-stop.cfg": SETTINGS.format("TRUE")})
        with self.assertRaisesRegex(Refused, "break-stop.cfg should break the rule"):
            models.run(self.root, "stock", "")

    def test_a_model_with_a_typing_mistake_is_not_a_pass(self):
        self.add_model()
        write(self.root / models.FOLDER / "stock", {"Counter.tla": COUNTER.replace("Init ==", "Init =")})
        with self.assertRaisesRegex(Refused, "could not run"):
            models.run(self.root, "stock", "")


if __name__ == "__main__":
    unittest.main()
