from __future__ import annotations

import unittest

from devteam.errors import Refused
from devteam.git import Git
from tests.support import ShopTest, write

CHANGE = {"src/price.py": "def total(items):\n    return sum(items) - 0\n"}


class Verdicts(ShopTest):
    def setUp(self):
        super().setUp()
        self.task = self.new_task("Discount", criteria=["The total is right", "An empty basket is zero"])
        self.build(self.task, CHANGE)

    def refuses(self, words, **changes):
        with self.assertRaisesRegex(Refused, words):
            self.verify(self.task, self.verdict(self.task, **changes))
        self.assertEqual(self.reload(self.task).status, "building")

    def test_a_pass_with_proof_is_kept(self):
        self.verify(self.task)
        self.assertEqual(self.reload(self.task).status, "verified")
        kept = self.store.evidence_folder(self.verdict(self.task)["commit"])
        self.assertEqual(len(list(kept.iterdir())), 2)

    def test_another_commits_verdict_is_refused(self):
        self.refuses("the branch is at", commit=self.dev())

    def test_nothing_ran_means_no_pass(self):
        self.refuses("No run means no pass", ran=" ")

    def test_every_criterion_needs_an_answer(self):
        self.refuses("not answered: An empty basket", criteria=[
            {"text": "The total is right", "result": "pass", "evidence": "proof.txt"}])

    def test_every_answer_needs_a_proof_file(self):
        self.refuses("no proof file", criteria=[
            {"text": text, "result": "pass", "evidence": "missing.png"} for text in self.task.criteria])

    def test_an_empty_proof_file_is_not_proof(self):
        write(self.folder / "proof", {"empty.txt": ""})
        self.refuses("no proof file", criteria=[
            {"text": text, "result": "pass", "evidence": "empty.txt"} for text in self.task.criteria])

    def test_a_criterion_left_out_of_reach_is_not_a_pass(self):
        self.refuses("did not pass", criteria=[
            {"text": text, "result": "blocked", "evidence": "proof.txt"} for text in self.task.criteria])

    def test_a_pass_with_a_blocking_finding_is_refused(self):
        self.refuses("can't carry a blocking finding", findings=[{"what": "x", "proof": "y", "blocking": True}])

    def test_files_changed_while_verifying_are_refused(self):
        write(self.worktree(self.task), {"src/extra.py": "x = 1\n"})
        self.refuses("Files changed while verifying")

    def test_it_has_to_run_where_the_code_was_verified(self):
        with self.assertRaisesRegex(Refused, "worktree where"):
            from devteam import verdicts
            verdicts.record(Git(self.root), self.store, self.reload(self.task), self.verdict(self.task), self.folder)

    def test_a_fail_needs_proof(self):
        self.refuses("no proof", result="fail", findings=[{"what": "Looks wrong", "blocking": True}])

    def test_a_suspicion_does_not_block(self):
        self.refuses("at least one blocking", result="fail", findings=[{"what": "Hm", "blocking": False}])

    def test_the_third_fail_parks_the_task(self):
        proven = [{"what": "The total is wrong", "proof": "checkout([1]) gave 0", "blocking": True}]
        for status in ("building", "building", "parked"):
            self.verify(self.task, self.verdict(self.task, result="fail", findings=proven))
            self.assertEqual(self.reload(self.task).status, status)


class Tasks(ShopTest):
    def test_a_high_risk_task_says_why(self):
        from devteam import tasks
        with self.assertRaisesRegex(Refused, "--why"):
            tasks.create(self.git, self.store, self.config, "Refunds", "high", ["x"])

    def test_code_work_needs_a_criterion(self):
        with self.assertRaisesRegex(Refused, "criterion"):
            self.new_task("Refunds", criteria=[])

    def test_two_workers_cannot_take_the_same_job(self):
        self.new_task("Refunds", issue=4)
        with self.assertRaisesRegex(Refused, "exists already"):
            self.new_task("Refunds", issue=4)


if __name__ == "__main__":
    unittest.main()
