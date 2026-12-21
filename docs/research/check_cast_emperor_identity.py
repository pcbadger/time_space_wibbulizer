"""PR 114 round 384, 6c401b46be41669dae7b5eeb1f8440f0546a8d80.
row646 DW-01784 BT-002670, cast_decisions_114_v1.csv, revision 3854467.
Base and built foes both The Dalek Emperor. Logged alias Dalek.
High confidence matcher lacks specificity. Actual wiki wording unverified.
This match alone gives unknown individual presence and role. Inspect the
full linked identity and scene before rating. Preserve existing value.
Run beside the PR 114 checker.
"""
import unittest
try:
    from cast_wiki_check_v1 import infobox_match
except ModuleNotFoundError as exc:
    if exc.name != "cast_wiki_check_v1":
        raise
    infobox_match = None


@unittest.skipIf(infobox_match is None, "Requires PR 114 checker")
class SpecificIdentity(unittest.TestCase):
    def test_emperor(self):
        for name, expected in [("Dalek", False), ("Dalek Scientist", False),
                               ("Dalek Emperor", True)]:
            with self.subTest(name=name):
                field, _ = infobox_match("The Dalek Emperor", "{{Infobox|enemy=" + name + "}}")
                self.assertEqual(field == "enemy", expected)


if __name__ == "__main__":
    unittest.main()
