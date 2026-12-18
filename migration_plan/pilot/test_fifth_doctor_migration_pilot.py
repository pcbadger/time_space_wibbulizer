import unittest
from fifth_doctor_migration_pilot import normalize

class NormalizationTests(unittest.TestCase):
 def test_opening_doctor_who_and(self): self.assertEqual(normalize('Doctor Who and the Visitation')['key'],normalize('The Visitation')['key'])
 def test_source_annotation(self): self.assertEqual(normalize('The Immortals (1995 Yearbook)')['key'],normalize('The Immortals')['key'])
 def test_title_exception(self): self.assertEqual(normalize('The Man from DOCT(OR)')['key'],'themanfromdoctor')
 def test_instalment_detected(self): self.assertEqual(normalize('Logopolis (Part 4)')['instalments'],['4'])
 def test_beat_annotation(self): self.assertEqual(normalize('Earthshock (65 Million BCE Impact)')['key'],'earthshock')
 def test_do_not_split_slash(self): self.assertIn('/',normalize('The Cave of Skulls / The Forest of Fear')['original'])
 def test_distinct_titles(self): self.assertNotEqual(normalize('The Time of Your Life')['key'],normalize('Time of Your Life')['key'])
if __name__=='__main__':unittest.main()

class IntegrationTests(unittest.TestCase):
 def test_three_queues_and_preserve_beats(self):
  import tempfile, csv, json
  from pathlib import Path
  from fifth_doctor_migration_pilot import audit
  with tempfile.TemporaryDirectory() as d:
   d=Path(d); rp=d/'ref.csv'; gp=d/'beats.json'
   with rp.open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=['doctor','source','title','Publication','anchor_id']);w.writeheader();w.writerow({'doctor':'Fifth Doctor','source':'Short stories','title':'The Immortals','Publication':'ST: Past Tense'});w.writerow({'doctor':'Fifth Doctor','source':'TV episodes','title':'The Visitation'})
   gp.write_text(json.dumps({'beats':[{'id':'a','title':'The Immortals (1995 Yearbook)','category':'novel','v2':{'media':'Short story'}},{'id':'b','title':'The Visitation (1. Oxfordshire)','category':'tv','v2':{'media':'TV'}},{'id':'c','title':'Unknown','category':'short','v2':{'media':'Short story'}}]}))
   rows,s=audit(rp,gp)
   self.assertEqual([x['queue'] for x in rows],['B','LEDGER','A'])
   self.assertEqual(len(rows),3)
   self.assertEqual(rows[0]['legacy_id'],'a')
   self.assertIsNone(rows[0]['new_story_id'])
