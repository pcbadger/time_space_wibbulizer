"""v6: v5 + normalized effective-evidence overlay (Chas readback 7630536417). Raw v4/v5 values retained. Research only."""
import csv, collections
rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig')))
V5 = rd('participation_classification_v5.csv')
B = {r['source_id']: r for r in rd('comics_listing_batches_B1_B5_combined_v1.csv')}
F = ['effective_location','location_kind','effective_date','date_kind','effective_scene_cast','cast_status','publication_metadata','effective_provenance','effective_hold','effective_disposition_note','overlay_sources']
def row(loc='', lk='unknown', date='', dk='none', cast='', cs='unknown', pub='', prov='', hold='', note='', src=''):
    return dict(zip(F, [loc, lk, date, dk, cast, cs, pub, prov, hold, note, src]))
O = {}
# ---- audio (Chas 7627952052)
O['row586'] = row('Warehouse 9','in-story place stated','', 'none','Second Doctor with Harry Sullivan and Naomi Cross','stated by publisher','Big Finish news 25 Feb 2026 (release), not a story date','publisher (Big Finish news), upgraded from blog','shared story versus encounter per incarnation; no automatic crossover beat','physical_provisional kept','audio_readback_deltas_v1')
O['row570'] = row('garden party hosted by Mrs De Winter (precision held)','in-story place stated','', 'none','Doctor and Victoria','inferred from collection and compatible crew, not in individual synopsis','Companion Chronicles Series 12.2, Jun 2018','publisher (Big Finish release page, Second Doctor Vol 2)','Leela relationship and frame; place and date precision','unresolved to physical_provisional, medium-low','audio_readback_deltas_v1')
O['row569'] = row('Doctor and Ben at sea (offstage); Polly in Dorset','non-Doctor setting for the Dorset action','', 'none','Polly narrates; Doctor and Ben offstage','stated','Series 12.1, Jun 2018','publisher (Big Finish)','offstage hold: no Dorset visit by the Doctor','mention retained','audio_readback_deltas_v1')
O['row571'] = row('fourteenth-century France (Zoe\'s encounter; TARDIS arrival)','non-Doctor setting only','', 'century only: fourteenth century','Zoe','stated','Series 12.3, Jun 2018','publisher (Big Finish)','Doctor presence unresolved','unresolved retained','audio_readback_deltas_v1')
O['row572'] = row('Belize (Zoe and Ruth Matheson)','non-Doctor setting only','', 'none: seventeenth-century threat does not establish a scene date','Zoe, Ruth Matheson','stated','Series 12.4, Jun 2018','publisher (Big Finish)','Doctor presence unresolved; scene date','unresolved retained','audio_readback_deltas_v1')
O['row92'] = row('past Telos, the tomb','in-story place stated','', 'none','Second Doctor and Jamie (Second Doctor strand)','stated by publisher synopsis','Big Finish release','publisher (Big Finish), evidence strengthened','distinct visit identity versus the TV story; direct inter-incarnation encounter; cast listed in places is Fourth Doctor strand cast','physical_provisional kept','audio_readback_deltas_v1')
# ---- Five Card Draw
O['P31-0442'] = row('castle in medieval England','in-story place stated','12th century','century only','First, Second, Third, Fifth and Sixth Doctors; Peri (Fifth Doctor crew)','Second Doctor companions not stated','Short Trips: Zodiac, 6 Mar 2002','wiki (Tardis Fandom page supplied by The Dude), story level','summoning/transport hold; per-incarnation location; personal timeline placement none','unresolved to physical_provisional, medium-low','five_card_draw_delta_v1')
# ---- 7628955481
O['CM03-0028'] = row(note='alias of Coming of the Cybermen; unresolved', src='readback_deltas_7628955481_v1', hold='no synopsis; alias unverified', pub='')
O['CM03-0032'] = row(note='alias of Cyber-Mole; candidate pointer to COM-2-TVC10 (title match only)', src='readback_deltas_7628955481_v1', hold='issue conflict: 842 only (checklist) versus 842 to 845 (eyespider) preserved; existence is not identity', pub='TV Comic 842 (checklist) or 842 to 845')
O['CM03-0049'] = row('Planet of the Dwarfs','in-story place stated','future (tag); no year','none: future tag only','Second Doctor (rescue action)','not stated','TV Comic 911 to 915','wiki page (tardis.guide), read by Chas','no year; cast','unresolved to physical_provisional, medium-low','readback_deltas_7628955481_v1')
O['P31-0626'] = row(hold='title-level corroboration only (timeline blog); participation hold',note='unresolved retained',src='readback_deltas_7628955481_v1')
O['P31-1217'] = row(hold='title-level corroboration only; anthology Indefinable Magic corroborated; participation hold',note='unresolved retained',src='readback_deltas_7628955481_v1')
O['GL06-0006'] = row(hold='board game; original roster 1/4/11/12, Second/Sixth expansion GF9DW005; playable mechanics not fixed narrative; edition hold; no beat',note='unresolved retained',src='readback_deltas_7628955481_v1')
# ---- 7629149011
O['CM01-0080'] = row('','unknown','', 'none','Doctor with Ben, Polly and Jamie (per biography summary)','not scene-level','','secondary (Second_Doctor/Biography)','location and date held','unresolved to physical_provisional','readback_deltas_7629149011_v1')
O['CM03-0054'] = row('London and Mexico','in-story place stated','1960s','decade only','not scene-level','solo cohort (series index)','TV Comic 925 to 928','wiki page (The Brotherhood), story level','publication metadata; no year','physical_provisional kept','readback_deltas_7629149011_v1')
O['CM03-0053'] = row(pub='TV Comic 921 to 924',hold='frame/flashback hold',note='physical_provisional kept',src='readback_deltas_7629149011_v1')
O['CM03-0055'] = row(pub='TV Comic 929 to 933',hold='date hold',note='physical_provisional kept',src='readback_deltas_7629149011_v1')
O['CM04-0004'] = row('inside a uranium nucleus','in-story place stated','', 'none','Second Doctor, Jamie, Victoria','stated','annual 1969','wiki page (Atoms Infinite)','no date','physical_provisional kept, evidence strengthened','readback_deltas_7629149011_v1')
O['CM04-0005'] = row(pub='annual 1969',hold='Polly in text versus Victoria illustrated conflict retained',note='physical_provisional kept',src='readback_deltas_7629149011_v1')
O['CM04-0002'] = row(pub='annual 1968',note='physical_provisional kept',src='readback_deltas_7629149011_v1')
O['CM04-0003'] = row(pub='annual 1968',note='physical_provisional kept',src='readback_deltas_7629149011_v1')
O['CM36-0023'] = row('Brittanicus Base among settings (page)','in-story place stated','51st century (among settings)','century only','Second Doctor and Victoria','stated by page','','wiki page (A Stitch in Time)','candidate overlap with an existing Victoria visit (Ice Warriors cameo per a timeline site); no new beat','unresolved retained, identity found','readback_deltas_7629149011_v1')
O['CM37-0004'] = row(hold='possible typo Fireflight; Once Upon a Time Lord flashback listing; identity and physical mode held',note='unresolved retained',src='readback_deltas_7629149011_v1')
O['CM16-0001'] = row(hold='multi-Doctor list includes remote encounters; mode hold',note='unresolved retained',src='readback_deltas_7629149011_v1')
O['CM35-0008'] = row(hold='multi-Doctor list includes remote encounters; mode hold',note='unresolved retained',src='readback_deltas_7629149011_v1')
O['CM34-0014'] = row(hold='only the Eleventh Doctor named on the page',note='unresolved retained',src='readback_deltas_7629149011_v1')
O['P31-0966'] = row('hospital ward (physical visit); dream entry distinct','in-story place stated','', 'none','Second Doctor, Jamie present; Zoe offstage','stated','A Day in the Life no. 16','wiki page (Visiting Hours), strengthened','no date','physical_provisional kept','readback_deltas_7629149011_v1')
O['P31-1076'] = row('Earth, biodome (page: Earth 54010)','in-story place stated','54010 (page)','year (as written on the page)','Second Doctor and Jamie','stated','Short Trips: Snapshots, 30 Jun 2007','wiki and clivebanks index','retrospective story; Season 6B placement is reviewer inference only','physical_provisional kept, evidence strengthened','readback_deltas_7629149011_v1')
O['P31-1149'] = row('Scotland (William Wallace era)','in-story place stated','13th century','century only','Second Doctor, Jamie, Victoria','stated','The Quality of Leadership','wiki page (On a Pedestal)','no exact year','physical_provisional kept, evidence strengthened','readback_deltas_7629149011_v1')
O['P31-1177'] = row('Ovoid planet','in-story place stated','', 'none','Second Doctor (Jamie and Zoe per earlier page)','stated for the Doctor; companions per earlier page','How the Doctor Changed My Life, 30 Sep 2008','clivebanks index, strengthened','date unknown','physical_provisional kept, evidence strengthened','readback_deltas_7629149011_v1')
O['P31-1194'] = row("Vivian's family home",'in-story place stated','', 'none','','cast blank','','clivebanks index; existing Second attribution combined','location and date unknown; cast blank','unresolved to physical_provisional, medium-low','readback_deltas_7629149011_v1')
O['GL01-0018'] = row(hold='captive Doctor, not player travel; location and mode hold; Graak rescues first seven Doctors (official)',note='unresolved retained',src='readback_deltas_7629149011_v1')
O['GL01-0089'] = row('feudal Japan (FASA 1986 RPG module)','module setting','', 'none','generic player Time Lord','not a fixed Second cast','FASA RPG 1986','tardis.guide and rpg.net','identity resolved; fixed Second narrative participation held','unresolved retained','readback_deltas_7629149011_v1')
O['GL06-0014'] = row('technology expo','in-story place stated','', 'none','Second Doctor and Jamie (Zoe mentioned)','stated','preview 2 Oct 2024, synopsis 15 Oct 2024 (publication)','wiki and developer event page, strengthened','no year','physical_provisional kept','readback_deltas_7629149011_v1')
# ---- 7629200948 / 7629335521
O['P31-0569'] = row('alien spaceship','owner-relayed setting','1975','year (owner-relayed)','Second Doctor, Jamie, Zoe (featured); scene cast not established','featured on wiki; scene not stated','18 Jul 1996 (publication)','owner confirmation via Lance (not inspected primary text); wiki page revision 3842354','exact ship identity; coordinates; Hope involvement; arrival mode','physical_provisional kept; missing-year hold lifted','owner_confirmed_values_v1; readback_deltas_7629200948_v1')
O['CM05-0006'] = row('alien world; Denossus spaceport context retained separately','owner-relayed setting plus publisher place','5629','year (owner-relayed)','Second Doctor, Jamie, Zoe','stated by publisher','DWM 224 to 226, 1995 cover dates','participation: publisher (DWM collection), high at story level; date: owner confirmation via Lance','Denossus relationship; coordinates; transport; scene detail','physical_provisional kept, provenance upgraded; missing-year hold lifted','owner_confirmed_values_v1; readback_deltas_7629335521_v1')
O['CM35-0015'] = row('Cyberfactory','owner evidence','c.2300','approximate (owner evidence)','Second Doctor and Jamie (secondary synopsis, Jamie present)','Jamie per secondary synopsis','Official Annual 2019 (identity corroborated)','owner evidence; secondary synopsis','1953 Buckingham Palace, London synopsis conflict preserved; transport; personal placement; no shared encounter assumed','unresolved to physical_provisional, medium','owner_confirmed_values_v1; readback_deltas_7629335521_v1')
O['GL05-0003'] = row('caves of Alfava Metraxis','owner evidence; place corroborated by the Legacy page','', 'none','Second, Ninth, Eleventh Doctors and Ianto Jones (owner evidence; page does not list scene cast)','owner evidence; scene cast kept distinct from the travelling cohort and the playable roster','','owner evidence; wiki page','date; transport; XO-019 hold','physical_provisional kept (low-medium)','owner_confirmed_values_v1; readback_deltas_7629335521_v1')
# ---- publication-only metadata rows (20-ID and 7628955481 sets)
PUB = {}
for x in rd('readback_deltas_7629051612_v1.csv'): PUB[x['source_id']] = x['checklist_issue_range_or_issue']
for k, v in {'CM01-0016':'TV Comic 846 to 849 (checklist; wiki said 845 to 848)','CM03-0023':'Holiday Special 1967','CM03-0026':'Annual 1968','CM03-0027':'Annual 1968','CM03-0033':'Holiday Special 1968','CM03-0034':'Holiday Special 1968','CM03-0038':'Annual 1969','CM03-0039':'Annual 1969','CM03-0048':'Holiday Special 1969','CM03-0050':'Annual 1970','CM03-0051':'Annual 1970'}.items(): PUB[k] = v
NOTE = {'CM03-0040':'separate scene casts: university departure then Jamie reunion; no blanket three-companion cast','CM03-0044':'July (Fandom index) versus March (Confessions of Who and archived Wikipedia) publication-date conflict preserved','CM03-0035':'cast John and Gillian supported by series index only, not scene level'}
for k, v in PUB.items():
    o = O.setdefault(k, row())
    o['publication_metadata'] = o['publication_metadata'] or v
    o['overlay_sources'] = (o['overlay_sources'] + '; ' if o['overlay_sources'] else '') + 'readback_deltas_7629051612_v1/7628955481_v1 (publication metadata only, not narrative dates)'
    if k in NOTE: o['effective_hold'] = (o['effective_hold'] + '; ' if o['effective_hold'] else '') + NOTE[k]
    if not o['effective_provenance']: o['effective_provenance'] = 'unchanged (v4 setting_and_date_stated_v4 retained)'
for k in ('CM03-0035',):
    o = O.setdefault(k, row()); o['effective_hold'] = NOTE[k]
assert set(O) <= {r['source_id'] for r in V5}, set(O) - {r['source_id'] for r in V5}
AUDIO_EFF = {'row570': 'applied in v5 (unresolved to physical_provisional)', 'row586': 'no class change; provenance upgrade effective in overlay', 'row92': 'no class change; evidence strengthened effective in overlay',
             'row569': 'no class change', 'row571': 'no class change', 'row572': 'no class change'}
out = []
for r in V5:
    n = dict(r); i = r['source_id']
    o = O.get(i, row())
    for f in F: n['eff_' + f] = o[f]
    n['audio_delta_effective_v6'] = AUDIO_EFF.get(i, '')
    out.append(n)
with open('participation_classification_v6.csv', 'w', encoding='utf-8', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator='\n'); wr.writeheader(); wr.writerows(out)
assert len(out) == 296 and len({o['source_id'] for o in out}) == 296
assert all(o['participation_class_v5'] == r['participation_class_v5'] for o, r in zip(out, V5))
c = collections.Counter(o['participation_class_v5'] for o in out)
print(dict(c)); print(len(O), 'overlay rows;', sum(1 for o in out if o['eff_effective_location']), 'with effective location;', sum(1 for o in out if o['eff_effective_date']), 'with effective date;', sum(1 for o in out if o['eff_publication_metadata']), 'with publication metadata')
