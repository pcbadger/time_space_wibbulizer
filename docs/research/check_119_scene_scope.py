"""PR #119 research ledger, 21 Dec 2026, 7e365e6499e07610587f4dee2cdb4dd5cf86db19.

Run from repository root. This flags a scope mismatch, not proof of absence.
DW-03169 Seasons of Fear, Big Finish 030, March 2002, Cornell/Symcox.
One audio family. All four identities high from release credits [1], audio
range and stable IDs in data/doctor_08.json. Reopen on conflicting credits.
Prior BF-MR030 England/Roman Britain 122 CE unverified, date unknown.
Source pass6_monsters_v1.csv under docs/eyespider_combined_list, BF-MR030
Daleks infobox 1 -> built monsters Daleks, v2.monstersBasis whole story.
Other three built monsters missing. Missing does not imply absence.

Field ledger (first encounter order medium throughout [2], exact numeric
slots 281-284 low as editorial indices, revisit on a timed scene list).
BF-MR030 BT-004251 opening 31 Dec 1930 high, Singapore high [1] synopsis.
Raffles appointment high [1], meeting venue disputed if conflated with
Hilton [5] narration. Tea gardens unknown exact site. Closing Singapore
medium [2] finale, 1931 low [2], same day unknown. y 6.348 low proxy
(DW-02357 vs DW-02087 at 6.475, two families). Seek a gazetteer anchor.
SPL-BF-MR030-20 BT-007324 date 305 medium, Roman Britain medium [2,4],
exact fort unknown. Part four locally before part one medium [2] finale.
Dalek cue medium [2] anomalies and [3] Roman segment, physical presence
and hostility unknown. Nimon medium [2] fort battle, antagonism medium.
SPL-BF-MR030-21 BT-007325 date 1055 medium, London medium [4] London
1055 review, Edward's court medium [2] royal encounter.
SPL-BF-MR030-22 BT-007326 date 1806 medium, Buckinghamshire caves and
Hellfire Club medium [2] banquet. Exact Wickham spelling unknown.
Nimon presence and antagonism medium [2] attack.
Roman y 3.19 low inherited. London 1.4 and Buckinghamshire 2.43 low
regional proxies per each v2.bandBasis, pending precise site mapping.
All beats Doctor and Charley cast high at release level [1], presence
high opening [1], medium each British setting and close [2] plot.
Charley travelling companion medium [2] journey, separate friends role
unknown on each beat (copied). Dalek scene and allegiance unknown on
all other beats. No line-level audio or private transcript inspected.
Seek timed dialogue, effects or script directions before changing cast,
dates, local order or named places. No inherited label upgrades.
[1] https://www.bigfinish.com/releases/v/doctor-who-seasons-of-fear-654
[2] https://timelordarchives.wordpress.com/2017/04/10/audio-drama-review-seasons-of-fear/
[3] https://bluetowel.wordpress.com/2018/09/08/doctor-who-seasons-of-fear-big-finish/
[4] https://www.pagefillers.com/dwrg/seasf.htm
[5] https://thebloggingdj.com/2025/09/07/doctor-who-audio-book-review-30-seasons-of-fear/
"""
import json
from pathlib import Path


def check(beats):
    rows = {b["id"]: b for b in beats if b.get("storyId") == "DW-03169"}
    host = rows["BF-MR030"]
    if ("SPL-BF-MR030-20" in rows and "Singapore" in host["location"]
            and "Daleks" in (host.get("monsters") or "")
            and host["v2"].get("monstersBasis", "").startswith("whole story")):
        raise AssertionError("BF-MR030 Singapore carries story-wide Daleks. Check scene provenance.")


if __name__ == "__main__":
    check(json.loads(Path("data/doctor_08.json").read_text(encoding="utf-8"))["beats"])
