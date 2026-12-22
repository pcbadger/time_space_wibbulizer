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

    def test_raw_json_is_read_only(self):
        # Raw JSON can be inspected, never written: no raw write method exists and viewing changes nothing.
        before = self.csv.read_bytes()
        raw, name = self.d.raw_beat("A")
        self.assertEqual((raw["id"], name), ("A", "doctor_01.json"))
        self.assertFalse(hasattr(self.d, "raw_save"))
        with self.assertRaises(ValueError):
            self.d.raw_beat("nope")
        self.assertEqual(before, self.csv.read_bytes())
        import app
        self.assertNotIn("rawsave", Path(app.__file__).read_text())

    def test_branch_table_is_read_only_and_counts_live(self):
        (self.root / "docs/migration").mkdir(parents=True)
        (self.root / "docs/migration/divergent_branches_v1.csv").write_text("branch id,display name (x),beats today,splits from (beat ID),end state (y),rejoin reference,description,evidence / note\nb1,One,9,,ends,,d,n\n", encoding="utf-8")
        doc = json.loads(self.data.read_text()); doc["beats"][0]["branchId"] = "b1"; doc["beats"][1]["branchId"] = "zz"; self.data.write_text(json.dumps(doc))
        before = self.csv.read_bytes(); d = Desk(self.root)
        self.assertEqual(d.state()["branches"], [["b1", "One", 1, "", "ends", "", "d", "n"], ["zz", "(not in the table yet)", 1, "", "", "", "", ""]])
        self.assertEqual(before, self.csv.read_bytes())

    def classes_root(self, branches=("b1", "b2")):
        (self.root / "docs/migration").mkdir(parents=True, exist_ok=True)
        (self.root / "docs/migration/divergent_branches_v1.csv").write_text("branch id,display name,beats today,splits from,end state,rejoin,description,note\n" + "".join("%s,N,0,,ends,,,\n" % x for x in branches), encoding="utf-8")
        doc = json.loads(self.data.read_text()); doc["beats"][0]["storyId"] = "DW-S1"; doc["beats"][1]["storyId"] = "DW-S1"; self.data.write_text(json.dumps(doc))
        return Desk(self.root)

    def refused(self, d, edits):
        size = self.csv.stat().st_size
        with self.assertRaises(ValueError) as caught:
            d.save({"edits": edits})
        self.assertEqual(size, self.csv.stat().st_size, "CSV must not be written on rejection")
        return str(caught.exception)

    def test_branch_and_class_fields(self):
        d = self.classes_root()
        d.save({"edits": {"A": {"branchId": "b1", "v2.cls_spinoff": "false", "v2.cls_companionOnly": "unknown"}}})
        got = {(r["field"]): json.loads(r["new value (JSON)"]) for r in rows(self.csv) if r["beat id"] == "A"}
        self.assertEqual((got["branchId"], got["v2.cls_spinoff"], got["v2.cls_companionOnly"]), ("b1", "false", "unknown"))
        d.save({"undo": True})
        self.assertIsNone(d.beats["A"]["branchId"])
        for bad in ({"branchId": "nope"}, {"v2.cls_spinoff": "maybe"}, {"v2.cls_divergentTimeline": "false", "branchId": "b1"}):
            self.refused(d, {"A": bad})
        self.assertIn("approves", self.refused(d, {"A": {"v2.cls_apocryphal": "true"}}))

    def test_unregistered_branch_is_diagnostic_only(self):
        doc = json.loads(self.data.read_text()); doc["beats"][1]["branchId"] = "zz"; self.data.write_text(json.dumps(doc))
        d = self.classes_root()
        self.assertIn(["zz", "(not in the table yet)", 1, "", "", "", "", ""], d.state()["branches"])
        self.assertIn("Unknown branch", self.refused(d, {"A": {"branchId": "zz"}}))

    def test_false_then_branch_is_refused_in_any_order(self):
        d = self.classes_root()
        d.save({"edits": {"A": {"v2.cls_divergentTimeline": "false"}}})
        self.assertIn("build would reject", self.refused(d, {"A": {"branchId": "b1"}}))            # branch-only edit after a saved false
        self.assertIn("build would reject", self.refused(d, {"B": {"branchId": "b1"}}))            # same-story peer
        d.save({"edits": {"A": {"v2.cls_divergentTimeline": None, "branchId": "b1"}}})            # clearing the false and branching in one batch is fine
        self.assertEqual(d.beats["A"]["branchId"], "b1")
        d.save({"undo": True})                                                                      # undo goes through the same check and works
        self.assertEqual(d.beats["A"]["v2.cls_divergentTimeline"], "false")

    def test_story_peers_outside_the_desk_and_override_table_count(self):
        d = self.classes_root()
        (self.root / "data/spinoffs.json").write_text(json.dumps({"beats": [{"id": "G", "storyId": "DW-S1", "branchId": "b2", "v2": {}}]}))
        d = Desk(self.root)
        self.assertIn("build would reject", self.refused(d, {"A": {"v2.cls_divergentTimeline": "false"}}))   # peer on a branch in another dataset
        (self.root / "data/spinoffs.json").unlink()
        (self.root / "docs/migration/story_classifications_v1.csv").write_text("story_id,classification,value,source/evidence,decided_by,decision_date\r\nDW-S1,divergent-timeline,false,ruling,The Dude,2026-12-19\r\n", encoding="utf-8")
        d = Desk(self.root)
        self.assertIn("build would reject", self.refused(d, {"A": {"branchId": "b1"}}))            # story override false vs a new branch

    def structure_root(self):
        (self.root / DOC / "split_beats_v1.json").write_text("[]", encoding="utf-8")
        (self.root / DOC / "dropped_new_beats_v1.csv").write_bytes(b"\xef\xbb\xbfbeat id,title,reason\n")
        return Desk(self.root)

    def test_delete_uses_the_drop_file_and_undoes_exactly(self):
        d = self.structure_root(); drop = self.root / DOC / "dropped_new_beats_v1.csv"; before = drop.read_bytes(); corr = self.csv.read_bytes()
        for bad in ({"id": "B"}, {"id": "nope", "reason": "x"}, {"id": "GL-1", "reason": "x"}):
            with self.assertRaises(ValueError):
                d.delete_beat(bad)
        self.assertEqual(before, drop.read_bytes())
        d.delete_beat({"id": "B", "reason": "Not a story, with a comma"})
        self.assertNotIn("B", d.beats)
        got = list(rows(drop))
        self.assertEqual((got[0]["beat id"], "Not a story, with a comma" in got[0]["reason"], "Desk" in got[0]["reason"]), ("B", True, True))
        self.assertEqual(d.state()["structure"]["drops"][0][0], "B")
        self.assertEqual(corr, self.csv.read_bytes())                                       # corrections untouched
        self.assertFalse(d.preview()["ok"]); self.assertIn("build chain", d.preview()["log"])  # deploy refuses while structure is pending
        self.assertNotIn("B", Desk(self.root).beats)                                         # still hidden after a restart
        d.save({"undo": True})
        self.assertEqual(before, drop.read_bytes()); self.assertIn("B", d.beats); self.assertEqual(d.state()["structure"]["drops"], [])

    def test_delete_refuses_anchors(self):
        d = self.structure_root()
        d.beats["A"]["v2.afterBeat"] = "B"                                                    # a link to B, as a saved link would set
        with self.assertRaises(ValueError) as caught:
            d.delete_beat({"id": "B", "reason": "x"})
        self.assertIn("referenced", str(caught.exception))
        self.assertEqual(len(list(rows(self.root / DOC / "dropped_new_beats_v1.csv"))), 0)

    def test_split_uses_the_split_file_and_undoes_exactly(self):
        d = self.structure_root(); path = self.root / DOC / "split_beats_v1.json"; before = path.read_bytes()
        for bad in ({"id": "A", "title": "Trial", "reason": "x"}, {"id": "A", "title": "New", "reason": ""}, {"id": "A", "title": "", "reason": "x"}, {"id": "A", "title": "N", "reason": "x", "year": "soon"}):
            with self.assertRaises(ValueError):
                d.split_beat(bad)
        self.assertEqual(before, path.read_bytes())
        d.split_beat({"id": "A", "title": "Trial (2. Somewhere)", "location": "Somewhere", "year": 1999, "y": 2, "reason": "Two settings"})
        d.split_beat({"id": "A", "title": "Trial (3. Elsewhere)", "reason": "Third setting"})
        entries = json.loads(path.read_text())
        self.assertEqual([(e["host"], e["n"], e["title"]) for e in entries], [("A", 2, "Trial (2. Somewhere)"), ("A", 3, "Trial (3. Elsewhere)")])
        self.assertEqual((entries[0]["year"], entries[0]["y"], entries[1]["year"], entries[1]["y"]), (1999, 2, 2007, 1))    # defaults come from the host
        self.assertEqual([s[0] for s in d.state()["structure"]["splits"]], ["SPL-A-2", "SPL-A-3"])
        self.assertEqual([s[0] for s in Desk(self.root).state()["structure"]["splits"]], ["SPL-A-2", "SPL-A-3"])
        self.assertFalse(d.preview()["ok"])
        d.save({"undo": True}); d.save({"undo": True})
        self.assertEqual(before, path.read_bytes()); self.assertEqual(d.state()["structure"]["splits"], [])

    def test_structure_rejections_change_nothing(self):
        d = self.structure_root(); drop = self.root / DOC / "dropped_new_beats_v1.csv"; sp = self.root / DOC / "split_beats_v1.json"
        for rel, field in (("seamless", "seamlessWith"), ("v2.x", "branchFromId")):
            doc = json.loads(self.data.read_text()); doc["beats"].append({"id": "R", "year": 1, "y": 1, field: "B"})
            self.data.write_text(json.dumps(doc)); d = Desk(self.root)
            before = drop.read_bytes(); keys = set(d.beats)
            with self.assertRaises(ValueError) as caught:
                d.delete_beat({"id": "B", "reason": "x"})
            self.assertIn("referenced", str(caught.exception))
            self.assertEqual((before, keys), (drop.read_bytes(), set(d.beats)))
            self.assertEqual(d.state()["structure"]["drops"], [])
            doc["beats"].pop(); self.data.write_text(json.dumps(doc))
        d = Desk(self.root)
        d.split_beat({"id": "A", "title": "Trial (2. X)", "reason": "r"})
        with self.assertRaises(ValueError):                           # a host with a dependent split cannot be deleted
            d.delete_beat({"id": "A", "reason": "x"})
        self.assertEqual(drop.read_bytes(), b"\xef\xbb\xbfbeat id,title,reason\n")

    def test_split_keeps_host_uncertainty_unless_ruled(self):
        d = self.structure_root(); sp = self.root / DOC / "split_beats_v1.json"
        d.split_beat({"id": "A", "title": "Trial (2. Same)", "reason": "r"})
        d.split_beat({"id": "A", "title": "Trial (3. Entered)", "reason": "r", "year": 1999, "location": "Mars"})
        d.split_beat({"id": "A", "title": "Trial (4. Ruled)", "reason": "r", "year": 1998, "ownerRuled": True})
        e = json.loads(sp.read_text())
        self.assertEqual((e[0]["dateConfidence"], e[0]["dateStatus"], e[0]["provenance"], e[0]["tier"]), ("unknown", "sourced", "editor", "editor"))
        self.assertEqual((e[1]["dateConfidence"], e[1]["locationConfidence"], e[1]["dateStatus"]), ("unverified (editor entry)",) * 2 + ("editor entry, unverified",))
        self.assertEqual((e[2]["dateConfidence"], e[2]["locationConfidence"]), ("owner", "owner"))
        self.assertNotIn("wiki", json.dumps(e[0]).lower())

    def test_numbers_never_reuse_allocated_ids(self):
        d = self.structure_root(); mig = self.root / "docs/migration"; mig.mkdir(parents=True)
        (mig / "beat_ids_v1.csv").write_text("beat id,legacy beat id,story id\nBT-1,SPL-A-5,DW-1\n", encoding="utf-8")
        (self.root / DOC / "dropped_new_beats_v1.csv").write_bytes(b"\xef\xbb\xbfbeat id,title,reason\nSPL-A-7,Gone,old\n")
        d = Desk(self.root)
        d.split_beat({"id": "A", "title": "T (2)", "reason": "r"})
        self.assertEqual(json.loads((self.root / DOC / "split_beats_v1.json").read_text())[-1]["n"], 8)
        d.save({"undo": True})                                         # an undone, unbuilt proposal is free again
        d.split_beat({"id": "A", "title": "T (2)", "reason": "r"})
        self.assertEqual(json.loads((self.root / DOC / "split_beats_v1.json").read_text())[-1]["n"], 8)

    def test_outside_changes_block_writes_and_stale_undo(self):
        d = self.structure_root(); drop = self.root / DOC / "dropped_new_beats_v1.csv"
        d.delete_beat({"id": "B", "reason": "x"})
        mine = drop.read_bytes(); drop.write_bytes(mine + b"V2-OTHER,Other,external\n")
        with self.assertRaises(ValueError):
            d.save({"undo": True})
        self.assertTrue(drop.read_bytes().endswith(b"external\n"))     # the external edit was not overwritten
        with self.assertRaises(ValueError):
            d.split_beat({"id": "A", "title": "Z (2)", "reason": "r"})
        with self.assertRaises(ValueError):
            d.preview()

    def test_split_date_and_place_are_judged_separately(self):
        doc = json.loads(self.data.read_text())
        doc["beats"][0].update(yearLabel="2005-09", dateConfidence="medium", locationConfidence="high", location="Cardiff")
        doc["beats"][0]["v2"].update(dateStatus="sourced", locationStatus="sourced", datePrecision="approximate", datePrecisionForced="range", dateRangeLow=2005, dateRangeHigh=2009, dateSource="x")
        self.data.write_text(json.dumps(doc)); d = self.structure_root(); sp = self.root / DOC / "split_beats_v1.json"
        y0 = d.beats["A"]["year"]
        d.split_beat({"id": "A", "title": "T (2. blank)", "reason": "r"})
        d.split_beat({"id": "A", "title": "T (3. band only)", "reason": "r", "y": 2})
        d.split_beat({"id": "A", "title": "T (4. place only)", "reason": "r", "location": "Mars"})
        d.split_beat({"id": "A", "title": "T (5. year only)", "reason": "r", "year": y0 + 1})
        e = json.loads(sp.read_text())
        self.assertEqual((e[0]["dateConfidence"], e[0]["locationConfidence"], e[0]["yearLabel"]), ("medium", "high", "2005-09"))
        self.assertEqual(e[0]["v2Extra"], {"dateRangeLow": 2005, "dateRangeHigh": 2009, "datePrecision": "approximate", "datePrecisionForced": "range"})
        self.assertEqual((e[1]["dateConfidence"], e[1]["locationConfidence"]), ("medium", "unverified (editor entry)"))
        self.assertEqual((e[2]["dateConfidence"], e[2]["locationConfidence"]), ("medium", "unverified (editor entry)"))
        self.assertEqual((e[3]["dateConfidence"], e[3]["locationConfidence"], "v2Extra" in e[3]), ("unverified (editor entry)", "high", False))

    def test_pending_drops_cover_every_built_dataset(self):
        (self.root / "data/spinoffs.json").write_text(json.dumps({"beats": [{"id": "X", "title": "Spin", "v2": {}}]}))
        self.structure_root()
        (self.root / DOC / "dropped_new_beats_v1.csv").write_bytes(b"\xef\xbb\xbfbeat id,title,reason\nX,Spin,gone\n")
        d = Desk(self.root)
        self.assertEqual([r[0] for r in d.state()["structure"]["drops"]], ["X"])
        self.assertTrue(d.preview()["ok"] is False)

    def test_undo_refuses_when_other_inputs_or_built_data_changed(self):
        d = self.structure_root(); drop = self.root / DOC / "dropped_new_beats_v1.csv"
        d.split_beat({"id": "A", "title": "S (2)", "reason": "r"})
        drop.write_bytes(drop.read_bytes() + b"V2-OTHER,O,external\n")
        with self.assertRaises(ValueError):
            d.save({"undo": True})
        self.assertEqual(len(d.pending_splits), 1)
        self.setUp(); d = self.structure_root()
        d.split_beat({"id": "A", "title": "S (2)", "reason": "r"})
        self.data.write_text(self.data.read_text() + " ")             # an external build changes the JSON but neither input
        with self.assertRaises(ValueError):
            d.save({"undo": True})
        with self.assertRaises(ValueError):
            d.delete_beat({"id": "B", "reason": "x"})

    def test_story_prediction_flags_ambiguity(self):
        doc = json.loads(self.data.read_text())
        doc["beats"].append({"id": "H1", "title": "Human Nature", "storyId": "DW-1", "v2": {"media": "TV"}})
        doc["beats"].append({"id": "H2", "title": "Human Nature", "storyId": "DW-2", "v2": {"media": "TV"}})
        doc["beats"][0]["v2"]["media"] = "TV"
        self.data.write_text(json.dumps(doc)); d = self.structure_root()
        d.split_beat({"id": "A", "title": "Human Nature", "reason": "r"})
        self.assertIn("ambiguous", d.state()["structure"]["splits"][0][5])
        self.assertIn("DW-1, DW-2", d.state()["structure"]["splits"][0][5])

    def test_split_copies_range_bounds_and_saved_edits(self):
        doc = json.loads(self.data.read_text())
        doc["beats"][1]["v2"] = {"yearFrom": 2005, "yearTo": 2009, "datePrecision": "range", "dateStatus": "sourced"}
        doc["beats"][1]["yearLabel"] = "2005-09"
        self.data.write_text(json.dumps(doc)); d = self.structure_root(); sp = self.root / DOC / "split_beats_v1.json"
        d.split_beat({"id": "B", "title": "R (2. blank)", "reason": "r"})
        d.save({"edits": {"A": {"v2.yearFrom": 1990, "v2.yearTo": 2000, "v2.dateStatus": "owner"}}, "reason": "range"})
        d.split_beat({"id": "A", "title": "R (2. saved first)", "reason": "r"})
        e = json.loads(sp.read_text())
        self.assertEqual((e[0]["year"], e[0]["yearLabel"], e[0]["dateConfidence"]), (2007, "2005 to 2009 (midpoint)", "inferred"))
        self.assertEqual(e[0]["v2Extra"], {"yearFrom": 2005, "yearTo": 2009, "datePrecision": "range"})
        self.assertEqual((e[1]["year"], e[1]["yearLabel"], e[1]["dateConfidence"], e[1]["dateStatus"]), (1995, "1990 to 2000 (midpoint)", "inferred", "interpolated"))
        self.assertEqual(e[1]["v2Extra"], {"yearFrom": 1990, "yearTo": 2000, "datePrecision": "range"})

    def test_a_sourced_range_keeps_its_status_and_an_owner_range_is_interpolated(self):
        from editor.timeline import range_sourced
        self.assertTrue(range_sourced({"dateStatus": "sourced", "dateSource": "a page"}) and range_sourced({"dateStatus": "researched: two wikis", "dateSource": "wiki"}))
        self.assertFalse(range_sourced({"dateStatus": "researched: two wikis", "dateSource": "  "}) or range_sourced({"dateStatus": "sourced"}))
        self.assertFalse(range_sourced({"dateStatus": "owner"}) or range_sourced({"dateStatus": "interpolated"}) or range_sourced({}))

    def test_projection_keeps_a_sourced_range_rating_and_rejects_an_unsourced_one(self):
        from editor.timeline import project
        def run(v2, conf):
            doc = {"beats": [{"id": "A", "year": 2000, "yearLabel": "x", "dateConfidence": conf, "v2": dict(v2)}]}
            beat = {"base": None, "fullTV": False, "gold": False, "midpoint": 2014.5, "v2.yearFrom": 2010, "v2.yearTo": 2019}
            return json.loads(project(doc, {"A": beat}))["beats"][0]
        src = {"dateStatus": "researched: two wikis", "dateSource": "wiki page"}
        for conf in ("disputed", "unknown", "low", "high", "medium"):
            self.assertEqual(run(src, conf)["dateConfidence"], conf)
        self.assertEqual(run(src, "inferred")["dateConfidence"], "unknown")
        r = run({"dateStatus": "researched: two wikis", "dateSource": ""}, "medium")
        self.assertEqual((r["v2"]["dateStatus"], r["dateConfidence"]), ("interpolated", "inferred"))
        r = run(src, "medium")
        self.assertEqual((r["year"], r["yearLabel"], r["v2"]["dateStatus"], r["v2"]["datePrecision"]), (2014.5, "2010 to 2019 (midpoint)", "researched: two wikis", "range"))

    def test_changing_the_bounds_of_a_sourced_range_requires_a_new_basis(self):
        doc = json.loads(self.data.read_text())
        doc["beats"][1]["v2"] = {"yearFrom": 1980, "yearTo": 1989, "datePrecision": "range", "dateStatus": "researched: wiki", "dateSource": "wiki 1980s only"}
        self.data.write_text(json.dumps(doc)); d = self.structure_root()
        key = doc["beats"][1]["id"]
        with self.assertRaisesRegex(ValueError, "range bounds changed on a sourced date"):
            d.save({"edits": {key: {"v2.yearFrom": 1990, "v2.yearTo": 1999}}, "reason": "bounds only"})
        d.save({"edits": {key: {"v2.yearFrom": 1990, "v2.yearTo": 1999, "v2.dateSource": "wiki 1990s"}}, "reason": "bounds with a new basis"})
        d.save({"edits": {key: {"v2.yearFrom": 1990, "v2.yearTo": 1999, "note": "same bounds"}}, "reason": "control"})

    def test_split_after_a_saved_edit_clears_a_range(self):
        doc = json.loads(self.data.read_text())
        doc["beats"][1]["v2"] = {"yearFrom": 2005, "yearTo": 2009, "datePrecision": "range", "dateStatus": "sourced", "dateOffsetDerived": False}
        self.data.write_text(json.dumps(doc)); d = self.structure_root(); sp = self.root / DOC / "split_beats_v1.json"
        d.save({"edits": {"B": {"year": 2015, "yearLabel": "2015 CE", "v2.yearFrom": None, "v2.yearTo": None}}, "reason": "single year"})
        d.split_beat({"id": "B", "title": "Single (2. blank)", "reason": "r"})
        e = json.loads(sp.read_text())[0]
        self.assertEqual((e["year"], e["yearLabel"]), (2015, "2015 CE"))
        self.assertEqual(e.get("v2Extra", {}), {"dateOffsetDerived": False})           # no bounds, no range precision, unrelated evidence kept
        doc = json.loads(self.data.read_text())          # the built child as the builder would write it, loaded back through the desk's resolve
        doc["beats"].append({"id": "SPL-B-2", "year": e["year"], "yearLabel": e["yearLabel"], "y": e["y"], "title": e["title"], "v2": dict(e.get("v2Extra", {}))})
        self.data.write_text(json.dumps(doc))
        back = Desk(self.root).beats["SPL-B-2"]
        self.assertEqual((back["year"], back["midpoint"], back.get("v2.yearFrom"), back.get("v2.yearTo")), (2015, None, None, None))

    def test_story_prediction_follows_register_grouping(self):
        doc = json.loads(self.data.read_text())
        doc["beats"][0]["v2"]["media"] = "Prose"
        doc["beats"] += [{"id": "T1", "title": "Same Name", "storyId": "DW-TV", "v2": {"media": "TV"}}]
        self.data.write_text(json.dumps(doc)); d = self.structure_root()
        d.split_beat({"id": "A", "title": "Same Name", "reason": "r"})
        self.assertEqual(d.state()["structure"]["splits"][0][5], "new story")           # Prose + TV alone is not a match
        doc["beats"] += [{"id": "N1", "title": "Same Name", "storyId": "DW-NOV", "v2": {"media": "Novel"}}]
        self.data.write_text(json.dumps(doc))
        self.assertEqual(Desk(self.root).state()["structure"]["splits"][0][5], "DW-NOV")  # Prose folds into the Novel of the same title
        doc["beats"][0]["v2"]["media"] = None; self.data.write_text(json.dumps(doc))
        self.assertIn("uncertain", Desk(self.root).state()["structure"]["splits"][0][5])

    def test_invalid_batch_is_not_partially_written(self):
        original = self.csv.read_bytes()
        with self.assertRaises(ValueError):
            self.d.save({"edits": {"A": {"year": 1973}, "B": {"id": "bad"}}})
        self.assertEqual(original, self.csv.read_bytes())

    def test_timeline(self):
        from editor.timeline import classify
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
        desk.save({"edits":{"A":{"v2.dateRating":"none","v2.placeRating":"none"}}})   # "none" = looked at, no supporting evidence found (The Dude, 22 Dec 2026)
        out2 = json.loads(Desk(self.root).export(self.data.name))["beats"][0]
        self.assertEqual((out2["v2"]["dateRating"], out2["v2"]["placeRating"]), ("none", "none"))
        with self.assertRaises(ValueError):
            desk.save({"edits":{"A":{"v2.dateRating":"nothing"}}})

    def test_publish(self):
        import zipfile
        folder = self.root / SCRIPTS
        folder.mkdir(parents=True)
        extra = self.root / "data/manifest.json"
        extra.write_bytes(b'{"datasets":[]}\n')
        other = self.root / "data/doctor_02.json"
        other.write_bytes(b'{"beats": []}\n')
        before = self.data.read_bytes()
        doc = json.loads(before)
        doc["beats"][0]["year"] = 1955
        (folder / "build_v2.py").write_text(
            "from pathlib import Path\nPath('data/doctor_01.json').write_text(" + repr(json.dumps(doc)) +
            ")\nPath('data/doctor_02.json').write_text('{\"beats\":[]}')\nprint('audit problems: 0')")
        preview = self.d.preview()
        self.assertEqual(preview["changed"], [self.data.name])
        with self.assertRaises(ValueError):
            self.d.deploy({"preview": preview["preview"], "confirm":"no"})
        self.assertEqual(before, self.data.read_bytes())
        reply = self.d.deploy({"preview": preview["preview"], "confirm":"yes"})
        self.assertEqual(json.loads(self.data.read_bytes()), doc)
        with zipfile.ZipFile(self.root / reply["backup"]) as z:
            self.assertEqual(z.read(self.data.name), before)
            self.assertEqual(z.read(extra.name), extra.read_bytes())
            self.assertEqual(z.read(other.name), other.read_bytes())
        with self.assertRaises(ValueError):
            self.d.deploy({"preview": preview["preview"], "confirm":"yes"})
        preview = self.d.preview()
        extra.write_bytes(b"{}")
        with self.assertRaises(ValueError):
            self.d.deploy({"preview": preview["preview"], "confirm":"yes"})

    def test_seamless_and_range(self):
        doc = json.loads(self.data.read_text())
        for key, n in [("53", 1), ("54", 11), ("55", 21)]:
            doc["beats"].append(dict(id=key, category="tv", v2={"media":"TV","masterOrder":n}))
        self.data.write_text(json.dumps(doc))
        desk = Desk(self.root)
        desk.save({"edits":{"53":{"v2.beforeBeat":"54", "v2.seamlessBefore":True}}})
        with self.assertRaises(ValueError):
            desk.save({"edits":{"A":{"v2.afterBeat":"53","v2.beforeBeat":"54"}}})
        desk.save({"edits":{"A":{"v2.afterBeat":"53","year":1963,"v2.yearTo":1967,"v2.castRating":"medium"}}})
        result = json.loads(desk.export(self.data.name))["beats"][0]
        self.assertEqual(result["mainlineOrder"],16)
        self.assertEqual(result["year"],1965)
        self.assertEqual(result["v2"]["castRating"],"medium")
        desk.save({"edits":{"A":{"v2.yearTo":None}}})
        self.assertEqual(json.loads(desk.export(self.data.name))["beats"][0]["year"],1963)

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
