from __future__ import annotations

import atexit
import json
import os
import shutil
import tempfile
import unittest
from functools import lru_cache
from pathlib import Path
from typing import Dict, List

from devteam import config, merge, tasks, verdicts
from devteam.git import Git
from devteam.store import Store

os.environ.update(
    GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="test@example.com",
    GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="test@example.com",
    GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull,
)

SHOP = {
    ".gitignore": "__pycache__/\n",
    "CLAUDE.md": "# Shop\n\nStart at [the map](docs/map.md).\n",
    "README.md": "# Shop\n",
    "src/price.py": "def total(items):\n    return sum(items)\n",
    "src/basket.py": "from price import total\n\n\ndef checkout(items):\n    return total(items)\n",
    "test_shop.py": (
        "import sys\nsys.path.insert(0, 'src')\n"
        "from basket import checkout\n\nassert checkout([1, 2]) == 3\n"
    ),
    "docs/map.md": (
        "# Map\n\n| Part | What it does | Code | Tests |\n|---|---|---|---|\n"
        "| Prices | Adds up a basket | `src/price.py#total` | `test_shop.py` |\n"
        "| Basket | Checks out | `src/basket.py#checkout` | `test_shop.py` |\n"
    ),
    "docs/features.md": (
        "# Features\n\n## Run the app\n\n- Start: `python3 test_shop.py`\n- Ready when: it exits\n- Stop: it stops alone\n\n"
        "### Checkout\n\n- Open: the basket\n- Do: check out\n- Expect: the total\n"
        "- Code: `src/basket.py#checkout`\n- Diagram: [checkout](diagrams/checkout.md)\n"
    ),
    "docs/diagrams/checkout.md": (
        "# Checkout\n\n```mermaid\nsequenceDiagram\n  participant Buyer\n  participant Basket\n  participant Prices\n"
        "  Buyer->>Basket: check out\n  Basket->>Prices: total\n  Prices-->>Basket: sum\n"
        "  %% Buyer = outside\n  %% Basket = src/basket.py#checkout\n  %% Prices = src/price.py#total\n```\n"
    ),
    "docs/decisions/README.md": "# Decisions\n\nNone yet.\n",
    config.CONFIG_PATH: json.dumps({
        "checks": [{"name": "tests", "run": "python3 test_shop.py"}],
        "source_dirs": ["src"],
        "land": "local",
    }),
}


def write(folder: Path, files: Dict[str, str]) -> None:
    for name, text in files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


@lru_cache(maxsize=None)
def _template(settings: str) -> Path:
    """One finished shop repo per set of settings. Copying it is much faster than building it for every test."""
    folder = Path(tempfile.mkdtemp())
    atexit.register(shutil.rmtree, folder, ignore_errors=True)
    git = Git(folder)
    git.run("init", "--quiet", "--initial-branch=main")
    write(folder, SHOP)
    write(folder, {config.CONFIG_PATH: json.dumps({**json.loads(SHOP[config.CONFIG_PATH]), **json.loads(settings)})})
    git.run("add", "--all")
    git.run("commit", "--quiet", "--message=Start")
    git.run("branch", "dev")
    return folder


class ShopTest(unittest.TestCase):
    """A small shop repo that passes every check, with main and dev at the same commit."""

    settings: Dict[str, object] = {}
    with_origin = False

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        self.root = self.folder / "shop"
        shutil.copytree(_template(json.dumps(self.settings)), self.root)
        self.git = Git(self.root)
        if self.with_origin:
            self.origin = self.folder / "origin.git"
            Git(self.folder).run("clone", "--quiet", "--bare", str(self.root), str(self.origin))
            self.git.run("remote", "add", "origin", str(self.origin))
            self.git.run("fetch", "--quiet", "origin")
        self.store = Store(self.root)

    @property
    def config(self) -> config.Config:
        return config.load(self.root)

    def new_task(self, title: str, risk: str = "normal", criteria: List[str] = ("It works",), **more) -> tasks.Task:
        why = "it moves money" if risk == "high" else ""
        return tasks.create(self.git, self.store, self.config, title, risk, list(criteria), why_risky=why, **more)

    def worktree(self, task: tasks.Task) -> Path:
        folder = self.folder / "builders" / task.id
        if not folder.exists():
            self.git.run("worktree", "add", "--quiet", str(folder), task.branch)
        return folder

    def build(self, task: tasks.Task, files: Dict[str, str]) -> str:
        folder = self.worktree(task)
        write(folder, files)
        git = Git(folder)
        git.run("add", "--all")
        git.run("commit", "--quiet", f"--message={task.title}")
        return git.commit("HEAD")

    def verdict(self, task: tasks.Task, **changes) -> dict:
        return {
            "commit": tasks.head(self.git, task),
            "result": "pass",
            "ran": "Checked out a basket",
            "criteria": [{"text": text, "result": "pass", "evidence": "proof.txt"} for text in task.criteria],
            "findings": [],
            **changes,
        }

    def verify(self, task: tasks.Task, verdict: dict = None) -> str:
        proof = self.folder / "proof"
        write(proof, {"proof.txt": "the total was 3\n"})
        git = Git(self.worktree(task))
        return verdicts.record(git, self.store, self.reload(task), verdict or self.verdict(task), proof)

    def review(self, task: tasks.Task, decision: str = "approve") -> None:
        verdicts.record_review(self.git, self.store, self.reload(task), decision, "Checked the amounts")

    def merge(self, task: tasks.Task) -> merge.Outcome:
        return merge.integrate(self.git, self.store, self.reload(task))

    def reload(self, task: tasks.Task) -> tasks.Task:
        return tasks.load(self.store, task.id)

    def dev(self) -> str:
        return self.git.commit("refs/heads/dev")
