"""Save -> delete -> split -> real build -> ID registry in a disposable checkout (the cases Chas raised on PR 100)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import Desk, ROOT, DOC, SCRIPTS


class StructureBuild(unittest.TestCase):
    def test_save_delete_split_build_register(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for sub in (DOC, SCRIPTS, Path("data"), Path("docs/migration"), Path("scripts")):
                shutil.copytree(ROOT / sub, root / sub, ignore=shutil.ignore_patterns("archive", "__pycache__"))
            for f in (ROOT / SCRIPTS.parents[1]).glob("doctor_*_first_pass_v*.csv"):
                shutil.copy(f, root / SCRIPTS.parents[1])
            (root / "editor").mkdir()
            for f in (ROOT / "editor").glob("*.py"):
                shutil.copy(f, root / "editor")
            with patch.object(Desk, "check_branch", lambda self: None):
                d = Desk(root)
                free = [k for k, b in d.beats.items() if k.startswith("V2-SIXTHD") and not b["gold"] and not b.get("v2.boundary")
                        and not b.get("v2.fixedAnchor") and not b.get("fullTV") and not d.references_to(k)]
                gone, host = free[3], free[5]
                d.save({"edits": {gone: {"note": "saved before delete"}, host: {"flags.flashback": True, "v2.doctorsPresent": ["6", "7"]}}, "reason": "structure build test"})
                d.delete_beat({"id": gone, "reason": "test delete"})
                d.split_beat({"id": host, "title": d.beats[host]["title"] + " (2. test)", "reason": "test split"})
            env = dict(os.environ, GL_REPO=tmp)
            def run(*cmd):
                r = subprocess.run([sys.executable, "-I", *cmd], cwd=root, env=env, capture_output=True, encoding="utf-8")
                self.assertEqual(r.returncode, 0, r.stdout[-600:] + r.stderr[-600:])
                return r.stdout
            self.assertIn("audit problems: 0", run(str(root / SCRIPTS / "build_v2.py")))
            run(str(root / SCRIPTS / "id_maps.py")); run("scripts/story_register_v1.py")
            self.assertIn("audit problems: 0", run(str(root / SCRIPTS / "build_v2.py")))
            beats = {b["id"]: b for p in (root / "data").glob("doctor_*.json") for b in json.loads(p.read_text(encoding="utf-8"))["beats"]}
            self.assertNotIn(gone, beats)
            s = beats["SPL-%s-2" % host]
            self.assertIn("flashback", s["flags"])
            self.assertEqual(s["v2"]["doctorsPresent"], ["6", "7"])
            self.assertEqual((s["yearLabel"], s["dateConfidence"], s["locationConfidence"]), (beats[host]["yearLabel"], beats[host]["dateConfidence"], beats[host]["locationConfidence"]))
            self.assertEqual(s["v2"].get("datePrecision"), beats[host]["v2"].get("datePrecision"))
            self.assertTrue(s.get("storyId") and s["v2"].get("btId"))
            self.assertIn("retired", (root / "docs/migration/beat_ids_v1.csv").read_text(encoding="utf-8").split(gone)[1].split("\n")[0])


if __name__ == "__main__":
    unittest.main()
