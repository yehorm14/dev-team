from __future__ import annotations

import unittest

from devteam import findings, release, reports, verdicts
from devteam.errors import Refused
from devteam.git import Git
from tests.support import ShopTest

DISCOUNT = {"src/price.py": "def total(items):\n    return sum(items) - 0\n"}
SMALL = {"what": "The total has no currency sign", "proof": "Checked out a basket of 3 and read 3", "blocking": False}
SMALLER = {"what": "The heading is not centred", "proof": "Opened the basket at 375 wide", "blocking": False}


class Findings(ShopTest):
    def setUp(self):
        super().setUp()
        self.task = self.new_task("Discount")
        self.build(self.task, DISCOUNT)

    def passes_with(self, *found, task=None):
        task = task or self.task
        return self.verify(task, self.verdict(task, findings=list(found)))

    def waiting(self):
        return [(finding.task, finding.what) for finding in findings.waiting(self.git, self.store, self.dev())]

    def follow_up(self, title="Follow-ups"):
        return findings.follow_up(self.git, self.store, self.config, title)

    def test_a_pass_with_small_findings_says_to_merge(self):
        said = self.passes_with(SMALL, SMALLER)
        self.assertIn("2 findings don't block", said)
        self.assertIn("Merge it now", said)

    def test_a_pass_without_findings_says_nothing_about_them(self):
        self.assertNotIn("findings", self.passes_with())

    def test_they_wait_after_the_task_has_merged(self):
        self.passes_with(SMALL)
        self.assertEqual(self.merge(self.task).status, "merged")
        self.assertEqual(self.waiting(), [("discount", SMALL["what"])])

    def test_they_wait_while_the_task_is_only_verified(self):
        self.passes_with(SMALL)
        self.assertEqual(self.waiting(), [("discount", SMALL["what"])])

    def test_findings_that_made_a_task_fail_are_the_builders_job(self):
        self.verify(self.task, self.verdict(self.task, result="fail", findings=[{**SMALL, "blocking": True}]))
        self.assertEqual(self.waiting(), [])

    def test_they_are_still_found_after_the_task_took_in_dev(self):
        self.passes_with(SMALL)
        other = self.new_task("Greeting")
        self.build(other, {"README.md": "# Shop\n\nWelcome.\n"})
        self.verify(other)
        self.merge(other)
        Git(self.worktree(self.task)).run("merge", "--quiet", "--no-ff", "--message=Bring in dev", "dev")
        self.merge(self.task)
        self.assertEqual(self.waiting(), [("discount", SMALL["what"])])

    def test_a_task_whose_branch_is_gone_has_nothing_to_say(self):
        self.passes_with(SMALL)
        self.git.run("worktree", "remove", "--force", str(self.worktree(self.task)))
        self.git.run("branch", "--quiet", "-D", self.task.branch)
        self.assertEqual(self.waiting(), [])

    def test_one_follow_up_task_takes_them_all(self):
        self.passes_with(SMALL)
        self.merge(self.task)
        other = self.new_task("Greeting")
        self.build(other, {"README.md": "# Shop\n\nWelcome.\n"})
        self.passes_with(SMALLER, task=other)
        self.merge(other)
        follow_up = self.follow_up()
        self.assertEqual(follow_up.criteria, [
            f"Fixed, or shown to be no fault: {SMALL['what']} (found in discount)",
            f"Fixed, or shown to be no fault: {SMALLER['what']} (found in greeting)",
        ])
        self.assertEqual(self.waiting(), [])

    def test_a_follow_up_needs_something_to_follow_up(self):
        with self.assertRaisesRegex(Refused, "No findings are waiting"):
            self.follow_up()

    def test_the_person_reads_them_before_approving(self):
        risky = self.new_task("Refunds", risk="high")
        self.build(risky, {"README.md": "# Shop\n\nRefunds.\n"})
        self.passes_with(SMALL, task=risky)
        self.review(risky)
        self.merge(risky)
        self.assertIn(f"- Found, and left for a follow-up: {SMALL['what']}", reports.waiting(self.git, self.store))

    def release_text(self):
        verdicts.record_release_review(self.git, self.store, self.config, "approve", "Read the whole diff")
        return release.prepare(self.git, self.store, self.config).body

    def test_a_release_names_what_is_known_and_not_fixed(self):
        self.passes_with(SMALL)
        self.merge(self.task)
        text = self.release_text()
        self.assertIn("## Known and not fixed yet", text)
        self.assertIn(f"- {SMALL['what']} (found in Discount)", text)

    def test_a_release_with_the_follow_up_in_it_has_nothing_left_to_name(self):
        self.passes_with(SMALL)
        self.merge(self.task)
        follow_up = self.follow_up()
        self.build(follow_up, {"src/price.py": "def total(items):\n    return sum(items) - 0 - 0\n"})
        self.verify(follow_up)
        self.merge(follow_up)
        self.assertNotIn("Known and not fixed yet", self.release_text())

    def test_a_release_before_the_follow_up_still_names_them(self):
        self.passes_with(SMALL)
        self.merge(self.task)
        self.follow_up()
        self.assertIn(f"- {SMALL['what']} (found in Discount, to be fixed in follow-ups)", self.release_text())


if __name__ == "__main__":
    unittest.main()
