"""The Dude, 25 Dec 2026, 07:46 "Go on": the 311 entries that read "Unknown location" but were rated low as stand-ins on 24 Dec. Each now has a real place, is marked as having no setting, or goes back to unknown.
Sources: the setting line of each story's Tardis Wiki page, every wiki page citing the story, TARDIS Guide and Big Finish release pages. Results for all 311 are in stand_in_places_v1.csv. Run once from the repo root."""
import csv, glob, hashlib, json, statistics
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "Stand-in places (The Dude, 25 Dec 2026, 07:46)"
A = [b for f in glob.glob("data/*.json") if "manifest" not in f for b in json.load(open(f, encoding="utf-8"))["beats"]]
S = {b["v2"]["btId"][3:]: b for b in A if (b.get("location") or "").startswith("Unknown location") and b["v2"].get("placeRating") not in ("none", "unknown")}; assert len(S) == 311, len(S)
W, G, F, M, X = "Tardis Wiki", "TARDIS Guide", "Big Finish release page", "medium", "low"
TD = ("The Doctor's TARDIS", -2, M, W, -2.12); FI = "Fortress Island"; LO = ("London, England", 1, M, W, 1.6); PR = ("Unnamed planet (The Promise)", 12, M, W, 12.0); HT = ("Earth, at various times", 6, M, W)
N = {"000569": HT, "000570": HT, "000571": HT, "000572": HT, "000573": HT, "001819": LO, "002200": ("Chaldera", 12, M, W), "002204": ("Drummond", 12, M, W), "002213": ("Kaerula", 12, M, W), "002287": ("Kembel", 12, M, W), "002288": ("Kembel", 12, M, W), "002607": ("The Meggatun toy factory, Earth", 6, M, W), "003419": ("Molaruss", 12, M, W), "003542": ("Cressida, a former moon of Uranus", 10, M, W),
     "003594": ("Mel's space station", 11, M, W), "003819": ("The Mermaid, sailing from Sydney, Australia", 6, M, W), "004187": ("Parallel / Divergent Timeline — Planet Tersurus", -1, M, W, -1.31), "004261": ("A Kubthukian court", 12, X, W), "004384": ("Rykerzon", 12, M, W), "004388": ("Salzburg, Austria", 5, M, W), "004554": ("The Master's TARDIS", -2, M, W, -2.12), "004568": ("Tharius", 12, X, W + ": the box set's world that worships war"), "004569": ("Tharius", 12, M, W),
     "004580": ("Dalek City, Skaro", 12, M, W), "004581": ("Shoreditch, in the Barber-Surgeon's dimension", -2, M, W), "004784": ("A Terileptil ship", 12, M, W), "004785": TD, "004875": TD, "005058": ("An unnamed planet of robots", 12, M, W), "005134": ("Eladen", 12, M, W), "005197": TD, "005282": TD, "005408": TD, "005455": TD, "005505": ("13 Bannerman Road, Ealing, London", 1, M, W), "005571": ("The SS Lucy Gray", 11, M, W), "005669": TD, "005780": ("The Elysium", 12, M, W), "005782": ("The Elysium", 12, X, W + ": the same ship as in Analysis Lessons"), "005783": ("The Elysium", 12, X, W + ": the same ship as in Analysis Lessons"), "005795": TD,
     "005917": ("The Shadow Proclamation", 12, M, W), "005948": ("Florana", 12, M, W), "006058": ("Matrimonia, a pocket universe", -2, M, W), "006128": TD, "006355": ("Sweet Haven, Earth", 6, M, W), "006392": ("Calandra", 12, M, W), "006412": ("The Mondasian colony ship", 11, M, W), "006460": ("A volcanic city on an alien planet", 12, M, W), "004695": PR, "004696": PR, "004699": PR, "004698": ("The Forbidden Zone", 12, M, W), "006719": ("The Match of the Day space station", 11, M, W),
     "006992": ("Geneva, Switzerland", 5, M, W), "006995": ("Camelot", -1, M, W + ": Ancelyn's world, not ours"), "006996": LO, "007008": ("London and the Gobi Desert", 6, M, W), "007009": LO, "007010": LO, "007012": ("Geneva, Switzerland", 5, M, W), "007013": ("The Tower of London", 1, M, W), "007014": ("Antarctica and Gibraltar", 6, M, W), "007016": LO, "007017": ("England", 3, M, W, 3.5), "007018": ("London and the Unified Space Platform", 7, M, W), "007020": ("The Atlantic Ocean", 6, M, W),
     "007021": ("A Silurian nest off Greece", 5, M, W), "007022": LO, "007029": (FI + ", Earth", 6, M, W + "; also a parallel Earth"), "007030": (FI + ", Earth", 6, M, W), "007031": ("London and " + FI, 1, M, W), "007053": ("The Void World", 12, M, W + "; also the Royal Arsenal"), "007056": ("Tromsø, Norway", 5, M, W + "; also Alberta and Beijing"), "007057": ("Alberta, Canada", 6, M, W + "; also Tromsø"), "007058": ("The Isle of Wight, England", 3, M, W + "; also an asteroid ship"), "007060": ("The Tower of London", 1, M, W),
     "007061": ("Montpellier, France", 5, M, W + "; also the Pacific and Cambridge in later years"), "007062": ("A planet in the Andromeda galaxy", 12, M, W + "; also Douro, Portugal"), "007284": ("Gallifrey", 13, M, W + " and " + F), "007286": ("Marinus", 12, M, G)}
GAMES = {"001254", "001255", "001256", "001257", "001258", "001259", "001426", "002020", "002205", "004802", "004803", "004858", "005028", "006539", "006541"}
STORY = {"002239", "002240", "002241", "000865", "004261", "004816", "004817", "004819", "004820", "005832", "006343"}   # may have a setting; not found
def nosetting(t, b):
    n = b["v2"].get("placeRatingReview", ""); m = b["v2"].get("media") or ""
    if t in STORY or b["title"].startswith("Unt") or b["v2"].get("mentionedIn"): return None
    if "reference" in b["flags"]: return "reference work"
    if t in GAMES: return "game"
    if "Reference work, poem" not in n: return None
    if m == "Prose": return "poem, letter or notes"
    if t in ("005628", "000543", "002652", "001837"): return {"005628": "live show", "000543": "painting book", "002652": "character notes", "001837": "pantomime"}[t]
    if m == "TV" or t in ("006678", "002293", "003694", "007188"): return "promo, trailer or sketch"
    return None
seen = {}
for b in A: seen.setdefault(b.get("location"), []).append(b["y"])
def coord(p, band, y):
    if y is not None: return y
    old = [v for v in seen.get(p, []) if band <= v < band + 1]
    return round(statistics.median(old), 3) if old else round(band + 0.1 + int(hashlib.sha1(p.encode()).hexdigest(), 16) % 80 / 100, 3)
rows, led, res = [], [], []
for t, b in S.items():
    r = N.get(t); k = None if r else nosetting(t, b); base = [x for x in b["flags"] if x not in ("place-assumed", "placeholder-location", "location-unknown")]
    if r:
        p, band, rate, why = r[:4]; v = {"location": p, "y": coord(p, band, r[4] if len(r) > 4 else None), "v2.locationBeforeCorrection": b["location"], "v2.locationStatus": "researched", "locationConfidence": rate, "v2.unknownLocationProxy": False, "v2.placeRating": rate, "flags": base}; out = "placed"
    elif k: why = "no setting of its own: " + k; v = {"location": "No setting (%s)" % k, "v2.locationBeforeCorrection": b["location"], "v2.locationStatus": "ruling", "v2.placeRating": "low", "flags": base + ["no-setting"]}; out = "no setting"
    else: why = "no source found gives a place; the stand-in rating is withdrawn"; v = {"v2.placeRating": "none", "flags": base}; out = "still unknown"
    v["v2.locationSource"] = TAG + ": " + why; v["v2.placeRatingReview"] = "25 Dec 2026: %s." % why
    rows += [[b["id"], a, json.dumps(x, ensure_ascii=False), TAG] for a, x in v.items()]
    res.append([b["v2"]["btId"], b["title"], out, v.get("location", ""), v["v2.placeRating"], why]); led.append([b["title"], b["id"], "place", b["location"], v.get("location", b["location"]), TAG, "applied: %s; %s" % (out, why)])
assert set(N) <= set(S), set(N) - set(S)
with open(D + "beat_corrections_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(rows)
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerows(led)
with open("docs/research/stand_in_places_v1.csv", "w", newline="", encoding="utf-8") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["beat id", "title", "outcome", "place", "rating", "why"]); w.writerows(res)
import collections; print(collections.Counter(r[2] for r in res))
