"""None sweep batch 3: the Fourth Doctor (The Dude, 23 Dec 2026 19:33: "I like the sound of 2. Batch them up, run through the sources, gather up the questions into one mr").
Scope: the beats of the Fourth Doctor file whose v2.dateRating or v2.placeRating is "none" with an EMPTY review note. Those "none"s were migrated from the legacy "inferred" confidence (confidence_map_v1.csv) and were never looked up. Each one is looked up here and the result is written into the review note, so "none" now means "looked, nothing usable", never "never checked".
Sources: the Tardis Wiki local dump (setting field, recorded in none_sweep_batch3_fourth_evidence_v1.csv) and TARDIS.wiki (pages read 23 Dec 2026, recorded in the HAND table). The two wikis are one source family, so the ceiling is medium (low where only a page summary was read). Nothing is quoted from private texts.
Outcomes (stored values are NEVER changed here):
 - the stored value is a real value (not an inferred placeholder) and the sources support it: rated low or medium by the same rules as unrated batch 8;
 - the stored value is a real value and a source disagrees: stays none, flagged, and listed in the questions file;
 - the stored value is an inferred placeholder ("~NNNN (inferred, not a story date)", "Unknown location (inferred ...)"): stays none, the note says what the sources give, and a better value, if the sources give one, is a QUESTION (a proposed value for The Dude to approve), because moving a beat changes its spatial band too;
 - nothing usable on either wiki: stays none, with the note that both were looked at.
Run from a clean worktree on main: python3 -I docs/research/none_sweep_batch3_fourth_v1.py"""
import csv, importlib.util, json, math, os, re, sys
ROOT = os.environ.get('GL_REPO') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
R = os.path.join(ROOT, 'docs', 'research') + os.sep
D = os.path.join(ROOT, 'docs', 'eyespider_combined_list') + os.sep
FILES = ['doctor_04']
LOOKED = '23 Dec 2026'
_s = importlib.util.spec_from_file_location('b8', R + 'unrated_batch8_fourth_v1.py'); B8 = importlib.util.module_from_spec(_s); _s.loader.exec_module(B8)
KEY = {'date': 'dateRating', 'place': 'placeRating'}
TW = 'TARDIS.wiki (pages read 23 Dec 2026)'
DUMP = 'Tardis Wiki (local dump)'
BOTH = 'Tardis Wiki (local dump) and TARDIS.wiki (one source family)'
REASON = 'None sweep batch 3, Fourth Doctor (The Dude, 23 Dec 2026)'

# TARDIS.wiki pages read on 23 Dec 2026, by beat id: (page, what the page gives). kind: 'other' = the page is for another Doctor's story (title clash or reprint), 'nosetting' = no setting or year on the page, 'cand' = the page gives a place or year (a proposed value, never applied here).
HAND = {}
def H(bid, kind, page, finding, place='', year=''):
    HAND[bid] = (kind, page, finding, place, year)
H('CM32-0020', 'other', 'The Swords of Kali (comic story)', 'TARDIS.wiki: a Twelfth Doctor comic (Titan, 2014-15) set in the distant past of India; not a Fourth Doctor story')
H('V2-FOURTH-0009', 'other', 'Day of the Tune (comic story)', 'TARDIS.wiki: a Twelfth Doctor comic (2015) set on Planet Karaoke; the Fourth Doctor appears only in a flashback of the Twelfth')
H('P31-0550', 'nosetting', 'Anything You Can Do (short story)', 'TARDIS.wiki: Twelve Angels Weeping anthology story with the Master; no setting or year on the page')
H('P31-1821', 'nosetting', 'On the Slippery Trail (short story)', 'TARDIS.wiki: an unnamed world, no year on the page')
H('V2-FOURTH-0048', 'nosetting', 'The Heat-Seekers (short story)', 'TARDIS.wiki: an unnamed rock world drilled by "melters-of-rock"; no year')
H('P31-0873', 'cand', "The Republican's Story (short story)", 'TARDIS.wiki: Sarah and the Doctor in London in 1666 during the plague', place='London, England')
H('row164', 'nosetting', 'Green and Pleasant Planet (audio story)', 'TARDIS.wiki: a 2026 release; the page gives no in-universe year')
H('row1253', 'nosetting', 'The Box of Terrors (audio story)', 'TARDIS.wiki: a 60th anniversary multi-Doctor special; no single setting or year')
H('P31-0937', 'nosetting', 'UNIT Christmas Parties: Ships That Pass (short story)', 'TARDIS.wiki: a ship crashes on a planet during a UNIT Christmas; no setting or year on the page')
H('row1537', 'cand', 'Chain Reaction (audio story)', 'TARDIS.wiki: set in England (2011 is the release year); no story year', place='England')
H('V2-FOURTH-0116', 'nosetting', 'Dr Who in The Magic Box! (short story)', 'TARDIS.wiki: TV Comic Holiday Special 1975 story; no setting; 1975 is the publication year')
H('CM03-0089', 'nosetting', "Dr Who in Woden's Warriors (comic story)", 'TARDIS.wiki: TV Comic Annual 1976 comic; no setting; 1976 is the publication year')
for bid, pg, f in [('CM03-0092', 'Virus (comic story)', 'a TV Comic story; no setting or year'), ('CM03-0094', "Hubert's Folly (comic story)", 'a TV Comic story: an ancestral folly excavation; no year'), ('CM03-0095', 'Counter-Rotation (comic story)', 'a TV Comic story: a Martian stops the Earth rotating from orbit; no year'), ('CM03-0096', 'Mind Snatch (comic story)', 'a TV Comic story about the Goablins; no setting or year'), ('CM03-0099', 'The Mutant Strain (comic story)', 'a TV Comic story: a mad scientist and giant animals; no setting or year'), ('CM03-0101', 'Dredger (comic story)', 'a TV Comic story set on a tropical island; no year'), ('P31-1226', 'Hello Goodbye (short story)', 'a Short Trips story with the Brigadier and Benton; no setting or year on the page'), ('CM03-0110', 'Jackals of Space (comic story)', 'a TV Comic story; no setting or year'), ('row140', 'Peake Season (audio story)', 'the Doctor takes Mervyn Peake on a trip in the TARDIS; no setting; 2020-22 are production years'), ('CM03-0102', 'The False Planet (comic story)', 'a TV Comic story about the Diloons and a hibernating fleet; no year'), ('row148', 'Worlds Beyond (audio story)', 'a luxury resort world; no named place or year'), ('row149', 'Matryoshka (audio story)', 'the TARDIS is dragged to Earth; no place or year'), ('P31-1729', 'Murmuration (short story)', 'an Origin Stories story with Sarah; no setting or year on the page'), ('V2-FOURTH-0205', "Hamlet's Soliloquy (short story)", 'a Shakespeare Notebooks entry; an in-universe document with no story year'), ('V2-FOURTH-0227', 'Cut-Out (audio story)', 'a Short Trips reading with four Doctors; a shadowy island, no year'), ('P31-1104', 'The Nobility of Faith (short story)', 'an Arabian Nights style cave; no year'), ('P31-1126', 'Mutiny (short story)', 'features Harry Sullivan at UNIT while the Brigadier is in Geneva; no named place or year'), ('CM03-0109', 'The Aqua-City (comic story)', 'a TV Comic story with Leela, Cyeran robots and the Radites; no setting or year'), ('row1338', 'The Smallest Battle (audio story)', 'a Short Trips download; no setting on the page'), ('P31-0954', 'The Sooner the Better (short story)', 'a quiet suburb, early morning; no named place or year'), ('V2-FOURTH-0218', 'Master of the Blackhole (short story)', 'TV Comic Annual 1978; the TARDIS drifts to the outer universe; no place or year'), ('P31-0848', 'The Destroyers (short story)', 'a Short Trips story; no setting on the page'), ('P31-1004', 'The Very Last Picture Show (short story)', 'a cinema, Debbie and Richard; no named place or year'), ('row145', 'Stone Cold (audio story)', 'a rocky volcanic planet; no name or year'), ('P31-1107', 'Dear Great Uncle Peter (short story)', 'the day before Christmas; no place or year'), ('CM03-0112', 'The Space Garden (comic story)', 'a TV Comic story with the Dovans; no setting or year'), ('row1271', 'The God of Phantoms (audio story)', 'a colony world in the distant future; no name or year'), ('row124', 'Fever Island (audio story)', 'no setting on the page beyond the story hook; 1978 is the broadcast year of the original'), ('row1302', "The Doctor's First XI (audio story)", 'a planet devastated by orbital bombardment; no name or year'), ('P31-1281', 'Prelude Falls the Shadow (short story)', 'a car crash victim; no place or year'), ('V2-FOURTH-0527', 'The Time Lord Letters (novel)', 'an anthology of letters; no single setting'), ('V2-FOURTH-0536', 'Dr Who and the Turgids (comic story)', 'a Doctor Who Magazine advert strip; no setting'), ('P31-0930', 'Present Tense (short story)', 'Christmas aboard the TARDIS; no place or year'), ('P31-0919', 'The Eight Doctors of Christmas (short story)', 'a poem version of the Twelve Days of Christmas; no setting'), ('V2-FOURTH-0590', 'Seven Deadly Sins (short story)', 'features the Eighth Doctor at "Purgatoria"; not a Fourth Doctor story'), ('CM17-0009', 'Prologue: The Fourth Doctor (comic story)', 'the Fourth Doctor and K9 attacked by Cybermen in a mansion; no year'), ('P31-1665', 'Doctor Who and the Krikkitmen (novelisation)', 'a novelisation of an unproduced story; no setting or year'), ('P31-1115', 'All Snug in Their Beds (short story)', 'the colony ship Karsudan, launched over three centuries earlier; no year on the page'), ('P31-1168', 'Breadcrumbs (short story)', 'the Doctor tracks signals around the universe; 1979 and 2012 are not story years'), ('P31-1175', "Child's Play (short story)", 'a toy shop cashier, Kirsty; no named place or year'), ('V2-FOURTH-0616', 'The Not-So-Sinister Sponge (short story)', 'an uninhabited confectionery planet; no year'), ('V2-FOURTH-0618', 'Better Watch Out, Better Take Care (short story)', 'a Short Trips story; no setting on the page'), ('V2-FOURTH-0633', 'Christmas with the Plasmavores (short story)', 'the Plasmavores and Catherine Sullivan; no setting on the page'), ('V2-FOURTH-0661', 'Mind-Jump (short story)', 'Doctor Who Magazine story with Sharon Davies; no setting'), ('V2-FOURTH-0662', 'The Hole Truth (short story)', 'Doctor Who Magazine story with Sharon Davies; no setting'), ('V2-FOURTH-0663', 'Breakdown (short story)', 'Doctor Who Magazine story with Sharon Davies; no setting'), ('V2-FOURTH-0666', 'Black Legacy (comic story)', 'the dead world Goth and a war museum; no year'), ('V2-FOURTH-0677', 'The Touchdown on Deneb-7 (comic story)', 'a barnacled moon of the destroyed planet Deneb-7; no year'), ('row1369', 'The Thing from the Sea (audio story)', 'Fourth Doctor and Mrs Wibbsey audiobook; no setting on the page'), ('P31-1182', 'The Monster in the Wardrobe (short story)', 'a Short Trips story with Romana; no setting'), ('P31-1191', 'Insider Dealing (short story)', 'a Short Trips story with Romana; no setting'), ('P31-0817', 'Doing Time (short story)', 'a Short Trips story; no setting on the page'), ('row1640', 'Messages from the Dead (audio story)', 'the freighter Hermes in E-Space with Adric; no year'), ('P31-0792', 'Mauritz (short story)', 'a decaying chamber with archways; no place or year'), ('row1604', 'Erasure (audio story)', 'a Short Trips release; no setting on the page'), ('P31-1083', 'My Hero (short story)', 'a bank teller finds a piece of plastic in a fence; no named place or year'), ('CM05-0001', 'Junk-Yard Demon (comic story)', 'interstellar scrap dealers reprogram Cybermen; no year'), ('row1704', 'Watchers (audio story)', 'the TARDIS is trapped in the Vortex; no year'), ('V2-FOURTH-0654', 'Doctor Who and the Star Beast (audio story)', 'a Comic Strip Adaptations audio; the page gives no setting'), ('V2-FOURTH-0663', 'Breakdown (short story)', 'Doctor Who Magazine story with Sharon Davies; no setting')]:
    H(bid, 'nosetting', pg, 'TARDIS.wiki: ' + f)
H('P31-1025', 'cand', 'Checkpoint (short story)', 'TARDIS.wiki: West Berlin and the border to East Berlin; a Cold War spy scene', place='West Berlin, Germany')
H('P31-0988', 'cand', 'Ode to Joy (short story)', 'TARDIS.wiki: the Doctor lands in 20th century Tokyo on Christmas Eve', place='Tokyo, Japan')
H('V2-FOURTH-0438', 'cand', 'Doctor Who and the Iron Legion (audio story)', 'TARDIS.wiki: the English village of Stockbridge in 1979 (the Iron Legion conquers it)', place='Stockbridge, England')
H('P31-1136', 'cand', 'Stanley (short story)', 'TARDIS.wiki: the Doctor and Leela at London Zoo', place='London Zoo, London, England')
H('row144', 'cand', 'The Friendly Invasion (audio story)', 'TARDIS.wiki: the village of Westbourne in 1943-44, allies garrisoning it', place='Westbourne (village), England')
H('row1739', 'cand', 'A Ghost of Alchemy (audio story)', 'TARDIS.wiki: New York in 1921, visiting Marie Curie', place='New York, United States')
H('row84', 'nosetting', 'Zygon Hunt (audio story)', 'TARDIS.wiki: the jungle planet Garros, no in-story year')
H('V2-FOURTH-0419', 'other', 'Size Control (comic story)', 'TARDIS.wiki: a Third Doctor TV Action comic redrawn with the Fourth Doctor in a reprint; unclear which Doctor lived it')
H('V2-FOURTH-0396', 'other', 'The Spoilers (comic story)', 'TARDIS.wiki: a Third Doctor TV Action comic reprinted with the Fourth Doctor; unclear which Doctor lived it')
H('V2-FOURTH-0405', 'other', 'The Unheard Voice (comic story)', 'TARDIS.wiki: the last regular Third Doctor TV Action story, reprinted with the Fourth Doctor; unclear which Doctor lived it')
H('CM03-0115', 'nosetting', 'The Image Makers (comic story)', 'TARDIS.wiki: the final original TV Comic story; no setting or year')
H('V2-FOURTH-0423', 'nosetting', 'Doctor Who Discovers The Conquerors (novel)', 'TARDIS.wiki: an educational Target novel (1978) meeting historical conquerors; no single setting')
H('V2-FOURTH-0428', 'other', 'Children in Need 2003 (TV story)', 'TARDIS.wiki: the 2003 Children in Need special with the Seventh and Sixth Doctors; the Fourth Doctor is a voice cameo')
H('P31-1084', 'nosetting', 'Plight of the Monkrah (short story)', 'TARDIS.wiki: the Doctor and Oliver Day meet Gravkrom-Vey; no setting or year')
H('OL-AG-SC4', 'nosetting', 'Tsar Wars (audio story)', 'TARDIS.wiki: the Robotov Palace in a distant galaxy; no in-story year')
H('P31-1120', 'nosetting', 'Machine Time (short story)', 'TARDIS.wiki: a room full of machines; no setting or year')
H('CM32-0014', 'nosetting', 'Doctor Who and the Fangs of Time (comic story)', 'TARDIS.wiki: a meta-fiction DWM strip between two comics; no setting')
H('row520', 'nosetting', 'Tales from the Vault (audio story)', 'TARDIS.wiki: a Companion Chronicles story set in the Vault, a high security Time Lord-era museum of terrors; no year')
H('row520/r512Four', 'nosetting', 'Tales from the Vault (audio story)', 'TARDIS.wiki: a Companion Chronicles story set in the Vault; no year')
H('P31-1782', 'other', 'One Night Only (A Fela Kuti Story) (novel)', 'TARDIS.wiki: a 2025 Icons Series novella, not a Fourth Doctor story')
H('V2-FOURTH-0003', 'none', 'Doctor Who and the Ark', 'TARDIS.wiki title search: only the audio story and the Ark in Space titles; no page of this name for this beat')
for bid in ['V2-FOURTH-0011', 'V2-FOURTH-0013', 'V2-FOURTH-0015', 'V2-FOURTH-0016']:
    H(bid, 'nosetting', 'poem in the anthology Now We Are Six Hundred', 'TARDIS.wiki title search: the page is a poem in the anthology Now We Are Six Hundred; no setting')
H('V2-FOURTH-0049', 'nosetting', 'The Cyber Files (novel)', 'TARDIS.wiki: an in-universe history of the Cybermen (FASA); no single setting')
H('GL01-0040', 'nosetting', 'The Horror of Flat Holm (video game)', 'TARDIS.wiki: episode five of the video game Doctor Who Infinity; no story setting on the page')
H('GL01-0071', 'nosetting', 'Doctor Who and the Vortex Crystal (novel)', 'TARDIS.wiki: a FASA gamebook on the fog-shrouded planet Gathwyr; no year')
H('row1313', 'nosetting', 'Only Connect (short story)', 'TARDIS.wiki: a Short Trips story; no setting on the page')
H('V2-FOURTH-0134', 'other', 'A Vampire in Climping (short story)', 'TARDIS.wiki: a Tales of the TARDIS story with the Third Doctor, Jo and Liz; not a Fourth Doctor story')
H('GL01-0075', 'nosetting', 'The Game of Time & Space (game)', 'TARDIS.wiki: a 1980 tabletop game; no story setting')
H('V2-FOURTH-0200', 'none', 'Doctor Who and the Hell Planet', 'TARDIS.wiki title search: no page of this name')
H('V2-FOURTH-0296', 'nosetting', 'Prequel to The Legacy of Time (webcast)', 'TARDIS.wiki: a Big Finish webcast of 18 July 2019; no setting')
H('P51-0003', 'nosetting', 'The Day Time Stood Still (short story)', 'TARDIS.wiki: a DWM special edition story with Leela; no setting on the page')
H('V2-FOURTH-0336', 'none', 'Untitled 0006', 'TARDIS.wiki title search: no page of this name')
H('V2-FOURTH-0361', 'none', 'Requiem for the Rocket Man', 'TARDIS.wiki title search: no page of this name')
H('V2-FOURTH-0374', 'nosetting', 'Infinity (video game)', 'TARDIS.wiki title search: only the video game and unrelated pages; no setting for this beat')
H('V2-FOURTH-0402', 'none', 'Doctor Who Discovers Strange and Mysterious Creatures', 'TARDIS.wiki title search: no page of this name')
H('CM01-0156', 'none', 'The War of Words', 'TARDIS.wiki title search: no page of this name')
H('V2-FOURTH-0417', 'other', 'Untitled (TVC short story)', 'TARDIS.wiki: redirected from Milena; an untitled 1979 TV Comic Annual story with the Fourth Doctor and Milena; no setting')
H('V2-FOURTH-0418', 'other', 'Lords of the Ether (comic story)', 'TARDIS.wiki: Moon Exploration redirects here; a Second or Third Doctor comic reprinted with the Fourth Doctor')
H('V2-FOURTH-0484', 'nosetting', 'The Final Battle (webcast)', 'TARDIS.wiki: a 2024 promotional mini-episode for the Season 15 Blu-ray; no story setting')
H('V2-FOURTH-0494', 'other', 'Pericles (short story)', 'TARDIS.wiki: a Shakespeare Notebooks entry featuring a representation of Romana I; not a Fourth Doctor story')
H('V2-FOURTH-0503', 'nosetting', 'Time Is Everything (TV story)', 'TARDIS.wiki: 1997 New Zealand superannuation adverts with Tom Baker as an aged Fourth Doctor; no story setting')
H('V2-FOURTH-0543', 'none', 'Under Reykjavic', 'TARDIS.wiki title search: no page of this name')
H('CM36-0001', 'other', 'The Stolen Tardis (comic story)', 'TARDIS.wiki: a 1979 DWM backup comic set on Gallifrey with Plutar; no Fourth Doctor')
for bid in ['V2-FOURTH-0585', 'V2-FOURTH-0586']: H(bid, 'other', 'Beige Planet Mars (novel)', 'TARDIS.wiki: a Virgin New Adventures novel with Bernice Summerfield and Jason Kane; not a Fourth Doctor story')
H('row1310', 'nosetting', 'Breadcrumbs (short story)', 'TARDIS.wiki: the Doctor tracks signals around the universe; no year')
H('P31-0616', 'nosetting', 'The Not-So-Sinister Sponge (short story)', 'TARDIS.wiki: the first of four linked Special Occasions stories; an uninhabited confectionery planet; no year')
H('P31-0623', 'nosetting', 'Do You Love Anyone Enough? (short story)', 'TARDIS.wiki: the Doctor and Romana watch the end of the universe; no place or year')
H('V2-FOURTH-0625', 'nosetting', 'Better Watch Out, Better Take Care (short story)', 'TARDIS.wiki: the third Special Occasions story; no setting on the page')
H('P31-0631', 'nosetting', 'Playing with Toys (short story)', 'TARDIS.wiki: the fourth Special Occasions story, relaxing in the TARDIS; no year')
H('P31-0629', 'nosetting', 'Better Watch Out, Better Take Care (short story)', 'TARDIS.wiki: the third Special Occasions story; no setting on the page')
H('V2-FOURTH-0641', 'nosetting', 'Throwback: The Soul of a Cyberman (comic story)', 'TARDIS.wiki: the planet Mondaran under Cyberman rule; no year')
H('V2-FOURTH-0643', 'nosetting', 'The Invisible Man (comic story)', 'TARDIS.wiki: a Tales from the TARDIS adaptation of H. G. Wells narrated by the Fourth Doctor; no story setting')
H('V2-FOURTH-0644', 'none', 'Untitled 0023', 'TARDIS.wiki title search: no page of this name')
H('V2-FOURTH-0645', 'nosetting', 'The First Men in the Moon (comic story)', 'TARDIS.wiki: a Tales from the TARDIS adaptation of H. G. Wells narrated by the Fourth Doctor; no story setting')
H('CM36-0002', 'nosetting', "Dr. Who's Time Tales (comic series)", 'TARDIS.wiki: a Doctor Who Weekly feature of reformatted Marvel strips introduced by the Fourth Doctor; no single setting')
H('V2-FOURTH-0676', 'nosetting', 'Star Death (comic story)', 'TARDIS.wiki: the early Time Lord civilisation at the time of Rassilon and Omega (DWM 1981); no year')
H('V2-FOURTH-0706', 'nosetting', 'Season 17', 'TARDIS.wiki title search: Season 17 is a season, not a story')
H('V2-FOURTH-0711', 'none', 'Child of Darkness', 'TARDIS.wiki title search: no page of this name')
H('V2-FOURTH-0745', 'nosetting', 'Whotopia: The Ultimate Guide to the Whoniverse (reference book)', 'TARDIS.wiki: a reference book; no story setting')
H('GL03-0011', 'none', 'The Hartlewick Horror', 'TARDIS.wiki title search: no page of this name')

for bid, pg, f in [('row1269', 'The Genesis Chamber (audio story)', 'a 2016 Philip Hinchcliffe Presents audio with Leela; no setting year on the page'), ('row1460', 'Night of the Vashta Nerada (audio story)', 'the planet Funworld, a theme world under construction; no in-story year'), ('row1474', 'The Dying Breed (audio story)', 'the Lupari homeworld, a kingdom in disarray; no in-story year'), ('V2-FOURTH-0341', 'Hamlet (short story)', 'a Shakespeare Notebooks transcript featuring a representation of the Fourth Doctor; an in-universe document with no story year'), ('row1321', 'Waiting for Gadot (audio story)', 'a Short Trips subscriber download; no year on the page'), ('row1673', 'Plague World (audio story)', 'an audio adaptation of a 1982 Annual comic; no in-story year (1982 is the publication year)'), ('P31-0928', 'The Clanging Chimes of Doom (short story)', "Prince Tarvick's ship Valentine is hit by warp torpedoes; no year"), ('V2-FOURTH-0695', "On Through the 80's! (TV story)", 'a 1980 Prime Computers advert mini-episode; no in-story setting or year (1980 is the release year)'), ('V2-FOURTH-0704', "Step Into the 80's! (TV story)", 'a 1979 Prime Computers advert mini-episode; no in-story setting or year (1979 is the release year)'), ('V2-FOURTH-0728', 'The Introduction (TV story)', 'the opening scene of the 2003 documentary The Story of Doctor Who with Jon Culshaw as the Fourth Doctor; no story setting'), ('row1215', 'Exploration Earth: The Time Machine (audio story)', 'the plot sends the TARDIS back about 4,500 million years; the page gives no calendar year')]:
    H(bid, 'nosetting', pg, 'TARDIS.wiki: ' + f)
for bid, pg, f in [('row409', 'Island of the Fendahl (audio story)', 'an Eighth Doctor audio'), ('P31-0524', 'Einstein and the Doctor (short story)', 'a Thirteenth Doctor story'), ('P31-0524/r226Four', 'Einstein and the Doctor (short story)', 'a Thirteenth Doctor story'), ('V2-FOURTH-0355', 'The Doctor Who History Tour Number Nine (comic story)', 'a Sixth Doctor comic'), ('V2-FOURTH-0389', 'Doomcloud (comic story)', 'a Third Doctor comic'), ('V2-FOURTH-0398', 'Who is the Stranger (comic story)', 'a Third Doctor comic'), ('V2-FOURTH-0407', 'The Amateur (comic story)', 'a Third Doctor comic'), ('V2-FOURTH-0408', 'The Magician (comic story)', 'a Third Doctor comic'), ('V2-FOURTH-0410', 'The Wanderers (comic story)', 'a Third Doctor comic'), ('MD-4-50th', 'The Day of the Doctor (TV story)', 'an Eleventh Doctor story (the Fourth Doctor is the Curator)'), ('MD-4-50th/r451Four', 'The Day of the Doctor (TV story)', 'an Eleventh Doctor story (the Fourth Doctor is the Curator)'), ('V2-FOURTH-0589', 'Telling Tales (short story)', 'a Sixth Doctor story')]:
    H(bid, 'other', pg, 'Tardis Wiki dump: the page of this title is ' + f + ', so it is not the setting of this Fourth Doctor beat (title clash or reprint)')

GENERIC_PLACE = re.compile(r'^(unnamed|unknown|unspecified|various|space|outer space|deep space|earth|the tardis)\b', re.I)
def norm(s): return re.sub(r'\s+', ' ', (s or '').lower().replace('’', "'").replace('&', 'and')).strip()
def date_placeholder(b):
    lab = (b.get('yearLabel') or '').lower()
    return 'inferred' in lab or 'interpolated' in lab or 'placeholder' in lab
def place_placeholder(b):
    loc = (b.get('location') or '').lower()
    return loc.startswith('unknown location') or 'inferred' in loc or 'placeholder' in loc

GZ = {r['place'].strip().lower(): (float(r['band']), float(r['y'])) for r in csv.DictReader(open(D + 'gazetteer_v1.csv', encoding='utf-8-sig'))}

# Follow-up rulings (The Dude, 23 Dec 2026): 20:28 "Don't assume a planet is alien just because you don't recognise it. There are tests."; 20:29 "parallel universe is a valid band".
# The tests are in docs/build_guide_general.md 3.2.1 (evidence for human / alien) and 3.1 ("Assume people are human unless the evidence says otherwise"); the dump pages hold only an infobox line, so a planet with no alien evidence is human (band 11).
import zlib
def yfor(band, key):
    f = zlib.crc32(key.encode('utf-8')) % 80 / 100.0
    return round(band + 0.1 + f, 3) if band >= 0 else round(band - 0.1 - f, 3)
EARTH = {  # beat id: (place text, band)
 'P31-1210': ('Papua New Guinea', 6), 'P31-0643': ('UNIT HQ, United Kingdom', 4), 'row167': ('Ongud', 6), 'CM03-0091': ('Station 5, Yorkshire, England', 3), 'row137': ('Ravencliff, Kent, England', 2),
 'P31-0996': ('Callahuanca', 6), 'row147': ('Calcutta, India', 6), 'row152': ('SS Maycrest, Atlantic Ocean', 6), 'P31-1238': ('Charing Cross Road, London', 1), 'P31-1202': ('Israel', 6),
 'V2-FOURTH-0298': ('London, England (Victorian era)', 1), 'row1739': ('New York, United States', 6), 'row143': ('England', 3), 'CM03-0114': ('Bayscroft, England', 3), 'row121': ('Newstead Abbey, England', 3),
 'P31-0924': ('St Albans, England', 2), 'P31-1025': ('West Berlin, Germany', 5), 'V2-FOURTH-0619': ('Post office, Ganymede', 10), 'V2-FOURTH-0756': ('United States of America', 6),
 'P31-1005': ('Maine, United States', 6), 'P31-1017': ('Cape Helles, Gallipoli, Turkey', 5), 'P31-0690': ('England', 3),
 'P31-1792': ('Memory TARDIS', -3), 'V2-FOURTH-0615': ("The Doctor's TARDIS, outside the Universe", -3),
 'row126': ('Purgatory 12, E-Space', -2), 'row129': ("The Engineer's planet ship, E-Space", -2), 'P31-0820': ('The Structure, E-Space', -2)}
PLANET = {  # beat id: (planet, class, why)
 'P31-0636': 'Lexoptera', 'P31-0636/r145Four': 'Lexoptera', 'P31-0638': 'Tyrano', 'row166': 'Gakoria', 'CM04-0011': 'Skarol', 'P31-0641': 'Peugross', 'CM04-0013': 'Metalupiter', 'CM04-0014': 'Vona', 'row1469': 'Systalzyn',
 'row1346': 'Muir', 'P31-0648': 'Tantalogus', 'V2-FOURTH-0278': 'Shem', 'row1671': 'Shem', 'P31-0649': 'Pendor', 'CM04-0017': 'Zorka', 'row113': 'Chaldera', 'row157': 'Kaerula', 'V2-FOURTH-0381': 'Kaerula', 'row158': 'Kaerula',
 'CM04-0018': 'Xaboi', 'P31-0651': 'Zed', 'P31-0652': 'Valeria', 'P31-0654': 'Vandelan', 'V2-FOURTH-0639': 'Koblos', 'V2-FOURTH-0640': 'Neto', 'V2-FOURTH-0656': 'Deneb III', 'P31-0658': 'Xiter',
 'V2-FOURTH-0548': 'Vyga III', 'V2-FOURTH-0698': 'Karn', 'P31-0639': 'Zotto'}
ALIEN_BY_EVIDENCE = {'P31-0639': 'the setting is another galaxy (the Zaurus galaxy): alien by evidence rule 2'}
def override(bid, field, pageset):
    """-> (location text, y, key, basis) for a held place, or None"""
    if field != 'place': return None
    if bid in EARTH:
        t, band = EARTH[bid]
        if band == -2: return (t, -2.5, 'e-space', 'pocket universe band -2 (E-Space, y -2.5 as in the build guide)')
        if band == -3: return (t, yfor(-3, t), t.lower(), 'vortex and dimensions band -3 (TARDIS-only setting)')
        return (t, yfor(band, t), t.lower(), 'Earth/solar-system band %d from the wiki wording (docs/build_guide_general.md spatial bands)' % band)
    if bid in PLANET:
        pl = PLANET[bid]; k = pl.lower().replace(' iii', ' 3').replace(' ii', ' 2').replace(' iv', ' 4')
        if k in GZ: band, y = GZ[k]; return ('%s (%s planet)' % (pl, 'human' if band == 11 else 'alien'), y, k, 'planets list / gazetteer: band %d' % int(band))
        if bid in ALIEN_BY_EVIDENCE: return ('%s (alien planet)' % pl, yfor(12, pl), k, 'band 12: ' + ALIEN_BY_EVIDENCE[bid])
        return ('%s (human planet by default)' % pl, yfor(11, pl), k, 'band 11: no alien evidence on the page (guide 3.2.1 tests), so the planet is human by default (guide 3.1 "assume people are human unless the evidence says otherwise")')
    return None

ACTIONS = {}
OWNER = 'Owner ruling (The Dude, 23 Dec 2026 19:47): wiki is better than placeholder'

BADWORD = re.compile(r'\b(unknown|unspecified|unnamed|future|past|present|various|alternate|timeline|primeval|prehistoric|era|c|ca|circa|late|early|mid|the)\b', re.I)
def place_proposal(text, multi=False, note=''):
    """an unambiguous single place that the gazetteer can band: (location text, y, key) or None. Not a multi-setting page (';', 'and', '&', '/'), no digits or time words left in the place text."""
    if multi or not text or re.search(r';|\band\b|&|/', note or text): return None
    if not re.fullmatch(r"[A-Za-z][A-Za-z'.\- ()]*(, [A-Za-z][A-Za-z'.\- ()]*){0,3}", text) or any(BADWORD.search(x) for x in text.split(',')): return None
    parts = [x.strip() for x in text.split(',') if x.strip()]
    for pt in parts:
        k = re.sub(r'\s*\(.*?\)', '', pt).strip().lower()
        if k in GZ: return (text, GZ[k][1], k)
    return None

def date_proposal(r):
    """an unambiguous single year, two consecutive years, decade or century from the dump setting field: ('year', Y) or ('range', a, b) or None.
    Follow-up (The Dude, 23 Dec 2026 20:28: "A century is a valid range"): a century is a range (early = first half, late = second half, mid = middle half, as in wiki_century_ranges_v1.py)."""
    if not r: return None
    note = r['setting note']
    if re.search(r';|&|prehistor|\bfuture\b|\bpast\b|\b(post|pre|before|after|around|circa|approx\w*)\b', note, re.I): return None
    ys = [x for x in r['years stated'].split(';') if x]; rg = [x for x in r['year ranges stated'].split(';') if x]; cn = sorted({x for x in r['century ranges stated'].split(';') if x})
    if ys and any(abs(int(y)) > 9999 for y in ys): return None
    if len(ys) == 1 and not rg and not cn: return ('year', int(ys[0]))
    if len(ys) == 2 and not rg and not cn and abs(int(ys[0]) - int(ys[1])) == 1: return ('range', min(int(ys[0]), int(ys[1])), max(int(ys[0]), int(ys[1])))
    if not ys and not cn and len(rg) == 1:
        a, b = [int(x) for x in re.fullmatch(r'(-?\d+)-(-?\d+)', rg[0]).groups()]; return ('range', a, b)
    if not ys and not rg and len(cn) == 1:
        a, b = [int(x) for x in re.fullmatch(r'(-?\d+)-(-?\d+)', cn[0]).groups()]
        if re.search(r'\bearly\b', note, re.I): return ('range', a, a + 49)
        if re.search(r'\blate\b', note, re.I): return ('range', a + 50, b)
        if re.search(r'\bmid\b', note, re.I): return ('range', a + 25, b - 25)
        return ('range', a, b)
    return None

def load_evidence():
    ev = {}
    for r in csv.DictReader(open(R + 'none_sweep_batch3_fourth_evidence_v1.csv', encoding='utf-8')): ev[(norm(r['story']), r['medium'])] = r
    return ev

def cohort():
    out = []
    for fn in FILES:
        for b in json.load(open(os.path.join(ROOT, 'data', fn + '.json'), encoding='utf-8'))['beats']:
            v = b['v2']
            for field in ('date', 'place'):
                if v.get(KEY[field]) == 'none' and not v.get(KEY[field] + 'Review'): out.append((b, field))
    return out

def setting_candidate(r, field):
    """what the Tardis Wiki dump setting field proposes: (year text or place text), or ''"""
    st = (r or {}).get('setting note', '')
    if field == 'date':
        parts = [x for x in [r.get('years stated', ''), r.get('year ranges stated', ''), r.get('century ranges stated', '')] if x] if r else []
        return ('year(s) ' + '; '.join(parts)) if parts else ''
    t = re.sub(r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\b', '', st)
    t = re.sub(r'\d+(st|nd|rd|th) century|\d{3}0s|(?<![\d,])\d{3,5}(?![\d,])|\b(BCE|BC|CE|AD)\b|\bearly\b|\blate\b|\bmid\b', '', t, flags=re.I)
    t = re.sub(r'\s*,\s*,', ',', t).strip(' ,;.-')
    return '' if (not t or GENERIC_PLACE.match(t)) else t

def run():
    ev = load_evidence(); out = []; qs = []
    for b, field in cohort():
        t = re.sub(r'\s*\[.*', '', b['title']); med = b['v2'].get('media') or ''
        r = ev.get((norm(t), med)); h = HAND.get(b['id'])
        stored = b['yearLabel'] if field == 'date' else b['location']
        ph = date_placeholder(b) if field == 'date' else place_placeholder(b)
        pg = r['page'] if r else ''
        ov = override(b['id'], field, None) if ph else None
        if ov:
            ACTIONS[(b['id'], field)] = (ov, 'Tardis Wiki (local dump) setting' + ('' if r else ' / TARDIS.wiki page'))
            pgx = pg or (h[1] if h else '')
            why = 'the stored value was an inferred placeholder; the wiki gives the setting "%s"; applied under the owner rulings (wiki is better than placeholder, 19:47; century/planet/parallel rulings, 20:28 and 20:29): %s; rated low (one source family)' % (ov[0], ov[3])
            out.append([b['id'], b['title'], med, field, stored[:90], 'low', DUMP + ' (setting field); one source family', pgx, why, '', 'The Dude (owner ruling, 19:47 and 20:28)']); continue
        # a dump page that belongs to another Doctor was already excluded when the evidence was built; a TARDIS.wiki 'other' page is a title clash or a misfiled story
        if h and h[0] == 'other':
            rating, src, why = 'none', TW, h[2] + '; no setting can be taken from it for this beat'
            qs.append([b, field, 'misfile or title clash', h[1] + ': ' + h[2]])
            flag = 'other Doctor'
        else:
            cand = setting_candidate(r, field) if r else ''
            hc = (h[3] if field == 'place' else h[4]) if h and h[0] == 'cand' else ''
            if r and not ph:
                rr = [dict(r)]
                rating, src, why, fl = (B8.decide_date if field == 'date' else B8.decide_place)(b, rr)
                src = DUMP + ' and TARDIS.wiki (one source family)' if rating else src
                if rating is None: rating = 'none'; why = why.replace('; left unknown for a reading', '')
                if fl or rating == 'none' and 'does not match' in why or rating == 'none' and ' not ' in why and field == 'date':
                    qs.append([b, field, 'source disagrees with a real stored value', why])
                flag = 'wiki disagrees' if (rating == 'none' and ('does not match' in why or ' not ' in why)) else ''
                if rating == 'none' and flag == '': src = DUMP + ' and TARDIS.wiki (one source family)'
                out.append([b['id'], b['title'], med, field, stored[:90], rating, src, pg, why, flag, 'sweep']); continue
            if r and ph:
                pr = None
                if field == 'date': pr = date_proposal(r)
                elif cand: pr = place_proposal(cand, False, r['setting note'])
                if pr:
                    rating, src = 'low', DUMP + ' (setting field); one source family'
                    ACTIONS[(b['id'], field)] = (pr, 'Tardis Wiki (local dump) page "%s", setting "%s"' % (pg, r['setting note']))
                    why = 'the stored value was an inferred placeholder and the Tardis Wiki page (%s) gives the setting "%s"; applied under the owner ruling (wiki is better than placeholder), rated low (one source family)' % (pg, r['setting note'])
                    out.append([b['id'], b['title'], med, field, stored[:90], rating, src, pg, why, '', 'The Dude (owner ruling, 19:47)']); continue
                if cand:
                    why = 'the stored value is an inferred placeholder; the Tardis Wiki page (%s) gives the setting "%s", which is not a single unambiguous %s that can be placed, so it is a question' % (pg, r['setting note'], 'year' if field == 'date' else 'place')
                    qs.append([b, field, 'wiki setting is ambiguous or cannot be banded', 'Tardis Wiki page %s: setting "%s"' % (pg, r['setting note'])])
                else:
                    why = 'the stored value is an inferred placeholder; the Tardis Wiki page (%s) gives %s' % (pg, ('a setting of "%s" with no usable %s' % (r['setting note'], field)) if r['setting note'] else 'no setting')
                rating, src, flag = 'none', DUMP + (' and ' + TW if h else ''), ''
                if h and h[0] != 'none': why += '; ' + h[2]
                out.append([b['id'], b['title'], med, field, stored[:90], rating, src, pg, why, flag, 'sweep']); continue
            if h:
                kind, hpg, hf, hp, hy = h
                if kind == 'cand' and hc and ph and field == 'place' and place_proposal(hc):
                    ACTIONS[(b['id'], field)] = (place_proposal(hc), 'TARDIS.wiki page "%s"' % hpg)
                    out.append([b['id'], b['title'], med, field, stored[:90], 'low', TW + '; one source family', hpg, 'the stored value was an inferred placeholder; ' + hf + '; applied under the owner ruling (wiki is better than placeholder), rated low (one source family)', '', 'The Dude (owner ruling, 19:47)']); continue
                if kind == 'cand' and hc:
                    why = 'the stored value is an inferred placeholder; ' + hf + '; proposed %s: %s, which cannot be placed unambiguously' % (field, hc)
                    qs.append([b, field, 'proposed value from the TARDIS.wiki page', hf])
                elif kind == 'cand': why = 'the stored value is an inferred placeholder; ' + hf + '; no %s on the page' % field
                else: why = ('the stored value is an inferred placeholder; ' if ph else '') + hf
                out.append([b['id'], b['title'], med, field, stored[:90], 'none', TW + ('' if kind == 'none' else ''), hpg, why, '', 'sweep']); continue
            why = 'the stored value is an inferred placeholder; no page of this title was found on the Tardis Wiki dump or on TARDIS.wiki'
            out.append([b['id'], b['title'], med, field, stored[:90], 'none', 'Tardis Wiki (local dump) and TARDIS.wiki (title search)', '', why, '', 'sweep']); continue
        out.append([b['id'], b['title'], med, field, stored[:90], rating, src, h[1], why, '', 'sweep'])
    return out, qs

def fmt_year(Y): return ('%d BCE' % -Y) if Y < 0 else ('%d CE' % Y)

def apply(out):
    beats = {b['id']: b for fn in FILES for b in json.load(open(os.path.join(ROOT, 'data', fn + '.json'), encoding='utf-8'))['beats']}
    corr = []; drop = {}
    for bid, title, med, field, stored, rating, src, page, why, flag, step in out:
        k = 'v2.' + KEY[field]; act = ACTIONS.get((bid, field)) if step.startswith('The Dude') else None
        reason = '%s: %s' % (REASON, why)
        extra = ''
        if act:
            pr, srcdesc = act; b = beats[bid]; reason = '%s; %s: %s' % (OWNER, srcdesc, why)
            if field == 'date':
                if pr[0] == 'year':
                    Y = pr[1]; new = '%s (Tardis Wiki setting; year only, midpoint used; one source family)' % fmt_year(Y)
                    corr += [[bid, 'year', json.dumps(Y + 0.5), reason]]
                else:
                    a_, b_ = pr[1], pr[2]; new = '%s to %s (Tardis Wiki setting: a range, midpoint plotted; one source family)' % (fmt_year(a_), fmt_year(b_))
                    corr += [[bid, 'year', json.dumps((a_ + b_) / 2), reason], [bid, 'v2.yearFrom', json.dumps(a_), reason], [bid, 'v2.yearTo', json.dumps(b_), reason], [bid, 'v2.datePrecision', json.dumps('range'), reason]]
                corr += [[bid, 'yearLabel', json.dumps(new), reason], [bid, 'v2.dateBeforeCorrection', json.dumps(b['yearLabel']), reason], [bid, 'dateConfidence', json.dumps('low'), reason],
                         [bid, 'v2.dateStatus', json.dumps('sourced: Tardis Wiki setting (one source family)'), reason], [bid, 'v2.dateSource', json.dumps('%s; replaces the inferred placeholder %s' % (srcdesc, b['yearLabel'])), reason]]
                drop.setdefault(bid, set()).update({'year-placeholder', 'year-inferred'})
                extra = ' The placeholder date "%s" is replaced by "%s" (kept in v2.dateBeforeCorrection).' % (b['yearLabel'], new)
            else:
                loc, y, key = pr[:3]; newloc = '%s (Tardis Wiki setting)' % loc
                corr += [[bid, 'location', json.dumps(newloc), reason], [bid, 'y', json.dumps(y), reason], [bid, 'v2.locationBeforeCorrection', json.dumps(b['location']), reason], [bid, 'locationConfidence', json.dumps('low'), reason],
                         [bid, 'v2.locationStatus', json.dumps('sourced: Tardis Wiki setting (one source family)'), reason], [bid, 'v2.locationSource', json.dumps('%s; replaces the inferred placeholder; y from the gazetteer (%s)' % (srcdesc, key)), reason]]
                drop.setdefault(bid, set()).update({'placeholder-location', 'transit-default-unverified'})
                extra = ' The placeholder place "%s" is replaced by "%s" (kept in v2.locationBeforeCorrection); y %s from the gazetteer.' % (b['location'], newloc, y)
        note = '%s: looked at %s (%s); %s; %s.%s%s Step: %s.' % (LOOKED, src, 'one source family, so medium is the most it can give' if rating == 'medium' else 'rated ' + rating, why, 'the stored value was replaced' if act else 'the stored value was not changed', extra, ' Flagged: the source disagrees with the stored value, listed for a separate decision.' if flag == 'wiki disagrees' else '', step)
        corr += [[bid, k, json.dumps(rating), reason], [bid, k + 'Review', json.dumps(note), reason]]
    for bid, dr in drop.items():
        fl = [f for f in (beats[bid].get('flags') or []) if f not in dr]
        corr.append([bid, 'flags', json.dumps(fl), '%s: stale placeholder tags removed' % OWNER])
    return corr

if __name__ == '__main__':
    out, qs = run()
    with open(R + 'none_sweep_batch3_fourth_decisions_v1.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beat id', 'story', 'medium', 'field', 'stored value before', 'rating', 'source family', 'page', 'finding', 'flag', 'step']); w.writerows(out)
    corr = apply(out)
    with open(D + 'beat_corrections_v1.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f, lineterminator='\n').writerows(corr)
    qp = os.environ.get('NS_QUESTIONS', '/home/claude/questions/ns3_questions.csv')
    with open(qp, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['PR', 'Doctor file', 'BT ID', 'legacy beat id', 'title', 'field', 'stored place', 'stored date label', 'question or finding', 'raised by'])
        seen = set()
        for b, field, kind, txt in qs:
            if kind.startswith('misfile') and (b['id'], kind) in seen: continue
            seen.add((b['id'], kind)); w.writerow(['', 'Doctor file 04', b['v2'].get('btId', ''), b['id'], b['title'], field, b['location'][:90], (b.get('yearLabel') or '')[:90], kind + ': ' + txt, 'None sweep batch 3 (Clive, 23 Dec 2026)'])
    import collections
    c = collections.Counter((r[3], r[5]) for r in out)
    print(len(out), 'decisions;', len(corr), 'correction rows;', dict(sorted(c.items())), '; questions', len(qs))
