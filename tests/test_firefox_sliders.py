"""Firefox ignores the WebKit slider pseudo-elements, so every WebKit track/thumb rule needs a ::-moz-range twin (The Dude, 20 Dec 2026:
only the 4th Doctor secondary room rendered its sliders on his PC). Scans only the CSS (style blocks and allthemes.css), rule by rule."""
import re, os, sys, time
R = os.environ.get("GL_REPO", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
t0 = time.time(); bad = 0
def check(n, ok, info=""):
    global bad
    print(("PASS  " if ok else "FAIL  ") + n + (("  (" + str(info) + ")") if info else ""))
    bad += 0 if ok else 1
def css_of(path):
    t = open(os.path.join(R, path), encoding="utf-8").read()
    if path.endswith(".html"): t = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", t, flags=re.S))
    return re.sub(r"/\*.*?\*/", "", t, flags=re.S)
def selectors(css):
    sels = set()
    for rule in css.split("}"):
        head = rule.split("{")[0] if "{" in rule else ""
        for s in head.split(","):
            s = s.strip().split("\n")[-1].strip() if s.strip().startswith("@") else s.strip()
            if s: sels.add(s)
    return sels
allsel = {}
for f in ("allthemes.css", "index.html"):
    allsel[f] = selectors(css_of(f))
    missing = [s for s in allsel[f] if "::-webkit-slider-" in s and s.replace("::-webkit-slider-runnable-track", "::-moz-range-track").replace("::-webkit-slider-thumb", "::-moz-range-thumb") not in allsel[f]]
    check("%s: every WebKit slider track and thumb rule has a Firefox twin (%d WebKit selectors)" % (f, sum("::-webkit-slider-" in s for s in allsel[f])), not missing, missing[:3])
themes = ["1963", "1970", "1975", "1976-wood", "1996-8th", "2010-11th", "2018-13th", "2023-15th"]
check("every themed slider console has Firefox thumb rules", all(('body.theme-%s input[type="range"].horizontal-slider::-moz-range-thumb' % th) in allsel["allthemes.css"] for th in themes))
print("RESULT: %s (%.2fs)" % ("FAIL" if bad else "PASS", time.time() - t0)); sys.exit(1 if bad else 0)
