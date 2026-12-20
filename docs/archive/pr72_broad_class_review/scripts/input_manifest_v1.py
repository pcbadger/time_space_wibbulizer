#!/usr/bin/env python3
"""Reproducible manifest of the private inputs and generated outputs of the broad-class pass. No source text is read into the output:
only file names, sizes and SHA-256 hashes (private inputs) and row counts and hashes (generated files).
Usage (repo root): python3 -I scripts/input_manifest_v1.py [PRIVATE_DIR ...]   (default: /mnt/user-data/uploads and the private wiki dump directory)"""
import csv, hashlib, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "docs", "eyespider_combined_list")
dirs = sys.argv[1:] or ["/mnt/user-data/uploads", "/home/claude/private_text_sources/wiki_dumps"]
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""): h.update(c)
    return h.hexdigest()
rows = []
for d in dirs:
    for dp, _, fs in sorted(os.walk(d)):
        for f in sorted(fs): p = os.path.join(dp, f); rows.append(["private input", os.path.relpath(p, d) if len(dirs) > 1 else f, d.rstrip("/").split("/")[-1], os.path.getsize(p), sha(p), ""])
for f in sorted(x for x in os.listdir(D) if (x.startswith("broad_class_") and x.endswith(".csv") and "manifest" not in x) or x in ("adaptation_links_v1.csv", "adaptation_inheritance_proposed_v1.csv")):
    p = os.path.join(D, f)
    if os.path.exists(p): rows.append(["generated output", f, "docs/eyespider_combined_list", os.path.getsize(p), sha(p), sum(1 for _ in csv.reader(open(p, encoding="utf-8"))) - 1])
with open(os.path.join(D, "broad_class_input_manifest_v1.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["kind", "name", "location", "bytes", "sha256", "rows"]); w.writerows(rows)
print(len(rows), "manifest rows;", sum(1 for r in rows if r[0] == "private input"), "private inputs")
