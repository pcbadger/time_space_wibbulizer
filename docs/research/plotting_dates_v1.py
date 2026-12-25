"""The Dude, 25 Dec 2026, 09:45 "Sure" (raised by Chas, round 31): entries whose date is only there so they can be plotted (borrowed from a neighbouring story, because the story is set in the TARDIS, in a dream or outside time) were rated medium. They become low and flagged date-assumed. No year or label changes. Run once from the repo root."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; TAG = "Plotting dates (The Dude, 25 Dec 2026, 09:45)"
B = sorted((b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]), key=lambda b: b["v2"]["btId"])
X = [b for b in B if "plotting placeholder" in (b.get("yearLabel") or "")]; assert len(X) == 63 and all(b["v2"]["dateRating"] == "medium" for b in X)
rows, led, out = [], [], []
for b in X:
    lab = b["yearLabel"]; kind = "in the TARDIS" if "entirely in the TARDIS" in lab else "in a dream" if "in a dream" in lab else "outside time and space"; assert kind != "outside time and space" or kind in lab
    how = "between two neighbouring stories" if "interpolated between" in lab else "from the next story" if "date of the next story" in lab else "from the previous story"; assert how != "from the previous story" or "date of the previous story" in lab
    note = "25 Dec 2026: assumed, not evidence. The story is set %s, so its date is taken %s only to plot it." % (kind, how); old = b["v2"].get("dateRatingReview"); note += " " + old if old else ""
    fl = [x for x in b.get("flags") or [] if x not in ("year-placeholder", "date-assumed")] + ["date-assumed"]
    for k, v in (("v2.dateRating", "low"), ("dateConfidence", "low"), ("v2.dateRatingReview", note), ("flags", fl)): rows.append([b["id"], k, json.dumps(v, ensure_ascii=False), TAG])
    led.append([b["title"], b["id"], "date rating", "medium", "low", TAG, "applied: " + note]); out.append([b["v2"]["btId"], b["title"], b.get("doctor") or "", b["year"], kind, how])
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator="\n").writerows(rows)
with open("docs/research/story_evidence_ledger_v1.csv", "a", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator="\r\n").writerows(led)
with open("docs/research/plotting_dates_v1.csv", "w", newline="", encoding="utf-8") as h: w = csv.writer(h, lineterminator="\n"); w.writerow(["beat id", "title", "doctor", "year", "set", "date taken"]); w.writerows(out)
print(len(X))
