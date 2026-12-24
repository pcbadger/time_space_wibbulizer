"""Seven beats retired and one moved (The Dude, 24 Dec 2026, 16:40: "Sure"). Five sat under a Doctor who is not in the story while the right Doctor already has it; two repeated War Doctor scenes of The Day of the Doctor.
The Man in the Ion Mask is a Third Doctor strip (Doctor Who Magazine Winter Special 1991) and had been filed as a Second Doctor TV Comic strip set in 1669 France. It gets a beat of its own beside The Daemons.
Its opening panel says 1976, but it falls between The Daemons and The Sea Devils, so The Dude placed it a few years earlier, 1971 to 1973: an exception for this story, with the printed 1976 kept (v2.yearPrinted). Run once from the repo root, last."""
import csv, json
D = "docs/eyespider_combined_list/"; L = "docs/research/story_evidence_ledger_v1.csv"; TAG = "The Dude, 24 Dec 2026, 16:40"
ION = "The strip is printed 1976. The Dude wants it a few years earlier because of the UNIT dating inconsistencies, so this range is an owner-directed chronology adjustment, for this story only (relayed by Chas, 24 Dec 2026, 17:59)."
DROP = [("DEC-3-4TH", "The Ghosts of N-Space", "Third Doctor story, already there as BT-001767"), ("SS-4-TSB", "Interstitial Insecurity", "Sixth Doctor story, already there as BT-002540"), ("NOV-13-15D", "The Hollows of Time", "Sixth Doctor story, already there as BT-003101"),
        ("NOV-13-AIL4", "The Lonely Planet", "Tenth Doctor comic, already there inside BT-004962"), ("V2-FIFTEE-0065", "Scream", "Eleventh Doctor comic, already there as BT-005721"), ("V2-WARDOC-0118", "The Day of the Doctor", "The 1562 scene is already there as BT-000778"),
        ("SPL-V2-WARDOC-0118-2", "The Day of the Doctor", "The modern London scene is already there as BT-000779"), ("COM-2-TVC19", "The Man in the Ion Mask", "Third Doctor strip, moved to his file as COM-3-DWMS91")]
with open(D + "dropped_new_beats_v1.csv", "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows([i, t, "%s (%s)" % (w, TAG)] for i, t, w in DROP)
P = "docs/eyespider_combined_list/added_beats_v1.json"; A = json.load(open(P, encoding="utf-8"))
A.append({"id": "COM-3-DWMS91", "doctor": "3rd Doctor", "era": "Comic • DWM Winter Special 1991", "title": "The Man in the Ion Mask", "location": "Aylesbury Grange Detention Centre, England", "year": 1972.0, "yearLabel": "1971 to 1973 CE (owner-directed; printed 1976)", "y": 2.45, "transit": "vortex",
    "companions": "", "event": "Visits the Master in UNIT's detention centre and foils his escape", "note": ION, "category": "comic", "flags": ["comic", "transit-default-unverified"],
    "locationConfidence": "sourced", "dateConfidence": "low", "friends": "Brigadier Lethbridge-Stewart; Sergeant Benton", "foes": "The Master / Missy", "hostBeat": "61", "after": True,
    "v2": {"masterRow": "Third Doctor #100", "masterGroup": "Third Doctor", "masterOrder": 100, "media": "Comic", "beatSource": "moved from the Second Doctor's file (%s)" % TAG, "sourceIds": ["COM-3-DWMS91"], "locationStatus": "sourced", "locationSource": "Tardis Wiki (local dump), The Man in the Ion Mask (comic story)",
           "dateStatus": "ruling", "dateSource": ION, "datePrecision": "approximate", "yearFrom": None, "yearTo": None, "yearPrinted": 1976, "dateRating": "low", "dateRatingReview": "24 Dec 2026: " + ION,
           "placeRating": "medium", "placeRatingReview": "24 Dec 2026: the story's own wiki page names UNIT's Aylesbury Grange Detention Centre."}})
open(P, "w", encoding="utf-8").write(json.dumps(A, ensure_ascii=False, indent=1) + "\n")
with open(L, "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\r\n").writerow(["The Man in the Ion Mask", "COM-3-DWMS91", "doctor", "Second Doctor, France, 1669", "Third Doctor, Aylesbury Grange Detention Centre, 1971 to 1973 (page says 1976)", "Tardis Wiki (local dump)", "applied: moved to the Third Doctor (%s)" % TAG])
print(len(DROP), "retired or moved, 1 added")
