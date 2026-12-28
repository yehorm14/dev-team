from __future__ import annotations

import unittest

from devteam import approvals, release, reports, verdicts
from devteam.errors import ChecksFailed, Refused
from devteam.git import Git
from tests.support import ShopTest, write

CHANGE = {"src/price.py": "def total(items):\n    return sum(items) - 0\n"}


class Releases(ShopTest):
    def land(self, title, files=None):
        task = self.new_task(title)
        self.build(task, files or CHANGE)
        self.verify(task)
        return self.merge(task)

    def review_release(self, decision="approve"):
        verdicts.record_release_review(self.git, self.store, self.config, decision, "Read the whole diff")

    def prepare(self):
        return release.prepare(self.git, self.store, self.config)

    def commit_straight_to_dev(self, files):
        folder = self.folder / "direct"
        self.git.run("worktree", "add", "--quiet", str(folder), "dev")
        write(folder, files)
        Git(folder).run("add", "--all")
        Git(folder).run("commit", "--quiet", "--message=Straight to dev")

    def test_a_reviewed_dev_is_ready(self):
        self.land("Discount")
        self.review_release()
        ready = self.prepare()
        self.assertEqual(ready.commit, self.dev())
        self.assertIsNotNone(self.store.load("ready", self.dev()))
        self.assertIn("Discount", ready.body)
        self.assertIn("It works", ready.body)

    def test_what_was_checked_is_listed_for_a_task_that_took_in_dev_before_it_merged(self):
        task = self.new_task("Discount", criteria=["The total is right"])
        self.build(task, CHANGE)
        self.verify(task)
        self.land("Greeting", {"README.md": "# Shop\n\nWelcome.\n"})
        Git(self.worktree(task)).run("merge", "--quiet", "--no-ff", "--message=Bring in dev", "dev")
        self.merge(task)
        self.review_release()
        self.assertIn("The total is right", self.prepare().body)

    def test_nothing_to_release(self):
        with self.assertRaisesRegex(Refused, "nothing"):
            self.prepare()

    def test_the_whole_release_needs_its_own_review(self):
        self.land("Discount")
        with self.assertRaisesRegex(Refused, "devteam review release"):
            self.prepare()

    def test_work_that_skipped_the_integrator_needs_the_person(self):
        self.commit_straight_to_dev({"README.md": "# Shop, quietly changed\n"})
        self.review_release()
        with self.assertRaisesRegex(Refused, "Straight to dev"):
            self.prepare()
        approvals.approve(self.git, self.store, self.config, "release")
        self.assertIn("Straight to dev", self.prepare().body)

    def test_a_broken_dev_is_not_released(self):
        self.commit_straight_to_dev({"src/price.py": "def total(items):\n    return 0\n"})
        self.review_release()
        approvals.approve(self.git, self.store, self.config, "release")
        with self.assertRaises(ChecksFailed):
            self.prepare()

    def test_main_has_to_be_part_of_dev(self):
        self.land("Discount")
        write(self.root, {"README.md": "# Hotfix\n"})
        self.git.run("commit", "--quiet", "--all", "--message=Hotfix")
        with self.assertRaisesRegex(Refused, "main has commits"):
            self.prepare()

    def test_held_work_is_named_but_not_released(self):
        task = self.new_task("Refunds", risk="high")
        self.build(task, {"README.md": "# Refunds\n"})
        self.verify(task)
        self.review(task)
        self.merge(task)
        self.land("Discount")
        self.review_release()
        body = self.prepare().body
        self.assertIn("Waiting for you", body)
        self.assertIn("/dev-team:approve refunds", reports.waiting(self.git, self.store))
        self.assertNotIn("Refunds\n", self.git.run("show", "dev:README.md") + "\n")


if __name__ == "__main__":
    unittest.main()
