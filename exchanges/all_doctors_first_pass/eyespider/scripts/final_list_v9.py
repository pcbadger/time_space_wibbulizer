import csv,re
W='/home/claude/eyespider_work/'
R=list(csv.DictReader(open(W+'combined_list_v8.csv',encoding='utf-8-sig')));keys=list(R[0].keys())
WT='working title proposed by Clive from the wiki and eyespider notes (not an official title)'
OT='official title from the Tardis wiki page for the Tales of the TARDIS short story collection'
WIKI='https://tardis.wiki/wiki/Tales_of_the_TARDIS_(TV_series)'
M='Memory Tardis (Tales of the Tardis)'
T={ # (doctor,seq):(title,basis,link,note)
(M,'3'):('Tales of the TARDIS: Earthshock',WT,WIKI,'Fifth Doctor and Tegan recall Earthshock (framing scenes)'),
(M,'6'):('Tales of the TARDIS: The Mind Robber',WT,WIKI,'Jamie and Zoe recall The Mind Robber; the wiki lists no Doctor'),
(M,'7'):('Tales of the TARDIS: Vengeance on Varos',WT,WIKI,'Sixth Doctor and Peri recall Vengeance on Varos'),
(M,'8'):('Tales of the TARDIS: The Three Doctors',WT,WIKI,'wiki names Jo and Clyde (eyespider says Jo Jones); no Doctor listed on the wiki'),
(M,'9'):('Tales of the TARDIS: The Time Meddler',WT,WIKI,'Steven and Vicki recall the serial eyespider calls The Meddling Monk; the wiki calls it The Time Meddler and notes the First Doctor is only heard chuckling at the end'),
(M,'10'):('Tales of the TARDIS: The Curse of Fenric',WT,WIKI,'Seventh Doctor and Ace recall The Curse of Fenric'),
(M,'11'):('The Red Hatching',OT,WIKI,'Tenth Doctor and Martha; prose anthology Tales of the TARDIS'),
(M,'12'):('An Unearthly Bonfire',OT,WIKI,'First Doctor and Susan; prose anthology'),
(M,'13'):('The Moving Mountain',OT,WIKI,'Seventh Doctor and Ace; prose anthology'),
(M,'14'):('Invasion of the Buffles',OT,WIKI,'Eleventh Doctor and Clara; prose anthology'),
(M,'15'):('The Great Hunt',OT,WIKI,'Fifteenth Doctor and Belinda; prose anthology'),
(M,'16'):('Simulata',OT,WIKI,'Fifth Doctor and Nyssa; prose anthology'),
(M,'17'):('The Citrus Cycle Conundrum',OT,WIKI,'Thirteenth Doctor and Yaz; prose anthology'),
(M,'18'):('A Vampire in Climping',OT,WIKI,'Third Doctor with Jo and Liz; prose anthology'),
('Eighth Doctor','250'):('Poker with His Future Self (scene in 100 Days of the Doctor)',WT,'http://eyespider.org.uk/drwho/cb/list.html#BF100d','eyespider note: on the American frontier the Doctor plays poker with his future self'),
('Eighth Doctor','286'):('Poker with His Past Self (scene in 100 Days of the Doctor)',WT,'http://eyespider.org.uk/drwho/cb/list.html#BF100d','eyespider note: on the American frontier the Doctor plays poker with his past self'),
('Fifth Doctor','14'):('Consciousness Splinter (scene in The Auton Infinity and The Caves of Androzani)',WT,'http://eyespider.org.uk/drwho/pd/list.html#BF4021','eyespider note: splinter projected into an Auton duplicate, then forward into the Doctor\'s future body'),
('First Doctor','16'):('Fleeing Gallifrey (flashbacks in Time & Time Again and The Name of the Doctor)',WT,'http://eyespider.org.uk/drwho/sm/list.html#DWMC207','eyespider note: the Doctor and Susan fleeing Gallifrey'),
('Fourth Doctor','411'):('Laurence and the Story-Telling Machine (flashback in Telling Tales)',WT,'http://eyespider.org.uk/drwho/cb/list.html#ST1206','eyespider note: the Doctor meets Laurence, resolved in Seven Deadly Sins'),
('Sixth Doctor','312'):("Jason and Crystal Taken as the Sixth Doctor's Companions (after A Fix with Sontarans)",WT,'http://eyespider.org.uk/drwho/cb/list.html#TVFIX','eyespider note; a wiki page on The Ultimate Adventure Doctor confirms Jason, Crystal and Zog of the divergent timeline were taken as the Sixth Doctor\'s companions'),
('War Doctor','59'):('War Doctor Appearance (The Day of the Doctor or Supremacy of the Cybermen)',WT,'http://eyespider.org.uk/drwho/ms/list.html#TV50AN','eyespider note: the appearance is in The Day of the Doctor, or alternatively Supremacy of the Cybermen'),
}
keys+=['title_basis']
done=[];n=0;fn=0
for x in R:
    x['title_basis']=''
    k=(x['doctor'],x['eyespider_seq'])
    if 'NO TITLE' in x['conflicts'] and k in T:
        t,b,l,note=T[k]; x['title']=t; x['title_basis']=b
        x['conflicts']=re.sub(r'NO TITLE[^;]*;? ?','',x['conflicts']).strip('; ')
        x['applied_ruling']=(x['applied_ruling']+'; ' if x['applied_ruling'] else '')+'untitled row given a title (The Dude 19:16)'
        x['notes']=(x['notes']+'; ' if x['notes'] else '')+note
        done.append((x['doctor'],x['eyespider_source'],x['eyespider_seq'],t,b,l,note)); n+=1
    if x['media'].startswith('footnote'):
        x['conflicts']=re.sub(r'FOOTNOTE ROW[^;]*;? ?','',x['conflicts']).strip('; ')
        x['applied_ruling']=(x['applied_ruling']+'; ' if x['applied_ruling'] else '')+'footnote row becomes a beat of its own (The Dude 19:16)'
        x['needs_new_beat']='yes' if not x['in_json'] and not x['in_first_pass'] else ''
        x['notes']=(x['notes']+'; ' if x['notes'] else '')+'scene inside another story'
        fn+=1
    elif x['status']=='eyespider only': x['needs_new_beat']='yes'
assert n==21,n
R.sort(key=lambda x:(x['doctor'],x['title'].lower()))
with open(W+'combined_list_v9.csv','w',newline='',encoding='utf-8-sig') as f: w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(R)
with open(W+'untitled_working_titles_v1.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['doctor / label','eyespider section','eyespider row number','title to use','how the title arose','link','basis']);w.writerows(done)
from collections import Counter
print(len(R),fn,Counter(x['needs_new_beat'] for x in R),sum(1 for x in R if x['conflicts']))
