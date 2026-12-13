#!/usr/bin/env python3
"""Build data/doctor_01.json (the First Doctor dataset) from the accepted research candidate.

Source: exchanges/first_doctor/guide_conformance/conformed_candidate.csv (383 rows, pinned by the First Doctor
research freeze). Nothing is dropped: every row becomes one beat. Dates, locations, cast, transit and flags are
copied as they are. The candidate CSV is never edited. The Dude approved making this the production First Doctor
file on 11 Dec 2026 (PR #10); the previous 111-beat file is in git history only.

    python3 tools/build_doctor_01.py            # writes data/doctor_01.json and the notes audit
    python3 tools/build_doctor_01.py --check    # exits 1 if either differs from what the CSV would produce

Owner rulings that differ from the candidate are listed in tools/doctor_01_overrides.csv and applied on top
(each must match the value it replaces).

Conversion rules (see docs/build_guide.md section 6.5):
  * beats are ordered by personal_order (rows without one keep their CSV order, after the numbered rows)
  * flags: a JSON list string ('["novel"]', '[]') or a comma string becomes a list, nothing added or removed
  * transit: legacy ship becomes space and summons becomes scoop (none occur here); every other value, including
    blank, is copied as stored
  * plot_scope is kept as `plotScope`; the app uses it to tell variants and non-plot rows apart
  * `friends` and `foes` come from the candidate's proposed split; `Solo` is only set by an owner ruling
  * the legacy `companions` column is not carried: friends/foes replace it. Where it held something friends/foes
    do not (legacy Solo, extra names), the row is listed in exchanges/first_doctor/doctor_01_build/
    legacy_companions_not_carried.csv
  * `castStatus` and `verification.settingStatus` / `coordinateStatus` are not carried; their values are listed in
    exchanges/first_doctor/doctor_01_build/dropped_status_fields.csv
  * empty values (null, blank, empty list) are left out of the JSON; a missing field means blank
  * every beat carries "series": "1st Doctor" so the Soul pilot row stays in the First Doctor filter
  * source links and source labels (`sourceNote`, `verification.sources`) are not carried; they stay in the CSV
  * notes are shortened (slim_text below): research-process labels such as "Pass 19:", "Exchange 11:", "Ex16:" and
    "Chas files" are removed, repeated or boilerplate sentences are dropped, and internal index fields and change
    history are left out of `verification`. The full original text stays in conformed_candidate.csv, and every
    change is listed in exchanges/first_doctor/doctor_01_build/slim_notes_audit.csv.
"""
import csv, json, sys, os, re, argparse, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import confidence_rating

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "exchanges", "first_doctor", "guide_conformance", "conformed_candidate.csv")
OUT = os.path.join(ROOT, "data", "doctor_01.json")
LEGACY = os.path.join(ROOT, "exchanges", "first_doctor", "doctor_01_build", "legacy_companions_not_carried.csv")
DROPPED = os.path.join(ROOT, "exchanges", "first_doctor", "doctor_01_build", "dropped_status_fields.csv")
AUDIT = os.path.join(ROOT, "exchanges", "first_doctor", "doctor_01_build", "slim_notes_audit.csv")
OVERRIDES = os.path.join(ROOT, "tools", "doctor_01_overrides.csv")


# Transit vocabulary decided in build guide 5.2: "summons" is merged into "scoop" and "ship" is replaced by "space".
# Other values, including blank, are copied unchanged (the blank-transit policy is still open).
TRANSIT_MAP = {"summons": "scoop", "ship": "space"}


def parse_flags(s):
    s = (s or "").strip()
    if not s:
        return []
    if s.startswith("["):
        return [str(x) for x in json.loads(s)]
    return [t.strip() for t in s.split(",") if t.strip()]


def num(s):
    s = (s or "").strip()
    if s == "":
        return None
    f = float(s)
    return int(f) if f.is_integer() else f


# ---- shorter notes --------------------------------------------------------------------------------------------
# Research-process labels at the start of a note segment: "Pass 19:", "Exchange 11:", "Ex16:", "Pass 17 journey audit:",
# "Exchange 21 research (2026-12-11):", "Chas ...:". Only the label is removed; the statement after it is kept.
TAG = re.compile(r"^\s*(?:merged\s+)?(?:(?:pass|ex|exchange|round)\s?\d+[^:|;]{0,45}|chas(?: files)?[^:|;]{0,30})\s*:\s*", re.I)
# Whole segments that only say a process step happened, or restate a flag, are dropped.
DROP = re.compile(r"^(?:(?:exchange|ex)\s?\d+ proposal applied\.?|chas classification|journey assessment accepted; editorial single-beat assumptions where applicable\.?)$", re.I)
SOURCE_LABEL = re.compile(r"^(?:chas files;\s*|pass \d+ (?=[A-Z]{2,}-))", re.I)
# Tokens inside a ';' list that repeat what the flags already say.
FLAG_TOKENS = {"year-chained", "year-interpolated", "year-placeholder", "year placeholder year chained from the previous story in timeline order.",
               "era placeholder year chained from the previous story in timeline order."}


# Standard sentences shortened at The Dude's request (11 Dec 2026).
SHORTEN = {
    "User ruling 2026-12-10: placement locked; nature of John and Gillian deliberately undecided.": "Nature of John & Gillian undecided",
    "Undated alien-world default. Not a canonical date.": "Date inferred",
}
SETTING_OLD = "Setting not confirmed from sources; placeholder placement"
def dump(d):
    """Indented JSON (readable; The Dude asked for the file not to be minified)."""
    return json.dumps(d, indent=2, ensure_ascii=False) + "\n"


# ---- notes that only repeat a flag or a field -------------------------------------------------------------------
# A piece of a note is dropped when it says nothing the beat's flags or fields (location, friends, foes) do not
# already say. Pieces are the "; " separated parts of each sentence of each " | " segment. Rules (The Dude, 11 Dec 2026):
#  1. flag rules: a stock phrase is dropped when the matching flag is on the beat (FLAG_RULES)
#  2. field rule: a piece whose words are all found in the beat's own location, friends or foes (no digits), apart from
#     filler such as "confirmed by catalogue synopsis", is dropped
def has(*names):
    return lambda b, flags: bool(flags & set(names))


ALWAYS = lambda b, flags: True
FLAG_RULES = [
    (r"setting inferred", has("year-placeholder", "year-interpolated", "year-chained", "location-estimate", "coordinate-estimate")),
    (r"year-interpolated from .+ towards .+", has("year-interpolated")),
    (r"year-chained", has("year-chained", "year-placeholder")),
    (r"date not established by this source\.?", has("year-placeholder", "date-estimate")),
    (r"inherited numerical year remains a plotting placeholder\.?", has("year-placeholder")),
    (r"date inferred", has("date-estimate", "year-placeholder", "year-interpolated", "year-chained")),
    (r"not a canonical date\.?", has("date-estimate", "year-placeholder")),
    (r"year approximate\.?", has("date-estimate", "year-placeholder", "year-interpolated")),
    (r"existing setting and year retained as unverified plotting values\.?", has("year-placeholder", "coordinate-estimate", "location-estimate")),
    (r"possible multi-doctor story, lead\? to be checked", has("multi-doctor", "participation-review")),
    (r"owner-confirmed cast: solo\.?", lambda b, flags: (b.get("friends") or "") == "Solo"),
    (r"personal placement: the massacre interlude \(preferred_default\)\.?", has("massacre-interlude")),
    (r"user-defined massacre interlude, after .+", has("massacre-interlude")),
    (r"proposed john/gillian relative story order \d+/\d+ within user massacre interlude", has("massacre-interlude")),
    (r"order and exact stop inferred from .+", lambda b, flags: b.get("confidence") == "inferred"),
    (r"gallifrey time follows the doctor's age\.?", ALWAYS),  # the Gallifrey convention is in the build guide, not a per-beat fact
]
FILLER = {"and", "the", "in", "of", "a", "with", "is", "are", "confirmed", "by", "catalogue", "synopsis"}
WORD = re.compile(r"[a-z']+")


# Words that mark a piece as process talk about how a date was worked out, not about the story (The Dude, 11 Dec 2026).
PROCESS_WORDS = re.compile(r"interpolat|supersede|inherit", re.I)


DROP_FILE = os.path.join(ROOT, "tools", "doctor_01_drop_pieces.txt")


def load_drop_patterns():
    with open(DROP_FILE, encoding="utf-8") as f:
        return [re.compile(l.strip(), re.I) for l in f if l.strip() and not l.lstrip().startswith("#")]


DROP_PIECES = load_drop_patterns()


def drop_redundant(note, b):
    flags = set(b.get("flags") or [])
    known = set()
    for f in ("location", "friends", "foes"):
        known |= set(WORD.findall((b.get(f) or "").lower()))
    loc_words = [w for w in WORD.findall((b.get("location") or "").lower()) if w not in FILLER and len(w) > 2]
    years = {str(int(b["year"]))} if isinstance(b.get("year"), (int, float)) and abs(b["year"]) >= 100 else set()
    years |= set(re.findall(r"\d{3,}", b.get("yearLabel") or ""))
    known -= {"era", "variant", "solo"}  # words that carry meaning of their own, never treated as a repeated field value
    out_segs, seen_tokens = [], set()
    for seg in note.split(" | "):
        sentences = []
        for sent in re.split(r"(?<=\.)\s+", seg):
            toks = []
            for tok in sent.split("; "):
                t = tok.strip()
                if b.get("yearLabel"):  # "Dated January 1963" repeats yearLabel
                    t = re.sub(r"\s*\bDated\s+" + re.escape(b["yearLabel"]) + r"\b\.?", "", t).strip()
                    tok = t if t != tok.strip() else tok
                if any(re.fullmatch(pat, t, re.I) and ok(b, flags) for pat, ok in FLAG_RULES):
                    continue
                if any(pat.fullmatch(t.rstrip(". ")) for pat in DROP_PIECES):
                    continue  # listed in tools/doctor_01_drop_pieces.txt
                if PROCESS_WORDS.search(t):
                    continue  # no interpolation, supersede or inherit wording in notes
                tw = set(WORD.findall(t.lower()))
                leftover = [w for w in WORD.findall(t.lower()) if w not in FILLER and w not in loc_words]
                if (loc_words and set(loc_words) <= tw and len(leftover) <= 3 and not tw & {"ruling", "owner"}):
                    continue  # repeats the location field (and says little else)
                if any(re.match(r"~?" + y + r"(?!\d)", t) for y in years):
                    continue  # starts with the beat's own year: a statement about the date field
                if t.lower() in seen_tokens:
                    continue
                seen_tokens.add(t.lower())
                words = [w for w in WORD.findall(t.lower()) if w not in FILLER]
                if words and all(w in known for w in words) and not re.search(r"\d", t) and len(t) < 90:
                    continue
                if t:
                    toks.append(tok)
            if toks:
                text = "; ".join(toks)
                if len(toks) < len(sent.split("; ")) and not text.endswith((".", "!", "?")):
                    text += "."  # a dropped last piece took the full stop with it
                sentences.append(text)
        if sentences:
            out_segs.append(" ".join(sentences))
    return " | ".join(out_segs)


def slim_text(text):
    segs, seen = [], set()
    for seg in re.split(r"\s\|\s", text or ""):
        seg = seg.strip()
        while TAG.match(seg):  # "Merged Pass 19: Pass 08: ..." has more than one label
            seg = TAG.sub("", seg, count=1).strip()
        seg = SOURCE_LABEL.sub("", seg).strip()
        seg = re.sub(r"^(?:exchange|ex)\s?\d+\s+(?=[a-z])", "", seg, flags=re.I) if re.match(r"^(?:exchange|ex)\s?\d+\s+(?:annual|owner)", seg, re.I) else seg
        if not seg or DROP.match(seg):
            continue
        seg = re.sub(r"(?:\b(?:supported by|source:|see)\s*)?https?://[^\s;|]+\s*:?\s*", "", seg, flags=re.I).strip(" ;:")  # links stay in the CSV
        if not seg:
            continue
        seg = SHORTEN.get(seg, seg)
        seg = seg.replace(", step capped at 2000 years", "")
        if seg.startswith(SETTING_OLD):
            seg = "Setting inferred" + seg[len(SETTING_OLD):]
        toks = [t.strip() for t in re.split(r";\s*", seg) if t.strip()]
        kept = [t for t in toks if t.lower().rstrip(".") not in {x.rstrip(".") for x in FLAG_TOKENS}]
        seg = "; ".join(kept)
        if not seg or seg.lower() in seen:
            continue
        seen.add(seg.lower())
        segs.append(seg)
    return " | ".join(segs)


def slim_verification(v):
    keep = {k: v[k] for k in ("status",) if k in v}
    return keep  # verification.notes is not carried (The Dude, 11 Dec 2026): it repeated flags and fields


def apply_overrides(beats):
    """Apply owner rulings recorded in tools/doctor_01_overrides.csv (id, field, from, to, authority, date).
    The candidate CSV is never edited; each override must match the value it replaces or the build stops."""
    if not os.path.exists(OVERRIDES):
        return 0
    by_id = {b["id"]: b for b in beats}
    n = 0
    with open(OVERRIDES, encoding="utf-8", newline="") as f:
        for o in csv.DictReader(f):
            b = by_id[o["id"]]
            if str(b.get(o["field"]) or "") != o["from"]:
                raise SystemExit(f"override for {o['id']}.{o['field']}: expected {o['from']!r}, found {b.get(o['field'])!r}")
            b[o["field"]] = o["to"]
            n += 1
    return n


BUILD_EXTRA = {}


def build():
    with open(SRC, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    numbered = sorted((r for r in rows if r["personal_order"].strip()), key=lambda r: int(float(r["personal_order"])))
    rest = [r for r in rows if not r["personal_order"].strip()]
    beats = []
    for r in numbered + rest:
        b = {
            "id": r["id"],
            "doctor": r["doctor"],
            "series": "1st Doctor",
            "era": r["era"],
            "title": r["title"],
            "location": r["location"],
            "year": num(r["year"]),
            "yearLabel": r["yearLabel"],
            "y": num(r["y"]),
            "transit": TRANSIT_MAP.get(r["transit"], r["transit"]),
            "friends": r["friends_proposed"],
            "foes": r["foes_proposed"],
            "castStatus": r["cast_side_status"],
            "event": r["event"],
            "note": r["note"],
            "category": r["category"],
            "flags": parse_flags(r["flags"]),
            "branchId": r["branchId"] or None,
            "branchFromId": r["branchFromId"] or None,
            "plotScope": r["plot_scope"],
            "personalOrder": num(r["personal_order"]),
            "mainlineOrder": num(r["mainline_order"]),
            "afterTV": r["afterTV"],
            "confidence": r["confidence"],
            "storyId": r["storyId"] or None,
            "parentStoryId": r["parentStoryId"] or None,
            "encounterId": r["encounterId"] or None,
            "encounterType": r["encounterType"] or None,
            "temporalTransition": r["temporalTransition"] or None,
        }
        if r["verification"].strip():
            b["verification"] = json.loads(r["verification"])
        beats.append(b)
    apply_overrides(beats)
    audit, legacy, dropped = [], [], []
    for b, r in zip(beats, numbered + rest):
        for field in ("note",):
            new = slim_text(b.get(field))
            if field == "note":
                new = drop_redundant(new, b)
            if new != (b.get(field) or ""):
                audit.append([b["id"], field, b.get(field), new])
                b[field] = new
        yl = b.get("yearLabel") or ""
        if ", capped at 2000 years" in yl:  # The Dude, 11 Dec 2026: "interpolated" is enough
            new = yl.replace(", capped at 2000 years", "")
            audit.append([b["id"], "yearLabel", yl, new])
            b["yearLabel"] = new
        if "verification" in b:
            for field in ("settingStatus", "coordinateStatus"):
                if b["verification"].get(field):
                    dropped.append([b["id"], field, b["verification"][field]])
            before = json.dumps(b["verification"], ensure_ascii=False)
            b["verification"] = slim_verification(b["verification"])
            after = json.dumps(b["verification"], ensure_ascii=False)
            if before != after:
                audit.append([b["id"], "verification", before, after])
        # castStatus, verification.settingStatus and verification.coordinateStatus are not carried (The Dude, 11 Dec 2026);
        # their values are kept in dropped_status_fields.csv
        if b.get("castStatus"):
            dropped.append([b["id"], "castStatus", b["castStatus"]])
        b.pop("castStatus", None)
        co = r["companions"].strip()
        if co and co != (b.get("friends") or ""):
            legacy.append([b["id"], co, b.get("friends") or "", b.get("foes") or ""])
        # process flags (pass19-merged, pass19-carried) and personalOrder (the array order is personalOrder) are not carried
        for f in [f for f in b.get("flags", []) if f.startswith("pass")]:
            dropped.append([b["id"], "flag", f])
        b["flags"] = [f for f in b.get("flags", []) if not f.startswith("pass")]
        b.pop("personalOrder", None)
        # leave out empty values; the app treats a missing field as blank
        for k in [k for k, v in b.items() if v in (None, "", [], {})]:
            del b[k]
    BUILD_EXTRA["audit"], BUILD_EXTRA["legacy"], BUILD_EXTRA["dropped"] = audit, legacy, dropped
    confidence_rating.apply(beats)  # dateConfidence / locationConfidence, derived from flags (The Dude, 12 Dec 2026)
    return {
        "doctorIndex": 1,
        "doctor": "1st Doctor",
        "eraRange": "FIRST DOCTOR: all beats from the research candidate (conformed_candidate.csv), "
                    "including variant and non-plot rows.",
        "datasetType": "conformed",
        "beats": beats,
    }


def to_csv(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--force", action="store_true", help="overwrite data/doctor_01.json even though it is now a version 2 (conformed) file")
    a = ap.parse_args()
    try:
        current = json.load(open(OUT, encoding="utf-8")).get("datasetType")
    except FileNotFoundError:
        current = None
    except (OSError, ValueError) as e:  # unreadable or malformed: fail closed, never treat as absent
        print("cannot read the existing data/doctor_01.json (%s); not writing anything." % e)
        sys.exit(2)
    if current == "conformed" and not a.force and not a.check:
        print("data/doctor_01.json is now the version 2 (conformed) file built by the all-Doctors build (eyespider/scripts/build_v2.py). "
              "This script would replace it with the old 383-beat First Doctor file. Re-run with --force only if that is intended. "
              "--check compares without writing and is still allowed (it will report the files as different).")
        sys.exit(2)
    text = dump(build())
    files = {OUT: text, AUDIT: to_csv(["id", "field", "before", "after"], BUILD_EXTRA["audit"]),
             DROPPED: to_csv(["id", "field", "value"], BUILD_EXTRA["dropped"]),
             LEGACY: to_csv(["id", "legacy_companions", "friends", "foes"], BUILD_EXTRA["legacy"])}
    if a.check:
        bad = [p for p, t in files.items() if not os.path.exists(p) or open(p, encoding="utf-8", newline="").read() != t]
        if bad:
            print("out of date (run tools/build_doctor_01.py):", *[os.path.relpath(p, ROOT) for p in bad]); sys.exit(1)
        print("data/doctor_01.json and its audit files are up to date"); return
    for p, t in files.items():
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write(t)
    d = json.loads(text)
    print(f"wrote {OUT}: {len(d['beats'])} beats")


if __name__ == "__main__":
    main()
