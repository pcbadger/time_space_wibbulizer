"""Utopia's Cardiff scene and the Torchwood series 1 finale move to 2008 together (The Dude, 24 Dec 2026 08:49; Tenth Doctor present day is release year plus one).
The placed Torchwood episodes are re-spaced to match: series 1 between Boom Town (2006.50) and Utopia (2008.48), series 2 between Utopia and The Stolen Earth. Episodes with their own sourced year stay put.
He also ruled that Partners in Crime, Planet of the Dead and The End of Time keep their stored dates. Run once from the repo root after a build."""
import csv, glob, json, re
WHY = "Owner ruling (The Dude, 24 Dec 2026 08:49): Utopia's Cardiff scene and the Torchwood series 1 finale are in 2008; placed episodes re-spaced to fit"
B = {b["id"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
rows = []
def put(i, y, label, loc=None):
    b = B[i]; vals = [("year", y), ("yearLabel", label), ("v2.yearBeforeCorrection", b["v2"].get("yearBeforeCorrection") or "%s %s" % (b["year"], b["yearLabel"]))] + ([("location", loc)] if loc else [])
    rows.extend([i, k, json.dumps(v, ensure_ascii=False), WHY] for k, v in vals)
for i in ("200a", "V2-TENTHD-0214", "SPL-V2-TENTHD-0214-20", "SPL-V2-TENTHD-0214-21", "V2-TORCHW-0022"):
    put(i, 2008.48, "~2008 CE (Cardiff; Tenth Doctor present day, owner ruling)", B[i]["location"].replace("(2007)", "(2008)"))
for n in range(5, 46):
    i = "V2-TORCHW-%04d" % n; b = B[i]; m = re.search(r"PLACED: Torchwood series (\d) episode (\d+) of 13", b["yearLabel"])
    if not m: continue
    y = 2006.5 + (b["year"] - 2006.5) * (2008.48 - 2006.5) / (2007.48 - 2006.5) if m.group(1) == "1" else 2008.48 + (b["year"] - 2007.48) * (2009.48 - 2008.48) / (2009.48 - 2007.48)
    y = round(y, 2); put(i, y, "~%.2f (PLACED: Torchwood series %s episode %s of 13, between %s; re-spaced after the owner ruling of 24 Dec 2026)" % (y, m.group(1), m.group(2), "Boom Town 2006.50 and Utopia 2008.48" if m.group(1) == "1" else "the end of series 1 2008.48 and just before The Stolen Earth"))
with open("docs/eyespider_combined_list/beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
print(len({r[0] for r in rows}), "beats")
