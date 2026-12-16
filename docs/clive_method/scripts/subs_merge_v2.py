#!/usr/bin/env python3
"""Clive Method: subtitle merge v2 (15 Dec 2026), revised after Chas's 16:43 review of v1.
Changes: aliases map to SETS of stable story IDs and ambiguous aliases are rejected (no silent first-row choice); every chunk of a file name that identifies a story must
agree or the file is rejected; episode order comes from the parsed season/episode/part codes, not the file name's text order; duplicate releases of one episode are collapsed
(one file per episode identity, preferring a non-featurette file with more cues); only .srt files; encodings tried explicitly (utf-8-sig, utf-16, cp1252); inline caption
tags handled (kept as text, markup removed, sound-description lines dropped and counted); output file names are stable (hash of the story ID); a PRIVATE manifest records
every file, its match, its parsed codes and any rejection reason, so each match can be audited. Nothing but counts is written to the repo.
Env: GL_REPO, PRIVATE_TEXT.  Writes: private subs_stories/<hash>.txt, private subs_manifest.csv, private subs_index.csv; repo subs_merge_v2_report.csv (counts by match type, no titles of files)."""
import os, re, csv, hashlib, collections, unicodedata
REPO = os.environ.get("GL_REPO", "."); P = os.environ.get("PRIVATE_TEXT", "/home/claude/private_text_sources/")
SRC = P + "subtitles/"; DST = P + "subs_stories/"; os.makedirs(DST, exist_ok=True)
for f in os.listdir(DST): os.remove(DST + f)                       # no stale outputs
def n(s):
    s = (s or "").lower().replace("&", "and").replace("’", "").replace("'", "")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", re.sub(r"^(the|a|an) ", "", s.strip()))
GENERIC = {"doctorwho", "torchwood", "class", "thedoctor", "doctor", "shada"}
rows = [r for r in csv.DictReader(open(REPO + "/docs/clive_method/story_tiers_v2.csv", encoding="utf-8")) if r["media"] == "TV"]
alias = collections.defaultdict(set); titles = {}
for r in rows:
    titles[r["story_id"]] = r["title"]
    for part in r["title"].split("|"):
        for sub in re.split(r" / ", part):
            k = n(re.sub(r"\s*\(.*?\)\s*$", "", sub))
            if len(k) >= 4 and k not in GENERIC: alias[k].add(r["story_id"])
def codes(fn):
    m = re.search(r"(?i)\bS(\d{1,2})E(\d{1,3})\b", fn) or re.search(r"\b(\d{1,2})[xX](\d{1,3})\b", fn) or re.search(r"(?i)Series (\d+) Episode (\d+)", fn)
    season, ep = (int(m.group(1)), int(m.group(2))) if m else (None, None)
    pm = re.search(r"(?i)\b(?:Part|Episode)\s+(One|Two|Three|Four|Five|Six|\d+)\b", fn)
    words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}
    part = (words.get(pm.group(1).lower()) if pm and pm.group(1).lower() in words else (int(pm.group(1)) if pm and pm.group(1).isdigit() else None))
    return season, ep, part
def chunks(fn):
    b = re.sub(r"\.srt$", "", fn, flags=re.I)
    b = re.sub(r"\.(DVD|DVDrip|DVDRip|Unspecified|VHS|HDTV|WEB|BRrip|BluRay|WEBRip|eng|English|en\[cc\]|orig|updated|iNTERNAL|REPACK|720p|1080p)\b.*$", "", b)
    b = re.sub(r"[._]", " ", b) if b.count(" ") < 3 else b
    out = []
    for seg in re.split(r" - | S\d\dE\d\d | \d+x\d+ ", b):
        seg = re.sub(r"\(\d{4}\)|\(?[Pp]art \w+\)?|\bPart (One|Two|Three|Four|Five|Six|\d)\b|\bEpisode (One|Two|Three|Four|Five|Six|\d+)\b|^(?:0\d|1[0-3])\s+(?=[A-Za-z])|\b(Series|Season) \d+\b", "", seg, flags=re.I).strip(" ,")
        seg = re.sub(r",.*$", "", seg) if re.search(r",\s*(Part|Episode)", seg, re.I) else seg
        if seg: out.append(seg.strip())
    return out
def read(path):
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "utf-16", "cp1252"):
        try: return raw.decode(enc), enc
        except Exception: pass
    return raw.decode("utf-8", "replace"), "replace"
def clean(t):
    t = t.replace("\r", ""); t = re.sub(r"^\d+\n\d\d:\d\d:\d\d[,.]\d+ --> .*\n", "", t, flags=re.M); cues = 0
    t = re.sub(r"<[^>]+>|\{[^}]+\}", "", t)
    out = []
    for l in t.split("\n"):
        if not l.strip(): continue
        if re.fullmatch(r"\s*[\[(][^\])]{1,60}[\])]\s*", l): cues += 1; continue            # sound description
        out.append(l)
    return "\n".join(out), cues
# Manual decisions (each recorded in the private manifest as "manual override"). Pattern on the file name -> story IDs.
# Hartnell seasons 2 and 3 name some files by episode subtitle only; three collide with other stories' titles (found by the round 201 hand audit): The Dalek Invasion of Earth ep "The Daleks", The Romans ep "Inferno", The Web Planet ep "Invasion".
REJECT = [r"\(1963\) - 02x05 - The Daleks\.", r"\(1963\) - 02x15 - Inferno\.", r"\(1963\) - 02x20 - Invasion\."]
# Invasion of the Dinosaurs part one was titled just "Invasion" on screen, to hide the dinosaurs (The Dude, 15 Dec 2026).
OVERRIDE = {r"\(1963\) - 11x05 - Invasion\.": ["TV|invasionofthedinosaurs"], r"The Daleks - The Rescue": ["TV|daleks"], r"The Five Doctors\.DVD": ["TV|fivedoctors"]}
man = []; byep = collections.defaultdict(list); skipped = collections.Counter()
for fn in sorted(os.listdir(SRC)):
    if not fn.lower().endswith(".srt"): skipped["not srt"] += 1; continue
    if "featurette" in fn.lower(): man.append([fn, "", "", "", "rejected: featurette"]); skipped["featurette"] += 1; continue
    if any(re.search(pat, fn) for pat in REJECT): man.append([fn, "", "", "", "rejected: episode-subtitle collision (hand audit)"]); skipped["collision"] += 1; continue
    season, ep, part = codes(fn); ch = chunks(fn); hits = [(c, alias[n(c)]) for c in ch if n(c) in alias]
    if not hits: man.append([fn, "", "", f"{season},{ep},{part}", "rejected: no title match"]); skipped["no title match"] += 1; continue
    ids = set.union(*[h[1] for h in hits]); sids = None
    ov = [v for pat, v in OVERRIDE.items() if re.search(pat, fn)]
    if ov: sids = ov[0]; how = "manual override"
    elif len(ids) == 1: sids = list(ids); how = "unique alias"
    else:
        agree = set.intersection(*[h[1] for h in hits])
        comb = [i for i in ids if " / " in titles[i]]
        if len(agree) == 1: sids = list(agree); how = "chunks agree"
        elif len(ids) == 2 and len(comb) == 1 and any(n(titles[comb[0]].split(" / ")[j]) in {n(c) for c, _ in hits} for j in range(len(titles[comb[0]].split(" / ")))): sids = sorted(ids); how = "story row and its combined row"
        else: man.append([fn, "|".join(sorted(ids)), "", f"{season},{ep},{part}", "rejected: ambiguous or conflicting chunks"]); skipped["ambiguous/conflict"] += 1; continue
    body, cues = clean(read(SRC + fn)[0])
    for sid in sids:
        key = (sid, season, ep, part if part is not None else n(" ".join(ch))); byep[key].append((fn, body, cues))
    man.append([fn, "|".join(sids), how, f"{season},{ep},{part}", "accepted"])
stories = collections.defaultdict(list); dup = 0
for key, lst in byep.items():
    lst.sort(key=lambda x: (-len(x[1]), x[0])); stories[key[0]].append((key, lst[0])); dup += len(lst) - 1
idx = []; rep = collections.Counter()
for sid, eps in stories.items():
    eps.sort(key=lambda e: (e[0][1] if e[0][1] is not None else 99, e[0][2] if e[0][2] is not None else 999, e[0][3] if isinstance(e[0][3], int) else 0, e[1][0]))
    fname = hashlib.sha1(sid.encode()).hexdigest()[:12] + ".txt"
    open(DST + fname, "w", encoding="utf-8").write("\n".join(e[1][1] for e in eps)); idx.append([sid, titles[sid], fname, len(eps)])
with open(P + "subs_manifest.csv", "w", newline="", encoding="utf-8") as f: csv.writer(f).writerows([["file", "story_id", "matched_by", "season_episode_part", "result"]] + man)
with open(P + "subs_index.csv", "w", newline="", encoding="utf-8") as f: csv.writer(f).writerows([["story_id", "title", "file", "episodes"]] + idx)
cnt = collections.Counter(m[4] for m in man)
with open(REPO + "/docs/clive_method/subs_merge_v2_report.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["measure", "count"]); [w.writerow([k, v]) for k, v in sorted(cnt.items())]
    w.writerow(["duplicate releases collapsed", dup]); w.writerow(["stories with a subtitle text", len(idx)]); [w.writerow(["matched by: " + h, c]) for h, c in sorted(collections.Counter(m[2] for m in man if m[4] == "accepted").items())]
print(dict(cnt), "dups", dup, "stories", len(idx))
