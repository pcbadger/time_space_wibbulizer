"""Build guide 3.5: a story's cast may be carried across that Doctor's beats in the same story only as INFERRED. The 291 beats added by second_source_and_splits_v1.py copied their host's cast: this labels each carried cast
(castRating low, castSource INFERRED). A beat with no cast gets no label. Run once from the repo root, last."""
import csv, glob, json
B = {b["id"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
WHY = "Split cast (24 Dec 2026): carried from the host beat, build guide 3.5"
new = [b for b in B.values() if str(b["v2"].get("notes")).startswith("One beat per setting (The Dude, 24 Dec 2026)") and any(b.get(k) for k in ("friends", "companions", "monsters", "foes"))]
rows = [[b["id"], k, json.dumps(v), WHY] for b in new for k, v in (("v2.castRating", "low"), ("v2.castSource", "INFERRED: the story's cast carried from %s (build guide 3.5); scene evidence overrides it" % b["v2"]["splitFrom"]))]
with open("docs/eyespider_combined_list/beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
print(len(new), "beats labelled")
