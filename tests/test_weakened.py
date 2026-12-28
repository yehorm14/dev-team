from __future__ import annotations

import unittest

from devteam import approvals, weakened
from devteam.errors import Refused

from tests.support import ShopTest

TWO_TESTS = (
    "import unittest\n\n\nclass Shop(unittest.TestCase):\n"
    "    def test_empty(self):\n        self.assertEqual(sum([]), 0)\n\n"
    "    def test_full(self):\n        self.assertEqual(sum([1, 2]), 3)\n"
)
ONE_TEST = TWO_TESTS.split("    def test_full")[0]
NO_CHECKS = "print('ok')\n"


class ThroughTheMerge(ShopTest):
    def test_a_task_that_empties_a_test_needs_a_second_review(self):
        task = self.new_task("Faster tests")
        self.build(task, {"test_shop.py": NO_CHECKS})
        self.verify(task)
        with self.assertRaisesRegex(Refused, "test_shop.py no longer checks anything.*second review"):
            self.merge(task)

    def test_and_then_it_waits_for_the_person(self):
        before = self.dev()
        task = self.new_task("Faster tests")
        self.build(task, {"test_shop.py": NO_CHECKS})
        self.verify(task)
        self.review(task)
        outcome = self.merge(task)
        self.assertEqual(outcome.status, "held")
        self.assertEqual(self.dev(), before)
        approvals.approve(self.git, self.store, self.config, task.id)
        self.assertEqual(self.merge(task).status, "merged")

    def test_a_task_that_adds_tests_merges_as_before(self):
        task = self.new_task("More tests")
        self.build(task, {"tests/test_more.py": TWO_TESTS})
        self.verify(task)
        self.assertEqual(self.merge(task).status, "merged")


class Reasons(ShopTest):
    def setUp(self):
        super().setUp()
        self.task = self.new_task("Tests")
        self.before = self.build(self.task, {"tests/test_more.py": TWO_TESTS, "tests/data/prices.json": "[1, 2]\n"})

    def reasons(self, files=None, remove=(), rename=None):
        folder = self.worktree(self.task)
        for name in remove:
            (folder / name).unlink()
        if rename:
            (folder / rename[0]).rename(folder / rename[1])
        after = self.build(self.task, {"README.md": "# Shop\n\nChanged.\n", **(files or {})})
        return weakened.reasons(self.git, self.before, after)

    def test_nothing_to_say_about_a_change_that_keeps_every_test(self):
        self.assertEqual(self.reasons({"tests/test_more.py": TWO_TESTS + "\n    def test_more(self):\n        assert 1\n"}), [])

    def test_a_deleted_test_file(self):
        self.assertEqual(self.reasons(remove=["tests/test_more.py"]), ["takes away the test file tests/test_more.py"])

    def test_deleted_test_data_is_not_a_test(self):
        self.assertEqual(self.reasons(remove=["tests/data/prices.json"]), [])

    def test_a_renamed_test_file_keeps_its_tests(self):
        self.assertEqual(self.reasons(rename=("tests/test_more.py", "tests/test_sums.py")), [])

    def test_a_test_file_renamed_so_that_no_runner_finds_it(self):
        self.assertEqual(self.reasons(rename=("tests/test_more.py", "more_checks.py")),
                         ["takes away the test file tests/test_more.py"])

    def test_a_test_file_split_in_two_keeps_its_tests(self):
        head = "import unittest\n\n\n"
        first = head + "class Empty(unittest.TestCase):\n    def test_empty(self):\n        self.assertEqual(sum([]), 0)\n"
        second = head + "class Full(unittest.TestCase):\n    def test_full(self):\n        self.assertEqual(sum([1, 2]), 3)\n"
        self.assertEqual(self.reasons({"tests/test_empty.py": first, "tests/test_full.py": second},
                                      remove=["tests/test_more.py"]), [])

    def test_a_name_git_has_to_quote(self):
        self.build(self.task, {"tests/test_caf\u00e9.py": TWO_TESTS})
        self.before = self.git.commit(self.task.branch)
        self.assertEqual(self.reasons(remove=["tests/test_caf\u00e9.py"]), ["takes away the test file tests/test_caf\u00e9.py"])

    def test_fewer_tests_than_before(self):
        self.assertEqual(self.reasons({"tests/test_more.py": ONE_TEST}), ["has 1 test fewer in tests/test_more.py"])

    def test_tests_moved_to_another_file_are_still_there(self):
        moved = "import unittest\n\n\nclass Full(unittest.TestCase):\n    def test_full(self):\n        self.assertEqual(sum([1, 2]), 3)\n"
        self.assertEqual(self.reasons({"tests/test_more.py": ONE_TEST, "tests/test_full.py": moved}), [])

    def test_a_test_that_is_commented_out_is_gone(self):
        hidden = TWO_TESTS.replace("    def test_full(self):\n        self", "    # def test_full(self):\n    #     self")
        self.assertEqual(self.reasons({"tests/test_more.py": hidden}), ["has 1 test fewer in tests/test_more.py"])

    def test_a_test_file_that_stops_checking(self):
        hollow = TWO_TESTS.replace("self.assertEqual(sum([]), 0)", "pass").replace("self.assertEqual(sum([1, 2]), 3)", "pass")
        self.assertEqual(self.reasons({"tests/test_more.py": hollow}), ["tests/test_more.py no longer checks anything"])

    def test_a_new_skip(self):
        skipped = TWO_TESTS.replace("    def test_full", "    @unittest.skip('later')\n    def test_full")
        self.assertEqual(self.reasons({"tests/test_more.py": skipped}), ["skips tests in tests/test_more.py"])

    def test_code_outside_the_tests_is_not_looked_at(self):
        self.assertEqual(self.reasons({"src/price.py": "def total(items):\n    return sum(items) - 0\n"}), [])


class Counting(unittest.TestCase):
    def test_tests_in_other_languages(self):
        for text in (
            "it('adds', () => {\n  expect(1).toBe(1)\n})\n",
            "  test.each([1, 2])('adds %i', (n) => {})\n",
            "func TestAdds(t *testing.T) {\n}\n",
            "func (s *Suite) TestAdds() {\n}\n",
            "    @Test\n    void adds() {}\n",
            "#[test]\nfn adds() {}\n",
            "#[tokio::test]\nasync fn adds() {}\n",
            "    [Fact]\n    public void Adds() {}\n",
            "  it \"adds\" do\n  end\n",
            "    func testAdds() {}\n",
            "async def test_adds():\n    pass\n",
        ):
            with self.subTest(text):
                self.assertEqual(weakened.count_tests(text), 1)

    def test_lines_that_are_not_tests(self):
        for text in ("// it('adds', () => {})\n", "# def test_adds():\n", "def latest_price():\n", "iterate(items)\n"):
            with self.subTest(text):
                self.assertEqual(weakened.count_tests(text), 0)

    def test_skips_in_other_languages(self):
        for text in (
            "it.skip('adds', () => {})\n", "describe.only('sums', () => {})\n", "xit('adds', () => {})\n",
            "@pytest.mark.skip\ndef test_adds(): pass\n", "@pytest.mark.xfail(reason='later')\n",
            "    pytest.skip('later')\n", "    t.Skip(\"later\")\n", "    @Disabled\n", "#[ignore]\n",
            "    [Fact(Skip = \"later\")]\n", "    self.skipTest('later')\n", "  test.fixme('adds', async () => {})\n",
        ):
            with self.subTest(text):
                self.assertEqual(weakened.count_skips(text), 1)

    def test_checks_in_other_languages(self):
        for text in (
            "assert total == 3\n", "self.assertEqual(a, b)\n", "expect(total).toBe(3)\n", "assert_eq!(total, 3);\n",
            "Assert.Equal(3, total);\n", "t.Errorf(\"got %d\", total)\n", "require.Equal(t, 3, total)\n",
            "XCTAssertEqual(total, 3)\n", "cy.get('#total').should('have.text', '3')\n", "EXPECT_EQ(total, 3);\n",
            "    assert!(total == 3);\n", "assert.equal(total, 3)\n", "  refute total == 4\n", "REQUIRE(total == 3);\n",
            "  it { is_expected.to eq 3 }\n", "verify(prices).total()\n",
        ):
            with self.subTest(text):
                self.assertEqual(weakened.count_checks(text), 1)

    def test_words_that_only_look_like_checks(self):
        for text in (
            "it('should add up', () => {})\n", "test('asserts nothing yet', () => {})\n", "const fs = require('fs')\n",
            "expected.append(3)\n", "print('no assertions here')\n", "def check(total):\n",
        ):
            with self.subTest(text):
                self.assertEqual(weakened.count_checks(text), 0)

    def test_a_check_that_is_commented_out_checks_nothing(self):
        for text in ("    # assert total == 3\n", "  // expect(total).toBe(3)\n"):
            with self.subTest(text):
                self.assertEqual(weakened.count_checks(text), 0)

    def test_which_files_are_tests(self):
        for path in ("test_shop.py", "pkg/price_test.go", "src/price.test.ts", "web/e2e/login.spec.ts",
                     "tests/unit/prices.py", "app/__tests__/price.js", "spec/price_spec.rb", "src/test/java/PriceTest.java"):
            with self.subTest(path):
                self.assertTrue(weakened.is_test(path))
        for path in ("src/price.py", "src/contest.py", "docs/testing.md", "src/latest/price.py", "tests/README.md"):
            with self.subTest(path):
                self.assertFalse(weakened.is_test(path))
