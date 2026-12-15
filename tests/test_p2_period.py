"""Regression tests for the pass 2 wiki period rules (p2_wiki.py). Run: GL_REPO=$PWD python3 -I tests/test_p2_period.py"""
import sys,os
os.environ.setdefault('GL_REPO',os.getcwd())
sys.path.insert(0,os.path.join(os.getcwd(),'exchanges/all_doctors_first_pass/eyespider/scripts'))
import p2_wiki as w
ok=True
def eq(name,got,want):
    global ok
    if got!=want: ok=False; print('FAIL',name,'got',got,'want',want)
sp=lambda s:w.period_from_setting(w.clean(s))
# place + period (Chas round 91: Enemy from Nowhere)
eq('cornwall 1970s',sp('[[Cornwall]], [[1970s]]')[0],1975.0)
eq('century only',sp('the 20th century')[0],1950.0)
eq('place + century',sp('Earth, 21st century')[0],2050.0)
# qualifiers and prehistory are held, not midpoint-filled (Virgin Lands, Time Snatch)
eq('late century',sp('Sydney, Australia, the late [[20th century]]'),'qualifier')
eq('early decade',sp('Lancashire, early 1920s'),'qualifier')
eq('prehistory',sp('[[North America]]n desert; [[20th century]] & [[BC|prehistory]]'),'qualifier')
# several periods or dates are a range/split, held
eq('decade and date',sp("Exley St Michael's, 1970s and 9 February 1855"),'several')
eq('years and century',sp('Chalstone Manor, December 1340, 1589, 21st century'),'several')
eq('no period',sp('Trentillys Castle, Wales'),None)
# tag periods: decade edges (1980 is not in the 1970s; 1900s decade sits inside the 20th century)
t=w.period_from_tags(['Stories set in the 1970s','Stories set in the 20th century'])
eq('tag decade mid',t[0],1975.0); eq('1980 not in 1970s',t[1]<=1980.0<=t[2],False); eq('1979.5 in 1970s',t[1]<=1979.5<=t[2],True)
eq('1900s in 20th',w.period_from_tags(['Stories set in the 1900s','Stories set in the 20th century'])[0],1905.0)
eq('1900s not in 19th',w.period_from_tags(['Stories set in the 1900s','Stories set in the 19th century']),None)
eq('two decades = range',w.period_from_tags(['Stories set in the 1960s','Stories set in the 1970s']),None)
eq('century 20 bounds',(w.period_from_tags(['Stories set in the 20th century'])[1]>1900.0,w.period_from_tags(['Stories set in the 20th century'])[2]),(True,2000))
eq('392nd century',sp('Morestra, 392nd century')[0],39150.0)
eq('two dated settings',w.date_from('Pompeii, 1980; 23-24 August 79'),None)
eq('one dated setting',w.date_from('Manchester, 28-29 February 2008')[0]>2008,True)
eq('multi-era tags',w.tags_consistent(['Stories set in 1066','Stories set in 1980','Stories set in the 30th century'],w.period_from_tags(['Stories set in the 30th century'])),False)
eq('consistent tags',w.tags_consistent(['Stories set in 1972','Stories set in the 1970s'],w.period_from_tags(['Stories set in the 1970s'])),True)
# precise year tag beats a period
eq('year tag',w.year_from_tags(['Stories set in 1975','Stories set in the 1970s','Stories set in the 20th century']),1975)
eq('year tag disagrees with decade',w.year_from_tags(['Stories set in 1985','Stories set in the 1970s']),None)
# period containment
eq('within',w.within(w.period_from_tags(['Stories set in the 1970s']),sp('20th century')),True)
# ambiguity: same tier, different values is held; same value is kept
mk=lambda b,f,y,l:{'beat id':b,'field':f,'year':y,'location':'','y':'','locator':'x; match: doctor+title+media'}
w.AMBIG.clear(); r=w.best([mk('B1','date','1950.0',''),mk('B1','date','1975.0',''),mk('B2','date','1950.0',''),mk('B2','date','1950.0','')])
eq('ambiguous held',sorted(x['beat id'] for x in r),['B2']); eq('ambig list',sorted(set(w.AMBIG)),[('B1','date')])
print('p2 period tests:','PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
