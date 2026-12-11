"""Priority pass (The Dude 11 Dec 2026): find in-story location and date for physical_provisional candidates that have none.
Wiki or index page level only, no primary text read. Research proposals; v4 to v7 untouched. No invented dates: relative placements are kept as relative."""
import csv
H = ['source_id','story_title','media','second_doctor_presence','location','location_kind','date_text','date_kind','companions_stated','source','caveats']
R = []
def add(*a): R.append(list(a))
W = 'tardis.wiki page'; G = 'tardis.guide page'
add('P31-0302','uPVC','prose','listed with the Seventh Doctor','The Doctor\'s TARDIS (page tag; spoiler-flagged)','page tag','not stated','none','Jamie, Zoe and Ace listed; not allocated to a Doctor',G,'location is the TARDIS only; no real-world place or date; companions not tied to the Second Doctor')
add('P31-0314','The Christmas Presence','prose','present','Lavender House retirement home near Reigate, Surrey','in-story place stated','December 2007','month and year as stated (infobox)','Jamie',W,'')
add('P31-0497','Something at the Door','prose','present','The Doctor\'s TARDIS (main setting); a secondary control room','in-story place stated','not stated','none','Polly, Ben, Jamie',W,'no real-world date; a TARDIS-interior story')
add('P31-0563','Vortex of Fear','prose','present','a hotel inside the Time Vortex','in-story place stated','not stated','none','Jamie, Zoe',W,'')
add('P31-0635','World of Ice','prose','present','Pendant (planet)','in-story place stated','not stated','none','Jamie, Victoria',W,'told from Victoria\'s perspective; summary section marked to be added; planet spelled Pindant in another story')
add('P31-0876','The Steward\'s Story','prose','present','a maharaja\'s court, India','in-story place stated','circa 1st century BC to 15th century AD','range as listed (not a year)','not clearly stated; Charley Pollard appears; Third Doctor at the end',W,'date is a wide range; companions unclear; Third Doctor appears at the end')
add('P31-0812','Dust','prose','present','Mars (Solar System)','in-story place stated','future; no year','none: future tag only','not stated',G,'human colony, murder mystery tropes only; no plot')
add('P31-0913','The Man Who (Nearly) Killed Christmas','prose','present','England, United Kingdom (location tag)','page tag','not stated','none','not stated (Santa listed)',G,'ninth story in A Christmas Treasury; no plot')
add('P31-0419','Extraction Point','prose','listed; two Doctors in the plot','Kraal Vassta; Satellite 5; Svoda','in-story places stated','not stated','none','not stated',G,'a time-travelling assassin story; Second Doctor participation level unclear')
add('P31-0999','Saint Nicholas\'s Bones','prose','present','Myra, the town of Saint Nicholas','in-story place stated','1087','year stated','Victoria',W,'')
add('P31-0603','Scientific Adviser','prose','present','London (Leicester Square tube station); film set','in-story place stated','the 1990s','decade only','none stated (the Brigadier is a featured character, not a companion)',W,'page read to character 100000 of 109185')
add('P31-0633','Valley of Dragons','prose','present','an unnamed minor planet, home of the Manti','in-story place stated (planet unnamed)','not stated','none','Jamie, Victoria',W,'')
add('P31-1142','The Slave War','prose','present','Bruttium, Roman Republic (Italy)','in-story place stated','71 BC','year stated','Ben, Polly, Jamie',W,'')
add('P31-1033','The Avant Guardian','prose','present','London: Hammersmith Pier, Acton, Kensington, Bloomsbury','in-story places stated','1968','year as stated (infobox main setting)','Jamie, Zoe',W,'')
add('P31-1001','Father Figure','prose','present','London: TARDIS in Covent Garden; a cemetery','in-story place stated','the day after The Web of Fear (relative); exact date subject to the UNIT dating controversy','relative placement only','Victoria',W,'20th century; do not convert the relative placement into a year without an owner ruling')
add('P31-0593','War Crimes','prose','present','during the final episode of The War Games (reviewer placement); the Ulk-Ra story','relative placement, not a place','no calendar date','none','Jamie, Zoe',"bradleysbasement.co.uk timeline page (reviewer placement)",'a fan timeline placement, not the story\'s own statement; no real-world location established')
add('P31-0763','Twin Piques','prose','not shown','not found','none','not found','none','not found','tardis.guide reviews page (empty)','page gave only the title and rating')
add('P31-0597','Mother\'s Little Helper','prose','not shown','not found','none','not found','none','not found','tardis.guide reviews page','page gave only a one-line plot (Nanci, a strange little boy and man); Second Doctor not shown')
add('P31-0764','Constant Companion','prose','present','a strange (unnamed) planet where the TARDIS lands','in-story place stated (planet unnamed)','not stated','none','Jamie, Zoe (and Marmaduke, a cat-like creature)',W,'Equatorial Bridge, Carmalan Domains and Moga are destinations, not the setting')
add('P31-0789','Face-Painter','prose','present (as one of Rachel\'s "kids")','a tattoo shop in West Hollywood','in-story place stated','not stated','none','Jamie and Victoria listed with the Doctor as Rachel\'s kids; not called companions',W,'odd framing; confirm what the page means by "kids"')
add('P31-0901','The Last Emperor','prose','present','England and Antarctica','in-story places stated','2040','year stated','Jamie, Victoria (Frobisher with the Sixth Doctor; Ace and Bernice also appear)',W,'multi-Doctor; the Second Doctor group visits Stuart Mallory in a takeaway and his home, later travels to Antarctica where he dies peacefully; check which Doctor and which scenes')
add('P31-0968','Mercury','prose','present','Mercury: a moving solar-powered scientific dome','in-story place stated','not stated','none','Jamie, Zoe',W,'')
add('P31-0976','Pluto','prose','present','Charon, Pluto\'s moon','in-story place stated','not stated','none','Ben, Polly',W,'')
add('P31-0687','Dream a Little Dream for Me','prose','present','a space station','in-story place stated (station unnamed)','circa 2102','approximate year as stated','Zoe',W,'Zoe revived after sleeping twenty-five years; dream sequences of past adventures: check frame versus visit')
add('P31-0886','Screamager','prose','present','Ireland, in summer','in-story place stated','mid-14th century (Black Death reaching Ireland; real-world 1348 is the page\'s note)','century range as stated; 1348 is a real-world note, not a stated story year','Jamie, Victoria',W,'')
add('P31-0944','That Which Went Away','prose','present','Scandinavia, in winter','in-story place stated','the Doctor guesses 8th or 9th century; TARDIS coordinates point to the Serpentine, Jubilee week 1977','conflicting: guessed century versus the coordinates','Jamie, Zoe',W,'keep both statements; the story\'s true date is not settled by the page')
add('P31-0836','One Small Step...','prose','present','Isle of Wight (a deserted beach)','in-story place stated','1969, during the Moon landing broadcast','year stated','Jamie, Zoe','tardis.fandom.com page','earlier publisher and prose identity hold (P31-0836 versus the audio) is unchanged')
add('P31-1134','Homework','prose','listed as a character','London, England','page tag','not stated; "Past" tag; release March 2008','none','Jamie, Zoe','tardis.guide page','the story is a schoolboy\'s essay recounting a meeting: a narration frame; presence level unclear')
add('P31-0931','Goodwill Toward Men','prose','present (listed)','not stated','none','not stated','none','Jamie, Zoe','tardis.guide reviews page','page gave only the character list')
add('P31-0621','Please Shut the Gate','prose','present','Mars, near the TARDIS','in-story place stated','December 1999','month and year as stated','Jamie, Zoe','tardis.wiki revision page','a probe from Earth crashes onto the TARDIS')
add('P31-0994','The Revolutionaries','prose','present','USA, New Jersey','page tag','not stated','none','Jamie',G,'tropes: celebrity historical, Doctor imprisoned; no plot summary')
add('P31-1068','The Time Eater','prose','page names "the Doctor" without the incarnation','Prague','in-story place stated','not stated (the story passes through the 10th and 18th centuries)','none: centuries traversed, not a scene date','Jamie','tardis.wiki revision page','incarnation not named in the page read: presence unconfirmed')
add('P31-1071','Across Silent Seas','prose','present','Earth, main location Prague (Kemen\'s base in the Astronomical Clock tower)','in-story place stated','not stated','none','Jamie','tardis.fandom.com page','')
add('P31-1159','Blue Road Dance','prose','present (the only character listed)','Eshraya and Ost; the Time Vortex','in-story places stated','not stated; "Future" time-travel tag','none','not stated',G,'')
add('P31-1102','The Cutty Wren','prose','present (category: Second Doctor short stories; the text names "the Doctor")','Suffolk','category tag','1906','year from a category tag, not the page text','Jamie, Victoria','tardis.wiki revision page','location and year are category tags')
add('P31-1027','The Lost','prose','present (listed)','New York, USA (page location tag; spoiler-flagged)','page tag','not stated; "Past" tag','none','Jamie, Victoria',G,'no plot summary')
add('P31-1074','Golem','prose','not shown','not found','none','not found','none','not found','tardis.wiki Golem of Prague page','that page does not mention a Second Doctor Golem short story; the ledger title may refer to a different item')
add('P31-1132','One Step Forward, Two Steps Back','prose','present (multi-Doctor)','Atkya, during the Yelyahj Peace Festival; a parallel timeline a thousand years earlier','in-story place stated','not stated','none','Jamie (with the Second Doctor); Turlough (with the Fifth Doctor)',W,'the Second Doctor and Jamie arrive after the Fifth Doctor\'s cure alters history: multi-Doctor; shared story versus encounter not established')
add('P31-1199','Mirth, or Walking Spirits','prose','present (listed)','Antarctica (Earth); the Arctic also mentioned; the Scottish National Antarctic Expedition','in-story places stated','not stated','none','Jamie, Zoe',G,'')
add('P31-1223','Pass It On','prose','present','London','in-story place stated','1935 (first part); late 1960s or early 1970s (second part); about twenty years later (last part)','year stated for the first part only; others relative','Ace listed (the Sixth Doctor is also listed)',G,'the Second Doctor appears in the 1935 part; later parts follow a chain of people; scene-level presence only for the first part')
add('P31-1727','The Myriapod Mutiny','prose','listed','London, England (page location tag)','page tag','not stated','none','page lists Yasmin Khan and Ryan Sinclair (not companions of the Second Doctor)',G,'listed characters are Thirteenth Doctor era; possible attribution or page mismatch: confirm before use')
add('P31-1748','The Anti-Hero','prose','present','the Musaeum of Alexandria, ancient Egypt','in-story place stated','about 60 AD ("60AD(-ish)")','approximate year as the reviewer states it','Zoe, Jamie','doctorwhotv.co.uk review (Time Trips)','a spoiler-free review, not a wiki page')
add('P38-0001','The Juror\'s Story','prose','Second Doctor listed as a featured Doctor (infobox)','London','in-story place stated','summer 1963','season and year as stated','Susan Foreman listed as a featured character','tardis.wiki revision page','Susan in 1963 with the Second Doctor listed is unusual: the incarnation and scene presence need checking')

U = {}
def addu(sid, url, *a):
    add(sid, *a); U[sid] = url
addu('P31-1279','https://tardis.fandom.com/wiki/Prelude_First_Frontier_(short_story)','Prelude: First Frontier','prose','present (Finney scene)','Korean War (Finney scene); Jack Siegel strand setting not stated','in-story place stated (one strand)','Korean War era; no year','era only','Jamie (Zoe mentioned, does not appear)','tardis.fandom page','two strands; only the Finney scene has the Doctor and Jamie')
addu('P31-1766','https://tardis.fandom.com/wiki/The_Face_of_Fear_(short_story)','The Face of Fear','prose','listed as featured','','none','not stated','none','Jamie, Zoe (page also lists Victoria, Ben, Polly)','tardis.fandom page','summary section empty (to be added); character listing is not scene cast; no setting stated')
addu('P55-0003','https://tardis.wiki/wiki/Daleks_Invade_Zaos','Daleks Invade Zaos','prose','present','Zaos, home of the Zaons','in-story place stated','not stated','none','none named','tardis.wiki page','publication: Dr Who\'s Space Adventure Book, 1967 (publication metadata, not a narrative date); also ran as 36 Sky Ray trading cards')
addu('CM01-0129','https://tardis.wiki/wiki/Daleks_Invade_Zaos','Daleks Invade Zaos','comic','present','Zaos, home of the Zaons','in-story place stated','not stated','none','none named','tardis.wiki page','same page and story as P55-0003 (P55-0003 = prose, CM01-0129 = comics; one shared story, do not count the plot twice)')
addu('row20','https://tardis.guide/story/wrath-of-the-ice-warriors','Wrath of the Ice Warriors','audio','present (Second Doctor played by Michael Troughton)','Cape Wrath, Scotland (publisher page supports the encounter: https://www.bigfinish.com/releases/v/doctor-who-the-second-doctor-adventures-beyond-war-games-2514); Mars and a Jupiter fleet are mentions or associations, not confirmed visits','in-story places stated (Cape Wrath only as a visit)','not stated','none','none named; Brigadier and Sheena Flynn assist','tardis.guide page','Brigadier present (UNIT era): relative placement not a date')
addu('row456','https://www.bigfinish.com/News/v/doctor-who-the-morton-legacy','The Morton Legacy','audio','present','London','in-story place stated (news page)','about a hundred years before the companions\' own time; no year','relative only','Polly, Ben, Jamie','Big Finish news page','relative placement is not a date; page also describes a different release (The Wreck of the World)')
addu('row454','https://www.bigfinish.com/News/v/doctor-who-the-early-adventures-the-night-witches-out-now','The Night Witches','audio','present','north of Stalingrad, Soviet Union','in-story place stated (news page)','1942','year stated on a publisher news page','Ben, Polly, Jamie','Big Finish news page','')
addu('row455','https://www.bigfinish.com/news/v/out-today-doctor-who-the-early-adventures-the-outliers','The Outliers','audio','not shown','','none','not stated','none','not stated','Big Finish news page','page is a template with only the title: nothing established')
for _t in ('P31-0854','P31-0872','P31-0952','P31-0980','P31-0464','P31-0430','P31-0487'):
    pass
addu('row1596','https://tardis.wiki/wiki/The_British_Invasion','The British Invasion','audio','present','South Bank beside the River Thames, London (Festival of Britain)','in-story place stated','1951','year as stated in page text (not anthology title)','Jamie, Zoe','tardis.wiki page','plot summary only; scene-level cast not separately checked')
ATT = []
def nopage(sid, t, m):
    ATT.append([sid, t, m, 'searched this session; no usable source page found or page empty', 'round 62'])
    addu(sid, 'none', t, m, 'not established', '', 'none', 'not stated', 'none', 'not stated', 'no source page located this session', 'no page found or page empty in this pass; nothing established; remains unresolved for location and date')
for sid,t,m in [('P31-0854','The Age of Ambition','prose'),('P31-0872',"The Farmer's Story",'prose'),('P31-0952','Undercurrents','prose'),('P31-0980','The Feast','prose'),('P31-0464','The Room with All the Doors','prose'),('P31-0430','The Glass Princess','prose'),('P31-0487','A Comedy of Terrors','prose'),('row19','The Final Beginning','audio'),('row21','Jamie','audio'),('row22','The Green Man','audio'),('row23','The Shroud','audio'),('row1627','Deleted Scenes','audio'),('CM01-0080','Card Conundrum','comic')]:
    nopage(sid,t,m)
POST = True

PRIOR = {
 'row19': ('present (publisher synopsis, no TARDIS)', 'an alien snowy world (name not stated)', 'in-story place stated by publisher synopsis', 'not stated', 'none', 'Doctor alone per synopsis', 'https://www.bigfinish.com/releases/v/doctor-who-the-second-doctor-adventures-beyond-war-games-2514', 'prior evidence audio_presence_evidence_v2_1.csv (publisher synopsis); medium confidence; Season 6B candidate per Chas'),
 'row21': ('present (individual visit)', 'Edinburgh Castle, Scotland', 'in-story place stated (publisher)', '1776', 'year stated by publisher listing', 'Jamie', 'https://www.bigfinish.com/releases/v/doctor-who-the-second-doctor-adventures-james-robert-mccrimmon-2618 ; https://www.bigfinish.com/news/v/james-robert-mccrimmon', 'prior evidence audio_presence_evidence_v2_1.csv; medium-high; Raven observing'),
 'row22': ('present (Doctor incapacitated but at the facility)', 'The Grove, Florestus Prime', 'in-story place stated (publisher)', 'future; date not stated', 'none: future tag only', 'Jamie', 'https://www.bigfinish.com/releases/v/doctor-who-the-second-doctor-adventures-james-robert-mccrimmon-2618 ; https://www.bigfinish.com/news/v/james-robert-mccrimmon', 'prior evidence audio_presence_evidence_v2_1.csv; medium-high'),
 'row23': ('present', 'the planet Ninevah (spelling as in prior evidence file)', 'in-story place stated (publisher)', 'future; date not stated', 'none: future tag only', 'Jamie', 'https://www.bigfinish.com/releases/v/doctor-who-the-second-doctor-adventures-james-robert-mccrimmon-2618 ; https://www.bigfinish.com/news/v/james-robert-mccrimmon', 'prior evidence audio_presence_evidence_v2_1.csv; medium-high'),
 'row1627': ('present (Second Doctor with Jamie, physically in the story)', "Paris; the TARDIS lands on an illusionist's stage", 'in-story place stated (both pages)', '1908', 'year stated by both pages; keep held until a scene-level check', 'Jamie (Victoria missed by Jamie)', 'https://massmovement.co.uk/doctor-who-short-trips-deleted-scenes/ ; https://www.bigfinish.com/releases/v/doctor-who-short-trips-deleted-scenes-1936', 'prior evidence multi_doctor_synopsis_evidence_v1.csv; the listed Fourth Doctor is unsupported'),
}
for r in R:
    if r[0] in PRIOR:
        p = PRIOR[r[0]]
        r[3], r[4], r[5], r[6], r[7], r[8] = p[0], p[1], p[2], p[3], p[4], p[5]
        r[9] = 'prior repo evidence (supersedes this session\'s failed search)'
        r[10] = p[7] + '; this session\'s search found no page (raw attempt kept in location_date_raw_attempts_v1.csv); a failed search is not a negative'
        U[r[0]] = p[6]
for r in R:
    if r[0] == 'CM01-0080':
        r[10] = 'prior evidence adjudication_evidence_v2.csv: Titan Comics 3-page strip by Richard Dinnick, 26 Sept 2018, Second Doctor with Jamie, Ben and Polly; title attribution only, no setting or date; a failed search this session is not a negative'
        r[3] = 'present (physical per prior synopsis; no placement evidence)'
        r[9] = 'prior repo evidence (title attribution)'
        r[8] = 'none'; r[7]='none'
        r[6]='not stated'; U['CM01-0080'] = 'see adjudication_evidence_v2.csv'

if __name__ == '__main__':
    RF = {x['source_id']: x['refetched_url'] for x in csv.DictReader(open('source_url_refetch_v1.csv', encoding='utf-8')) if x['refetched_url']}
    H2 = H + ['source_url', 'evidence_scope', 'date_basis']
    def scope(r):
        k = r[5]
        if 'page tag' in k: return 'page tag or infobox; not scene-level'
        if 'news page' in k or 'review' in r[9]: return 'publisher or reviewer text; not scene-level'
        return 'page summary text; scene-level not established'
    def dbasis(r):
        d = r[7]
        if 'stated for the first' in d: return 'split: year stated for the first strand (1935); later strands relative only'
        if d.startswith('none'): return 'no narrative date'
        if 'category' in d or 'tag' in d: return 'category/infobox tag'
        if 'relative' in d or 'era' in d: return 'relative or era only'
        return 'stated in page text/infobox (not anthology title)'
    rows = []
    for r in R:
        r = list(r)
        if r[4] == 'not found': r[4] = ''
        r[10] = r[10] + ('; url refetched later and checked only for title and Second Doctor presence (see source_url_refetch_v1.csv)' if r[0] in RF else '')
        rows.append(r + [{'none':''}.get(U.get(r[0]), U.get(r[0], RF.get(r[0], 'url_not_recorded'))), scope(r), dbasis(r)])
    with open('location_date_research_v1.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(H2); w.writerows(rows)
    ids = [r[0] for r in R]; assert len(ids) == len(set(ids))
    with open('location_date_raw_attempts_v1.csv','w',encoding='utf-8',newline='') as f:
        w2 = csv.writer(f, lineterminator='\n'); w2.writerow(['source_id','story_title','media','attempt_outcome','round']); w2.writerows(ATT)
    print(len(R), 'rows;', sum(1 for r in rows if r[4]), 'with a location;', sum(1 for r in rows if not r[7].startswith('none')), 'with some date')
