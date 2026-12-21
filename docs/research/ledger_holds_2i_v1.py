"""Ledger rows for stories checked on 21 Dec 2026 and held (no change to the data). Run from a repo worktree."""
import csv, json, glob
beats = {}
for f in glob.glob('data/doctor_*.json'):
    for b in json.load(open(f))['beats']: beats[b['id']] = b
H = [('V2-THIRDD-0414', 'Numb', 'Tardis Wiki and TARDIS.wiki: "Earth, 1970s; UNIT HQ, Ministry of Defence; Isle of Wight, 1950". The Isle of Wight scene (5 July 1950) is placed; the 1970s frame scene is not placed on either page', 'held: split candidate, the 1970s scene is not placed on the page'),
     ('P31-0693', 'Pulling Strings', 'Tardis Wiki: "Harrow Green, England, 21st century and 1693"; the wiki dump has no plot to assign scenes', 'held: split candidate, no scene assignment'),
     ('row1014', 'The Last Days of the Powell Estate', 'Tardis Wiki: "Powell Estate, 2036, 2006"; the wiki dump has no plot to assign scenes', 'held: split candidate, no scene assignment'),
     ('CM28-0032', 'Gunpowder, Time Lord and Plot', 'Tardis Wiki: "London, 21st century; 5 November 1605"; the dump plot is one line', 'held: split candidate, no scene assignment'),
     ('V2-THIRDD-0053', 'Intelligence For War', 'Tardis Wiki setting "1970s"; the TARDIS.wiki page has no infobox, so the second wiki gives no setting', 'held: TARDIS.wiki gives no decade'),
     ('V2-THIRDD-0171', 'Storm of the Horofax', 'Tardis Wiki setting "1970s"; the TARDIS.wiki page could not be fetched', 'held: TARDIS.wiki page unreadable'),
     ('V2-THIRDD-0012', 'AWOL', 'Tardis Wiki "Peru, 1970s"; TARDIS.wiki "Supe Puerto and Caral, Peru, 20th century" with a UNIT dating footnote', 'held: the two wikis differ'),
     ('V2-FIRSTD-0156', 'A Stitch in Time', 'wiki settings for the comic series are multi-setting ("Manhattan, 1938", "New York, 1872") and a beat per Doctor', 'held: multi-setting series')]
led = []
for bid, title, ev, status in H:
    b = beats[bid]
    led.append([title, bid, 'date', '%s %s (interpolated)' % (b['year'], b['yearLabel']), ev, 'Tardis Wiki + TARDIS.wiki (both checked where readable)', status])
p = 'docs/research/story_evidence_ledger_v1.csv'
with open(p, newline='', encoding='utf-8') as f: old = list(csv.reader(f))
done = {(r[1], r[2]) for r in old if len(r) > 6 and r[6].startswith('held')}
led = [r for r in led if (r[1], r[2]) not in done]
with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\r\n').writerows(old + led)
print(len(led), 'ledger rows added')
