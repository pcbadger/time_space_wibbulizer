"""Story classifications: precedence, unknown handling, table validity and branch coverage (docs/proposals/branch_table_and_tags_plan_v1.md)."""
import csv, glob, importlib.util, json, os, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_p = ROOT + '/exchanges/all_doctors_first_pass/eyespider/scripts/story_classes_v1.py'
_s = importlib.util.spec_from_file_location('sc', _p); sc = importlib.util.module_from_spec(_s); _s.loader.exec_module(sc)
def beat(sid, bt, **kw):
    v = kw.pop('v2', {}); v['btId'] = bt
    return dict(storyId=sid, v2=v, **kw)
class T(unittest.TestCase):
    def test_precedence_and_unknown(self):
        bl = [beat('SJ-1', 'BT-1'), beat('SJ-1', 'BT-2'), beat('DW-1', 'BT-3', branchId='x'), beat('DW-2', 'BT-4', v2={'doctorsPresent': []}), beat('DW-3', 'BT-5', flags=['spinoff'])]
        ov = {('SJ-1', 'spinoff'): (False, 'override: ruling'), ('BT-2', 'spinoff'): (True, 'override: beat')}
        sc.project(bl, ov)
        c = lambda i: bl[i]['v2']['classes']
        self.assertIs(c(0)['spinoff'], False)            # explicit false beats the derived true (series prefix)
        self.assertIs(c(1)['spinoff'], True)             # beat override beats story override
        self.assertIs(c(2)['divergentTimeline'], True)   # derived from branchId
        self.assertNotIn('companionOnly', c(2))          # unknown doctorsPresent stays unknown, never false
        self.assertIs(c(3)['companionOnly'], True)
        self.assertIs(c(4)['spinoff'], True)             # existing flag token on a DW story
        self.assertIs(c(2)['spinoff'], False)            # DW default only
        for b in bl: self.assertNotIn('apocryphal', b['v2']['classes'])   # never derived
        self.assertIn('override', bl[0]['v2']['classSources']['spinoff'])
    def test_unregistered_beats_are_isolated(self):
        bl = [beat(None, 'BT-1', branchId='x', v2={'doctorsPresent': []}), beat(None, 'BT-2'), beat('', 'BT-3', flags=['spinoff'])]
        sc.project(bl, {})
        self.assertIn('divergentTimeline', bl[0]['v2']['classes']); self.assertNotIn('divergentTimeline', bl[1]['v2'].get('classes', {}))
        self.assertIs(bl[0]['v2']['classes']['companionOnly'], True); self.assertNotIn('companionOnly', bl[1]['v2'].get('classes', {}))
        self.assertNotIn('spinoff', bl[1]['v2'].get('classes', {})); self.assertIs(bl[2]['v2']['classes']['spinoff'], True)
    def test_divergence_cannot_be_contradicted_and_inheritance_is_labelled(self):
        bl = [beat('DW-1', 'BT-1', branchId='x'), beat('DW-1', 'BT-2')]
        sc.project(bl, {})
        self.assertIn('this beat is on branch x', bl[0]['v2']['classSources']['divergentTimeline'])
        self.assertIn('inherited', bl[1]['v2']['classSources']['divergentTimeline'])
        for key in ('DW-1', 'BT-1'):
            with self.assertRaises(ValueError): sc.project(bl, {(key, 'divergentTimeline'): (False, 'override: x')})
        sc.project([beat('DW-9', 'BT-9')], {('DW-9', 'divergentTimeline'): (False, 'override: x')})   # fine with no branch
    def test_unknown_override_suppresses_and_mixed_doctors_present(self):
        bl = [beat('SJ-1', 'BT-1'), beat('DW-2', 'BT-2', v2={'doctorsPresent': []}), beat('DW-2', 'BT-3')]
        sc.project(bl, {('SJ-1', 'spinoff'): (None, 'override: unknown')})
        self.assertNotIn('spinoff', bl[0]['v2'].get('classes', {}))           # suppressed, not false
        self.assertNotIn('companionOnly', bl[1]['v2']['classes'])             # one beat unknown -> story unknown
    def test_beat_level_editor_corrections(self):
        bl = [beat('SJ-1', 'BT-1', v2={'cls_spinoff': 'false', 'cls_apocryphal': 'true'}), beat('SJ-1', 'BT-2', v2={'cls_spinoff': 'unknown'}), beat('DW-3', 'BT-3', branchId='x', v2={'cls_divergentTimeline': 'false'})]
        with self.assertRaises(ValueError): sc.project(bl, {})                                  # false divergence on a branch beat
        bl[2]['v2']['cls_divergentTimeline'] = 'true'
        sc.project(bl, {('SJ-1', 'spinoff'): (True, 'override: story')})
        self.assertIs(bl[0]['v2']['classes']['spinoff'], False)                                   # beat correction beats the story override
        self.assertNotIn('spinoff', bl[1]['v2'].get('classes', {}))                                       # explicit unknown suppresses
        self.assertIs(bl[0]['v2']['classes']['apocryphal'], True)
        self.assertIn('editor correction', bl[0]['v2']['classSources']['spinoff'])
    def test_csv_loading_rules(self):
        import tempfile
        hdr = 'story_id,classification,value,source/evidence,decided_by,decision_date\r\n'
        def load(body):
            with tempfile.NamedTemporaryFile('w', suffix='.csv', delete=False, encoding='utf-8') as f: f.write(hdr + body)
            try: return sc.load_overrides(f.name)
            finally: os.unlink(f.name)
        ok = load('DW-1,spinoff,false,ruling,The Dude,2026-12-19\r\nDW-2,spinoff,unknown,review,The Dude,2026-12-19\r\n')
        self.assertEqual(ok[('DW-1', 'spinoff')][0], False); self.assertIsNone(ok[('DW-2', 'spinoff')][0])
        for bad in ('DW-1,spinoff,false,a,b,c\r\nDW-1,spinoff,true,a,b,c\r\n', 'DW-1,nonsense,true,a,b,c\r\n', 'DW-1,spinoff,maybe,a,b,c\r\n', ',spinoff,true,a,b,c\r\n'):
            with self.assertRaises(ValueError): load(bad)
    def test_table_and_branches(self):
        rows = list(csv.DictReader(open(ROOT + '/docs/migration/story_classifications_v1.csv', encoding='utf-8-sig')))
        stories = {r['story id'] for r in csv.DictReader(open(ROOT + '/docs/migration/story_ids_v1.csv', encoding='utf-8-sig'))}
        beats = {r['beat id'] for r in csv.DictReader(open(ROOT + '/docs/migration/beat_ids_v1.csv', encoding='utf-8-sig'))}
        for r in rows:
            self.assertIn(r['classification'], sc.NAMES); self.assertIn(r['value'].lower(), ('true', 'false', 'unknown'))
            self.assertTrue(r['story_id'] in stories or r['story_id'] in beats, r['story_id'])
        table = {r['branch id'] for r in csv.DictReader(open(ROOT + '/docs/migration/divergent_branches_v1.csv', encoding='utf-8-sig'))}
        used = set()
        for f in glob.glob(ROOT + '/data/*.json'):
            d = json.load(open(f, encoding='utf-8'))
            for b in d.get('beats', []) if isinstance(d, dict) else []:
                x = b.get('branchId') or b['v2'].get('branchId')
                if x: used.add(x)
        self.assertEqual(used - table, set(), 'branch IDs used by beats but missing from divergent_branches_v1.csv')
    def test_data_matches_projection(self):
        # the committed data equals a fresh projection (catches a stale build)
        allb = []; files = {}
        for f in sorted(glob.glob(ROOT + '/data/*.json')):
            d = json.load(open(f, encoding='utf-8'))
            if isinstance(d, dict) and 'beats' in d: files[f] = d; allb += d['beats']
        snap = lambda: json.dumps([[b['v2'].get('classes'), b['v2'].get('classSources')] for b in allb], sort_keys=True)
        before = snap()
        sc.project(allb, sc.load_overrides(ROOT + '/docs/migration/story_classifications_v1.csv'))
        self.assertEqual(before, snap(), 'data/ is stale (classes or classSources): rerun build_v2.py')
if __name__ == '__main__': unittest.main()
