"""PR 118. Validate the one-beat premise across the full manifest.
Run from the checkout root. Reads only public build fields and script literals.
"""
import ast
import json
from collections import defaultdict
from pathlib import Path


def check(records, candidates):
    families = defaultdict(list)
    by_id = {}
    for key, story, bt in records:
        families[story].append((key, bt))
        by_id[key] = story
    return {by_id[k]: families[by_id[k]] for k in candidates if len(families[by_id[k]]) != 1}


if __name__ == "__main__":
    script = Path("docs/research/wiki_setting_batch2_v1.py")
    candidates = next(ast.literal_eval(n.value) for n in ast.parse(script.read_text()).body
                      if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "B")
    data = Path("data")
    records = [(b["id"], b["storyId"], b.get("v2", {}).get("btId"))
               for name in json.loads((data / "manifest.json").read_text())["datasets"]
               for b in json.loads((data / name).read_text())["beats"]]
    failures = check(records, candidates)
    print(failures)
    raise SystemExit(int(bool(failures)))
