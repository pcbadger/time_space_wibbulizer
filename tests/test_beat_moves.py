#!/usr/bin/env python3
"""Owner-directed placements (docs/eyespider_combined_list/beat_moves_v1.csv): each listed beat sits immediately before or after its host beat in the same Doctor file.
The Tourist sits immediately before Press Play (The Dude, 21 Dec 2026 21:19)."""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def check(name, ok, info=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  (%s)" % info if info else "")); ok or fails.append(name)
files = {f: [b["id"] for b in json.load(open(f, encoding="utf-8"))["beats"]] for f in glob.glob(os.path.join(ROOT, "data", "doctor_*.json"))}
where = {i: (f, n) for f, ids in files.items() for n, i in enumerate([x for x in ids if not x.startswith("SPL-")])}   # a story's split scenes follow their first beat, so they may sit between a moved beat and its host
rows = list(csv.DictReader(open(os.path.join(ROOT, "docs", "eyespider_combined_list", "beat_moves_v1.csv"), encoding="utf-8-sig")))
check("there is at least one move", len(rows) >= 1)
for r in rows:
    b, h = r["beat id"], r["host beat id"]
    ok = b in where and h in where and where[b][0] == where[h][0] and where[b][1] == where[h][1] + (1 if r["side"] == "after" else -1)
    check("%s sits %s %s" % (b, r["side"], h), ok)
check("The Tourist is a Thirteenth Doctor beat, immediately before Press Play", where["V2-FUGITI-0016"][1] + 1 == where["NOV-13-LD02a"][1])
# Hardening (reviewer, PR 128): the CSV may not move a beat beside itself or list a beat twice, and the build refuses a row that matches no beat.
check("no row names a beat as its own host", all(r["beat id"] != r["host beat id"] for r in rows))
check("no beat is listed twice", len({r["beat id"] for r in rows}) == len(rows))
check("every row's beat exists in exactly one Doctor file", all(sum(r["beat id"] in ids for ids in files.values()) == 1 for r in rows))
import shutil, subprocess, tempfile
def build_with(extra):
    """Run the build on a temporary copy of the repo whose beat_moves_v1.csv has extra rows; return (exit code, output tail)."""
    tmp = tempfile.mkdtemp()
    try:
        shutil.rmtree(tmp); shutil.copytree(ROOT, tmp, ignore=shutil.ignore_patterns(".git", "node_modules", "*.pkl", "__pycache__"))
        with open(os.path.join(tmp, "docs", "eyespider_combined_list", "beat_moves_v1.csv"), "a", encoding="utf-8") as fh: fh.write(extra)
        env = dict(os.environ, GL_REPO=tmp)
        r = subprocess.run([sys.executable, "-I", os.path.join(tmp, "exchanges", "all_doctors_first_pass", "eyespider", "scripts", "build_v2.py")], capture_output=True, text=True, env=env, cwd=tmp, timeout=240)
        return r.returncode, (r.stderr or "")[-300:]
    finally: shutil.rmtree(tmp, ignore_errors=True)
if True:   # three extra builds on a temporary copy (each with a 240 s timeout so CI cannot hang)
    rc, err = build_with("V2-FUGITI-0016,V2-FUGITI-0016,before,self host\n"); check("the build rejects a beat hosted by itself", rc != 0 and "own host" in err, err[-80:])
    rc, err = build_with("V2-FUGITI-0016,NOV-13-LD02a,after,duplicate row\n"); check("the build rejects a beat listed in two rows", rc != 0 and "more than one row" in err, err[-80:])
    rc, err = build_with("NO-SUCH-BEAT,NOV-13-LD02a,before,unknown beat\n"); check("the build rejects a row whose beat matches nothing", rc != 0 and "exactly once" in err, err[-80:])
print("RESULT: " + ("FAIL" if fails else "PASS")); sys.exit(1 if fails else 0)
