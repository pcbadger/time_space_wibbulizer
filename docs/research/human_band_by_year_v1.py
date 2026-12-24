"""Human space (band 11) by year (The Dude, 24 Dec 2026 08:42: "For stuff in human space with a specific year and no other indication of placement, the later the year, the higher in the band it should be").
Replaces the name-hash or default fraction with one that rises with the year: 11.05 at 2100 or earlier, 11.90 at 12000, 11.95 at most, on a log scale of years after 2000.
Only for a place used by one story, with a specific sourced year. Untouched: places set by hand or by an owner ruling on the place itself, places shared by several stories (they keep one coordinate), ranges, proxies and undated beats.
Run once from the repo root after owner_rulings_24dec_v1.py and a build."""
import collections, csv, glob, json, math, re
WHY = "Human band by year (The Dude, 24 Dec 2026 08:42): specific year, no other sign of where it is, so later years sit higher in band 11"
PROXY = re.compile(r"inferred|interpolat|placeholder|midpoint|proxy|not a story date|unknown|unspecified|range", re.I)
gaz = {r["place"]: float(r["y"]) for r in csv.DictReader(open("docs/eyespider_combined_list/gazetteer_v1.csv", encoding="utf-8")) if "name-hash" in r["basis"]}
B = [b for f in sorted(glob.glob("data/*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"] if 11 <= b["y"] < 12]
stories = collections.defaultdict(set)
for b in B: stories[b["location"]].add(b["title"])
def base(l): return re.sub(r"\s*[\(\[].*", "", l).strip().lower()
def frac(y): return 0.05 if y <= 2100 else min(0.95, 0.05 + 0.85 * (math.log10(y - 2000) - 2) / 2)
def default(b):
    st, loc = str(b["v2"].get("locationStatus")), b["location"]
    if "owner ruling" in loc or "owner-authoritative" in loc or b["v2"].get("parked") or b["id"].startswith("GL-"): return False
    if b["v2"].get("locationSource", "").startswith("Owner rulings (The Dude, 24 Dec 2026)") or st == "researched: private text pass": return True
    g = gaz.get(base(loc)); return (g is not None and abs(g - b["y"]) < 0.006) or b["y"] in (11.0, 11.5)
def specific(b):
    v = b["v2"]; return v.get("dateRating") in ("low", "medium", "high") and not PROXY.search(b["yearLabel"] or "") and v.get("yearFrom") == v.get("yearTo")
pick = [b for b in B if len(stories[b["location"]]) == 1 and default(b) and specific(b)]
first = {}
for b in pick: first[b["location"]] = min(first.get(b["location"], b["year"]), b["year"])   # one place, one coordinate
rows = [[b["id"], "y", json.dumps(round(11 + frac(first[b["location"]]), 3)), WHY] for b in pick if abs(b["y"] - 11 - frac(first[b["location"]])) > 0.0005]
with open("docs/eyespider_combined_list/beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
print(len(rows), "coordinates moved")
