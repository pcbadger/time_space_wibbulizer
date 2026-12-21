"""PR 114 round 381 research ledger and regression cases, 21 Dec 2026 GMT.
Head dd8899429322a1b99dadf241e4a8e7f2ec309d52. Run beside cast_wiki_check_v1.py.
Both synthetic checks fail at this head. Neither proves the private dump's content.

DW-02820 / BT-003872 / row700, whole story. Round 381 comment 7897975760
says Hex stays. cast_candidates_held_v1.csv holds Hex (25), pass6_cast_additions_v1.csv
adds only Ace for row700, data/doctor_07.json friends and companions both Ace.
Base a3b511f0a258cb7411c465747167ca20385b8351 had neither field populated here.
Earlier review cast_review_114_7ed1610.csv preserved. No automatic reinstatement.
Identity high: BF 67 Dreamtime, Simon A Forward, March 2005, Seven.
https://www.bigfinish.com/releases/v/dreamtime-233 (credits and About)
https://doctorwhoworld.org.uk/dreamtime (cast, Philip Olivier as Hex)
Count shared synopsis once. Hex and Ace story presence high, travel together
high from first trip and guide description. Friends medium each from cooperation,
scene presence unknown each until timecoded action. No independent scene audit.
Date low (~2018 interpolated), location unknown (Uhuru City owner label unrated),
master slot 409 unknown as personal chronology. See row700 v2.dateSource and
masterRow. Require direct time/place cues and continuity anchors respectively.
Revisit identity on conflicting release credits, roles on direct dialogue.
No per-role ratings in the generated adds. Inspect exact revision before
attributing the hold to parsing. Do not promote from mention counts.
"""
import unittest
try:
    from cast_wiki_check_v1 import infobox_hit
except ModuleNotFoundError as exc:
    if exc.name != "cast_wiki_check_v1":
        raise
    infobox_hit = None


@unittest.skipIf(infobox_hit is None, "Requires PR 114 checker")
class InfoboxScope(unittest.TestCase):
    def test_unrelated_template(self):
        self.assertFalse(infobox_hit("Ace", "==Trivia==\n{{Example|companions=Ace}}"))

    def test_piped_link_before_second_credit(self):
        page = "{{Infobox\n|companions=[[Ace (companion)|Ace]], [[Hex]]\n}}"
        self.assertEqual(infobox_hit("Hex", page), "companions")


if __name__ == "__main__":
    unittest.main()
