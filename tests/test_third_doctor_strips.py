#!/usr/bin/env python3
"""Third and Fourth Doctor strips with their own issues and settings, two strips added, Chas's date queries and leads (The Dude, 26 Dec 2026, 08:25). Method: docs/research/third_doctor_strips_v1.py."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, info=""): print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % (info,) if info else "")); ok or fails.append(name)
B = {b["v2"]["btId"]: b for f in glob.glob(os.path.join(ROOT, "data", "*.json")) if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
I = {b["id"]: b for b in B.values()}
ISS = {"BT-001397": "944–949", "BT-001403": "950–954", "BT-001404": "955–959", "BT-001424": "960-964", "BT-001602": "970–976", "BT-001803": "1184–1190", "BT-001497": "Countdown #1–5", "BT-001498": "Countdown #6–13", "BT-007344": "Countdown #6–13", "BT-001662": "Countdown #15–22", "BT-001665": "Countdown #23–32", "BT-001671": "Countdown #47–54", "BT-007358": "Countdown #47–54", "BT-001675": "TV Action #79–88", "BT-001688": "TV Action #112", "BT-007359": "TV Action #112", "BT-001703": "TV Action #120", "BT-001707": "TV Action #125–129", "BT-001448": "TV Comic Annual 1971", "BT-001666": "TV Comic #1251–1258", "BT-001552": "Annual 1974", "BT-007348": "Annual 1974", "BT-001692": "Holiday Special 1973", "BT-001694": "Holiday Special 1973", "BT-001847": "1204–1214", "BT-002569": "1215–1222", "BT-001958": "1223–1231", "BT-001959": "1232–1238"}
bad = [t for t, s in ISS.items() if not B[t]["era"].endswith(s)]; check("real strips carry the issues they were printed in", not bad, bad)
PL = {"BT-001404": "Cragwell, West Country, England", "BT-001803": "Yorkshire Dales, England", "BT-001804": "Yorkshire Dales, England", "BT-001665": "Puddlesfield, England", "BT-001662": "Vogan spaceship", "BT-001666": "Ercos", "BT-001448": "A desert island, Caribbean", "BT-000289": "The ruins of London"}
bad = [t for t, p in PL.items() if B[t]["location"] != p or B[t]["v2"]["placeRating"] != "medium"]; check("settings come from each story's own page", not bad, bad)
bad = [t for t in list(ISS) + ["BT-001335", "BT-001310", "BT-001290"] if "replaces" in B[t]["yearLabel"] or "#" in B[t]["yearLabel"]]; check("no date label quotes an issue number or an older date", not bad, bad)
check("the three dates Chas queried stand, each with its source", [(B[t]["yearLabel"], B[t]["v2"]["dateRating"]) for t in ("BT-001335", "BT-001310", "BT-001290")] == [("2971 CE", "medium"), ("1880 CE", "high"), ("2901 to 3000 (midpoint)", "medium")])
check("A Stitch in Time (3rd Doctor) is London in 5000, then New York in 1872", B["BT-000289"]["year"] == 5000 and I["SPL-V2-THIRDD-0302-1"]["location"] == "New York" and I["SPL-V2-THIRDD-0302-1"]["storyId"] == B["BT-000289"]["storyId"])
check("two strips added: The Planet of the Daleks and The Orb", I["TVA-3-POD"]["location"] == "Skaro" and I["TVC-4-ORB"]["yearLabel"] == "1977 CE" and I["TVA-3-POD"]["storyId"] != B["BT-001599"]["storyId"])
RE = ["BT-001718", "BT-001724", "BT-001726", "BT-001804", "BT-001814", "BT-001704", "BT-001685", "BT-001706", "BT-001710"]
check("the 4th Doctor's reprints of 3rd Doctor strips are kept", all(B[t]["doctor"] == "4th Doctor" for t in RE))
check("Chas's leads", B["BT-003662"]["location"] == "New Starhome" and B["BT-007158"]["location"] == "Space near Vega" and "place-assumed" in B["BT-007158"]["flags"] and B["BT-006496"]["location"] == "The Jurassic Coast, England" and B["BT-007143"]["yearLabel"] == "12 October 1970 CE")
check("a named century runs from year 01 to year 00: Space War Two and Vox Dei, both the 30th century, share one range", all((B[t]["v2"].get("yearFrom"), B[t]["v2"].get("yearTo")) == (2901, 3000) for t in ("BT-001290", "BT-007313")))
G = {"BT-001398": "BT-001668", "BT-001447": "BT-001448", "BT-001452": "BT-001451", "BT-001986": "BT-001985", "BT-001683": "BT-001450", "BT-001676": "BT-001709", "BT-001805": "BT-001973", **{t: None for t in ("BT-001508", "BT-001523", "BT-001672", "BT-001689", "BT-001690", "BT-001708", "BT-001711", "BT-001713", "BT-001806", "BT-001815", "BT-001966", "BT-002113")}}
ID = {r["beat id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs", "migration", "beat_ids_v1.csv"), encoding="utf-8-sig"))}
check("nineteen entries with no strip of their own are retired (The Dude, 08:59), IDs reserved, and what they copied remains", len(G) == 19 and all(t not in B and ID[t]["status"].startswith("retired") and (k is None or k in B) for t, k in G.items()))
check("the entries kept carry the issues", B["BT-001451"]["era"].endswith("985–991") and B["BT-001451"]["v2"]["placeRating"] == "medium" and B["BT-001450"]["era"].endswith("977–984"))
sys.exit(1 if fails else 0)
