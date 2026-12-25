"""Hidden Mysteries and An Unlikely Heist are one game (The Dude, 25 Dec 2026, 12:55). TARDIS.wiki, Hidden Mysteries (tardis.wiki/wiki/Hidden_Mysteries_(video_game)): launched 7 April 2023 as An Unlikely Heist, renamed 9 May 2023; An Unlikely Heist is still the name of its main story, episodes 1 to 19, with the Thirteenth Doctor and Yaz. Run once from the repo root."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; TAG = "Hidden Mysteries (The Dude, 25 Dec 2026, 12:55)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
SRC = "TARDIS.wiki, Hidden Mysteries (tardis.wiki/wiki/Hidden_Mysteries_(video_game))"
d = B["BT-005320"]; why = "the same game as An Unlikely Heist, its launch name; the Thirteenth Doctor's scenes are held by BT-006547 and BT-007666 to BT-007669"
led = [[d["title"], d["id"], "story", "separate entry", "retired", TAG, "applied: " + why + ". " + SRC]]; rows = []
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerow([d["id"], d["title"], "%s (%s)" % (why, TAG)])
for t in ("BT-006547", "BT-007666", "BT-007667", "BT-007668", "BT-007669"):
    b = B[t]; rows.append([b["id"], "v2.notes", json.dumps(((b["v2"].get("notes") or "") + " Main story of the game now called Hidden Mysteries (An Unlikely Heist at launch).").strip(), ensure_ascii=False), TAG])
b = B["BT-005319"]; w = SRC + ": the Tenth Doctor is featured in the game, but the page does not say in which story or where"
rows.append([b["id"], "v2.placeRatingReview", json.dumps((b["v2"].get("placeRatingReview") or "") + " 25 Dec 2026: %s; still unknown." % w, ensure_ascii=False), TAG]); led.append([b["title"], b["id"], "place", b["location"], b["location"], TAG, "still unknown: " + w])
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
