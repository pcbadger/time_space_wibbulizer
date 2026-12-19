"""Every beat in data/ has a permanent beat ID and a story ID in the registries (docs/migration), IDs are unique and none has drifted.
If this fails after a data change, run `python3 -I scripts/story_register_v1.py` to allocate IDs for the new beats."""
import csv, glob, json, os, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n): return list(csv.DictReader(open(ROOT + '/docs/migration/' + n, encoding='utf-8-sig')))
class T(unittest.TestCase):
    def test_registry(self):
        beats = load('beat_ids_v1.csv'); stories = {r['story id'] for r in load('story_ids_v1.csv')}
        by = {r['legacy beat id']: r for r in beats}
        self.assertEqual(len(by), len(beats)); self.assertEqual(len({r['beat id'] for r in beats}), len(beats))
        ids = []
        for f in glob.glob(ROOT + '/data/*.json'):
            d = json.load(open(f, encoding='utf-8'))
            ids += [b['id'] for b in d['beats']] if isinstance(d, dict) and 'beats' in d else []
        missing = [i for i in ids if i not in by]
        self.assertEqual(missing[:5], [], 'beats without an ID')
        for r in beats: self.assertIn(r['story id'], stories)
        self.assertEqual(len(load('identity_drift_v1.csv')), 0, 'a beat now groups into a different story than its registry entry')
    def test_data_carries_registered_ids(self):
        # Every beat in data/ holds the story ID and beat ID the registries give its legacy ID (catches moved, new or unregistered beats).
        cw = {r['beat id (legacy)']: r for r in load('beat_story_crosswalk_v1.csv')}; bad = []
        for f in glob.glob(ROOT + '/data/*.json'):
            d = json.load(open(f, encoding='utf-8'))
            for b in d.get('beats', []) if isinstance(d, dict) else []:
                r = cw.get(str(b['id']))
                if not r or b.get('storyId') != r['story id'] or (b.get('v2') or {}).get('btId') != r['beat id (new)']: bad.append(b['id'])
        self.assertEqual(bad[:5], [], 'beats whose IDs differ from the registry: rerun story_register_v1.py then the build (%d)' % len(bad))
    def test_rerun_changes_nothing(self):
        # Rerunning the allocation on a copy of the registries must add no IDs, report no drift and leave every registry row unchanged.
        import shutil, subprocess, sys, tempfile
        with tempfile.TemporaryDirectory() as tmp:
            for n in ('story_ids_v1.csv', 'beat_ids_v1.csv'): shutil.copy(ROOT + '/docs/migration/' + n, tmp + '/' + n)
            env = dict(os.environ, GL_MIG_DIR=tmp)
            r = subprocess.run([sys.executable, '-I', ROOT + '/scripts/story_register_v1.py'], capture_output=True, text=True, env=env, cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stderr[-500:])
            self.assertIn('new story IDs 0 new beat IDs 0 drift 0', r.stdout)
            for n in ('story_ids_v1.csv', 'beat_ids_v1.csv'):
                self.assertEqual(open(tmp + '/' + n, 'rb').read(), open(ROOT + '/docs/migration/' + n, 'rb').read(), n + ' changed on a rerun')
if __name__ == '__main__': unittest.main()
