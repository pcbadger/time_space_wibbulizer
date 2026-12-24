"""The Dude, 24 Dec 2026, 22:01 "Sure": retire four duplicates and fill every blank format. A blank format comes from the entry's own era text (Novel, Short Story, Gamebook) or its category; minis follow the other entry of the same story.
Shada (BT-002388 to BT-002392) and The Redacted follow the first entry of their story. Both Crisis in Time gamebook entries are Interactive, as he ruled for Search for the Doctor.
A title in another medium is another story (The Dude, 19 Dec 2026), so five entries leave the story ID they shared while their format was blank, and five Little Drummer Boy audio scenes join the audio's ID. Run once from the repo root."""
import csv, glob, hashlib, json
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Formats and four duplicates (The Dude, 24 Dec 2026, 22:01)"
A = [b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]; B = {b["v2"]["btId"][3:]: b for b in A}
DROP = {"001026": ("001081", "The same audio as The Way Forwards"), "001237": (None, "A box set title; its stories are Humpty Dumpty, Secret of the Daleks and War of the Morai"), "003151": ("003149", "The same gamebook as BT-003149"), "003452": ("003457", "The same short story as BT-003457")}
OVER = dict.fromkeys(("110.5b", "110.5c", "110.5d", "110.5e", "110.5f"), "Video") | {"SPIN-ANTH-12AW-R": "Audio"}
def fmt(b):
    if b["id"] in OVER: return OVER[b["id"]]
    e, c = b.get("era") or "", b["category"]
    if c == "novel": return "Short story" if "Short Story" in e else "Interactive" if "Gamebook" in e else "Novel"
    if c == "mini": return "Video" if any(x["storyId"] == b["storyId"] and x["v2"].get("media") == "Video" for x in A) else "TV"
    return {"tv": "TV", "comic": "Comic", "audio": "Audio", "game": "Interactive", "stage": "Live"}[c]
rows = [[b["id"], "v2.media", json.dumps(fmt(b)), TAG] for b in A if b["v2"].get("media") is None and b["v2"]["btId"][3:] not in DROP]
rows.append(["NOV-6-GB02a", "v2.media", json.dumps("Interactive"), TAG])
p = "USA — Summer Park Mall (1986)"; rows.append([B["001081"]["id"], "y", json.dumps(round(6.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)), TAG + ": the USA is not in the London band"])
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([B[t]["id"], B[t]["title"], "%s (%s)" % (w, TAG)] for t, (_, w) in DROP.items())
live = {b["storyId"] for t, b in B.items() if t not in DROP}
with open("docs/migration/identity_changes_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(["24 Dec 2026", "merge", B[t]["storyId"], B[k]["storyId"], w, "The Dude"] for t, (k, w) in DROP.items() if k and B[t]["storyId"] not in live)
M = "docs/migration/"
with open(M + "beat_ids_v1.csv", encoding="utf-8-sig", newline="") as f: rd = csv.DictReader(f); reg = list(rd); names = rd.fieldnames
with open(M + "story_ids_v1.csv", encoding="utf-8-sig", newline="") as f: rd = csv.DictReader(f); st = list(rd); snames = rd.fieldnames
ids = {b["id"]: b for b in A}; nxt = max(int(r["story id"].split("-")[1]) for r in st if r["story id"].startswith("DW-")); move, log = {}, []
for i, m in (("COM-2-TVC05", "Comic"), ("COM-4-TVC05", "Comic"), ("COM-4-TVC08", "Comic"), ("ANN-82-02", "Short story"), ("SS-6-LOS", "Short story")):
    nxt += 1; new = "DW-%05d" % nxt; old = next(r for r in st if r["story id"] == ids[i]["storyId"]); move[i] = new
    st.append({"story id": new, "series": "DW", "display title": ids[i]["title"], "match key": "|".join(old["match key"].split("|")[:3] + [m]), "status": "active", "allocated": "24 Dec 2026"}); log.append(["24 Dec 2026", "split", ids[i]["storyId"], new, "%s %s is a %s; the shared ID came from a blank format" % (ids[i]["v2"]["btId"], ids[i]["title"], m.lower()), "The Dude"])
for x in "bcdef": move["AUD-1-072" + x] = "DW-00211"
log.append(["24 Dec 2026", "move", "DW-00202", "DW-00211", "BT-000464 to BT-000468 The Little Drummer Boy are scenes of the audio", "The Dude"])
for r in reg: r["story id"] = move.get(r["legacy beat id"], r["story id"])
for n, fn, R in (("beat_ids_v1.csv", names, reg), ("story_ids_v1.csv", snames, st)):
    with open(M + n, "w", encoding="utf-8-sig", newline="") as f: w = csv.DictWriter(f, fieldnames=fn, lineterminator="\n"); w.writeheader(); w.writerows(R)
with open(M + "identity_changes_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(log)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows([B[t]["title"], B[t]["id"], "story", "separate entry", "retired", TAG, "applied: " + w] for t, (_, w) in DROP.items())
print(len(rows) - 2, "blank formats,", len(DROP), "retired")
