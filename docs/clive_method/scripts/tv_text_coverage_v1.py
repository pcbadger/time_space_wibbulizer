"""Which TV stories have subtitles, a novelisation or prose version, or a script in the private store. Titles only are written.
Run with cwd = the private text store (it is not in the repo). Output path is the first argument."""
import csv,re,os,glob,sys
def nk(s): return re.sub(r'[^a-z0-9]','',re.sub(r'\(.*?\)','',s.lower().replace('&','and')))
T=[r for r in csv.DictReader(open(sys.argv[2],encoding='utf-8')) if r['media']=='TV']
files={}
for d in ('target','nov','nsa','telos','target_novelisations','scripts','subtitles','subs_new','subs_new2','annual','short_trips','benny_audio_prose','decalogs','ss'):
    for f in glob.glob(d+'/*'): files.setdefault(nk(os.path.basename(f)),set()).add(d)
ALIAS={'Doctor Who: The Movie':['themovie','thmovie1996','movie1996'],"The Daleks' Master Plan":['missiontotheunknown','mutationoftime'],'Galaxy 4':['galaxyfour'],'The Trial of a Time Lord':['mysteriousplanet','mindwarp','terrorofthevervoids','ultimatefoe'],'The Curse of Fenric - The Special Edition':['curseoffenric'],'Battlefield: Special Edition':['battlefield'],'The Five Doctors: Special Edition':['fivedoctors'],'The Wheel in Space: Episode 1':['wheelinspace'],'Doctor Who and the Ambassadors of Death':['ambassadorsofdeath'],'Planet of Fire The Movie':['planetoffire'],'Last Christmas':['christmasspecial2014'],'Twice Upon a Time':['twiceuponatime'],'The Day of the Doctor':['thedayofthedoctor50thanniversary'],'The Return of Doctor Mysterio':['thereturnofdoctormysterio']}
rows=[]
for r in T:
    t=r['title']; keys=ALIAS.get(t) or [nk(re.sub(r' - (Part|Episode) \d+$','',p)) for p in re.split(r'\s*/\s*',t) if p]
    k=set()
    for key in keys:
        if len(key)>=4:
            for fn,ds in files.items():
                if key in fn: k|=ds
    g=lambda names: any(x in k for x in names)
    rows.append([r['story_id'],t,r['doctors'],g(('subtitles','subs_new','subs_new2')),g(('target','nov','nsa','telos','target_novelisations')),g(('scripts',)),';'.join(sorted(k))])
csv.writer(open(sys.argv[1],'w',encoding='utf-8',newline=''),lineterminator='\n').writerows([['story id','title','doctors','subtitles held','novelisation or prose held','script held','stores matched']]+rows)
n=lambda i:sum(1 for r in rows if r[i])
print('subs',n(3),'nov/prose',n(4),'script',n(5),'none of the three',sum(1 for r in rows if not(r[3] or r[4] or r[5])),'no subs and no nov',sum(1 for r in rows if not(r[3] or r[4])))
def cat(d): return 'Torchwood' if 'Torchwood' in d else 'SJA' if 'Sarah Jane' in d else 'K9' if 'K9' in d else 'DW'
for r in rows:
    if not(r[3] or r[4] or r[5]) and cat(r[2])=='DW' and not re.search(r'(?i)prequel|prologue|doctor|tardis|christmas on|children in need|disney|radio|season|untitled|announcement|bafta|quiz|supergirl|sprout|pudsey|super|zygon and|time lord style|secrets|history|trip|storyteller|shrink|devious|happy|future|introduction|hall of|analysis|alien file|bad music|fear is|flux|friend|great detective|hero|hollows|lenny|meanwhile|message|moment|naked|night with|one born|on through|step into|we.re|which|who is|wild|yellow|united|universe|space,|search|merry|meet|mission|looking|appliance|breaking|blue peter|24|50 years|15 years|200|10 facts|2020|famine|dr\. who|clock|dermot|destination|destiny|legend|new doctor|famine|twenty|u\.n\.i|time is|a time for|the doctor',r[1]): print('  ',r[1],'|',r[2][:22])
