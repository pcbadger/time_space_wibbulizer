"""Synthetic regression cases for PR 114. No private dump needed.

Run from a checkout containing cast_wiki_check_v1.py. A failure demonstrates
a false candidate. Even a passing lexical match cannot determine a role.
"""
import ast
import re
import unittest
from pathlib import Path


def load_matcher():
    source = Path(__file__).with_name("cast_wiki_check_v1.py")
    if not source.exists():
        raise unittest.SkipTest("Requires the PR 114 checker alongside this test")
    tree = ast.parse(source.read_text(encoding="utf-8"))
    # Load the pure helpers without running the private-data pipeline.
    tree.body = [n for n in tree.body if
                 (isinstance(n, ast.FunctionDef) and n.name in {"clean", "toks", "plot_candidate"})
                 or (isinstance(n, ast.Assign) and any(
                     isinstance(t, ast.Name) and t.id == "ALIAS" for t in n.targets))]
    ns = {"re": re}
    exec(compile(tree, str(source), "exec"), ns)
    return ns


class CastEvidence(unittest.TestCase):
    def test_plot_candidates(self):
        ns = load_matcher()
        for name, page, expected in [
            ("Time Lords", "<title>Gallifrey</title>", False),
            ("Ace", "==Plot==\nspace travel", False),
            ("Adric", "==Continuity==\nNyssa remembers Adric.", False),
            ("Hex", "==Plot==\nHex opens the door.", True),
        ]:
            with self.subTest(name=name):
                if "plot_candidate" in ns:
                    actual = ns["plot_candidate"](name, page)
                else:
                    body = ns["clean"](page).lower()
                    actual = any(t in body for t in ns["toks"](name))
                self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
