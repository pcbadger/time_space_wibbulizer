"""Exercise the real builder and a local deploy in a disposable checkout."""
import csv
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


class RoundTrip(unittest.TestCase):
    def test_save_deploy_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for sub in (DOC, SCRIPTS, Path("data"), Path("docs/migration")):
                shutil.copytree(ROOT/sub, root/sub, ignore=shutil.ignore_patterns("archive", "__pycache__"))
            for f in (ROOT/SCRIPTS.parents[1]).glob("doctor_*_first_pass_v*.csv"):
                shutil.copy(f, root/SCRIPTS.parents[1])
            (root/"editor").mkdir()
            for f in (ROOT/"editor").glob("*.py"):
                shutil.copy(f, root/"editor")
            desk = Desk(root)
            result = desk.preview()
            self.assertTrue(result["ok"], str(result)[:500])
            if result.get("migration"):
                print("Initial migration", len(result["changed"]), flush=True)
                desk.deploy({"preview": result["preview"], "confirm": "yes"})
                desk = Desk(root)
                result = desk.preview()
            self.assertEqual(result["changed"], [])
            self.assertIsNone(result["preview"])
            key = "V2-FIRSTD-0004"
            desk.save({"edits": {key: {"year": 1980, "v2.yearTo": 1990,
                                      "v2.afterBeat": "3", "v2.beforeBeat": "5",
                                      "v2.castRating": "medium",
                                      "v2.dateRating": "none", "v2.placeRating": "unknown"}}, "reason": "round trip test"})
            result = desk.preview()
            self.assertTrue(result["ok"], str(result)[:500])
            self.assertEqual(result["changed"], ["doctor_01.json"])
            desk.deploy({"preview": result["preview"], "confirm": "yes"})
            def files():
                return {p.name:p.read_bytes() for p in (root/"data").glob("doctor_??.json")}
            deployed = files()
            beat = next(b for b in json.loads(deployed["doctor_01.json"])["beats"] if b["id"] == key)
            self.assertEqual(beat["year"], 1985)
            self.assertEqual(beat["mainlineOrder"], desk.beats[key]["slot"])
            self.assertEqual(beat["v2"]["castRating"], "medium")
            self.assertEqual((beat["v2"]["dateRating"], beat["v2"]["placeRating"]), ("none", "unknown"))
            self.assertNotIn("dateRatingBasis", beat["v2"]); self.assertNotIn("placeRatingBasis", beat["v2"])
            subprocess.run([sys.executable, "-I", str(root/SCRIPTS/"build_v2.py")], cwd=root,
                           env=dict(os.environ, GL_REPO=tmp), check=True, stdout=subprocess.DEVNULL)
            rebuilt = files()
            self.assertEqual(deployed.keys(), rebuilt.keys())
            for name in deployed:
                self.assertEqual(json.loads(deployed[name]) == json.loads(rebuilt[name]), True, name)
            self.assertTrue(deployed["doctor_01.json"] == rebuilt["doctor_01.json"])
            result = Desk(root).preview()
            self.assertTrue(result["ok"], str(result)[:500])
            self.assertEqual(result["changed"], [])
            self.assertIsNone(result["preview"])
            (root/".git").mkdir()
            with patch("subprocess.check_output", side_effect=FileNotFoundError):
                with self.assertRaisesRegex(ValueError, "Git"):
                    desk.check_branch()
            with desk.csv.open("a", newline="", encoding="utf8") as out:
                csv.writer(out).writerow([key, "v2.yearTo", "1900", "[Desk test] invalid"])
            with self.assertRaisesRegex(ValueError, r"\d+: V2-FIRSTD-0004 v2.yearTo"):
                Desk(root)


if __name__ == "__main__":
    unittest.main()
