#!/usr/bin/env python3
"""Match private texts (scripts, epub conversions) to master-list stories. Writes docs/eyespider_combined_list/text_matches_v1.csv (facts only, no quoted text).
Run: GL_REPO=<repo> python3 text_match.py"""
import csv, os, re, sys, glob, collections
REPO = os.environ.get("GL_REPO", "."); PRIV = "/home/claude/private_text_sources/"
def n(t): return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", re.sub(r"^(the|a|an) ", "", t.lower().replace("&", "and").replace("’", "'").replace("'", "")))).strip()
rows = list(csv.DictReader(open(REPO + "/docs/eyespider_combined_list/master_story_list_v0.1.0.csv", encoding="utf-8-sig")))
stories = {}
for r in rows:
    if r["media"].startswith("footnote"): continue
    stories.setdefault((r["title"], r["media"]), r["doctor"])
tv = {n(re.sub(r"\s*\(.*?\)$", "", t)): (t, d) for (t, m), d in stories.items() if m == "TV"}
# S10-S13 files carry no title in the file name; series/episode map (from the broadcast list)
EP = {("10",1):"The Pilot",("10",2):"Smile",("10",3):"Thin Ice",("10",4):"Knock Knock",("10",5):"Oxygen",("10",6):"Extremis",("10",7):"The Pyramid at the End of the World",("10",8):"The Lie of the Land",("10",9):"Empress of Mars",("10",10):"The Eaters of Light",("10",11):"World Enough and Time",("10",12):"The Doctor Falls",
 ("11",1):"The Woman Who Fell to Earth",("11",2):"The Ghost Monument",("11",3):"Rosa",("11",4):"Arachnids in the UK",("11",5):"The Tsuranga Conundrum",("11",6):"Demons of the Punjab",("11",7):"Kerblam!",("11",8):"The Witchfinders",("11",9):"It Takes You Away",("11",10):"The Battle of Ranskoor Av Kolos",
 ("12",1):"Spyfall",("12",2):"Spyfall",("12",3):"Orphan 55",("12",4):"Nikola Tesla's Night of Terror",("12",5):"Fugitive of the Judoon",("12",6):"Praxeus",("12",7):"Can You Hear Me?",("12",8):"The Haunting of Villa Diodati",("12",9):"Ascension of the Cybermen",("12",10):"The Timeless Children",
 ("13",1):"The Halloween Apocalypse",("13",2):"War of the Sontarans",("13",3):"Once, Upon Time",("13",4):"Village of the Angels",("13",5):"Survivors of the Flux",("13",6):"The Vanquishers"}
out = []
GENERIC = {"doctor who", "invasion", "", "doctor", "episode", "script", "children in need", "the doctor", "doctors", "time"}
halves = {}
for kk, v in tv.items():
    for part in re.split(r"\s*/\s*", v[0]): halves.setdefault(n(re.sub(r"\s*\(.*?\)$", "", part)), v)
OVERRIDE = {"christmas-invasion": "The Christmas Invasion", "doomsday": "Army of Ghosts / Doomsday", "episode-7-42": "42", "music-of-the-spheres": "Music of the Spheres",
 "hider-in-the-house": "Hide", "inversion-of-the-zygons": "The Zygon Invasion / The Zygon Inversion", "invasion-of-the-zygons": "The Zygon Invasion / The Zygon Inversion", "rebel-flesh": "The Rebel Flesh / The Almost People",
 "under-the-lake": "Under the Lake / Before the Flood", "before-the-flood": "Under the Lake / Before the Flood", "11-ny-": "Resolution", "legend-of-the-sea-devils": "Legend of the Sea Devils",
 "revolution-of-the-daleks": "Revolution of the Daleks", "the-doctor-falls": "World Enough and Time / The Doctor Falls", "writers-tale": "(non-fiction) The Writer's Tale"}
def find_tv(title_guess):
    k = n(title_guess)
    if k in GENERIC: return None
    if k in tv: return tv[k]
    if k in halves: return halves[k]
    for kk, v in halves.items():
        if len(kk) > 8 and kk == k: return v
    return None
for f in sorted(glob.glob(PRIV + "scripts/*.txt")):
    if os.path.basename(f).startswith("bbcmsa"): continue   # BBC modern slavery statement, not a story
    b = os.path.basename(f)[:-4]; head = " ".join(l.strip() for l in open(f, errors="ignore").read().split("\n")[:80] if l.strip())
    res = None; method = ""
    for key, tt in OVERRIDE.items():
        if key in b.lower().replace("’", "").replace("'", "") or key in b.lower():
            res = find_tv(tt) or next(((t0, d0) for (t0, m0), d0 in stories.items() if t0 == tt), None) or ((tt, "") if tt.startswith("(non-fiction)") else None); method = "reviewed override" if res else ""; break
    m = re.match(r"doctor-who-s(\d+)-ep(\d+)", b) if not res else None
    if m and (m.group(1), int(m.group(2))) in EP:
        res = find_tv(EP[(m.group(1), int(m.group(2)))]); method = "series/episode map"
    if not res:
        nb = " " + n(b.replace("-", " ").replace("_", " ")) + " "
        cands = [(len(kk), v) for kk, v in halves.items() if len(kk) > 3 and kk not in GENERIC and (" " + kk + " ") in nb]
        if cands: res = max(cands, key=lambda x: x[0])[1]; method = "file name title"
    if not res:
        nh = " " + n(head[:600]) + " "
        cands = [(len(kk), v) for kk, v in halves.items() if len(kk) > 5 and kk not in GENERIC and (" " + kk + " ") in nh]
        if cands: res = max(cands, key=lambda x: x[0])[1]; method = "title page text"
    out.append(["script", os.path.basename(f), res[0] if res else "", res[1] if res else "", ("Video" if res and res[0]=="Music of the Spheres" else "TV") if res else "", method if res else "no match"])
# epubs: match by title in file name
prose = {n(re.sub(r"\s*\(.*?\)$", "", t)): (t, d, m) for (t, m), d in stories.items() if m in ("Novel", "Prose", "Short story", "Audio")}
ANTH = {"short_trips", "decalogs", "benny_audio_prose"}
shorts = {}
for (t, m), d in stories.items():
    if m in ("Short story", "Prose", "Audio"):
        k = n(re.sub(r"\s*\(.*?\)$", "", t))
        if len(k) >= 6 and k not in GENERIC: shorts.setdefault(k, []).append((t, d, m))
for series in ["telos", "nsa", "benny_audio_prose", "benny_nas", "decalogs", "short_trips"]:
    for f in sorted(glob.glob(PRIV + series + "/*.txt")):
        b = os.path.basename(f)[:-4]
        if series in ANTH:
            lines = {n(l) for l in open(f, errors="ignore").read().split("\n") if 3 <= len(l.strip()) <= 80}
            found = [(k, v) for k, v in shorts.items() if k in lines]
            for k, vs in found:
                for (t, d, m) in vs: out.append([series, os.path.basename(f), t, d, m, "story title as a line inside the anthology"])
            out.append([series, os.path.basename(f), "", "", "", "anthology volume (%d stories found inside)" % len(found)])
            continue
        core = re.sub(r"^\d+\s*-\s*", "", b); core = re.sub(r"\s+-\s+[A-Z][\w.’' ,]+( & [A-Z][\w.’' ]+)*$", "", core)
        k = n(core); hit = prose.get(k)
        if not hit and len(k) > 6:
            for kk, v in prose.items():
                if len(kk) > 6 and (kk == k or kk in k or k in kk): hit = v; break
        out.append([series, os.path.basename(f), hit[0] if hit else "", hit[1] if hit else "", hit[2] if hit else "", "file name title" if hit else "no match (not on master list)"])
w = csv.writer(open(REPO + "/docs/eyespider_combined_list/text_matches_v1.csv", "w", newline="", encoding="utf-8"))
w.writerow(["source_set", "text_file", "master_title", "doctor", "media", "method"]); w.writerows(out)
print(collections.Counter((r[0], r[5].split(" (")[0]) for r in out))
