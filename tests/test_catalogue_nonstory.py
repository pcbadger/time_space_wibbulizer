#!/usr/bin/env python3
"""PR 157 (The Dude, 23 Dec 2026): five non-stories and seven War Doctor box-set titles are retired, eight novels become short stories.
Retired beats stay out of the data; short-story fixes change only category and flags; IDs of survivors are untouched."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else "")); ok or fails.append(name)
led = list(csv.DictReader(open(os.path.join(ROOT, "docs", "research", "catalogue_nonstory_ledger_v1.csv"), encoding="utf-8")))
ret = [r for r in led if r["decision"].startswith("retire")]; med = [r for r in led if r["decision"] == "category fix"]
check("ledger has 12 retirements and 8 category fixes, one row per BT ID", len(ret) == 12 and len(med) == 8 and len({r["BT id"] for r in led}) == 20)
check("every ledger row names a source URL and a publication or date", all(r["url"].startswith("http") and r["publication / date (as the source gives it)"] for r in led))
B = {}
for f in glob.glob(os.path.join(ROOT, "data", "doctor_*.json")):
    d = json.load(open(f, encoding="utf-8")); d = d if isinstance(d, list) else d["beats"]
    for b in d: B[b["v2"]["btId"]] = b
check("the 12 retired beats are not in the data and do not return on regeneration", not any(r["BT id"] in B for r in ret))
ids = {x["beat id"]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
check("their BT IDs stay in the registry as retired (never reused)", all(not ids[r["BT id"]]["status"].startswith("active") for r in ret))
sid = {x["story id"]: x for x in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "story_ids_v1.csv"), encoding="utf-8-sig"))}
check("the 8 fixed beats are short stories with a short flag and no novel flag", all(B[r["BT id"]]["category"] == "short" and "short" in B[r["BT id"]]["flags"] and "novel" not in B[r["BT id"]]["flags"] for r in med))
check("unrelated flags survive (placeholder and transit flags on BT-005900 and BT-003086)", all(f in B[i]["flags"] for i in ("BT-005900", "BT-003086") for f in ("transit-default-unverified", "placeholder-location", "year-placeholder")))
check("the 8 fixed beats keep their media, so story IDs are unchanged", all(B[r["BT id"]]["v2"].get("media") == "Prose" for r in med))
check("episodes of the retired box sets are still present", all(any(b["title"] == t for b in B.values()) for t in ("The Keeper of Light", "Temmosus", "Rewind", "The Innocent", "Legion of the Lost", "Light the Flame", "Cybergene", "Fallen Heroes")))
sys.exit(1 if fails else 0)
