"""PR 117 research ledger and regression, 21 Dec 2026, 29b7c6a.
Run from checkout root. No writes. Fails on reviewed build.

266a / DW-04901 / BT-006256. Identity high, BBC TV Under the Lake,
3 October 2015, Toby Whithouse, Peter Capaldi, Twelfth Doctor.
https://www.doctorwho.tv/stories/under-the-lake (credits)
https://www.chakoteya.net/DoctorWho/35-3.html (Doctor lists rejected explanations)
https://tardis.guide/story/under-the-lake/transcript/ (same speech)
https://www.denofgeek.com/tv/doctor-who-series-9-geeky-spots-in-under-the-lake/
(ghost explanations paragraph). One scene, one evidence family.
High confidence explicit exclusion of Autons as the ghosts. Actual Auton
presence elsewhere unknown, role unknown. No independent positive scene
identified. No private cache or audiovisual inspection. Reopen for positive
scene evidence with timecode. Source pass6_monsters_v1.csv Autons [plot 1],
base no Autons, built Autons. Recommend hold. No other field assessed.
"""
import json
from pathlib import Path


def check(beats):
    beat, = (b for b in beats if b["id"] == "266a")
    assert (beat["storyId"], beat["v2"]["btId"]) == ("DW-04901", "BT-006256")
    tags = {s.strip() for s in (beat.get("monsters") or "").split(";")}
    assert "Autons" not in tags, "266a: rejected explanation counted as presence"


if __name__ == "__main__":
    check(json.loads(Path("data/doctor_12.json").read_text(encoding="utf8"))["beats"])
