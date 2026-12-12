#!/usr/bin/env python3
"""Add dateConfidence and locationConfidence to data/doctor_02.json (rules: tools/confidence_rating.py).

    python3 tools/rate_doctor_02.py            # rewrites data/doctor_02.json (idempotent)
    python3 tools/rate_doctor_02.py --check    # exits 1 if the ratings are missing or out of date
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import confidence_rating
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "doctor_02.json")
raw = open(P, encoding="utf-8", newline="").read()
d = json.loads(raw)
confidence_rating.apply(d["beats"])
out = json.dumps(d, indent=2, ensure_ascii=False) + "\n"
if "--check" in sys.argv:
    if out != raw: print("data/doctor_02.json ratings out of date (run tools/rate_doctor_02.py)"); sys.exit(1)
    print("data/doctor_02.json ratings up to date")
else:
    open(P, "w", encoding="utf-8", newline="").write(out); print("wrote", P, len(d["beats"]), "beats")
