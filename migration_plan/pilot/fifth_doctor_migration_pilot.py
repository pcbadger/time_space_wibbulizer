#!/usr/bin/env python3
"""Read-only Fifth Doctor story identity triage; stdlib only.

Usage: python fifth_doctor_migration_pilot.py eyespider_complete_adventures.csv doctor_05.json --out audit_out
This does not modify either input, the repository, or any legacy ID.
"""
import argparse, csv, hashlib, json, re
from collections import Counter, defaultdict
from pathlib import Path

TITLE_EXCEPTIONS = {'the man from doct(or)', 'the man who (nearly) killed christmas'}
SOURCE_MARKER = re.compile(r'annual|decalog|short trips|yearbook|quiz book|storybook|comic|titan|novella|target|anniversary|life science|zodiac|scientific secrets|adventures in history', re.I)
ANNOTATION = re.compile(r'\([^()]*\)|\[[^\[\]]*\]')
PART = re.compile(r'\(part\s+(one|two|three|four|five|\d+)\)', re.I)

def normalize(title):
    original = title or ''
    instalment = PART.findall(original)
    annotations = ANNOTATION.findall(original)
    work = original if original.casefold() in TITLE_EXCEPTIONS else ANNOTATION.sub(' ', original)
    work = re.sub(r'^doctor who and\s+', '', work, flags=re.I)
    key = re.sub(r'[^a-z0-9]+', '', work.casefold())
    return {'key': key, 'annotations': annotations, 'instalments': instalment, 'original': original}

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def audit(csv_path, json_path):
    with open(csv_path,encoding='utf-8-sig',newline='') as f: refs=list(csv.DictReader(f))
    with open(json_path,encoding='utf-8') as f: dataset=json.load(f)
    beats=dataset['beats']
    if len({(i,b.get('id')) for i,b in enumerate(beats)})!=len(beats): raise ValueError('Crosswalk key collision')
    eligible=[(i,r) for i,r in enumerate(refs, start=2) if r.get('doctor')=='Fifth Doctor' and r.get('title','').strip() and r.get('source')!='Unseen adventures and other footnotes']
    idx=defaultdict(list)
    for rowno,r in eligible:
        idx[normalize(r['title'])['key']].append({'csv_row':rowno,'title':r['title'],'publication':r['Publication'],'source':r['source'],'anchor_id':r['anchor_id']})
    out=[]
    for ordinal,b in enumerate(beats):
        title=b.get('title',''); n=normalize(title); v2=b.get('v2') or {}; media=v2.get('media') or ''
        matches=idx.get(n['key'],[])
        warnings=[]
        if any(SOURCE_MARKER.search(a) for a in n['annotations']):warnings.append('SOURCE_ANNOTATION')
        if 'footnote' in media.casefold() or 'scene in another' in media.casefold():warnings.append('FOOTNOTE_BEAT')
        if b.get('category')=='novel' and media.casefold() in ('short story','comic','audio'):warnings.append('MEDIA_CATEGORY_MISMATCH')
        if '/' in ANNOTATION.sub(' ',title):warnings.append('UNRESOLVED_SLASH')
        status='A' if not matches else 'B' if warnings else 'LEDGER'
        out.append({'queue':status,'legacy_dataset':'data/doctor_05.json','legacy_ordinal':ordinal,'legacy_id':b.get('id'),
          'doctor':b.get('doctor'),'raw_title':title,'normalized_title':n['key'],'annotations':n['annotations'],
          'category':b.get('category'),'detailed_media':media,'warnings':warnings,'reference_candidates':matches,
          'location':b.get('location'),'year_label':b.get('yearLabel'),'event':b.get('event'),
          'decision':'PENDING_REVIEW','new_story_id':None,'new_beat_id':None,'new_source_id':None})
    assert len(out)==len(beats)
    groups=defaultdict(list)
    for row in out: groups[row['normalized_title']].append(row)
    counts=Counter(row['queue'] for row in out)
    summary={'graph_records':len(beats),'reference_rows':len(refs),'fifth_reference_rows':sum(r.get('doctor')=='Fifth Doctor' for r in refs),
       'fifth_primary_titled_rows':len(eligible),'queue_counts':dict(counts),
       'unique_normalized_titles':len(groups),'repeated_title_groups':sum(len(g)>1 for g in groups.values()),
       'records_in_repeated_groups':sum(len(g) for g in groups.values() if len(g)>1),
       'input_sha256':{'reference_csv':sha(csv_path),'doctor_json':sha(json_path)},
       'limitations':['same-Doctor direct normalized-title matching only','no external publication verification','no canonical ID allocation']}
    return out,summary

def main():
    p=argparse.ArgumentParser();p.add_argument('reference_csv');p.add_argument('doctor_json');p.add_argument('--out',default='fifth_audit_out');args=p.parse_args()
    records,summary=audit(args.reference_csv,args.doctor_json)
    dest=Path(args.out);dest.mkdir(parents=True,exist_ok=True)
    for label in ('A','B','LEDGER'):
        with open(dest/f'{label}.jsonl','w',encoding='utf-8') as f:
            for r in records:
                if r['queue']==label:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    (dest/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
