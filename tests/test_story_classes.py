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
        before = json.dumps([b['v2'].get('classes') for b in allb], sort_keys=True)
        sc.project(allb, sc.load_overrides(ROOT + '/docs/migration/story_classifications_v1.csv'))
        self.assertEqual(before, json.dumps([b['v2'].get('classes') for b in allb], sort_keys=True), 'data/ is stale: rerun build_v2.py')
if __name__ == '__main__': unittest.main()
