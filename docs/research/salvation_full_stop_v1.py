"""The Dude, 25 Dec 2026, 10:24 "Yes please": move the audio Salvation (Doctor Who: Redacted, episode 10) from the First to the Thirteenth Doctor, and retire the eleven Full Stop entries that are not the Twelfth Doctor's. Run once from the repo root."""
import csv, glob, json
D = "docs/eyespider_combined_list/"; TAG = "Salvation and Full Stop (The Dude, 25 Dec 2026, 10:24)"
B = {b["v2"]["btId"]: b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]}
s = B["BT-000814"]; g = B["BT-005357"]; assert (s["id"], s["doctor"], g["id"], g["doctor"]) == ("V2-FIRSTD-0405", "1st Doctor", "row1442", "13th Doctor")
src = "Tardis Wiki (local dump), Salvation (audio story): Doctor Who: Redacted, series 1, episode 10, with the Thirteenth Doctor; the source row (row1444) sits with the other Redacted episodes"
v = {"doctor": "13th Doctor", "v2.masterGroup": "Thirteenth Doctor", "v2.masterOrderBeforeCorrection": s["v2"]["masterOrder"], "v2.masterOrder": g["v2"]["masterOrder"] + 0.5, "v2.notes": src}
rows = [[s["id"], k, json.dumps(x, ensure_ascii=False), TAG] for k, x in v.items()]
led = [["Salvation", s["id"], "doctor", "1st Doctor", "13th Doctor", TAG, "applied: " + src]]
F = [b for b in B.values() if b["title"] == "Full Stop" or b["v2"].get("titleBeforeCorrection") == "Full Stop"]; keep = [b for b in F if b["doctor"] == "12th Doctor"]; gone = sorted((b for b in F if b["doctor"] != "12th Doctor"), key=lambda b: b["v2"]["btId"])
assert len(keep) == 1 and len(gone) == 11 and len({b["storyId"] for b in F}) == 1
why = "only the Twelfth Doctor speaks in the poem Full Stop; the others are remembered, not present. Kept: " + keep[0]["v2"]["btId"]
drop = [[b["id"], b["title"], "%s (%s)" % (why, TAG)] for b in gone]; led += [[b["title"], b["id"], "story", "separate entry", "retired", TAG, "applied: " + why] for b in gone]
def add(p, r, e="\n"):
    with open(p, "a", newline="", encoding="utf-8") as h: csv.writer(h, lineterminator=e).writerows(r)
add(D + "beat_corrections_v1.csv", rows); add(D + "dropped_new_beats_v1.csv", drop); add("docs/research/story_evidence_ledger_v1.csv", led, "\r\n")
add(D + "beat_moves_v1.csv", [[s["id"], "row1442", "after", TAG + ": after Ghosts, episode 8 of the same series"]])
# the cast came from the text of the First Doctor novel of the same name: corrected where the build reads it
for f, new in (("pass2_cast_v1.csv", {"friends": "Abby McPhail; Cleo Proctor; Shawna Thompson; Vastra", "foes": "", "source": "fan wiki", "listing": "Salvation (audio story) (wiki dump)", "level": "4", "locator": "infobox main character/featuring"}), ("pass6_monsters_v1.csv", None)):
    raw = open(D + f, "rb").read(); bom = raw.startswith(b"\xef\xbb\xbf"); eol = "\r\n" if b"\r\n" in raw else "\n"
    with open(D + f, encoding="utf-8-sig", newline="") as h: r = csv.DictReader(h); cols = r.fieldnames; R = list(r)
    assert sum(x["beat id"] == s["id"] for x in R) == 1
    if new is None: R = [x for x in R if x["beat id"] != s["id"]]
    else:
        for x in R:
            if x["beat id"] == s["id"]: x.update({c: "" for c in cols if c != "beat id"}); x.update(new)
    with open(D + f, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as h: w = csv.DictWriter(h, cols, lineterminator=eol); w.writeheader(); w.writerows(R)
print(len(rows), [b["v2"]["btId"] for b in gone])
