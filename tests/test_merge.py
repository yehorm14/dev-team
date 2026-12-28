from __future__ import annotations

import os
import unittest
from unittest import mock

from devteam import approvals, landing, reports, tasks, verdicts
from devteam.config import CONFIG_PATH, Config
from devteam.errors import Busy, ChecksFailed, Conflict, Refused
from devteam.git import Git
from tests.support import SHOP, ShopTest, write

DISCOUNT = {"src/price.py": "def total(items):\n    return sum(items) - 0\n"}


class Merging(ShopTest):
    def test_verified_work_reaches_dev(self):
        task = self.new_task("Discount")
        self.build(task, DISCOUNT)
        self.verify(task)
        outcome = self.merge(task)
        self.assertEqual(outcome.status, "merged")
        self.assertEqual(self.dev(), outcome.commit)
        self.assertIn("- 0", self.git.run("show", "dev:src/price.py"))
        self.assertEqual(self.reload(task).status, "merged")

    def test_unverified_work_is_refused(self):
        task = self.new_task("Discount")
        self.build(task, DISCOUNT)
        before = self.dev()
        with self.assertRaisesRegex(Refused, "no passing verdict"):
            self.merge(task)
        self.assertEqual(self.dev(), before)

    def test_a_commit_after_the_verdict_is_refused(self):
        task = self.new_task("Discount")
        self.build(task, DISCOUNT)
        self.verify(task)
        self.build(task, {"src/price.py": "def total(items):\n    return sum(items) - 0 - 0\n"})
        with self.assertRaisesRegex(Refused, "no passing verdict"):
            self.merge(task)

    def test_two_changes_that_only_break_together_do_not_both_land(self):
        rename = self.new_task("Rename total")
        self.build(rename, {
            "src/price.py": "def amount(items):\n    return sum(items)\n",
            "src/basket.py": "from price import amount\n\n\ndef checkout(items):\n    return amount(items)\n",
            "docs/map.md": self.git.run("show", "dev:docs/map.md").replace("#total", "#amount") + "\n",
            "docs/diagrams/checkout.md":
                self.git.run("show", "dev:docs/diagrams/checkout.md").replace("#total", "#amount") + "\n",
        })
        caller = self.new_task("Receipt")
        self.build(caller, {
            "tools/receipt.py": "from price import total\n\n\ndef receipt(items):\n    return f'{total(items)}'\n",
            "test_shop.py": self.git.run("show", "dev:test_shop.py") + "\nsys.path.insert(0, 'tools')\nimport receipt\n",
        })
        self.verify(rename)
        self.verify(caller)
        self.assertEqual(self.merge(rename).status, "merged")
        after_first = self.dev()
        with self.assertRaisesRegex(ChecksFailed, "fails together"):
            self.merge(caller)
        self.assertEqual(self.dev(), after_first)

    def test_a_conflict_changes_nothing_and_names_the_file(self):
        first, second = self.new_task("First"), self.new_task("Second")
        self.build(first, {"src/price.py": "def total(items):\n    return sum(items) + 0\n"})
        self.build(second, DISCOUNT)
        self.verify(first)
        self.verify(second)
        self.merge(first)
        before = self.dev()
        with self.assertRaisesRegex(Conflict, "src/price.py"):
            self.merge(second)
        self.assertEqual(self.dev(), before)

    def test_only_one_merge_runs_at_a_time(self):
        task = self.new_task("Discount")
        self.build(task, DISCOUNT)
        self.verify(task)
        with self.store.only_one_integrator():
            with self.assertRaises(Busy):
                self.merge(task)
        self.assertEqual(self.merge(task).status, "merged")

    def test_a_lock_left_by_a_dead_merge_is_taken_over(self):
        lock = self.store.folder / "integrator.lock"
        write(lock, {"owner.json": '{"pid": 999999999, "host": "%s"}' % os.uname().nodename})
        task = self.new_task("Discount")
        self.build(task, DISCOUNT)
        self.verify(task)
        self.assertEqual(self.merge(task).status, "merged")

    def test_when_dev_moves_during_the_checks_they_run_again(self):
        task = self.new_task("Discount")
        self.build(task, DISCOUNT)
        self.verify(task)
        real, tested = landing.land, []

        def someone_else_lands_first(git, config, plan):
            tested.append(plan.base)
            if len(tested) == 1:
                other = self.folder / "other"
                self.git.run("worktree", "add", "--quiet", "--detach", str(other), "dev")
                write(other, {"README.md": "# Shop, now open\n"})
                Git(other).run("commit", "--quiet", "--all", "--message=Other")
                self.git.run("update-ref", "refs/heads/dev", Git(other).commit("HEAD"))
            return real(git, config, plan)

        with mock.patch.object(landing, "land", someone_else_lands_first):
            outcome = self.merge(task)
        self.assertEqual(len(tested), 2)
        self.assertEqual(tested[1], self.git.commit(f"{outcome.commit}^1"))
        self.assertIn("now open", self.git.run("show", "dev:README.md"))

    def test_the_merge_commit_says_what_it_was(self):
        task = self.new_task("Discount", issue=12)
        candidate = self.build(task, DISCOUNT)
        self.verify(task)
        message = self.git.run("log", "-1", "--format=%B", self.merge(task).commit)
        self.assertIn("Dev-Team-Task: 12-discount", message)
        self.assertIn(f"Dev-Team-Commit: {candidate}", message)
        self.assertIn("#12", message)

    def test_someone_commits_on_the_checked_out_dev_during_the_checks(self):
        self.git.run("checkout", "--quiet", "dev")
        task = self.new_task("Discount")
        self.build(task, DISCOUNT)
        self.verify(task)
        real, tested = landing.land, []

        def commit_first(git, config, plan):
            tested.append(plan.base)
            if len(tested) == 1:
                write(self.root, {"README.md": "# Shop, now open\n"})
                self.git.run("commit", "--quiet", "--all", "--message=Other")
            return real(git, config, plan)

        with mock.patch.object(landing, "land", commit_first):
            outcome = self.merge(task)
        self.assertEqual(len(tested), 2)
        self.assertEqual(self.dev(), outcome.commit)

    def test_a_worktree_that_has_dev_checked_out_follows_along(self):
        self.git.run("checkout", "--quiet", "dev")
        task = self.new_task("Discount")
        self.build(task, DISCOUNT)
        self.verify(task)
        self.merge(task)
        self.assertIn("- 0", (self.root / "src/price.py").read_text())
        self.assertTrue(self.git.is_clean())


class HighRisk(ShopTest):
    def setUp(self):
        super().setUp()
        self.task = self.new_task("Refunds", risk="high")
        self.build(self.task, DISCOUNT)

    def test_needs_a_second_review(self):
        self.verify(self.task)
        with self.assertRaisesRegex(Refused, "second review"):
            self.merge(self.task)

    def test_waits_for_the_person_and_leaves_dev_alone(self):
        before = self.dev()
        self.verify(self.task)
        self.review(self.task)
        outcome = self.merge(self.task)
        self.assertEqual(outcome.status, "held")
        self.assertEqual(self.dev(), before)
        self.assertEqual(self.reload(self.task).status, "held")

    def test_other_work_continues_while_it_waits(self):
        self.verify(self.task)
        self.review(self.task)
        self.merge(self.task)
        other = self.new_task("Greeting")
        self.build(other, {"README.md": "# Shop\n\nWelcome.\n"})
        self.verify(other)
        self.assertEqual(self.merge(other).status, "merged")

    def test_lands_after_approval(self):
        self.verify(self.task)
        self.review(self.task)
        self.merge(self.task)
        approvals.approve(self.git, self.store, self.config, "refunds")
        self.assertEqual(self.merge(self.task).status, "merged")

    def test_an_approval_does_not_cover_later_commits(self):
        self.verify(self.task)
        self.review(self.task)
        self.merge(self.task)
        approvals.approve(self.git, self.store, self.config, "refunds")
        self.build(self.task, {"src/price.py": "def total(items):\n    return sum(items) - 0 - 0\n"})
        self.verify(self.task)
        self.review(self.task)
        self.assertEqual(self.merge(self.task).status, "held")

    def test_only_the_version_that_was_held_can_be_approved(self):
        self.verify(self.task)
        self.review(self.task)
        held = self.merge(self.task).commit
        later = self.build(self.task, {"src/price.py": "def total(items):\n    return sum(items) - 0 - 0\n"})
        with self.assertRaisesRegex(Refused, f"held at {held[:10]}.*now at {later[:10]}"):
            approvals.approve(self.git, self.store, self.config, "refunds")
        self.assertFalse(approvals.is_approved(self.store, later))
        self.assertFalse(approvals.is_approved(self.store, held))

    def test_a_version_the_person_never_saw_is_held_again(self):
        self.verify(self.task)
        self.review(self.task)
        self.merge(self.task)
        self.build(self.task, {"src/price.py": "def total(items):\n    return sum(items) - 0 - 0\n"})
        with self.assertRaises(Refused):
            approvals.approve(self.git, self.store, self.config, "refunds")
        self.verify(self.task)
        self.review(self.task)
        self.assertEqual(self.merge(self.task).status, "held")

    def test_work_held_by_an_older_version_is_held_again_first(self):
        self.verify(self.task)
        self.review(self.task)
        self.merge(self.task)
        task = self.reload(self.task)
        task.held_at = ""
        tasks.save(self.store, task)
        with self.assertRaisesRegex(Refused, "older dev-team.*merged it again"):
            approvals.approve(self.git, self.store, self.config, "refunds")
        shown = reports.waiting(self.git, self.store)
        self.assertIn("refunds was held by an older dev-team", shown)
        self.assertNotIn("To approve exactly this version", shown)

    def test_the_person_is_shown_the_version_that_was_held(self):
        self.verify(self.task)
        self.review(self.task)
        held = self.merge(self.task).commit
        self.assertIn(f"{held[:10]}\n- To approve exactly this version", reports.waiting(self.git, self.store))
        later = self.build(self.task, {"src/price.py": "def total(items):\n    return sum(items) - 0 - 0\n"})
        shown = reports.waiting(self.git, self.store)
        self.assertIn(f"refunds was held at {held[:10]}, but its branch is now at {later[:10]}", shown)
        self.assertNotIn("To approve exactly this version", shown)

    def test_a_task_marked_normal_is_held_when_it_touches_risky_code(self):
        task = self.new_task("Tidy up")
        self.build(task, {"src/payments/pay.py": "def pay():\n    return True\n", "docs/map.md":
                          self.git.run("show", "dev:docs/map.md")
                          + "\n| Payments | Takes money | `src/payments/pay.py#pay` | `test_shop.py` |\n"})
        self.verify(task)
        self.review(task)
        outcome = self.merge(task)
        self.assertEqual(outcome.status, "held")
        self.assertIn("src/payments/pay.py", " ".join(outcome.reasons))

    def test_only_waiting_work_can_be_approved(self):
        with self.assertRaisesRegex(Refused, "not waiting"):
            approvals.approve(self.git, self.store, self.config, "refunds")


class AfterBringingInDev(ShopTest):
    """A task that was checked, and then only took in what dev already has."""

    def setUp(self):
        super().setUp()
        self.task = self.new_task("Discount")
        self.build(self.task, DISCOUNT)
        self.verify(self.task)
        other = self.new_task("Greeting")
        self.build(other, {"README.md": "# Shop\n\nWelcome.\n"})
        self.verify(other)
        self.merge(other)

    def bring_in(self, what="dev", edit=None) -> str:
        git = Git(self.worktree(self.task))
        git.run("merge", "--quiet", "--no-ff", "--no-commit", what)
        write(git.path, edit or {})
        git.run("add", "--all")
        git.run("commit", "--quiet", "--message=Bring in the newest dev")
        return git.commit("HEAD")

    def test_the_verdict_still_counts(self):
        self.bring_in()
        self.assertEqual(self.merge(self.task).status, "merged")

    def test_twice_in_a_row(self):
        self.bring_in()
        again = self.new_task("Footer")
        self.build(again, {"docs/decisions/README.md": "# Decisions\n\nStill none.\n"})
        self.verify(again)
        self.merge(again)
        self.bring_in()
        self.assertEqual(self.merge(self.task).status, "merged")

    def test_not_when_something_was_changed_by_hand_on_the_way(self):
        self.bring_in(edit={"src/price.py": "def total(items):\n    return sum(items) - 0 - 0\n"})
        with self.assertRaisesRegex(Refused, "no passing verdict"):
            self.merge(self.task)

    def test_not_when_it_took_in_work_that_dev_does_not_have(self):
        unfinished = self.new_task("Unfinished")
        self.build(unfinished, {"README.md": "# Shop\n\nWelcome.\n\nSoon.\n"})
        self.bring_in(unfinished.branch)
        with self.assertRaisesRegex(Refused, "no passing verdict"):
            self.merge(self.task)

    def test_a_fail_on_the_newer_commit_wins(self):
        self.bring_in()
        failed = self.verdict(self.task, result="fail", findings=[{"what": "Breaks", "proof": "ran it", "blocking": True}])
        self.verify(self.task, failed)
        with self.assertRaisesRegex(Refused, "no passing verdict"):
            self.merge(self.task)

    def test_the_lead_sees_which_verdict_counts(self):
        checked = tasks.head(self.git, self.task)
        newest = self.bring_in()
        found = verdicts.verdict_of(self.git, self.store, self.dev(), newest)
        self.assertEqual((found.record["result"], found.commit), ("pass", checked))


class HighRiskAfterBringingInDev(ShopTest):
    def setUp(self):
        super().setUp()
        self.task = self.new_task("Refunds", risk="high")
        self.build(self.task, DISCOUNT)
        self.verify(self.task)
        self.review(self.task)
        other = self.new_task("Greeting")
        self.build(other, {"README.md": "# Shop\n\nWelcome.\n"})
        self.verify(other)
        self.merge(other)

    def bring_in(self) -> str:
        git = Git(self.worktree(self.task))
        git.run("merge", "--quiet", "--no-ff", "--message=Bring in the newest dev", "dev")
        return git.commit("HEAD")

    def test_the_second_review_still_counts(self):
        self.bring_in()
        self.assertEqual(self.merge(self.task).status, "held")

    def test_the_persons_yes_does_not_move_along(self):
        self.merge(self.task)
        approvals.approve(self.git, self.store, self.config, "refunds")
        newest = self.bring_in()
        outcome = self.merge(self.task)
        self.assertEqual((outcome.status, outcome.commit), ("held", newest))

    def test_the_person_is_shown_the_checks_that_count(self):
        self.bring_in()
        self.merge(self.task)
        shown = reports.waiting(self.git, self.store)
        self.assertIn("Checked by running it: Checked out a basket", shown)
        self.assertIn("Second review: Checked the amounts", shown)
        self.assertIn("To approve exactly this version", shown)


class RulesOfTheBase(ShopTest):
    settings = {"high_risk_paths": ["src/price.py"]}

    def test_a_branch_cannot_loosen_the_rules_it_is_judged_by(self):
        task = self.new_task("Discount")
        self.build(task, {**DISCOUNT, CONFIG_PATH: SHOP[CONFIG_PATH]})
        self.verify(task)
        self.review(task)
        outcome = self.merge(task)
        self.assertEqual(outcome.status, "held")
        self.assertIn("src/price.py", " ".join(outcome.reasons))


class Onboarding(ShopTest):
    def test_the_change_that_adds_dev_team_goes_through_the_same_steps(self):
        self.git.run("rm", "--quiet", CONFIG_PATH)
        self.git.run("commit", "--quiet", "--message=Before dev-team")
        self.git.run("branch", "--force", "dev", "main")
        task = tasks.create(self.git, self.store, Config(), "Onboard", "normal", ["The app starts"])
        self.build(task, {CONFIG_PATH: SHOP[CONFIG_PATH]})
        self.verify(task)
        self.review(task)
        self.assertEqual(self.merge(task).status, "held")
        approvals.approve(self.git, self.store, Config(), "onboard")
        self.assertEqual(self.merge(task).status, "merged")
        self.assertIn(CONFIG_PATH, self.git.lines("ls-tree", "-r", "--name-only", "dev"))


class Prose(ShopTest):
    def test_a_docs_task_that_only_changes_prose_needs_no_verdict(self):
        task = self.new_task("Welcome text", kind="docs", criteria=[])
        self.build(task, {"README.md": "# Shop\n\nWelcome.\n"})
        self.assertEqual(self.merge(task).status, "merged")

    def test_a_docs_task_that_changes_code_needs_one(self):
        task = self.new_task("Welcome text", kind="docs", criteria=[])
        self.build(task, DISCOUNT)
        with self.assertRaisesRegex(Refused, "no passing verdict"):
            self.merge(task)


class WithOrigin(ShopTest):
    with_origin = True
    settings = {"land": "push"}

    def test_a_teammates_push_is_picked_up_before_merging(self):
        task = self.new_task("Discount")
        self.build(task, DISCOUNT)
        self.verify(task)
        mate = self.folder / "mate"
        Git(self.folder).run("clone", "--quiet", "--branch=dev", str(self.origin), str(mate))
        write(mate, {"README.md": "# Shop by a teammate\n"})
        Git(mate).run("commit", "--quiet", "--all", "--message=Teammate")
        Git(mate).run("push", "--quiet", "origin", "dev")
        outcome = self.merge(task)
        pushed = Git(self.origin)
        self.assertEqual(pushed.commit("dev"), outcome.commit)
        self.assertIn("teammate", pushed.run("show", "dev:README.md"))
        self.assertEqual(self.dev(), outcome.commit)

    def test_tasks_start_from_the_newest_dev(self):
        mate = self.folder / "mate"
        Git(self.folder).run("clone", "--quiet", "--branch=dev", str(self.origin), str(mate))
        write(mate, {"README.md": "# Newer\n"})
        Git(mate).run("commit", "--quiet", "--all", "--message=Newer")
        Git(mate).run("push", "--quiet", "origin", "dev")
        task = self.new_task("Discount")
        self.assertEqual(tasks.head(self.git, task), Git(mate).commit("HEAD"))


FAKE_GH = """#!/usr/bin/env python3
import json, os, subprocess, sys
args = sys.argv[1:]
fields = dict(args[i + 1].split("=", 1) for i, arg in enumerate(args) if arg == "-f")
method, route = args[args.index("--method") + 1], args[3].split("{repo}/")[1]
origin, state = os.environ["FAKE_ORIGIN"], os.environ["FAKE_STATE"]
git = lambda *a: subprocess.run(["git", "-C", origin, *a], check=True, capture_output=True, text=True).stdout.strip()
if route == "pulls" and method == "GET":
    print("[]")
elif route == "pulls":
    json.dump(fields, open(state, "w"))
    print(json.dumps({"number": 7}))
elif route == "pulls/7/merge":
    pull = json.load(open(state))
    open(state + ".tried", "a").write(fields["sha"] + "\\n")
    if git("rev-parse", pull["head"]) != fields["sha"]:
        sys.exit("Head branch was modified")
    behind = subprocess.run(["git", "-C", origin, "merge-base", "--is-ancestor", "dev", fields["sha"]]).returncode
    if os.environ.get("FAKE_NEEDS_UP_TO_DATE") and behind:
        sys.exit("Pull Request is not mergeable")
    if os.environ.get("FAKE_CHECKS_RUNNING"):
        sys.exit('Required status check "tests" is expected.')
    late = os.environ.get("FAKE_LATE_PUSH")
    if late:
        git("update-ref", "refs/heads/dev", late)
    tree = git("merge-tree", "--write-tree", "dev", fields["sha"])
    text = fields["commit_title"] + "\\n\\n" + fields["commit_message"]
    sha = git("commit-tree", tree, "-p", "dev", "-p", fields["sha"], "-m", text)
    git("update-ref", "refs/heads/dev", sha)
    print(json.dumps({"sha": sha}))
"""


class ThroughPullRequests(ShopTest):
    with_origin = True
    settings = {"land": "pr"}

    def setUp(self):
        super().setUp()
        tools = self.folder / "tools"
        write(tools, {"gh": FAKE_GH})
        (tools / "gh").chmod(0o755)
        environment = {
            "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}",
            "FAKE_ORIGIN": str(self.origin), "FAKE_STATE": str(self.folder / "pull.json"),
        }
        patch = mock.patch.dict(os.environ, environment)
        patch.start()
        self.addCleanup(patch.stop)
        self.task = self.new_task("Discount")
        self.build(self.task, DISCOUNT)
        self.verify(self.task)

    def test_lands_through_a_pull_request(self):
        outcome = self.merge(self.task)
        self.assertEqual(Git(self.origin).commit("dev"), outcome.commit)
        self.assertEqual(self.dev(), outcome.commit)
        self.assertIn("Dev-Team-Task: discount", self.git.run("log", "-1", "--format=%B", "dev"))

    def land_something_else_first(self):
        other = self.new_task("Greeting")
        self.build(other, {"README.md": "# Shop\n\nWelcome.\n"})
        self.verify(other)
        self.merge(other)

    def on_github(self, name: str) -> str:
        return Git(self.origin).commit(name)

    def test_a_branch_that_is_behind_lands_as_it_is_when_github_does_not_mind(self):
        checked = tasks.head(self.git, self.task)
        self.land_something_else_first()
        outcome = self.merge(self.task)
        self.assertEqual(self.git.parents(outcome.commit)[1], checked)

    def test_when_github_wants_the_branch_up_to_date_the_program_brings_dev_in(self):
        checked = tasks.head(self.git, self.task)
        self.land_something_else_first()
        before = self.on_github("dev")
        with mock.patch.dict(os.environ, {"FAKE_NEEDS_UP_TO_DATE": "1"}):
            outcome = self.merge(self.task)
        self.assertEqual(outcome.status, "merged")
        self.assertEqual(self.on_github("dev"), outcome.commit)
        self.assertEqual(self.git.parents(self.on_github(self.task.branch)), [checked, before])
        self.assertEqual(tasks.head(self.git, self.task), checked)
        self.assertIn("- 0", self.git.run("show", "dev:src/price.py"))
        self.assertIn("Welcome", self.git.run("show", "dev:README.md"))

    def test_while_github_runs_its_own_checks_the_same_commit_waits(self):
        self.land_something_else_first()
        with mock.patch.dict(os.environ, {"FAKE_NEEDS_UP_TO_DATE": "1", "FAKE_CHECKS_RUNNING": "1"}):
            with self.assertRaisesRegex(Refused, "merge again when they are done"):
                self.merge(self.task)
            waiting = self.on_github(self.task.branch)
            with self.assertRaisesRegex(Refused, "merge again when they are done"):
                self.merge(self.task)
            self.assertEqual(self.on_github(self.task.branch), waiting)
        with mock.patch.dict(os.environ, {"FAKE_NEEDS_UP_TO_DATE": "1"}):
            outcome = self.merge(self.task)
        self.assertEqual(self.git.parents(outcome.commit)[1], waiting)

    def test_after_dev_moved_again_the_next_try_starts_with_dev_brought_in(self):
        checked = tasks.head(self.git, self.task)
        self.land_something_else_first()
        with mock.patch.dict(os.environ, {"FAKE_NEEDS_UP_TO_DATE": "1", "FAKE_CHECKS_RUNNING": "1"}):
            with self.assertRaises(Refused):
                self.merge(self.task)
        footer = self.new_task("Footer")
        self.build(footer, {"docs/decisions/README.md": "# Decisions\n\nStill none.\n"})
        self.verify(footer)
        self.merge(footer)
        tried = self.folder / "pull.json.tried"
        tried.write_text("")
        with mock.patch.dict(os.environ, {"FAKE_NEEDS_UP_TO_DATE": "1"}):
            outcome = self.merge(self.task)
        self.assertEqual(tried.read_text().split(), [self.git.parents(outcome.commit)[1]])
        self.assertEqual(self.git.parents(self.git.parents(outcome.commit)[1])[0], checked)

    def test_a_refusal_for_another_reason_leaves_an_up_to_date_branch_alone(self):
        checked = tasks.head(self.git, self.task)
        with mock.patch.dict(os.environ, {"FAKE_CHECKS_RUNNING": "1"}):
            with self.assertRaisesRegex(Refused, "GitHub refused pull request 7"):
                self.merge(self.task)
        self.assertEqual(self.on_github(self.task.branch), checked)

    def test_work_the_person_approved_lands_after_dev_moved_without_asking_again(self):
        risky = self.new_task("Refunds", risk="high")
        self.build(risky, {"docs/decisions/README.md": "# Decisions\n\nRefunds are final.\n"})
        self.verify(risky)
        self.review(risky)
        self.assertEqual(self.merge(risky).status, "held")
        approvals.approve(self.git, self.store, self.config, "refunds")
        self.land_something_else_first()
        with mock.patch.dict(os.environ, {"FAKE_NEEDS_UP_TO_DATE": "1"}):
            self.assertEqual(self.merge(risky).status, "merged")

    def test_the_release_still_lists_what_was_checked(self):
        self.land_something_else_first()
        with mock.patch.dict(os.environ, {"FAKE_NEEDS_UP_TO_DATE": "1"}):
            self.merge(self.task)
        found = verdicts.verdict_of_task(self.git, self.store, self.dev(), self.reload(self.task))
        self.assertEqual(found.record.get("result"), "pass")

    def test_an_untested_combination_is_reported(self):
        late = self.folder / "late"
        Git(self.folder).run("clone", "--quiet", "--branch=dev", str(self.origin), str(late))
        write(late, {"README.md": "# Late\n"})
        Git(late).run("commit", "--quiet", "--all", "--message=Late")
        Git(late).run("push", "--quiet", "origin", "HEAD:refs/heads/late")
        with mock.patch.dict(os.environ, {"FAKE_LATE_PUSH": Git(late).commit("HEAD")}):
            with self.assertRaisesRegex(Refused, "nobody tested"):
                self.merge(self.task)


if __name__ == "__main__":
    unittest.main()
