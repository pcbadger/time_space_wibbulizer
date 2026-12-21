# Identity checkpoint · 21 December 2026

I continued from [the Taint and Free-Fall ledger](identity_taint_freefall.md). Recent PRs #117, #118, #120, #122 and #123 cover other work. I compared the Fourth Doctor data, active crosswalk, beat corrections and split source at main. [Built file](https://github.com/pcbadger/time_space_wibbulizer/blob/main/data/doctor_04.json).

## Dr. Who and the Hell Planet · DW-01266

Terrance Dicks, prose short story, Daily Mirror, 31 December 1976, page 11. The archive transcription supplies the encounter and closing reveal. Doctor Who Magazine #550 independently identifies the publication and author. TARDIS Guide identifies the Fourth Doctor. These catalogues refer to one publication family. I found no separate release for the catalogue spelling “Doctor Who and the Hell Planet”. Both beats already share a story ID and medium. The correction table explicitly records the media reconciliation for the second beat. Neither legacy ID provides a separate scene locator.

| Beat | Prior date and place | Confidence and disposition |
|---|---|---|
| V2-FOURTH-0200 / BT-002048 | 2751, typical Fourth Doctor Vortex proxy | Identity high. Year and location low as stored. Both conflict with the main encounter on prehistoric Earth. Hold correction until the beat is mapped to a scene. |
| V2-FOURTH-0416 / BT-002049 | −8420, Prehistoric Earth | Identity high. Year low, unrelated master-order interpolation. Earth high for the main encounter. Exact site unknown. |

| Field | Candidate | Assessment |
|---|---|---|
| Date | Roughly 70 million years before the narrator’s later Earth reference | Leading. High for the stated relative interval, medium for translating that into approximately 70 million years ago. The later point is unnumbered. No exact BCE year or geological boundary. |
| Date | −8420 or 2751 | Low. Both come from unrelated master-order neighbours and neither has scene evidence. |
| Location | Prehistoric Earth | High. The ending identifies the planet. Exact coordinates and graphical y are unknown. |
| Location | Vortex | Low as a display proxy. No locator ties this beat specifically to a Vortex scene. |
| Personal order | Separate scenes or duplicate records | Unknown. Two legacy rows, one newspaper story and one identified main encounter. Need distinct source locators before retiring either ID. |

No comparable independent case set for odds. Cast and individual roles remain unassessed on both beats. The original story identifies the Doctor and names the survey characters, but I did not map them to stored cast fields. Use the beginning, survey encounter and last paragraph to test whether either row denotes another beat. Source: [Daily Mirror page 11 transcription](https://www.cuttingsarchive.org/index.php/Dr._Who_and_the_Hell_Planet), [DWM #550](https://pocketmags.com/doctor-who-magazine/550-doctor-who-magazine/articles/dr-who-and-the-hell-planet), [TARDIS Guide](https://tardis.guide/story/dr.-who-and-the-hell-planet/).

## Free-Fall Warriors · DW-01552

COM-4-DWM14 / BT-002383 and V2-FOURTH-0752 / BT-002384 both point to Marvel UK issues 56–57. Parkhouse and Gibbons are credited for part one. Identity high at work level. Distinct beat identity remains unknown without page or panel references. Independent reviews describe a spaceport and the Festival of Five Planets. Location medium at story level and unknown per beat. The stored asteroid-armada setting and Vortex proxy need panels. No source verified either 2978 or 2724. Date low for the 2724 interpolation and unknown for 2978. Personal order and cast roles unassessed for both. One comic family. [Issue 56 credits](https://www.comics.org/issue/1105356/?display=list), [spaceport review](https://www.cuttingsarchive.org/index.php/Dr._Who_and_the_Hell_Planet), [Festival account](https://www.cuttingsarchive.org/index.php/Dr._Who_and_the_Hell_Planet).

## Audit and next batch

This checkpoint records evidence only. Both pairs retain their prior values, IDs and active crosswalk. No production files changed. For the Hell Planet correction, add a data assertion that any beat mapped to the survey encounter carries prehistoric Earth and the supported broad interval. Preserve the original values in the correction ledger and verify both BT IDs survive in active or retired form. An assertion for a specific calendar year would exceed the evidence.

Next batch: map the public newspaper scenes to the legacy rows, check the Free-Fall panels if accessible, then verify the Taint chapter locators. No private text is needed to verify the Hell Planet ending.
