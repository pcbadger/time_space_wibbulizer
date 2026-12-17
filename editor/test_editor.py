"""Run with python editor/test_editor.py from the repository root."""
import json
from pathlib import Path
import tempfile
import unittest
from app import Desk, DOC, HEADER, SCRIPTS, rows


class EditorTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / DOC).mkdir(parents=True)
        (self.root / "data/archive_v1").mkdir(parents=True)
        self.data = self.root / "data/doctor_01.json"
        self.data.write_text(json.dumps({"beats": [
            {"id": "A", "year": 2007, "y": 1, "title": "Trial", "v2": {"dateStatus": "sourced"}},
            {"id": "B", "year": 2000, "y": 4}, {"id": "C", "plotScope": "variant"},
            {"id": "D", "v2": {"parked": True}}]}))
        self.csv = self.root / DOC / "beat_corrections_v1.csv"
        self.csv.write_bytes((",".join(HEADER)+"\r\nA,year,2006.32,Earlier estimate").encode())
        self.d = Desk(self.root)

    def test_append_undo(self):
        original = self.csv.read_bytes()
        raw = self.data.read_bytes()
        self.assertEqual(set(self.d.beats), {"A", "B"})
        self.assertEqual(self.d.beats["A"]["differences"]["year"], 2006.32)
        self.d.save({"edits": {"A": {"year": 1963, "mainlineOrder": 2.5, "v2.dateStatus": "owner"},
                               "B": {"note": 'A, "B"\n— C'}}, "reason": "A trial, with commas"})
        self.assertEqual(Desk(self.root).beats["A"]["year"], 1963)
        self.assertEqual(Desk(self.root).beats["B"]["note"], 'A, "B"\n— C')
        self.assertTrue(self.csv.read_bytes().startswith(original))
        self.d.save({"undo": True})
        self.assertEqual(self.d.beats["A"]["year"], 2007)
        self.assertEqual(len(list(rows(self.csv))), 9)
        self.assertEqual(raw, self.data.read_bytes())

    def test_invalid_batch_is_not_partially_written(self):
        original = self.csv.read_bytes()
        with self.assertRaises(ValueError):
            self.d.save({"edits": {"A": {"year": 1973}, "B": {"id": "bad"}}})
        self.assertEqual(original, self.csv.read_bytes())

    def test_timeline(self):
        from timeline import classify
        self.assertEqual(classify(dict(category="short", v2={"media":"PROSE"})), "Short story")
        self.assertEqual(classify(dict(category="mini", v2={"media":"TV"})), "Mini")
        doc = json.loads(self.data.read_text())
        for key, n in [("53", 1), ("54", 11)]:
            doc["beats"].append(dict(id=key, category="tv", v2={"media":"TV", "masterOrder":n}))
        self.data.write_text(json.dumps(doc))
        desk = Desk(self.root)
        self.assertEqual(desk.beats["53"]["v2.orderRating"], "high")
        with self.assertRaises(ValueError):
            desk.save({"edits":{"53":{"v2.orderRating":"low"}}})
        desk.save({"edits":{"A":{"v2.yearFrom":-20, "v2.yearTo":10,
                                 "v2.afterBeat":"53","v2.beforeBeat":"54",
                                 "v2.orderRating":"medium","v2.placeRating":"low"}}})
        out = json.loads(Desk(self.root).export(self.data.name))["beats"][0]
        self.assertEqual((out["year"], out["mainlineOrder"]), (-5, 6))
        self.assertEqual(out["v2"]["placeRating"], "low")
        self.assertEqual(json.loads(self.data.read_text()), doc)
        with self.assertRaises(ValueError):
            desk.save({"edits":{"A":{"v2.beforeBeat":"A"}}})
        desk.save({"undo":True})
        self.assertEqual(json.loads(desk.export(self.data.name))["beats"][0]["year"], 2007)

    def test_isolated_preview(self):
        folder = self.root / SCRIPTS
        folder.mkdir(parents=True)
        (folder / "build_v2.py").write_text("""
import json, os
from pathlib import Path
root = Path(os.environ['GL_REPO'])
assert Path.cwd() == root
(root/'data/doctor_01.json').write_text(json.dumps({'beats':[{'id':'A','year':2007}]}))
print('audit problems: 0')
""")
        before = self.data.read_bytes()
        self.d.save({"edits": {"A": {"year": 2006.32}}})
        result = self.d.preview()
        import io, zipfile
        with zipfile.ZipFile(io.BytesIO(self.d.archive)) as z:
            self.assertEqual(json.loads(z.read(self.data.name))["beats"][0]["year"], 2007)
        self.assertEqual(result["conflicts"], [["A", "year", 2006.32, 2007]])
        self.assertEqual(before, self.data.read_bytes())


if __name__ == "__main__":
    unittest.main()
