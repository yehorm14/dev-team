from __future__ import annotations

import contextlib
import io
import json
import re
import shlex
import unittest
from pathlib import Path

from devteam import cli, config, docs, mermaid

PLUGIN = Path(__file__).resolve().parent.parent
PROMPTS = sorted([*PLUGIN.glob("agents/*.md"), *PLUGIN.glob("skills/*/SKILL.md"), *PLUGIN.glob("references/*.md")])
LIMIT = 35_000


def frontmatter(path: Path) -> dict:
    head = path.read_text().split("---\n")[1]
    return dict(re.findall(r"^([\w-]+):\s*(.+)$", head, re.MULTILINE))


def commands_in(text: str):
    code = re.findall(r"`(devteam [^`]+)`", text) + re.findall(r"^(devteam .+)$", text, re.MULTILINE)
    return [re.sub(r"<[^>]*>", "7", command).replace("...", "x") for command in code]


class Prompts(unittest.TestCase):
    def test_every_command_in_the_instructions_exists(self):
        parser = cli._parser()
        for path in [*PROMPTS, PLUGIN / "README.md", *PLUGIN.glob("templates/**/*.md")]:
            for command in commands_in(path.read_text()):
                with self.subTest(file=str(path.relative_to(PLUGIN)), command=command):
                    words = shlex.split(command)[1:]
                    errors = io.StringIO()
                    try:
                        with contextlib.redirect_stderr(errors):
                            parser.parse_args(words)
                    except SystemExit:
                        partial = "the following arguments are required" in errors.getvalue()
                        self.assertTrue(partial, errors.getvalue())

    def test_every_agent_that_is_named_exists(self):
        known = {frontmatter(path)["name"] for path in PLUGIN.glob("agents/*.md")}
        known |= {path.parent.name for path in PLUGIN.glob("skills/*/SKILL.md")}
        for path in [*PROMPTS, PLUGIN / "README.md"]:
            for name in re.findall(r"dev-team:([a-z-]+)", path.read_text()):
                with self.subTest(file=path.name, name=name):
                    self.assertIn(name, known)

    def test_every_file_they_point_at_exists(self):
        for path in PROMPTS:
            for target in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", path.read_text()):
                with self.subTest(file=path.name, target=target):
                    self.assertTrue((PLUGIN / target.rstrip(".")).exists())

    def test_they_stay_short(self):
        self.assertLess(sum(len(path.read_text()) for path in PROMPTS), LIMIT)

    def test_only_the_person_can_approve_or_start_a_run(self):
        for name in ("approve", "autopilot", "onboard"):
            head = frontmatter(PLUGIN / "skills" / name / "SKILL.md")
            self.assertEqual(head.get("disable-model-invocation"), "true")

    def test_a_newcomer_finds_every_command_and_agent_in_the_readme(self):
        readme = (PLUGIN / "README.md").read_text()
        commands = [f"`/dev-team:{path.parent.name}" for path in PLUGIN.glob("skills/*/SKILL.md")]
        agents = [f"| {path.stem.replace('-', ' ').capitalize()} |" for path in PLUGIN.glob("agents/*.md")]
        for name in commands + agents:
            with self.subTest(name=name):
                self.assertIn(name, readme)

    def test_claude_can_start_help_by_itself_without_asking(self):
        head = frontmatter(PLUGIN / "skills/help/SKILL.md")
        self.assertNotIn("disable-model-invocation", head)
        self.assertNotIn("allowed-tools", head)

    def test_help_and_the_readme_describe_the_commands_and_agents_the_same_way(self):
        rows = re.findall(r"^\| .+ \|$", (PLUGIN / "README.md").read_text().split("## Use")[1], re.MULTILINE)
        self.assertGreater(len(rows), 15)
        text = (PLUGIN / "skills/help/SKILL.md").read_text()
        for row in rows:
            with self.subTest(row=row):
                self.assertIn(row, text)

    def test_help_has_the_most_important_facts_even_if_the_readme_cannot_be_read(self):
        for path in (PLUGIN / "skills/help/SKILL.md", PLUGIN / "README.md"):
            text = path.read_text().replace("**", "")
            for fact in ("merges to `dev` without asking a person. Only high-risk work waits",
                         "macOS or Linux, Claude Code, git, and Python 3.9 or newer",
                         "A git repo with an app you can start and tests you can run",
                         "Most tasks take at least three agents"):
                with self.subTest(file=path.name, fact=fact):
                    self.assertIn(fact, text)

    def test_help_names_every_command_only_a_person_can_start(self):
        sentence = re.search(r"^Only a person can start (.+?)\.", (PLUGIN / "skills/help/SKILL.md").read_text(), re.MULTILINE)
        typed = {path.parent.name for path in PLUGIN.glob("skills/*/SKILL.md")
                 if frontmatter(path).get("disable-model-invocation") == "true"}
        self.assertEqual(set(re.findall(r"`([\w-]+)`", sentence.group(1))), typed)

    def test_agents_that_judge_cannot_edit(self):
        for name in ("verifier", "reviewer", "integrator", "senior-advisor"):
            tools = frontmatter(PLUGIN / "agents" / f"{name}.md")["tools"]
            self.assertNotRegex(tools, "Edit|Write")


class Packaging(unittest.TestCase):
    def test_json_files_are_valid_and_hooks_start_our_program(self):
        for path in PLUGIN.glob(".claude-plugin/*.json"):
            json.loads(path.read_text())
        hooks = json.loads((PLUGIN / "hooks/hooks.json").read_text())["hooks"]
        names = [hook["args"][-1] for groups in hooks.values() for group in groups for hook in group["hooks"]]
        self.assertEqual(sorted(names), ["approve", "guard", "stop"])

    def test_the_licence_is_there_and_named(self):
        manifest = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text())
        self.assertTrue((PLUGIN / "LICENSE").read_text().startswith(f"{manifest['license']} License"))

    def test_the_settings_template_is_valid(self):
        raw = json.loads((PLUGIN / "templates/dev-team.json").read_text())
        self.assertLessEqual(set(raw), set(config.Config.__dataclass_fields__))

    def test_the_diagram_template_ties_every_box_to_code(self):
        diagram = mermaid.diagrams_in((PLUGIN / "templates/docs/diagrams/checkout.md").read_text())[0]
        self.assertEqual(diagram.names, set(diagram.refs))

    def test_claude_md_template_fits(self):
        self.assertLess(len((PLUGIN / "templates/CLAUDE.md").read_text().splitlines()), docs.MAX_CLAUDE_LINES)


if __name__ == "__main__":
    unittest.main()
