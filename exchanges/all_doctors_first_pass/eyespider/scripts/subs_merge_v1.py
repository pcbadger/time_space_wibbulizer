#!/usr/bin/env python3
"""Clive Method: merge subtitle files into per-story private texts (15 Dec 2026). Reads srt files from the private store, strips timing and markup, drops
featurette (behind-the-scenes) files and sound-description lines, matches each file to one of our TV story titles by normalised title chunks, joins the parts of a
story in episode order, and writes ONE text per story to private_text_sources/subs_stories/. Only the private store is written; nothing is committed.
Writes a counts-only report to docs/clive_method/subs_merge_v1_report.csv (story title, files, matched by). Env: GL_REPO, PRIVATE_TEXT."""
import os, re, csv, collections, unicodedata
REPO = os.environ.get("GL_REPO", "."); P = os.environ.get("PRIVATE_TEXT", "/home/claude/private_text_sources/")
SRC = P + "subtitles/"; DST = P + "subs_stories/"; os.makedirs(DST, exist_ok=True)
def n(s):
    s = (s or "").lower().replace("&", "and").replace("’", "").replace("'", "")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", re.sub(r"^(the|a|an) ", "", s.strip()))
rows = [r for r in csv.DictReader(open(REPO + "/docs/clive_method/story_tiers_v2.csv", encoding="utf-8")) if r["media"] == "TV"]
GENERIC = {"doctorwho", "torchwood", "class", "thedoctor", "doctor", "shada"}   # series names are not story titles
ttl = {}
for r in rows:
    for part in r["title"].split("|"):
        for sub in re.split(r" / ", part):
            k = n(re.sub(r"\s*\(.*?\)\s*$", "", sub))
            if len(k) >= 4 and k not in GENERIC: ttl.setdefault(k, r["title"])
def chunks(fn):
    b = re.sub(r"\.(srt)$", "", fn, flags=re.I)
    b = re.sub(r"\.(DVD|DVDrip|DVDRip|Unspecified|VHS|HDTV|WEB|BRrip|BluRay|WEBRip|eng|English|en\[cc\]|orig|updated|iNTERNAL|REPACK|720p|1080p)\b.*$", "", b)
    b = re.sub(r"[._]", " ", b) if b.count(" ") < 3 else b
    out = []
    for seg in re.split(r" - |\s+-\s+| S\d\dE\d\d | \d+x\d+ ", b):
        seg = re.sub(r"\(\d{4}\)|\bPart (One|Two|Three|Four|Five|Six|\d)\b|\bEpisode (One|Two|Three|Four|Five|Six|\d+)\b|^(?:0\d|1[0-3])\s+(?=[A-Za-z])|,\s*$|\b(Series|Season) \d+\b|\bEpisode \d+\b", "", seg, flags=re.I).strip(" ,")
        seg = re.sub(r",.*$", "", seg) if re.search(r",\s*(Part|Episode)", seg, re.I) else seg
        if seg: out.append(seg)
    return out
def text(path):
    t = open(path, encoding="utf-8", errors="replace").read().lstrip("\ufeff")
    t = re.sub(r"\r", "", t); t = re.sub(r"^\d+\n\d\d:\d\d:\d\d[,.]\d+ --> .*\n", "", t, flags=re.M)
    t = re.sub(r"<[^>]+>|\{[^}]+\}", "", t); t = re.sub(r"^\s*[\[(][^\])]{1,60}[\])]\s*$", "", t, flags=re.M)   # sound-description lines
    return "\n".join(l for l in t.split("\n") if l.strip())
groups = collections.defaultdict(list); skipped = collections.Counter(); order = {}
for fn in sorted(os.listdir(SRC)):
    if "featurette" in fn.lower(): skipped["featurette"] += 1; continue
    ch = chunks(fn); hit = None
    for c in reversed(ch):                         # the last chunk usually carries the serial or episode title
        k = n(c)
        if k in ttl: hit = ttl[k]; break
    if not hit:
        for c in ch:
            if n(c) in ttl: hit = ttl[n(c)]; break
    if hit: groups[hit].append(fn)
    else: skipped["no title match"] += 1
rep = []
for title, fl in groups.items():
    body = "\n".join(text(SRC + f) for f in sorted(fl))
    safe = re.sub(r"[^A-Za-z0-9 ._-]", "", title.split("|")[-1]).strip() or "story"
    open(DST + safe + ".txt", "w", encoding="utf-8").write(body); rep.append([title, len(fl), len(body)])
with open(REPO + "/docs/clive_method/subs_merge_v1_report.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["story_title", "subtitle_files", "characters"]); w.writerows(rep)
print(len(groups), "stories written;", dict(skipped), "files skipped")
