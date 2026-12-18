"""Run from the repository root. All writes go to an isolated checkout."""
import shutil
import tempfile
import unittest
from pathlib import Path

from app import Desk, ROOT, DOC, SCRIPTS
from editor.chronology import LOOM, RETIRED, SOURCES, SIXTEEN, RETURN, WAR, permissions


class TimelineTest(unittest.TestCase):
    def test_permissions(self):
        for fields, expected in [
            ({}, (True, False)),
            ({'flags.flashback': True}, (False, False)),
            ({'v2.mainDoctor': 'war', 'flags.regen': True}, (False, True)),
            ({'v2.doctorsPresent': []}, (False, True)),
            ({'v2.doctorsPresent': ['variant', '1']}, (True, False)),
            ({'v2.fixedAnchor': True, 'v2.doctorsPresent': []}, (True, False)),
        ]:
            b = dict(fields, who='1', fullTV=True)
            permissions(b)
            self.assertEqual((b['gold'], b['outside']), expected)

    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for sub in (DOC, Path('data'), SCRIPTS):
                shutil.copytree(ROOT/sub, root/sub)
            for f in (ROOT/SCRIPTS.parents[1]).glob('doctor_*_first_pass_v*.csv'):
                shutil.copy(f, root/SCRIPTS.parents[1])
            (root/'editor').mkdir()
            for f in (ROOT/'editor').glob('*.py'):
                shutil.copy(f, root/'editor')
            desk = Desk(root)
            beats = desk.beats
            self.assertNotIn(RETIRED, beats)
            self.assertTrue(SOURCES.keys() <= beats.keys())
            self.assertEqual(beats['256c']['who'], '1')
            self.assertLess(beats[SIXTEEN]['slot'], beats[RETURN]['slot'])
            for key in (LOOM, WAR, SIXTEEN, RETURN, '2'):
                with self.assertRaises(ValueError):
                    desk.save({'edits': {key: {'mainlineOrder': 77}}})
            with self.assertRaises(ValueError):
                desk.save({'edits': {'256c': {'mainlineOrder': -1}}})
            desk.save({'edits': {'256c': {'flags.flashback': False},
                                 '278a': {'flags.flashback': False}}})
            for i in range(2):
                result = desk.preview()
                self.assertTrue(result['ok'], (result.get('conflicts', [])[:2], result['log'][-450:]))
                if not i:
                    desk.deploy({'preview': result['preview'], 'confirm': 'yes'})
                    desk = Desk(root)
                    self.assertEqual(beats.keys(), desk.beats.keys())
                    self.assertFalse(desk.beats['256c']['flags.flashback'])
                    self.assertFalse(desk.beats['278a']['flags.flashback'])
                else:
                    self.assertEqual(result['changed'], [])


if __name__ == '__main__':
    unittest.main()
