from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from devteam import autopilot, cli, config, hooks, tasks
from devteam.git import Git
from tests.support import SHOP, ShopTest, write
from tests.test_autopilot import NOW, usage

PROGRAM = Path(__file__).resolve().parent.parent / "bin" / "devteam"


class Commands(ShopTest):
    def run_in(self, folder, *arguments):
        out = io.StringIO()
        here = os.getcwd()
        os.chdir(folder)
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                code = cli.main(list(arguments))
        finally:
            os.chdir(here)
        return code, out.getvalue()

    def test_one_task_from_start_to_dev(self):
        code, text = self.run_in(self.root, "task", "new", "Discount", "--criterion", "The total is right")
        self.assertEqual(code, 0, text)
        task = self.reload(type("T", (), {"id": "discount"}))
        self.build(task, {"src/price.py": "def total(items):\n    return sum(items) - 0\n"})
        folder = self.worktree(task)
        code, text = self.run_in(folder, "check")
        self.assertEqual(code, 0, text)
        self.assertIn("docs/diagrams/checkout.md describes src/price.py", text)
        proof = self.folder / "proof"
        write(proof, {"proof.txt": "3", "verdict.json": json.dumps(self.verdict(task))})
        code, text = self.run_in(folder, "verdict", "discount", str(proof / "verdict.json"))
        self.assertEqual(code, 0, text)
        code, text = self.run_in(self.root, "merge", "discount")
        self.assertEqual(code, 0, text)
        self.assertIn("merged", text)

    def test_a_task_shows_the_verdict_that_counts_for_it(self):
        task = self.new_task("Discount")
        checked = self.build(task, {"src/price.py": "def total(items):\n    return sum(items) - 0\n"})
        self.verify(task)
        other = self.new_task("Greeting")
        self.build(other, {"README.md": "# Shop\n\nWelcome.\n"})
        self.verify(other)
        self.merge(other)
        Git(self.worktree(task)).run("merge", "--quiet", "--no-ff", "--message=Bring in dev", "dev")
        code, text = self.run_in(self.root, "task", "show", "discount")
        shown = json.loads(text)
        self.assertEqual((shown["verdict"]["result"], shown["verdict_given_for"]), ("pass", checked))
        self.assertNotEqual(shown["commit"], checked)

    def test_findings_that_passed_become_one_follow_up_task(self):
        task = self.new_task("Discount")
        self.build(task, {"src/price.py": "def total(items):\n    return sum(items) - 0\n"})
        small = {"what": "No currency sign", "proof": "Read 3 in the basket", "blocking": False}
        self.verify(task, self.verdict(task, findings=[small]))
        self.merge(task)
        code, text = self.run_in(self.root, "findings")
        self.assertEqual(code, 0, text)
        self.assertIn("- discount: No currency sign\n  proof: Read 3 in the basket", text)
        code, text = self.run_in(self.root, "task", "new", "Follow-ups", "--findings")
        self.assertEqual(code, 0, text)
        self.assertIn("follow-ups: branch task/follow-ups", text)
        self.assertIn("No currency sign", self.reload(type("T", (), {"id": "follow-ups"})).criteria[0])
        code, text = self.run_in(self.root, "findings")
        self.assertIn("No findings are waiting", text)
        code, text = self.run_in(self.root, "task", "new", "More follow-ups", "--findings")
        self.assertEqual(code, 4, text)

    def test_the_builder_hears_about_credit_to_claude_before_the_verifier_starts(self):
        task = self.new_task("Discount")
        self.build(task, {"src/price.py": "def total(items):\n    return sum(items) - 0\n"})
        folder = self.worktree(task)
        self.assertIn("ok   credit", self.run_in(folder, "check")[1])
        Git(folder).run("commit", "--quiet", "--amend", "--message=Discount\n\nCo-Authored-By: Claude <noreply@anthropic.com>")
        code, text = self.run_in(folder, "check")
        self.assertEqual(code, cli.PROBLEMS)
        self.assertIn("this commit credits Claude", text)
        self.assertEqual(self.run_in(folder, "check", "--against", "dev")[0], 0)

    def test_held_work_has_its_own_exit_code(self):
        task = self.new_task("Refunds", risk="high")
        self.build(task, {"README.md": "# Refunds\n"})
        self.verify(task)
        self.review(task)
        code, text = self.run_in(self.root, "merge", "refunds")
        self.assertEqual(code, cli.HELD)
        self.assertIn("/dev-team:approve refunds", text)

    def test_a_refusal_is_one_clear_message(self):
        code, text = self.run_in(self.root, "merge", "nothing")
        self.assertEqual(code, 4)
        self.assertIn("No task called nothing", text)
        self.assertNotIn("Traceback", text)

    def test_checks_need_committed_work(self):
        task = self.new_task("Discount")
        write(self.worktree(task), {"README.md": "# Later\n"})
        code, text = self.run_in(self.worktree(task), "check")
        self.assertEqual(code, 4)
        self.assertIn("Commit first", text)

    def test_the_program_starts_on_its_own(self):
        done = subprocess.run([sys.executable, str(PROGRAM), "task", "list"], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_the_check_can_be_copied_into_a_repo_for_ci(self):
        code, text = self.run_in(self.root, "ci")
        self.assertEqual(code, 0, text)
        self.git.run("add", "--all")
        self.git.run("commit", "--quiet", "--message=CI")
        copy = self.root / ".github/devteam/bin/devteam"
        done = subprocess.run([str(copy), "check", "--against", "dev"], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("--against", (self.root / ".github/workflows/dev-team.yml").read_text())

    def test_the_copy_for_ci_keeps_its_licence(self):
        self.run_in(self.root, "ci")
        self.assertIn("Permission is hereby granted", (self.root / ".github/devteam/LICENSE").read_text())


class HookCalls(ShopTest):
    def hook(self, name, event, **environment):
        with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(self.root), **environment}):
            return hooks.answer(name, {"cwd": str(self.root), **event}, now=NOW)

    def test_a_blocked_command(self):
        event = {"tool_name": "Bash", "tool_input": {"command": "git push origin main"}}
        code, out, err = self.hook("guard", event)
        self.assertEqual(code, 2)
        self.assertIn("integrator", err)

    def test_a_subagents_role_is_known(self):
        event = {"tool_name": "Bash", "tool_input": {"command": "devteam merge x"}, "agent_type": "dev-team:integrator"}
        self.assertEqual(self.hook("guard", event)[0], 0)

    def test_no_touch_repos_come_from_the_plugin_settings(self):
        autopilot.start(self.git, self.store, "x", "none", "s1", usage(), NOW)
        event = {"tool_name": "Read", "tool_input": {"file_path": "/x/bank/a"}}
        self.assertEqual(self.hook("guard", event)[0], 0)
        self.assertEqual(self.hook("guard", event, CLAUDE_PLUGIN_OPTION_NEVER_TOUCH="Bank")[0], 2)

    def test_a_typed_approval_is_recorded(self):
        task = self.new_task("Refunds", risk="high")
        self.build(task, {"README.md": "# Refunds\n"})
        self.verify(task)
        self.review(task)
        self.merge(task)
        event = {"command_name": "dev-team:approve", "command_args": "refunds"}
        code, out, err = self.hook("approve", event)
        self.assertEqual(code, 0, err)
        self.assertIn("refunds", out)
        self.assertEqual(self.merge(task).status, "merged")

    def test_onboarding_can_be_approved_before_the_settings_are_on_this_branch(self):
        self.git.run("rm", "--quiet", config.CONFIG_PATH)
        self.git.run("commit", "--quiet", "--message=Before dev-team")
        self.git.run("branch", "--force", "dev", "main")
        task = tasks.create(self.git, self.store, config.Config(), "Onboard", "normal", ["The app starts"])
        self.build(task, {config.CONFIG_PATH: SHOP[config.CONFIG_PATH]})
        self.verify(task)
        self.review(task)
        self.merge(task)
        code, out, err = self.hook("approve", {"command_name": "dev-team:approve", "command_args": "onboard"})
        self.assertIn("The person approved onboard", out)
        event = {"tool_name": "Bash", "tool_input": {"command": "devteam hook approve"}}
        self.assertEqual(self.hook("guard", event)[0], 2)

    def test_a_mistyped_approval_says_so(self):
        code, out, err = self.hook("approve", {"command_name": "dev-team:approve", "command_args": "refund"})
        self.assertEqual(code, 0)
        self.assertIn("Nothing was approved", out)

    def test_the_stop_hook_keeps_a_run_going(self):
        autopilot.start(self.git, self.store, "x", "none", "s1", usage(), NOW)
        snapshot = self.folder / "usage.json"
        snapshot.write_text(json.dumps(usage()))
        event = {"session_id": "s1", "background_tasks": []}
        code, out, err = self.hook("stop", event, AUTOPILOT_USAGE_FILE=str(snapshot))
        self.assertEqual(json.loads(out)["decision"], "block")

    def test_hooks_do_nothing_outside_a_repo(self):
        for name in ("guard", "stop"):
            self.assertEqual(hooks.answer(name, {"cwd": "/", "tool_input": {"command": "ls"}}, now=NOW)[0], 0)


if __name__ == "__main__":
    unittest.main()
