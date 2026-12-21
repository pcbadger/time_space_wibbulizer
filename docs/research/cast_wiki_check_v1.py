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

GENERIC = {'dalek', 'cyber', 'time', 'black', 'white', 'sea', 'ice', 'sontaran', 'silurian', 'zygon', 'ood', 'new', 'old', 'great', 'the', 'doctor', 'war', 'master', 'lady', 'lord', 'king', 'queen', 'captain', 'colonel', 'general', 'professor', 'dr', 'sir'}

def toks(nm):
    """Bounded regexes for a name. Explicit aliases win. Otherwise the full name without a leading 'The' (so 'The Dalek Emperor' needs 'Dalek Emperor', never bare 'Dalek');
    only a plain two-word personal name ('Ian Chesterton') may also match on its first word, and never when that word is a generic species, rank or title word."""
    if nm in ALIAS:
        return ALIAS[nm]
    core = re.sub(r'^The\s+', '', nm.strip())
    out = [r'\b' + re.escape(core) + r'\b']
    w = core.split()
    if nm == core and len(w) == 2 and len(w[0]) > 3 and w[0].lower() not in GENERIC and all(x[:1].isupper() for x in w):
        out.append(r'\b' + re.escape(w[0]) + r'\b')
    return out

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

def clean_both(s):
    """Keeps link target and display text, so [[Ace|McShane]] still matches Ace."""
    return re.sub(r"\[\[([^\]|]*)(?:\|([^\]]*))?\]\]", lambda m: m.group(1) + ' ' + (m.group(2) or ''), s)

def story_infobox(page):
    """The page's own story infobox: a '{{Infobox' template before the first heading, closed by brace balance. Templates elsewhere (Trivia, Continuity) are ignored."""
    head = re.split(r'^==', page, maxsplit=1, flags=re.M)[0]
    m = re.search(r'\{\{\s*Infobox', head, re.I)
    if not m:
        return ''
    depth, i = 0, m.start()
    while i < len(page):
        if page.startswith('{{', i): depth += 1; i += 2
        elif page.startswith('}}', i):
            depth -= 1; i += 2
            if depth == 0:
                return page[m.start():i]
        else: i += 1
    return page[m.start():]

def top_level_fields(box):
    """Splits an infobox on top-level pipes only (not those inside [[links]] or {{templates}}) and returns {field: value}."""
    inner = box[2:-2] if box.endswith('}}') else box[2:]
    parts, cur, depth = [], '', 0
    i = 0
    while i < len(inner):
        two = inner[i:i + 2]
        if two in ('[[', '{{'): depth += 1; cur += two; i += 2
        elif two in (']]', '}}'): depth -= 1; cur += two; i += 2
        elif inner[i] == '|' and depth == 0: parts.append(cur); cur = ''; i += 1
        else: cur += inner[i]; i += 1
    parts.append(cur)
    out = {}
    for p in parts[1:]:
        if '=' in p:
            k, v = p.split('=', 1)
            out[re.sub(r'\d+$', '', k.strip())] = (out.get(re.sub(r'\d+$', '', k.strip()), '') + ' ' + v).strip()
    return out

def infobox_match(name, page):
    """Returns (field, alias) when an alias of the name is in the story infobox's companions, featuring or enemy field; else ('', '')."""
    f = top_level_fields(story_infobox(page))
    for k in ('companions', 'featuring', 'enemy'):
        v = clean_both(f.get(k, ''))
        for t in toks(name):
            m = re.search(t, v)
            if m:
                return k, m.group(0)
    return '', ''

def infobox_hit(name, page):
    return infobox_match(name, page)[0]

def plot_match(name, page):
    m = re.search(r'^==\s*Plot\s*==[ \t]*$', page, re.M)
    if not m:
        return ''
    rest = page[m.end():]
    n = re.search(r'^==[^=]', rest, re.M)
    body = clean(rest[:n.start()] if n else rest)
    for t in toks(name):
        mm = re.search(t, body)
        if mm:
            return mm.group(0)
    return ''

def revision_id(page):
    m = re.search(r'<revision>\s*<id>(\d+)</id>', page)
    return m.group(1) if m else ''

def main():
    D = 'docs/eyespider_combined_list/'
    cv = {r['beat id']: r for r in csv.DictReader(open(D + 'cast_verify_v1.csv', encoding='utf-8-sig'))}
    ids = {}
    for f in glob.glob('data/doctor_*.json') + ['data/spinoffs.json', 'data/variants_apocrypha.json']:
        for b in json.load(open(f))['beats']:
            ids[b['id']] = b
    cand = []
    for srcn, x in enumerate(csv.DictReader(open('/home/claude/Transcript cast list matches by story.csv')), 2):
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
                    cand.append((i, nm, cnt, x['story'], srcn))
    def pg_of(i, story):
        return cv[i]['wiki page'] if i in cv and cv[i]['wiki page'] else story + ' (audio story)'
    pages = {pg_of(i, st) for i, _, _, st, _ in cand}
    text = {}
    for f in sorted(glob.glob('/home/claude/private_text_sources/wiki_dumps/Tardis*.xml')):
        t = open(f, errors='ignore').read()
        for m in re.finditer(r'<title>([^<]+)</title>', t):
            if m.group(1) in pages and m.group(1) not in text:
                text[m.group(1)] = t[m.start():t.find('</page>', m.start())]
    res = []
    for i, nm, cnt, story, srcn in cand:
        title = pg_of(i, story)
        pg = text.get(title)
        if pg is None:
            res.append((i, nm, cnt, story, 'no wiki page', '', title, '', '', srcn)); continue
        side, alias = infobox_match(nm, pg)
        if side:
            level, sec = 'infobox', 'infobox:' + side
        else:
            alias = plot_match(nm, pg)
            level, sec = ('plot', 'Plot') if alias else ('none', '')
        res.append((i, nm, cnt, story, level, side, title, revision_id(pg), alias if sec else '', srcn))
    json.dump(res, open('/tmp/cast_check.json', 'w'))
    print(collections.Counter((r[4], r[2] >= 5) for r in res), file=sys.stderr)

if __name__ == '__main__':
    main()
