"""Regression fixtures for scripts/migration_candidates_v1.py. Run from the repo root: python3 -I tests/test_migration_candidates.py"""
import csv, json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.getcwd(), "scripts"))
import migration_candidates_v1 as m
ok = True
def check(name, cond):
    global ok
    if not cond: ok = False
    print(("PASS  " if cond else "FAIL  ") + name)
def beat(i, **k):
    b = {"id": i, "title": "Story", "doctor": "5th Doctor", "year": 1985, "yearLabel": "1985 CE", "location": "London", "event": "the Doctor arrives", "mainlineOrder": 10, "v2": {"dateStatus": "sourced", "locationStatus": "sourced", "masterRow": "r" + i}}
    b.update(k); return b
# 1. an inferred or plot-only date is never evidenced, whatever its status field says
check("inferred label is not an evidenced date", not m.evidenced_date(beat("a", yearLabel="~2013 (inferred, not a story date)", v2={"dateStatus": "existing"})))
check("midpoint label is not an evidenced date", not m.evidenced_date(beat("a", yearLabel="the 1970s (midpoint 1975.0; wiki)", v2={"dateStatus": "pass 2: fan wiki"})))
check("sourced date with a plain label is evidenced", m.evidenced_date(beat("a")))
check("location proxy is not an evidenced location", not m.evidenced_location(beat("a", v2={"locationStatus": "sourced", "unknownLocationProxy": True})))
# 2. matching year, location and cast is not proof of no separate scene: event text and chronology are compared
p = beat("p"); sep = beat("s", event="a scene only in the adaptation", mainlineOrder=11)
d = m.compare(sep, p); check("adaptation-only scene is flagged by event text and chronology", "event text differs" in d and "Doctor chronology order differs" in d)
# 3. separated beats of one adventure: second beat differs in location and order
b2 = beat("p2", location="Skaro", mainlineOrder=11); check("separated beat is flagged", any(x.startswith("location differs") for x in m.compare(b2, p)))
# 4. multi-Doctor appearance: different Doctor is a version, never merged
check("different Doctor is flagged as a version", any("different Doctor" in x for x in m.compare(beat("x", doctor="6th Doctor"), p)))
# 5. identical beats report nothing, which still means manual review (the label says so)
check("no difference detected means an empty list only", m.compare(beat("same"), beat("same2")) == [])
# definitive divergent list (The Dude, 18 Dec 2026)
role = lambda title, doc, media: m.divergent_role(beat("z", title=title, doctor=doc, v2={"media": media}))
check("Star Beast 14th TV is canon", role("The Star Beast", "14th Doctor", "TV") == "canon")
check("Star Beast 4th comic is divergent", role("The Star Beast", "4th Doctor", "Comic") == "divergent")
check("Shada 8th TV is divergent and 4th TV canon", role("Shada", "8th Doctor", "TV") == "divergent" and role("Shada", "4th Doctor", "TV") == "canon")
check("another medium for the same title and Doctor is an adaptation", role("The Lodger", "11th Doctor", "Prose").startswith("adaptation"))
check("a Doctor not on the list is not covered", role("Human Nature", "6th Doctor", "Audio").startswith("not covered"))
check("a novelisation-style prefixed title is matched", role("Doctor Who and the Star Beast", "4th Doctor", "Comic") == "divergent")
Bm = {"302a": beat("302a", doctor="14th Doctor", title="The Star Beast", v2={"media": "TV"}), "302b": beat("302b", doctor="14th Doctor", title="The Star Beast", v2={})}
check("a later beat of a multi-beat story is not an adaptation", m.divergent_role(Bm["302b"], Bm) == "canon")
# 6. duplicate IDs are reported with file and ordinal, not dropped silently
with tempfile.TemporaryDirectory() as t:
    os.makedirs(os.path.join(t, "data"))
    json.dump({"beats": [beat("d1"), beat("d1")]}, open(os.path.join(t, "data", "doctor_05.json"), "w"))
    json.dump({"beats": [beat("d1")]}, open(os.path.join(t, "data", "doctor_06.json"), "w"))
    B, order, dups = m.load_beats(t)
    check("duplicate IDs are reported with file and ordinal", [(a, b, c) for a, b, c, _ in dups] == [("d1", "doctor_05.json", 1), ("d1", "doctor_06.json", 0)] and len(B) == 1)
    L = os.path.join(t, "l.csv"); open(L, "w").write("adaptation beat,title,media,parent beat,parent title,parent media,doctor group,parent strength,beat strength,direction\n")
    s = m.main(L, t); check("report runs and writes the divergent-adaptation checks for all four titles", all(x in open(os.path.join(t, "docs/migration_review/divergent_adaptation_checks_v1.csv")).read() for x in m.DIVERGENT))
import probable_duplicates_v1 as pdv
check("title key strips prefix, brackets and The", pdv.key("Doctor Who and the Star Beast") == pdv.key("The Star Beast (Comic - DWM)") == "star beast")
check("title key keeps the two bracket exceptions", pdv.key("The Man Who (Nearly) Killed Christmas") != pdv.key("The Man Who Killed Christmas"))
check("parts of a multi-beat story share a family", len({pdv.stem(i) for i in ("302a", "302b", "211e1", "211e2")}) == 2 and pdv.stem("SPL-CM01-0362-2") == "CM01-0362" and pdv.stem("1a/r78Firs") == pdv.stem("1a"))
check("prefixed ids with letter suffixes share a family", pdv.stem("PDA-37a") == pdv.stem("PDA-37b") == "PDA-37" and pdv.stem("302e2b") == "302" and pdv.stem("V2-FIRSTD-0269") == "V2-FIRSTD-0269" and pdv.stem("row1241") == "row1241")
print("RESULT:", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
