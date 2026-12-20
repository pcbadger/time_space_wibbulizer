"""Firefox ignores the WebKit slider pseudo-elements, so every WebKit track/thumb rule needs a ::-moz-range twin (The Dude, 20 Dec 2026:
only the 4th Doctor secondary room rendered its sliders on his PC)."""
import re, os, sys
R = os.environ.get("GL_REPO", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bad = 0
def check(n, ok, info=""):
    global bad
    print(("PASS  " if ok else "FAIL  ") + n + (("  (" + str(info) + ")") if info else ""))
    bad += 0 if ok else 1
for f in ("allthemes.css", "index.html"):
    t = open(os.path.join(R, f), encoding="utf-8").read()
    t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
    missing = []
    for m in re.finditer(r"([^{}]*?::-webkit-slider-(?:thumb|runnable-track)[^{}]*?)\{", t):
        for sel in m.group(1).split(","):
            sel = sel.strip()
            if not sel or sel.startswith("@"): continue
            twin = sel.replace("::-webkit-slider-runnable-track", "::-moz-range-track").replace("::-webkit-slider-thumb", "::-moz-range-thumb")
            if twin not in t: missing.append(sel)
    check("%s: every WebKit slider track and thumb rule has a Firefox twin" % f, not missing, missing[:3])
t = open(os.path.join(R, "allthemes.css"), encoding="utf-8").read()
themes = ["1963", "1970", "1975", "1976-wood", "1996-8th", "2010-11th", "2018-13th", "2023-15th"]
check("every themed slider console has Firefox thumb rules", all(("body.theme-%s input[type=\"range\"].horizontal-slider::-moz-range-thumb" % th) in t for th in themes))
print("RESULT: " + ("FAIL" if bad else "PASS")); sys.exit(1 if bad else 0)
