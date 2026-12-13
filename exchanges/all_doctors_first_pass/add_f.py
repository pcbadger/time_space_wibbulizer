import csv,sys
# usage: python3 add_f.py ; reads lines "doctor|source_id|location|y|year|yearLabel|note|approx" (exactly 8 fields, 7 pipes)
rows=[l.split('|') for l in sys.stdin.read().strip().split('\n') if l.strip()]
bad=[r for r in rows if len(r)>8];assert not bad,bad
rows=[r+[""]*(8-len(r)) for r in rows]
csv.writer(open('findings_v17.csv','a',newline='')).writerows([[x.strip() for x in r] for r in rows]);print(len(rows))
