from __future__ import annotations

import unittest

from devteam import coderefs, docs, mermaid
from tests.support import SHOP, ShopTest, write

DIAGRAM = "docs/diagrams/checkout.md"


class Documents(ShopTest):
    def problems(self, files=None):
        write(self.root, files or {})
        return "\n".join(docs.problems(self.root, self.config))

    def changed(self, name, old, new):
        self.assertIn(old, SHOP[name])
        return {name: SHOP[name].replace(old, new)}

    def test_the_sample_shop_is_complete(self):
        self.assertEqual(self.problems(), "")

    def test_a_long_claude_md(self):
        self.assertIn("Keep it to 100", self.problems({"CLAUDE.md": "line\n" * 101}))

    def test_code_missing_from_the_map(self):
        self.assertIn("src/stock.py is not on the map", self.problems({"src/stock.py": "x = 1\n"}))

    def test_a_map_that_points_at_nothing(self):
        text = self.problems(self.changed("docs/map.md", "#total", "#sum_up"))
        self.assertIn("sum_up is not defined in src/price.py", text)

    def test_a_diagram_that_points_at_renamed_code(self):
        text = self.problems({"src/basket.py": "from price import total\n\n\ndef pay(items):\n    return total(items)\n"})
        self.assertIn(f"{DIAGRAM}: Basket: checkout is not defined in src/basket.py", text)

    def test_a_box_that_points_at_no_code(self):
        text = self.problems(self.changed(DIAGRAM, "  %% Prices = src/price.py#total\n", ""))
        self.assertIn("Prices points at no code", text)

    def test_a_code_line_without_a_box(self):
        text = self.problems(self.changed(DIAGRAM, "  %% Buyer", "  %% Ghost = src/price.py\n  %% Buyer"))
        self.assertIn("Ghost has a code line but is not in the diagram", text)

    def test_a_diagram_that_mermaid_cannot_draw(self):
        text = self.problems({DIAGRAM: SHOP[DIAGRAM].replace("Basket", "Create")})
        self.assertIn(f"{DIAGRAM}: Mermaid keeps the word Create for itself in a sequenceDiagram", text)

    def test_at_least_one_runtime_diagram(self):
        chart = "```mermaid\nflowchart LR\n  A --> B\n  %% A = outside\n  %% B = src/price.py\n```\n"
        self.assertIn("nothing shows what happens at runtime", self.problems({DIAGRAM: chart}))

    def test_a_state_that_is_not_in_the_code(self):
        states = (
            "```mermaid\nstateDiagram-v2\n  [*] --> open\n  open --> paid\n  paid --> lost\n"
            "  %% * = src/order.py\n```\n"
        )
        text = self.problems({"docs/diagrams/order.md": states, "src/order.py": "OPEN, PAID = 'open', 'paid'\n"})
        self.assertIn("the state lost does not appear in src/order.py", text)
        self.assertNotIn("the state paid", text)

    def test_a_feature_that_cannot_be_checked(self):
        text = self.problems(self.changed("docs/features.md", "- Expect: the total\n", ""))
        self.assertIn("Checkout: Expect is missing", text)

    def test_how_to_run_the_app(self):
        text = self.problems(self.changed("docs/features.md", "- Ready when: it exits\n", ""))
        self.assertIn("Run the app: Ready when is missing", text)

    def test_decisions_are_listed_and_have_a_status(self):
        text = self.problems({"docs/decisions/ADR-0001-money.md": "# Money\n\n**Status:** maybe\n"})
        self.assertIn("is not listed in the index", text)
        self.assertIn("unknown status", text)

    def test_an_accepted_decision_may_be_amended(self):
        for status in ("accepted, amended 2026-12-23", "Superseded by ADR-0001", "Accepted; amended by ADR-0006", "accepted."):
            text = self.problems({"docs/decisions/ADR-0001-money.md": f"# Money\n\n**Status:** {status}\n"})
            self.assertNotIn("unknown status", text)

    def test_links_to_github_pages_of_the_repo(self):
        self.assertNotIn("releases", self.problems({"README.md": "[Releases](../../releases)\n"}))
        self.assertIn("docs/gone.md", self.problems({"README.md": "[Gone](docs/../docs/gone.md)\n"}))

    def test_broken_links(self):
        self.assertIn("links to gone.md", self.problems({"docs/map.md": SHOP["docs/map.md"] + "\n[x](gone.md)\n"}))

    def test_pages_about_changed_code_are_named(self):
        self.assertEqual(docs.to_reread(self.root, ["src/price.py"]), [f"{DIAGRAM} describes src/price.py"])
        self.assertEqual(docs.to_reread(self.root, ["src/price.py", DIAGRAM]), [])


class CodeReferences(ShopTest):
    def defined(self, name, text, symbol):
        write(self.root, {name: text})
        return coderefs.problem_with(self.root, coderefs.CodeRef(name, symbol)) is None

    def test_symbols_in_many_languages(self):
        cases = [
            ("a.ts", "export const useCart = () => {}\n", "useCart"),
            ("a.ts", "export default async function load() {}\n", "load"),
            ("a.ts", "class A {\n  async save(x: string): Promise<void> {\n  }\n}\n", "save"),
            ("A.java", "public class A {\n  private static int add(int a) {\n  }\n}\n", "add"),
            ("a.go", "func (s *Server) Handle(w W) error {\n}\n", "Handle"),
            ("a.kt", "suspend fun fetchAll(): List<A> {\n}\n", "fetchAll"),
            ("a.sql", "create table if not exists orders (id int);\n", "orders"),
            ("a.py", "class Basket:\n    limit = 3\n", "limit"),
            ("a.swift", "struct Cart: View {\n}\n", "Cart"),
            ("a.sh", "deploy() {\n}\n", "deploy"),
        ]
        for name, text, symbol in cases:
            with self.subTest(symbol=symbol, file=name):
                self.assertTrue(self.defined(name, text, symbol))

    def test_a_call_is_not_a_definition(self):
        for name, text in [("a.ts", "if (x) {\n  save(x);\n}\nreturn save(1);\n"), ("a.py", "save(1)\nx = save\n")]:
            with self.subTest(file=name):
                self.assertFalse(self.defined(name, text, "save"))

    def test_only_the_named_symbol_counts_as_changed(self):
        ref = [coderefs.CodeRef("src/two.py", "first")]
        write(self.root, {"src/two.py": "def first():\n    return 1\n\n\ndef second():\n    return 2\n"})
        before = coderefs.fingerprint(self.root, ref)
        write(self.root, {"src/two.py": "def first():\n    return 1\n\n\ndef second():\n    return 3\n"})
        self.assertEqual(coderefs.fingerprint(self.root, ref), before)
        write(self.root, {"src/two.py": "def first():\n    return 9\n\n\ndef second():\n    return 3\n"})
        self.assertNotEqual(coderefs.fingerprint(self.root, ref), before)


class Diagrams(unittest.TestCase):
    def names(self, text):
        return mermaid.diagrams_in(f"```mermaid\n{text}\n```\n")[0].names

    def test_sequence(self):
        text = "sequenceDiagram\n  actor U as User\n  U->>+Api: go\n  Api-->>-U: ok\n  Note over U,Api: hi\n  alt a\n  Api-)Queue: send\n  end"
        self.assertEqual(self.names(text), {"U", "Api", "Queue"})

    def test_flowchart(self):
        text = (
            'flowchart TB\n  subgraph one [Group]\n  A["Web --> app"] -->|calls| B(Api)\n  end\n'
            "  B -- reads --> C[(Db)]\n  B & D ==> E\n  E -.-> F\n  style A fill:#fff\n  classDef x fill:#000"
        )
        self.assertEqual(self.names(text), {"A", "B", "C", "D", "E", "F"})

    def unusable(self, text):
        return mermaid.unusable_names(mermaid.diagrams_in(f"```mermaid\n{text}\n```\n")[0])

    def test_words_a_sequence_diagram_keeps_for_itself(self):
        text = (
            "sequenceDiagram\n  participant Create\n  participant Creator\n  Create->>Creator: go\n"
            "  Creator->>end-user: done\n  Creator->>Order-create: note"
        )
        self.assertEqual(self.unusable(text), ["Create", "end-user"])

    def test_words_other_diagrams_keep_for_themselves(self):
        self.assertEqual(self.unusable("flowchart LR\n  Start --> end\n  End --> Ender"), ["end"])
        self.assertEqual(self.unusable("stateDiagram-v2\n  [*] --> Note\n  Note --> noted"), ["Note"])

    def test_entities(self):
        text = "erDiagram\n  USER ||--o{ ORDER : places\n  ORDER {\n    int id\n  }"
        self.assertEqual(self.names(text), {"USER", "ORDER"})


if __name__ == "__main__":
    unittest.main()
