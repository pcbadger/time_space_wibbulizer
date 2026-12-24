"""Beats filed under the wrong Doctor (The Dude, 24 Dec 2026, form: "Move to the right Doctor"; drop when that Doctor already has the story). 516 beats whose wiki page leads with another Doctor were checked;
187 doubtful ones were read. Four are wrong, each already ruled "doctor change" in the master list, and in each case the right Doctor has the story, so the copy is retired. BT IDs are never reused.
Kept by his earlier rulings: The Kingdom Builders (Second Doctor) and The Steward's Story (split across Doctors). Run once from the repo root as the last step."""
import csv
P = "docs/eyespider_combined_list/dropped_new_beats_v1.csv"
R = [("V2-FIFTHD-0206", "Whispers of Terror", "Sixth", "BT-002768"), ("V2-EIGHTH-0054", "Life After Queth", "Fifth", "BT-002917"), ("V2-EIGHTH-0172", "That Which Went Away", "Second", "BT-001128"), ("V2-EIGHTH-0212", "Muse of Fire", "Seventh", "BT-003888")]
have = {r["beat id"] for r in csv.DictReader(open(P, encoding="utf-8-sig"))}
with open(P, "a", newline="", encoding="utf-8") as f:
    csv.writer(f, lineterminator="\n").writerows([i, t, "Filed under the wrong Doctor: a %s Doctor story, already there as %s (master list ruling 'doctor change'; The Dude, 24 Dec 2026: move to the right Doctor)" % (d, k)] for i, t, d, k in R if i not in have)
print(len(R), "retired")
