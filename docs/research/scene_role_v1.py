"""Scenes in another story: part of the narrative, or a flashback (The Dude, 24 Dec 2026, 15:38). "The appearances in Day of the Doctor are very much part of the narrative ... and so should not be untelevised adventures. But the one in Nightshade
is also not part of the narrative, that's a flashback." The 107 beats marked "scene in another story" and labelled untelevised were read against the wiki.
narrative  the character takes part in the story: category follows the medium (v2.sceneRole narrative).   flashback  a memory, retelling, vision or prologue: stays untelevised and says where it is shown (v2.sceneRole flashback).
A flashback is untelevised whatever medium it is shown in (The Dude, 15:39), so 13 already labelled comic, audio or novel move to untelevised too.
The rest could not be settled and are left alone. Also retires three beats that repeat a magazine prelude we already have (15:38, "yes"). The War Doctor's regeneration (BT-004688) is generated, so it is set in editor/chronology.py.
Run once from the repo root, last."""
import collections, csv, glob, json
D = "docs/eyespider_combined_list/"; TAG = "Scene role (The Dude, 24 Dec 2026, 15:38)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
N = """001357 003038 003040 003041 000877 000874 000563 000565 000561 000557 002490 002882 002880 001372 001818 007369 007370 007371 007372 002772 002770 002771 001303 001301 000782 007335 000385 000387 000383 004977 004981 004979
002626 006235 003873 001064 002349 002066 001028 002432 000344 006824 006830 006835 006836 006849 006858 006880 006867 006897 006920 006922 006923 006945 006967 000097 000095 000093 000053 003003 003004 002584 000427 005472 005893 001486
001487 001510 001630 000111""".split()
F = "000834 000835 004673 003704 000001 000007 000008 000009 000015 000022 000026 000196 000521 000537 000635 000235 000236 000953 000822 000823 000824 000825 000826 000827 000832 000836 000534 000527 004597".split()
use = collections.defaultdict(collections.Counter)
for b in B.values(): use[b["v2"].get("media")][b["category"]] += b["category"] != "untelevised"
CATS = {"untelevised", "tv", "audio", "comic", "novel", "short", "stage", "game", "mini"}
rows = []; tally = collections.Counter()
def put(b, v, why): rows.extend([b["id"], k, json.dumps(x, ensure_ascii=False), TAG + ": " + why] for k, x in v.items())
for n in N:
    b = B["BT-" + n]; m = b["v2"]["media"]; cat = use[m].most_common(1)[0][0]; tally[cat] += 1; assert b["category"] == "untelevised", n
    v = {"category": cat, "flags": [cat] + [x for x in b.get("flags") or [] if x not in CATS], "v2.sceneRole": "narrative"}
    put(b, v, "takes part in the story")
for n in F:
    b = B["BT-" + n]; v = {"v2.sceneRole": "flashback"}
    if b["category"] != "untelevised": v.update({"category": "untelevised", "flags": ["untelevised"] + [x for x in b.get("flags") or [] if x not in CATS]}); tally["was " + b["category"]] += 1
    if not b.get("event"): v["event"] = "[📜] Flashback in %s, not part of its narrative" % b["title"]
    put(b, v, "a flashback, memory or prologue")
DROP = [("V2-SECOND-0222", "First Frontier", "Prelude: First Frontier", "BT-001123"), ("V2-THIRDD-0074", "White Darkness", "Prelude White Darkness", "BT-001417"), ("V2-FOURTH-0513", "Falls the Shadow", "Prelude Falls the Shadow", "BT-002322")]
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([i, t, "The scene is in the magazine prelude, already there as %s %s (The Dude, 24 Dec 2026, 15:38: retire)" % (k, p)] for i, t, p, k in DROP)
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
print(len(N), "narrative", dict(tally), len(F), "flashback,", len(DROP), "retired")
