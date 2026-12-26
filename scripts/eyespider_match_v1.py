#!/usr/bin/env python3
"""Match the dataset to the Eyespider base chronology and write docs/eyespider_base_chronology/matches_v1.csv; prints what is missing and what is out of order.
status: entry | in host story (an event told inside a story, held there: ruling of 18 Dec 2026) | box set (held as its separate stories) | repeat | linking note (says what happens between stories; no adventure of its own)."""
import csv, glob, json, os, re, sys
from collections import defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "docs", "eyespider_base_chronology")
n = lambda t: re.sub(r"[^a-z0-9]", "", re.sub(r"^(the|a|an) ", "", re.sub(r"^(dr\.?|doctor) who and ", "", (t or "").lower().strip().replace("&", "and").replace("æ", "ae"))))
FILES = {"Second Doctor": "second_doctor.csv", "Third Doctor": "third_doctor.csv"}
PICK = {  # same title twice, or a different title: which entry this line is
 "Second Doctor": {2: "BT-000264", 4: "BT-000955", 13: "BT-000970", 53: "BT-001081", 72: "EYE-2-STITCH", 86: "BT-000956", 135: "BT-000266", 147: "BT-001151", 155: "BT-001159", 168: "BT-001123", 184: "BT-001197", 227: "BT-001271", 228: "BT-000761", 250: "BT-001314", 254: "BT-001312", 260: "BT-001328", 284: "TVC-2-CHA"},
 "Third Doctor": {47: "BT-001448", 50: "BT-001451", 60: "BT-001417", 79: "BT-001486", 110: "EYE-3-STITCH", 136: "BT-001552", 138: "BT-001554", 142: "BT-001487", 143: "BT-001560", 164: "BT-001590", 168: "BT-000130", 174: "BT-001599", 191: "BT-001624", 193: "BT-001627", 195: "BT-000268", 231: "BT-007700", 232: "BT-000289", 266: "BT-000763", 274: "BT-001586", 278: "BT-001742", 281: "BT-001747", 282: "BT-001749", 295: "BT-001767", 302: "EYE-3-LAIKA", 303: "BT-001764", 307: "BT-000269", 328: "EYE-3-JASON", 330: "BT-001816"}}
OTHER = {"Second Doctor": {101: ("in host story", "BT-001226"), 103: ("repeat", "BT-001018"), 208: ("box set", "BT-001224;BT-001235;BT-001236"), 229: ("in host story", "BT-001380")},
         "Third Doctor": {10: ("in host story", "BT-001661"), 105: ("in host story", "BT-001513"), 107: ("in host story", "BT-001590"), 148: ("in host story", "BT-001565"), 149: ("in host story", "BT-001661"), 211: ("in host story", "BT-001801"), 222: ("in host story", "BT-001474"), 344: ("in host story", "BT-001830")}}
def load():
    pos = {}; A = []
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "*.json"))):
        if "manifest" in f: continue
        for i, b in enumerate(json.load(open(f, encoding="utf-8"))["beats"]): A.append(b); pos[b["v2"]["btId"]] = (os.path.basename(f), i)
    return A, pos
def match():
    A, pos = load(); T = {b["v2"]["btId"]: b for b in A}; T.update({b["id"]: b for b in A}); out, problems = [], []
    for doc, fn in FILES.items():
        I = defaultdict(list)
        for b in A:
            if b["v2"].get("masterGroup") == doc:
                for t in {b["title"], b["v2"].get("originalTitle") or ""} | set(b["title"].split(" / ")):
                    if t and b not in I[n(t)]: I[n(t)].append(b)
        last = (None, -1, "")
        for r in csv.DictReader(open(os.path.join(D, fn), encoding="utf-8")):
            p = int(r["position"]); name = r["title"] or r["appears_in"]
            if p in OTHER[doc]: s, ids = OTHER[doc][p]
            elif p in PICK[doc]: s, ids = "entry", T[PICK[doc][p]]["v2"]["btId"] if PICK[doc][p] in T else ""
            elif not name: s, ids = "linking note", ""
            else:
                h = [b for b in I.get(n(name), []) if b["v2"].get("masterOrder") is not None]; s, ids = "entry", h[0]["v2"]["btId"] if h else ""
                if len(h) > 1: problems.append("%s %d %s: %d entries share the title" % (doc, p, name, len(h)))
            if s == "entry":
                if not ids: problems.append("%s %d %s: missing" % (doc, p, name))
                else:
                    f, i = pos[ids]
                    if f == last[0] and i <= last[1]: problems.append("%s %d %s (%s): out of order, sits before %s" % (doc, p, name, ids, last[2]))
                    else: last = (f, i, name)
            out.append([doc, p, r["kind"], name, s, ids])
    return out, problems
if __name__ == "__main__":
    out, problems = match()
    with open(os.path.join(D, "matches_v1.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["doctor", "position", "kind", "title", "status", "beat ids"]); w.writerows(out)
    print(len(out), "lines;", len(problems), "problems"); [print(" ", p) for p in problems]
