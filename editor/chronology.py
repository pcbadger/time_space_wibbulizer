"""Owner's 17 December timeline. Shared by the builder, editor and preview.

Defaults are applied once per clean source snapshot. Replay explicit edits last,
including false and null. No catalogue position is changed.
"""
from collections import defaultdict
import json
import re

LOOM = 'V2-FIRSTD-0002'
RETIRED = 'V2-FIRSTD-0003'
WAR = 'GL-WAR-09'
TRIAL = 'GL-02-03'
CALL = 'GL-11-CALL'
SIXTEEN = 'GL-15-16'
RETURN = 'GL-16-RETURN'
# Chronological order, dataset, start and end (shared IDs are intentional).
REGISTRY = {
    'fugitive': (13, None, LOOM),
    '1': (1, LOOM, '28b'), '2': (2, '29', TRIAL),
    '3': (3, '53', '76c-unit2'), '4': (4, '77a', '117d'),
    '5': (5, '118', '137'), '6': (6, '138', '146'),
    '7': (7, '147', '162'), '8': (8, '162b-8', '165'),
    'war': (9, '166', WAR), '9': (9, WAR, '179b2'),
    '10': (10, 'V2-TENTHD-0549', '215c'), '11': (11, '216a1', '252b'),
    '12': (12, '253b', '282b2'), '13': (13, '284', '305e'),
    '14': (14, '302a', '304b/c'), '15': (15, '304a/r10Fift', '317d'),
    '16': (16, SIXTEEN, RETURN)
}
LABELS = {k: (k + {'1':'st','2':'nd','3':'rd'}.get(k,'th') if k.isdigit()
              else k.title()) + ' Doctor' for k in REGISTRY}
KEY = {v:k for k,v in LABELS.items()}
RANK = {k:i for i,k in enumerate(REGISTRY)}
SOURCES = {TRIAL:'49b', WAR:'168d', CALL:'252a2', SIXTEEN:'317d', RETURN:'317d'}
MOVES = {'256c':'1', '304b/c':'14', '304b/c-2':'15'}
TAGS = ('regen','flashback','flashforward','spinoff','variant')
CHECKS = ('v2.multiDoctorStory','v2.multiDoctorBeat','v2.variantDoctor','v2.fixedAnchor')
STORY = ('v2.multiDoctorStory','v2.mainDoctor')
CLASSES = ('spinoff','divergentTimeline','companionOnly','apocryphal')
CLASSFIELDS = ('branchId',) + tuple('v2.cls_'+k for k in CLASSES)   # beat-level branch and class overrides: 'true'/'false'/'unknown' or None for automatic
EXTRA = CHECKS + ('v2.mainDoctor','v2.doctorsPresent','v2.boundary') + tuple('flags.'+k for k in TAGS)
# Only screen rows for these exact titles participate. Adaptations stay independent.
MULTI = {
    'The Three Doctors': ('3','1 2 3'), 'The Five Doctors': ('5','1 2 3 4 5'),
    'The Two Doctors': ('6','2 6'), 'Dimensions in Time': ('7','1 2 3 4 5 6 7'),
    'Time Crash': ('10','5 10'), 'The Day of the Doctor': ('11','1 2 3 4 5 6 7 8 war 9 10 11 12'),
    'Fugitive of the Judoon': ('13','13 fugitive'), 'Twice Upon a Time': ('12','1 12'),
    'The Giggle': ('14','14 15'), 'The Reality War': ('15','13 15')
}
LEADS = dict(zip(('The Tenth Planet','The War Games','Planet of the Spiders','Logopolis',
    'The Caves of Androzani','Time and the Rani','The Movie','The Night of the Doctor',
    'The Parting of the Ways','The End of Time','The Time of the Doctor','The Power of the Doctor'),
    '1 2 3 4 5 7 8 8 9 10 11 13'.split()))
LEADS.update({t:v[0] for t,v in MULTI.items()})
REGEN = set('MD-1-TUAT-4 28b V2-SECOND-0397 76c-unit2 V2-FOURTH-0212 117d V2-FIFTHD-0411 137 V2-SIXTHD-0002 146 147 162 162b-8 165 166 179b2 V2-TENTHD-0549 215c 215d-11 252b 252c-12 282b2 282c-13 305e 300e-14 304b/c 303d-15 317d'.split()) | {TRIAL, WAR, SIXTEEN}


def filename(key):
    return 'doctor_%02d.json' % REGISTRY[key][0]


def tag(b, name, enabled):
    flags = b.setdefault('flags', [])
    if enabled and name not in flags:
        flags.append(name)
    if not enabled and name in flags:
        flags.remove(name)


def new_beat(source, key, owner, title, footnote=False):
    # Inherit coordinates only, never a cast, story key, order or flags by accident.
    b = {k:source[k] for k in ('year','yearLabel','y','location','transit') if k in source}
    media = 'untelevised' if footnote else 'tv'
    b.update(id=key, doctor=LABELS[owner], title=title, category=media, flags=[media],
             era='Footnote' if footnote else source.get('era','TV'),
             v2=dict(sourceIds=[source['id']], generatedFrom=source['id'],
                     media='Footnote' if footnote else 'TV', placement='deliberate',
                     dateSource='Proxy from '+source['id'], dateStatus='inferred',
                     locationSource='Proxy from '+source['id'], locationStatus='inferred'))
    return b


def initialize(docs):
    if 'doctor_01.json' not in docs:
        return
    beats = [b for d in docs.values() for b in d['beats']]
    ids = {b['id']:b for b in beats}
    if LOOM not in ids:  # Small, independent test catalogues.
        return
    if len(ids) != len(beats):
        raise ValueError('Duplicate input beat ID')
    if docs['doctor_01.json'].get('timelineRevision') == 1:
        if RETIRED in ids or not SOURCES.keys() <= ids.keys():
            raise ValueError('Incomplete timeline migration')
        return
    if ids.keys() & SOURCES.keys():
        raise ValueError('Generated ID collision')
    for key in [LOOM, RETIRED, *MOVES, *SOURCES.values()]:
        if key not in ids:
            raise ValueError('Missing source '+key)
    if 'doctor_16.json' in docs:
        raise ValueError('Review existing Doctor 16 before migration')
    docs['doctor_16.json'] = dict(doctorIndex=16, doctor=LABELS['16'], datasetType='conformed', beats=[])
    for key,owner,title,foot in [
        (TRIAL,'2','The War Games',False),
        (WAR,'war','The Day of the Doctor',False),
        (CALL,'11','Deep Breath',False),
        (SIXTEEN,'16','The Reality War',False),
        (RETURN,'16','Doctor Who Will Return',True)]:
        b = new_beat(ids[SOURCES[key]],key,owner,title,foot)
        ids[key] = b
        docs[filename(owner)]['beats'].append(b)
    for key,lab in ((TRIAL,'2nd/3rd Doctor Regeneration'),(WAR,'War/9th Doctor Regeneration'),(CALL,'Phone call from Trenzalore'),(SIXTEEN,'15th/16th Doctor Regeneration')):
        ids[key]['v2']['sceneLabel'] = lab   # bracket text is a scene label, not part of the story title (The Dude, 18 Dec 2026)
    ids[CALL].update(friends='Clara Oswald', event='The Eleventh Doctor calls Clara.')
    ids[TRIAL]['v2'].update(mainDoctor='2', doctorsPresent=['2','3'], sharedWith=LABELS['3'])
    ids[WAR]['era'] = 'Footnote'  # a second scene of the story, but part of its narrative, so TV and not untelevised (The Dude, 24 Dec 2026, 15:38)
    ids[WAR]['v2'].update(sceneRole='narrative', mainDoctor='war', doctorsPresent=['war','9'], sharedWith=LABELS['9'])
    ids[SIXTEEN]['v2'].update(mainDoctor='15', doctorsPresent=['15','16'])
    ids[RETURN].update(yearLabel='Undated · terminal proxy', location='Unknown', transit=None)
    ids[RETURN]['v2']['placement'] = 'default'
    ids[LOOM].update(title='The Doctor is Loomed', note='Fight me IRL')
    ids[LOOM]['v2'].update(mainDoctor='1', originalTitle='Lungbarrow')
    for key,owner in MOVES.items():
        b = ids[key]
        b['v2']['previousDoctor'] = b['doctor']
        b['doctor'] = LABELS[owner]
        if 'series' in b:
            b['series'] = b['doctor']
    ids['256c']['v2'].update(doctorsPresent=['1'], multiDoctorBeat=False)
    ids['256c']['event'] = 'Clara meets the young First Doctor in the barn on Gallifrey.'
    tag(ids['168d'],'regen',False)
    ids['168d'].pop('isRegen',None)
    groups = defaultdict(list)
    for doc in docs.values():
        doc['timelineRevision'] = 1
        marked = {b['v2']['masterRow'] for b in doc['beats'] if b.get('v2',{}).get('masterRow')
                  and (b['v2'].get('multiDoctorStory') or 'multi-doctor' in b.get('flags',[]))}
        for b in doc['beats']:
            k = b['id']
            if k == RETIRED:
                continue
            who = KEY[b['doctor']]
            groups[who].append(b)
            v = b.setdefault('v2',{})
            if 'multi-doctor' in b.get('flags',[]) or v.get('masterRow') in marked:
                v['multiDoctorStory'] = True
                tag(b,'multi-doctor',False)
            if k in REGEN:
                tag(b,'regen',True)
            if k in ('145a','145b','145d3','V2-SIXTHD-0237'):
                tag(b,'flashforward',True)
                tag(b,'flashback',True)
            if k == CALL:
                tag(b,'flashforward',True)
            if k == '256c' or k in ('278a','278b','278c','278d'):
                tag(b,'flashback',True)
            if k in ('162','162a-8','162b-8','163','V2-SEVENT-0571'):
                v['originalTitle'] = b['title']
                b['title'] = re.sub(r'^Doctor Who(?:: The Movie)?','The Movie',b['title'])
            if b.get('category') in ('tv','mini') and k not in SOURCES:
                name = b['title'].split(' (')[0].split(': Special Edition')[0]
                if name == 'Bad Wolf / The Parting of the Ways':
                    name = 'The Parting of the Ways'
                for title, lead in LEADS.items():
                    if name.casefold() == title.casefold():
                        v.update(mainDoctor=lead, timelineStory='screen/'+title)
                        if title in MULTI and who in MULTI[title][1].split():
                            v['multiDoctorStory'] = True
                        break
            if v.get('multiDoctorStory') or 'regen' in b.get('flags',[]):
                v.setdefault('mainDoctor',None)  # Unresolved ownership uses the current Doctor.
        doc['beats'] = []
    for who,(_,start,end) in REGISTRY.items():
        seq = groups[who]
        if who == '1':
            # A missing slot is not evidence for placing a beat after all of TV.
            # Preserve the catalogue locations of unplaced records and order
            # the placed subsequence by its existing personal order.
            ordered = iter(sorted((b for b in seq if b.get('mainlineOrder') is not None),
                                  key=lambda b:b['mainlineOrder']))
            seq[:] = [next(ordered) if b.get('mainlineOrder') is not None else b for b in seq]
        def place(key, pos):
            b = ids[key]
            seq.remove(b)
            seq.insert(pos,b)
        if start and ids[start]['doctor'] == LABELS[who]:
            place(start,0)
            ids[start]['v2']['boundary'] = 'start'
        if ids[end]['doctor'] == LABELS[who]:
            place(end,len(seq))
            ids[end]['v2']['boundary'] = 'end'
        if who == '1':
            place('256c',1)
        if who == '11':
            place(CALL,len(seq)-2)
        if who == '15':
            place('304b/c-2',1)
        # Opening cameos can precede the first full adventure.
        incoming = {'2':'V2-SECOND-0397','3':None,'4':'V2-FOURTH-0212',
                    '5':'V2-FIFTHD-0411','6':'V2-SIXTHD-0002','11':'215d-11',
                    '12':'252c-12','13':'282c-13','14':'300e-14','15':'303d-15'}
        if incoming.get(who):
            place(incoming[who],0)
        if who == '15':
            place('303d-15/r2Fift',1)
        for i,b in enumerate(seq,1):
            v = b['v2']
            if v.get('boundary'):
                v['fixedAnchor'] = True
            v['timelineBase'] = i
            if 'mainlineOrder' in b:
                v['priorPersonalOrder'] = b.pop('mainlineOrder')
        docs[filename(who)]['beats'].extend(seq)


def read_docs(root):
    docs = {p.name:json.loads(p.read_text(encoding='utf-8-sig'))
            for p in sorted((root/'data').glob('doctor_[0-9][0-9].json'))}
    initialize(docs)
    return docs


def permissions(b):
    who = b.get('who')
    other = b.get('v2.mainDoctor') not in (None, '', who)
    present = b.get('v2.doctorsPresent')
    fixed = b.get('v2.fixedAnchor') or b.get('v2.boundary')
    flash = b.get('flags.flashback') or b.get('flags.flashforward')
    guest = other and (b.get('v2.multiDoctorStory') or b.get('flags.regen') or flash)
    absent = present is not None and not any(x in REGISTRY for x in present)
    b['outside'] = bool(not fixed and (absent or guest))
    b['gold'] = bool(fixed or (not b['outside'] and not flash and
                              (b.get('fullTV') or (b.get('flags.regen') and not other))))


def expand(beats, edits):
    """Resolve only explicit screen families or identical local catalogue keys."""
    plans = {k:dict(fields) for k,fields in edits.items()}
    for key, fields in edits.items():
        b = beats[key]
        for field,value in fields.items():
            if field in CHECKS or field.startswith('flags.'):
                if type(value) is not bool:
                    raise ValueError('Expected checkbox for '+field)
            if field.startswith('v2.cls_') and value not in (None,'true','false','unknown'):
                raise ValueError('Class override must be true, false, unknown or automatic')
            if field == 'branchId' and value is not None and (not isinstance(value,str) or not value.strip() or value != value.strip()):
                raise ValueError('Branch must be a branch ID or none')
            if field == 'v2.cls_apocryphal' and value == 'true':
                raise ValueError('Apocryphal yes is not selectable until The Dude approves the display-without-connecting rendering')
            if field == 'v2.cls_divergentTimeline' and value == 'false' and (fields.get('branchId',b.get('branchId')) or any(p.get('storyId') and p.get('storyId')==b.get('storyId') and plans.get(k,{}).get('branchId',p.get('branchId')) for k,p in beats.items())):
                raise ValueError('Divergent timeline cannot be false while the beat is on a branch')
            if field == 'v2.mainDoctor' and value is not None and value not in REGISTRY:
                raise ValueError('Unknown main Doctor')
            if field == 'v2.doctorsPresent' and value is not None:
                if not isinstance(value,list) or any(x not in REGISTRY and x != 'variant' for x in value):
                    raise ValueError('Unknown Doctor in cast')
            if field == 'v2.boundary' and value not in (None,'start','end'):
                raise ValueError('Unknown boundary')
            if field in STORY and b.get('family'):
                for k,peer in beats.items():
                    if peer.get('family') == b['family']:
                        target = plans.setdefault(k,{})
                        if target.setdefault(field,value) != value:
                            raise ValueError('Conflicting edits for the same story')
        role = fields.get('v2.boundary')
        if role:
            plans[key]['v2.fixedAnchor'] = True
            for k,peer in beats.items():
                if k != key and peer['group']==b['group'] and peer.get('v2.boundary')==role:
                    if plans.get(k,{}).get('v2.boundary'):
                        raise ValueError('Two boundaries of the same kind')
                    plans.setdefault(k,{})['v2.boundary'] = None
                    plans[k]['v2.fixedAnchor'] = False
    return plans


def validate(beats):
    bounds = {}
    for b in beats.values():
        role = b.get('v2.boundary')
        if not role:
            continue
        pair = (b['who'],role)
        if pair in bounds or not b.get('v2.fixedAnchor') or b['slot'] is None:
            raise ValueError('Each boundary must be unique and fixed')
        bounds[pair] = b
    if LOOM not in beats:
        return
    if ('fugitive','start') in bounds or ('fugitive','end') in bounds or ('9','start') in bounds:
        raise ValueError('Shared boundaries are set on First and War respectively.')
    for who in REGISTRY:
        for role in ('start','end'):
            if (who,role) in [('fugitive','start'),('fugitive','end'),('9','start')]:
                continue
            if (who,role) not in bounds:
                raise ValueError('Choose a replacement '+role+' for '+LABELS[who])
    for b in beats.values():
        who, pos = b['who'], b['slot']
        if not who or pos is None:
            continue
        lo,hi = bounds.get((who,'start')),bounds.get((who,'end'))
        b['first'] = lo['id'] if lo else b['first']
        b['last'] = hi['id'] if hi else b['last']
        if lo and hi and lo['slot'] >= hi['slot']:
            raise ValueError('Start must precede end')
        if b['outside']:
            continue
        if ((lo and b is not lo and pos <= lo['slot']) or (hi and b is not hi and pos >= hi['slot'])
                or (who == '9' and pos <= 0)):
            raise ValueError(b['id']+' would cross a Doctor boundary')
    # The same event can be the end of one life and the start of another.
    for owner,role,other,side in [('1','start','fugitive','end'),('war','end','9','start')]:
        bounds[other,side] = bounds[owner,role]
    return bounds


def apply_field(raw, field, value):
    if field.startswith('flags.'):
        tag(raw,field[6:],value)
    elif field.startswith('v2.'):
        if value is None:
            raw['v2'].pop(field[3:],None)
        else:
            raw['v2'][field[3:]] = value
        if field in ('v2.dateRating', 'v2.placeRating'):
            raw['v2'].pop(field[3:] + 'Basis', None)   # a rating set by hand is no longer a migrated value
    else:
        raw[field] = value
