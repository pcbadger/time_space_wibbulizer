import csv,glob,re
W='/home/claude/eyespider_work/'; D='/home/claude/af_wt/exchanges/all_doctors_first_pass/'
T='https://tardis.wiki/wiki/Untitled_(%s_comic_story)'
WT='working title (made up by The Dude, not an official title)'
PT='title proposed by Clive from the wiki page (not an official title)'
rows=[ # title, Doctors, medium, series, author, date, link, note, how title arose, my record
('One Pointless End','Fifteenth Doctor','Minisode','BBC One/Series 14','','2024','https://tardis.fandom.com/wiki/Untitled_(2024_TV_story)',WT,'appearances list'),
('Greenwich','Seventh Doctor','Short story','Brief Encounter (DWM 169)','David Bishop','27 December 1990','https://tardis.fandom.com/wiki/Untitled_(DWM_169_short_story)',WT,'appearances list'),
('Duggan','Seventh Doctor','Short story','Brief Encounter (DWM 184)','Paul Ferry','20 February 1992','https://tardis.fandom.com/wiki/Untitled_(DWM_184_short_story)',WT,'appearances list'),
('Wild Ride','Fourteenth Doctor','Comic','Doctor Who Magazine','Alan Barnes','7 December 2023','',WT+'; no wiki link given','appearances list'),
('Grim Realisation','First Doctor; Second Doctor; Third Doctor; Fourth Doctor; Fifth Doctor; Sixth Doctor; Seventh Doctor','Comic','Doctor Who Yearbook 1994','Tim Quinn','September 1993','https://tardis.fandom.com/wiki/Untitled_(DWY94_comic_story)',WT+'; multi-Doctor story (one story, seven Doctors, my appearances list has a row for each); the wiki page only names the First Doctor ("makes a grim realisation") and credits Tim Quinn and Dicky Howett, so the multi-Doctor type is unconfirmed','appearances list (7 rows)'),
('Silver Time','Seventh Doctor','TV','Other','','1988','https://tardis.fandom.com/wiki/Untitled_(1988_TV_story)',WT,'appearances list'),
('Down With The Rat','Sixth Doctor','TV','Other','Colin Bostock-Smith','20 September 1986','https://tardis.fandom.com/wiki/Untitled_(1986_TV_story)',WT,'appearances list'),
("Tonight's the Night",'Tenth Doctor','TV','Parodies (2009)','','2009','https://tardis.fandom.com/wiki/Untitled_(Tonight%27s_the_Night)',WT+'; from the wiki multi-Doctor list (Parodies)','wiki multi-Doctor list'),
('In The Jungle','Sixth Doctor','Comic','The Doctor Who Fun Book','Tim Quinn & Dicky Howett','21 May 1987','https://tardis.fandom.com/wiki/Untitled_3_(The_Doctor_Who_Fun_Book_comic_story)',WT,'appearances list; first-pass 06 CM36-0035 (was "Untitled 3")'),
('Whose Box Is It Now?','Sixth Doctor','Comic','The Doctor Who Fun Book','','','https://tardis.fandom.com/wiki/Untitled_1_(The_Doctor_Who_Fun_Book_comic_story)',WT+'; one-panel spoof on the title page; the wiki says it is not a valid source','first-pass 06 (was "Untitled 1")'),
('The Well Dressed Zarbi','First Doctor','Comic','The Doctor Who Fun Book','Tim Quinn & Dicky Howett','','https://tardis.fandom.com/wiki/Untitled_4_(The_Doctor_Who_Fun_Book_comic_story)',WT+'; First Doctor and companions picnic on the Web Planet and a Zarbi steals Ian\'s trousers; not yet in my data','new, from your file'),
('The Highwayman','Fifteenth Doctor','Comic','Titan Comics FCBD 2024','Dan Watters','4 May 2024','https://tardis.fandom.com/wiki/Untitled_(FCBD2024_comic_story)',WT,'first-pass 15 CM25-0045 (was "Untitled (FCBD 2024)")'),
('Monstario','Fugitive Doctor','Comic','Titan Comics, Free Comic Book Day 2022','Jody Houser','7 May 2022','https://tardis.fandom.com/wiki/Untitled_(FCBD2022_comic_story)',WT+'; the first-pass row is in the frozen First Doctor file (FD CM27-0001), so I have not edited it','first-pass FD CM27-0001 (frozen)'),
('Tasty Buds','Twelfth Doctor','Comic','Titan Twelfth Doctor Year 1 #2 back-up (2014)','Colin Bell','19 November 2014','https://tardis.fandom.com/wiki/Untitled_(12D_comic_story)',WT+'; the Twelfth Doctor back-up strip in my appearances list (Colin Bell, 19 November 2014) looks like the same story as the first-pass row, so I have merged them: please confirm. The wiki page: the Twelfth Doctor and Clara eat chips on top of the TARDIS','first-pass 12 CM25-0022 and appearances list'),
('Whose Box Is It Anyway?','First Doctor','Comic','TV Comic specials (TVC 696)','M Waplington','17 April 1965','https://tardis.fandom.com/wiki/Untitled_(TVC_696_comic_story)',WT,'appearances list'),
('Whose Box Is It Again?','First Doctor','Comic','TV Comic specials (TVC 740)','K Kimber','17 February 1966','https://tardis.fandom.com/wiki/Untitled_(TVC_740_comic_story)',WT,'appearances list'),
('Factor 11','Tenth Doctor','Short story','Doctor Who Storybook 2007','Robert Shearman','1 July 2006','https://tardis.fandom.com/wiki/Untitled_(short_story)',WT+'; the eyespider row, my appearances row and my first-pass row (P31-0706) are the same story: one entry','eyespider; appearances list; first-pass 10 P31-0706 (was "Untitled")'),
]
tenth=[('10DY2_15','10DY2 15','The Slitheen Diet','26 October 2016','A Slitheen runs a diet programme (the Tenth Doctor and Joan feature)'),
('10DY2_17','10DY2 17','Attack of the Cybermice','21 December 2016','Cybermen, Cybermice and Doctor Mouse at the Paws \'N\' Claws pet shop, with Rose'),
('10DY3_2','10DY3 2','Window Dressing','15 February 2017','A surviving Auton tries to pass as a shop-window dummy; Rose mentions wiping out the Nestene Consciousness'),
('10DY3_3','10DY3 3','Hand-Me-Down Shadows','15 March 2017','The Vashta Nerada near Lake Windermere take over the Fourth Doctor\'s old clothes'),
('10DY3_4','10DY3 4','The Silurian Zookeeper','19 April 2017','Monkeys loose at Twycross zoo; Wanda, a Silurian zookeeper who cannot tell monkeys from humans'),
('10DY3_7','10DY3 7','Primordial Scream','26 July 2017','Rose takes the Doctor to a concert by Primordial Scream, whose band members are Primords'),
('10DY3_8','10DY3 8','The Saturnyn Waterpark','16 August 2017','A Saturnyn at a California waterpark (the page gives no plot; ride names Woohoo Falls and Kiwi Curl)'),
('10DY3_10','10DY3 10','Gurd and the Ice Warrior','18 October 2017','An Ice Warrior and a character called Gurd (the page gives no plot)'),
('10DY3_11','10DY3 11','The Zero Room Adipose','22 November 2017','Donna hides the Adipose in the TARDIS Zero Room'),
('10DY3_12','10DY3 12','The Rani\'s Greenhouse','27 December 2017','The Rani collects Earth plants, a fertilizer error makes them giant and mobile, and she makes a shrinking antidote'),
('10DY3_13','10DY3 13','Chantelle and Sil','31 January 2018','Sil and security staff; Rose is a fan of Chantelle (the page gives no plot)')]
for k,code,title,date,basis in tenth:
    rows.append((title,'Tenth Doctor','Comic','Doctor Who: The Tenth Doctor back-up strip (%s)'%code,'Rachael Smith',date,T%k,PT+'; basis: '+basis+'; wiki page has no plot summary','appearances list (Untitled (%s))'%code))
with open(W+'eyespider_untitled_resolved.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh);w.writerow(['title to use','Doctor(s)','medium','series / collection','author','date','wiki link','notes','where my record is']);w.writerows(rows)
print(len(rows))
# first-pass renames
REN={'06':[('Untitled 3','In The Jungle'),('Untitled 1','Whose Box Is It Now?')],'12':[('Untitled (Titan Twelfth Doctor #2 backup)','Tasty Buds')],'15':[('Untitled (FCBD 2024)','The Highwayman')],'10':[('Untitled','Factor 11')]}
for c,pairs in REN.items():
    fs=[(int(re.search(r'_v(\d+)',f).group(1)),f) for f in glob.glob(D+'doctor_%s_first_pass_v*.csv'%c)]; v,f=max(fs)
    rd=csv.DictReader(open(f,encoding='utf-8')); fl=rd.fieldnames; rs=list(rd)
    if 'eyespider_change' not in fl: fl=fl+['eyespider_change']
    n=0
    for r in rs:
        for a,b in pairs:
            if r['title']==a:
                r['title']=b; r['eyespider_change']=(r.get('eyespider_change','')+' | ' if r.get('eyespider_change') else '')+'retitled from "%s": working title (The Dude 16:40)'%a; n+=1
    if n:
        with open(D+'doctor_%s_first_pass_v%d.csv'%(c,v+1),'w',newline='',encoding='utf-8') as fh:
            w=csv.DictWriter(fh,fieldnames=fl,extrasaction='ignore');w.writeheader();w.writerows(rs)
        print(c,'v%d'%(v+1),n,'renamed')
# resolutions/open
res=list(csv.DictReader(open(W+'eyespider_resolutions.csv'))); hdr=list(res[0].keys())
op=list(csv.DictReader(open(W+'eyespider_still_open.csv'))); oh=list(op[0].keys())
orig=[r for r in op if r['Story title']=='Untitled']
for o in orig:
    res.append(dict(zip(hdr,['Untitled',o['mismatch type'],o['your doctor'],o['eyespider doctor'],o['your media'],o['eyespider media'],'resolved by working titles','see eyespider_untitled_resolved.csv','','"Untitled" is 28 different stories sharing a title; each now has its own working or proposed title','The Dude 16:40',''])))
op=[r for r in op if r['Story title']!='Untitled']
with open(W+'eyespider_resolutions.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=hdr);w.writeheader();w.writerows(res)
with open(W+'eyespider_still_open.csv','w',newline='',encoding='utf-8') as fh:
    w=csv.DictWriter(fh,fieldnames=oh);w.writeheader();w.writerows(op)
print(len(res),len(op))
