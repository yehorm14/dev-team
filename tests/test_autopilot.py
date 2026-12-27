from __future__ import annotations

import json
import unittest

from devteam import autopilot
from devteam.errors import Refused
from tests.support import ShopTest

NOW = 1_000_000


def usage(five_hour=10, weekly=10, age=0, resets_in=3600):
    return {
        "five_hour": {"used_percentage": five_hour, "resets_at": NOW + resets_in},
        "seven_day": {"used_percentage": weekly, "resets_at": NOW + 99999}, "written_at": NOW - age,
    }


class Runs(ShopTest):
    def start(self, never_touch="none", **more):
        return autopilot.start(self.git, self.store, goal="Sell more", never_touch=never_touch,
                               session="s1", usage=more.pop("usage", usage()), now=NOW, **more)

    def stop(self, snapshot=None, tasks=(), session="s1", now=NOW):
        return autopilot.on_stop(self.store, snapshot, list(tasks), session, now)

    def test_it_needs_a_clear_list_of_repos_to_leave_alone(self):
        for unset in ("", "${user_config.never_touch}"):
            with self.assertRaisesRegex(Refused, "never_touch"):
                self.start(never_touch=unset)

    def test_it_never_starts_in_a_repo_on_that_list(self):
        self.git.run("remote", "add", "origin", "git@github.com:me/bank.git")
        with self.assertRaisesRegex(Refused, "bank"):
            self.start(never_touch="Bank, other")

    def test_it_needs_to_see_usage(self):
        for blind in (None, usage(age=5000)):
            with self.assertRaisesRegex(Refused, "status line"):
                self.start(usage=blind)

    def test_two_runs_cannot_overlap(self):
        self.start()
        with self.assertRaisesRegex(Refused, "already"):
            self.start()

    def test_a_run_can_be_taken_over_by_a_new_session(self):
        self.start()
        autopilot.resume(self.store, "s2")
        self.assertIsNone(self.stop(usage(), session="s1"))
        self.assertIsNotNone(self.stop(usage(), session="s2"))

    def test_without_a_run_nothing_happens(self):
        self.assertIsNone(self.stop(usage()))

    def test_other_sessions_are_left_alone(self):
        self.start()
        self.assertIsNone(self.stop(usage(), session="other"))

    def test_an_unfinished_run_carries_on(self):
        self.start()
        self.assertIn("still going", self.stop(usage()))

    def test_waiting_for_agents_is_fine(self):
        self.start()
        self.assertIsNone(self.stop(usage(), tasks=[{"type": "subagent", "status": "running"}]))
        self.assertIsNone(self.stop(usage(), tasks=[{"type": "shell", "command": "devteam run wait"}]))
        self.assertIsNotNone(self.stop(usage(), tasks=[{"type": "shell", "command": "npm run dev"}]))

    def test_a_finished_run_may_stop(self):
        self.start()
        autopilot.set_phase(self.store, "done")
        self.assertIsNone(self.stop(usage()))

    def test_three_nudges_without_progress_end_it(self):
        self.start()
        for _ in range(3):
            self.assertIsNotNone(self.stop(usage()))
        self.assertIsNone(self.stop(usage()))
        autopilot.note(self.store, "Did something")
        self.assertIsNotNone(self.stop(usage()))

    def test_usage_limits(self):
        cases = [
            (usage(five_hour=79), "go"), (usage(five_hour=80), "finish"), (usage(five_hour=90), "wait"),
            (usage(weekly=93), "last"), (usage(weekly=95), "wrap up"), (usage(five_hour=95, weekly=95), "wrap up"),
            (usage(age=1000), "unknown"), (None, "unknown"), (usage(five_hour=95, resets_in=-10, age=1000), "go"),
        ]
        self.start()
        for snapshot, expected in cases:
            with self.subTest(expected=expected, snapshot=json.dumps(snapshot)):
                self.assertEqual(autopilot.advice(autopilot.current(self.store), snapshot, NOW).word, expected)

    def test_the_person_can_stop_it(self):
        self.start()
        autopilot.request_stop(self.store)
        self.assertEqual(autopilot.advice(autopilot.current(self.store), usage(), NOW).word, "wrap up")

    def test_how_long_to_wait(self):
        self.assertEqual(autopilot.seconds_to_wait(usage(resets_in=100), NOW), 220)
        self.assertEqual(autopilot.seconds_to_wait(usage(resets_in=99999), NOW), autopilot.LONGEST_WAIT)


if __name__ == "__main__":
    unittest.main()
