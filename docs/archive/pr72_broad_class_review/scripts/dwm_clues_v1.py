#!/usr/bin/env python3
"""DWM clue scan (read-only). Searches local OCR text of Doctor Who Magazine issues for weak stories' titles and records which issues
mention them and which setting/era keywords sit near the mention. Reviews often summarise a story's premise, so these are clues, low
confidence. The magazine text is never copied or quoted: only issue numbers, counts and matched keywords are written.
Needs the private store (default /home/claude/private_text_sources/dwm). Run from the repo root:
  python3 -I scripts/dwm_clues_v1.py [DWM_DIR]
Reads docs/eyespider_combined_list/broad_class_stories_v1.csv; writes dwm_clues_v1.csv."""
import csv, glob, os, re, sys, collections
sys.path.insert(0, os.path.join(os.getcwd(), "scripts"))
import story_class_v1 as sc
OUT = os.path.join(os.getcwd(), "docs/eyespider_combined_list")
D = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/private_text_sources/dwm"
ERA = {"past": r"victorian|edwardian|regency|georgian|tudor|elizabethan|medieval|roman|viking|stone age|ancient|world war|cold war|1920s|1930s|1940s|1950s|wartime|blitz|civil war|renaissance",
       "present": r"present[- ]day|modern[- ]day|contemporary|1960s|1970s|1980s|1990s|2000s|2010s|today",
       "future": r"far future|distant future|future earth|22nd century|23rd century|24th century|25th century|30th century|colony ship|space colony|star ?ship|space station|galactic"}
SET = {"earth": r"london|england|britain|wales|scotland|new york|paris|earth|village|town|school|hospital|manor|castle|city",
       "space": r"planet|alien world|spaceship|starship|space station|colony|asteroid|galaxy|moon base|orbit",
       "outside": r"inside the tardis|within the tardis|dream ?world|dreamscape|outside time|nowhere|the matrix|limbo"}
MEDIA = re.compile(r"audio|cd|big finish|novel|book|comic|strip|short stor|episode|story|adventure|release|play|webcast", re.I)

def main():
    st = list(csv.DictReader(open(os.path.join(OUT, "broad_class_stories_v1.csv"))))
    full = lambda r: r["setting"] == "outside" or (r["setting"] == "earth" and r["era"] in ("past", "present", "future")) or (r["setting"] == "space" and r["species"] == "human") or (r["setting"] == "space" and r["species"] == "alien" and r["era"] in ("past", "present", "future"))
    todo = [r for r in st if not full(r) and r["confidence"] != "ruling" and len(r["title"]) >= 9 and " " in r["title"].strip() and not re.search("untitled", r["title"], re.I)]
    issues = {}
    for f in glob.glob(os.path.join(D, "DWM_*.txt")):
        n = int(re.search(r"DWM_(\d+)", f).group(1)); issues[n] = open(f, errors="ignore").read()
    rows = []
    for r in todo:
        t = r["title"].lower().strip(); t = re.sub(r"^doctor who and the ", "", t)
        iss, era_c, set_c, kw = [], collections.Counter(), collections.Counter(), collections.Counter()
        t0 = re.sub(r"^doctor who and the ", "", r["title"].strip(), flags=re.I)
        forms = {t0, t0.upper(), t0.title()}
        for n, txt in issues.items():
            hit = False
            for form in forms:
                i = txt.find(form)
                while i != -1:
                    pre = txt[i - 1] if i else "\n"; post = txt[i + len(form)] if i + len(form) < len(txt) else "\n"
                    # a heading-like or quoted mention only: bounded by a line break, a quote mark or a bracket, not running text
                    if pre in "\n\"\u201c\u2018'(*_" and post in "\n\"\u201d\u2019')*_:":
                        w = txt[max(0, i - 300): i + len(form) + 1200].lower()
                        if MEDIA.search(w):
                            hit = True
                            for k, rx in ERA.items():
                                for m in re.finditer(rx, w): era_c[k] += 1; kw[m.group(0)] += 1
                            for k, rx in SET.items():
                                for m in re.finditer(rx, w): set_c[k] += 1; kw[m.group(0)] += 1
                    i = txt.find(form, i + len(form) + 1500)
            if hit: iss.append(n)
        if iss:
            rows.append([r["title"], r["media"], r["setting"], r["species"], r["era"], "; ".join(map(str, sorted(iss))), len(iss),
                         max(set_c, key=set_c.get) if set_c else "", dict(set_c) if set_c else "", max(era_c, key=era_c.get) if era_c else "", dict(era_c) if era_c else "",
                         "; ".join(k for k, _ in kw.most_common(8))])
    with open(os.path.join(OUT, "dwm_clues_v1.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["title", "media", "current setting", "species", "era", "DWM issues", "issue count", "keyword setting", "setting counts", "keyword era", "era counts", "keywords"]); w.writerows(rows)
    print(len(todo), "stories searched;", len(rows), "mentioned in the DWM text")

if __name__ == "__main__":
    main()
