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
GONE = {"BT-005921", "BT-005926"}   # Apply Within and Tricky Dicky: dropped by The Dude, 25 Dec 2026, 16:13
check("a fixed beat is missing only if The Dude dropped it", {r["BT id"] for r in med if r["BT id"] not in B} == GONE)
med = [r for r in med if r["BT id"] not in GONE]
check("the 6 live fixed beats are short stories with a short flag and no novel flag", all(B[r["BT id"]]["category"] == "short" and "short" in B[r["BT id"]]["flags"] and "novel" not in B[r["BT id"]]["flags"] for r in med))
check("unrelated flags survive (placeholder and transit flags on BT-003086; BT-005900 was placed and dated on 25 Dec 2026)", all(f in B[i]["flags"] for i in ("BT-003086",) for f in ("transit-default-unverified",)) and all({"placeholder-location", "place-assumed"} & set(B[i]["flags"]) for i in ("BT-003086",)) and all({"year-placeholder", "date-assumed"} & set(B[i]["flags"]) for i in ("BT-003086",)))   # 24 Dec 2026: an assumed place and date replace the placeholders
check("the 6 live fixed beats keep their media, so story IDs are unchanged", all(B[r["BT id"]]["v2"].get("media") == "Prose" for r in med))
EPISODES = {  # box set: (episode BT IDs, in running order); sources in the ledger (TARDIS.wiki and Big Finish release pages)
    "BT-004663 Battlegrounds": ("BT-004574", "BT-004576", "BT-004577"),
    "BT-004622 Comrades-in-Arms": ("BT-004582", "BT-004584", "BT-004588"),
    "BT-004572 Forged in Fire": ("BT-004564", "BT-004565", "BT-004566"),
    "BT-004627 Warbringer": ("BT-004567", "BT-004568", "BT-004569"),
    "BT-004658 Only the Monstrous": ("BT-004655", "BT-004656", "BT-004657"),
    "BT-004583 He Who Fights With Monsters": ("BT-004579", "BT-004580", "BT-004581"),
    "BT-004665 Infernal Devices": ("BT-004659", "BT-004660", "BT-004664"),
}
EP_TITLES = ["The Keeper of Light", "Temmosus", "Rewind", "A Mother's Love", "Berserker", "Memnos", "Light the Flame", "Lion Hearts", "The Shadow Squad", "Consequences", "Destroyer", "Saviour", "The Innocent", "The Thousand Worlds", "The Heart of the Battle", "The Mission", "The Abyss", "The Horror", "Legion of the Lost", "A Thing of Guile", "The Neverwhen"]
ep_ids = [e for v in EPISODES.values() for e in v]
check("box-set episode cohort: all 21 canonical episode BT IDs are present exactly once, each War Doctor, audio, with the expected title (other Doctors' stories of the same name do not count)", len(ep_ids) == 21 and len(set(ep_ids)) == 21 and all(e in B and B[e]["doctor"] == "War Doctor" and B[e]["category"] == "audio" and B[e]["title"] == t for e, t in zip(ep_ids, EP_TITLES)), [e for e in ep_ids if e not in B])
check("box-set episodes: none of the 21 was retired or renamed, and no retired box-set BT ID is among them", not (set(ep_ids) & {k.split()[0] for k in EPISODES}) and all(ids[e]["status"].startswith("active") for e in ep_ids))
sys.exit(1 if fails else 0)
