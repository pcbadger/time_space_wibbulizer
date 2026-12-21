"""Checks the transcript cast candidates against the Tardis Wiki page of each story (21 Dec 2026, revised after Chas's review of PR 114).
Reads the private wiki dumps and the private transcript list; writes /tmp/cast_check.json. Run from a repo worktree:  python3 -I docs/research/cast_wiki_check_v1.py
Levels: 'infobox' (the name is in the infobox companions, featuring or enemy field), 'plot' (a bounded alias appears in the Plot section only), 'none', 'no wiki page'.
A lexical match never decides a role: roles and scene presence are checked separately (docs/research/cast_review_114_7ed1610.csv)."""
import csv, json, glob, re, collections, sys

def clean(s):
    return re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r'\1', s)

# Bounded, case-sensitive aliases. Place names are never species aliases (Gallifrey is not "Time Lords").
ALIAS = {'The Master': [r'\bMaster\b', r'\bMissy\b'], 'Daleks': [r'\bDaleks?\b'], 'Time Lords': [r'\bTime Lords?\b'], 'Bernice Summerfield': [r'\bBernice\b', r'\bBenny\b'],
         'Sontarans': [r'\bSontarans?\b'], 'Cybermen': [r'\bCybermen\b', r'\bCyberman\b'], 'Mechanoids': [r'\bMechanoids?\b'], 'The Black Guardian': [r'\bBlack Guardian\b'],
         'The White Guardian': [r'\bWhite Guardian\b'], 'Brigadier Lethbridge-Stewart': [r'\bBrigadier\b', r'\bLethbridge-Stewart\b'], "Molly O'Sullivan": [r'\bMolly\b'],
         'Susan Foreman': [r'\bSusan\b'], 'Evelyn Smythe': [r'\bEvelyn\b'], 'Liv Chenka': [r'\bLiv\b'], 'Ace': [r'\bAce\b']}

def toks(nm):
    """Bounded regexes for a name (full name, or its first word of 4 or more letters)."""
    if nm in ALIAS:
        return ALIAS[nm]
    first = [t for t in re.split(r'\s+', nm) if len(t) > 3]
    return [r'\b' + re.escape(first[0]) + r'\b'] if first else [r'\b' + re.escape(nm) + r'\b']

def plot_candidate(name, page):
    """True when a bounded alias of the name appears in the Plot section (not the title, continuity, trivia or the rest of the page).
    The Plot section runs from its level 2 heading to the next level 2 heading; level 3 subsections stay in."""
    m = re.search(r'^==\s*Plot\s*==[ \t]*$', page, re.M)
    if not m:
        return False
    rest = page[m.end():]
    n = re.search(r'^==[^=]', rest, re.M)
    body = clean(rest[:n.start()] if n else rest)
    return any(re.search(t, body) for t in toks(name))

def info(pg):
    out = {}
    for k in ('companions', 'featuring', 'enemy', 'doctor'):
        out[k] = ' '.join(clean(m.group(1)) for m in re.finditer(r'\|\s*' + k + r'\d*\s*=\s*([^\n|]*(?:\{\{[^}]*\}\}[^\n|]*)*)', pg))
    return out

def infobox_hit(name, pg):
    inf = info(pg)
    for k in ('companions', 'featuring', 'enemy'):
        if any(re.search(t, inf[k]) for t in toks(name)):
            return k
    return ''

def main():
    D = 'docs/eyespider_combined_list/'
    cv = {r['beat id']: r for r in csv.DictReader(open(D + 'cast_verify_v1.csv', encoding='utf-8-sig'))}
    ids = {}
    for f in glob.glob('data/doctor_*.json') + ['data/spinoffs.json', 'data/variants_apocrypha.json']:
        for b in json.load(open(f))['beats']:
            ids[b['id']] = b
    cand = []
    for x in csv.DictReader(open('/home/claude/Transcript cast list matches by story.csv')):
        docs = [d.strip() for d in x['doctors'].split('/')]
        for i in x['beat_ids'].split():
            b = ids.get(i)
            if not b or b['v2'].get('media') != x['media']:
                continue
            if b.get('doctor') not in docs and b['v2'].get('masterGroup') not in docs:
                continue
            for n in x['characters_not_yet_on_beat'].split(';'):
                n = n.strip()
                if not n:
                    continue
                m = re.search(r' x(\d+)', n)
                cnt = int(m.group(1)) if m else 0
                nm = re.sub(r'\s*\[[^\]]*\]', '', n)
                nm = re.sub(r' x\d+$', '', nm).strip()
                if nm == 'The Master / Missy':
                    nm = 'The Master'
                if nm:
                    cand.append((i, nm, cnt, x['story']))
    def pg_of(i, story):
        return cv[i]['wiki page'] if i in cv and cv[i]['wiki page'] else story + ' (audio story)'
    pages = {pg_of(i, st) for i, _, _, st in cand}
    text = {}
    for f in sorted(glob.glob('/home/claude/private_text_sources/wiki_dumps/Tardis*.xml')):
        t = open(f, errors='ignore').read()
        for m in re.finditer(r'<title>([^<]+)</title>', t):
            if m.group(1) in pages and m.group(1) not in text:
                text[m.group(1)] = t[m.start():t.find('</page>', m.start())]
    res = []
    for i, nm, cnt, story in cand:
        title = pg_of(i, story)
        pg = text.get(title)
        if pg is None:
            res.append((i, nm, cnt, story, 'no wiki page', '', title)); continue
        side = infobox_hit(nm, pg)
        level = 'infobox' if side else ('plot' if plot_candidate(nm, pg) else 'none')
        res.append((i, nm, cnt, story, level, side, title))
    json.dump(res, open('/tmp/cast_check.json', 'w'))
    print(collections.Counter((r[4], r[2] >= 5) for r in res), file=sys.stderr)

if __name__ == '__main__':
    main()
