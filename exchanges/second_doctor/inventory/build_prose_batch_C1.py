import csv
H=["batch","source_id","story_title","finding","second_doctor_involvement","companions","setting_and_date_stated","pages_read","access_notes","proposed_effective_disposition","caveats"]
R=[
("P31-0569","Aliens and Predators","Decalog 3: Consequences story by Colin Brake (18 Jul 1996). Second Doctor with Jamie and Zoe aboard the ship Hope (androids, Nart); enemy 'The Other'. No plot summary on the page.","Second Doctor present (wiki, story level)","Jamie, Zoe","ship Hope; no date stated","tardis.wiki (fetched)","Wiki only; no plot","physical_provisional (wiki, story level, medium-low)","Anthology story; no scene-level or date evidence; Jamie and Zoe both listed so period is late Season 6 at most by crew but not verified"),
("P31-0626","Reunion","No page found by search (only generic Short Trips results).","none","none","none","none","search only","No evidence page reachable","unresolved (no page found)","Cannot confirm Second Doctor involvement beyond the ledger listing"),
("P31-0966","Visiting Hours","Short Trips A Day in the Life no. 16 (Eddie Robson). Second Doctor physically present with Jamie; Zoe mentioned, not present; hospital ward and a dreamlike place.","Second Doctor present (wiki, story level)","Jamie (Zoe mentioned only)","hospital ward and dreamlike place; no date","tardis.fandom.com (fetched)","Wiki only; no plot detail","physical_provisional (wiki, story level, medium-low)","Dreamlike setting may be non-physical; hold for scene-level confirmation"),
("P31-1076","All of Beyond","Short Trips: Snapshots story 3 (Helen Raynor, 30 Jun 2007). Second Doctor and Jamie; Earth in the future. Content warnings only, no plot.","Second Doctor present (wiki, story level)","Jamie","Earth in the future; no year","tardis.guide (fetched)","Index-style page; no plot","physical_provisional (wiki, story level, low-medium)","Very thin page; no plot or date"),
("P31-1149","On a Pedestal","The Quality of Leadership story 10 (Kathleen O. David). Second Doctor, Jamie and Victoria; Scotland in William Wallace's time, no year stated.","Second Doctor present (wiki, story level)","Jamie, Victoria","Scotland, William Wallace's time; no year","tardis.fandom.com (fetched)","Wiki only","physical_provisional (wiki, story level, medium-low)","Date not stated on page; do not infer a year"),
("P31-1177","Outstanding Balance","Short Trips: How the Doctor Changed My Life story 8 (Tim Lambert, 30 Sep 2008). Second Doctor, Jamie, Zoe; setting not stated; no plot.","Second Doctor present (wiki, story level)","Jamie, Zoe","not stated","tardis.guide (fetched)","Index-style page; no plot","physical_provisional (wiki, story level, low-medium)","Anthology theme (life-changing encounter) may mean a framed or retrospective telling; hold"),
("P31-1194","Lares Domestici","How the Doctor Changed My Life story 25 (Anna Bratton). Only the Second Doctor is named; companions, setting and date not stated; no plot.","Second Doctor named; presence level unstated","not stated","not stated","tardis.fandom.com (fetched)","Wiki only; no plot","unresolved (identity of involvement unclear: named but no scene evidence)","Could be a mention; no basis to call physical"),
("P31-1217","Favourite Star","No page found by search (unrelated results only).","none","none","none","none","search only","No evidence page reachable","unresolved (no page found)","Cannot confirm Second Doctor involvement beyond the ledger listing"),
]
with open("prose_listing_batch_C1_v1.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f);w.writerow(H)
    for r in R:w.writerow(["C1",*r])
plan={r[2]:None for r in csv.DictReader(open("listing_only_batches_v1.csv",encoding="utf-8"))} if False else None
ids={r[0] for r in R}
exp={r["source_id"] for r in csv.DictReader(open("listing_only_batches_v1.csv",encoding="utf-8")) if r["batch"]=="C1"}
assert ids==exp and len(R)==8,(ids^exp)
print("C1 ok",len(R))
