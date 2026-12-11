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
  * notes are shortened (slim_text below): research-process labels such as "Pass 19:", "Exchange 11:", "Ex16:" and
    "Chas files" are removed, repeated or boilerplate sentences are dropped, and internal index fields and change
    history are left out of `verification`. The full original text stays in conformed_candidate.csv, and every
    change is listed in exchanges/first_doctor/doctor_01_build/slim_notes_audit.csv.
"""
import csv, json, sys, os, re, argparse, io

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
URL = re.compile(r"https?://[^\s;|]+")


def compact_sources(beats):
    """Replace every URL used more than once (in sourceNote or verification.sources) with a {Snnn} key; return the key list."""
    def texts(b):
        yield b.get("sourceNote") or ""
        for u in (b.get("verification") or {}).get("sources") or []:
            yield u
    count = {}
    for b in beats:
        for t in texts(b):
            for u in URL.findall(t):
                count[u] = count.get(u, 0) + 1
    keys = {}
    for u, n in sorted(count.items(), key=lambda x: (-x[1], x[0])):
        if n > 1:
            keys[u] = "{S%03d}" % (len(keys) + 1)
    sub = lambda t: URL.sub(lambda m: keys.get(m.group(0), m.group(0)), t)
    for b in beats:
        if b.get("sourceNote"):
            b["sourceNote"] = sub(b["sourceNote"])
        if (b.get("verification") or {}).get("sources"):
            b["verification"]["sources"] = [sub(u) for u in b["verification"]["sources"]]
    return {k[1:-1]: u for u, k in keys.items()}


def expand_sources(beats, source_list):
    """Inverse of compact_sources (used by the build to prove nothing is lost)."""
    sub = lambda t: re.sub(r"\{(S\d{3})\}", lambda m: source_list[m.group(1)], t)
    out = []
    for b in beats:
        b = json.loads(json.dumps(b))
        if b.get("sourceNote"):
            b["sourceNote"] = sub(b["sourceNote"])
        if (b.get("verification") or {}).get("sources"):
            b["verification"]["sources"] = [sub(u) for u in b["verification"]["sources"]]
        out.append(b)
    return out


def dump(d):
    """Indented JSON (readable; The Dude asked for the file not to be minified)."""
    return json.dumps(d, indent=2, ensure_ascii=False) + "\n"


# ---- notes that only repeat a flag or a field -------------------------------------------------------------------
# A piece of a note is dropped when it says nothing the beat's flags or fields (location, friends, foes) do not
# already say. Pieces are the "; " separated parts of each sentence of each " | " segment. Rules (The Dude, 11 Dec 2026):
#  1. flag rules: a stock phrase is dropped when the matching flag is on the beat (FLAG_RULES)
#  2. field rule: a piece whose words are all found in the beat's own location, friends or foes (no digits), apart from
#     filler such as "confirmed by catalogue synopsis", is dropped
FLAG_RULES = [
    (r"setting inferred", {"year-placeholder", "year-interpolated", "year-chained", "location-estimate", "coordinate-estimate"}),
    (r"year-interpolated from .+ towards .+", {"year-interpolated"}),
    (r"year-chained", {"year-chained", "year-placeholder"}),
    (r"date not established by this source\.?", {"year-placeholder", "date-estimate"}),
    (r"inherited numerical year remains a plotting placeholder\.?", {"year-placeholder"}),
    (r"date inferred", {"date-estimate", "year-placeholder", "year-interpolated", "year-chained"}),
    (r"not a canonical date\.?", {"date-estimate", "year-placeholder"}),
]
FILLER = {"and", "the", "in", "of", "a", "with", "is", "are", "confirmed", "by", "catalogue", "synopsis"}
WORD = re.compile(r"[a-z']+")


def drop_redundant(note, b):
    flags = set(b.get("flags") or [])
    known = set()
    for f in ("location", "friends", "foes"):
        known |= set(WORD.findall((b.get(f) or "").lower()))
    known -= {"era", "variant", "solo"}  # words that carry meaning of their own, never treated as a repeated field value
    out_segs = []
    for seg in note.split(" | "):
        sentences = []
        for sent in re.split(r"(?<=\.)\s+", seg):
            toks = []
            for tok in sent.split("; "):
                t = tok.strip()
                if any(re.fullmatch(pat, t, re.I) and flags & need for pat, need in FLAG_RULES):
                    continue
                words = [w for w in WORD.findall(t.lower()) if w not in FILLER]
                if words and all(w in known for w in words) and not re.search(r"\d", t) and len(t) < 90:
                    continue
                if t:
                    toks.append(tok)
            if toks:
                sentences.append("; ".join(toks))
        if sentences:
            out_segs.append(" ".join(sentences))
    return " | ".join(out_segs)


def slim_text(text):
    segs, seen = [], set()
    for seg in re.split(r"\s\|\s", text or ""):
        seg = SOURCE_LABEL.sub("", TAG.sub("", seg.strip())).strip()
        seg = re.sub(r"^(?:exchange|ex)\s?\d+\s+(?=[a-z])", "", seg, flags=re.I) if re.match(r"^(?:exchange|ex)\s?\d+\s+(?:annual|owner)", seg, re.I) else seg
        if not seg or DROP.match(seg):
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
    keep = {k: v[k] for k in ("status", "sources") if k in v}
    if v.get("notes"):
        notes = []
        for n in v["notes"]:
            n = slim_text(n)
            if n and n not in notes:
                notes.append(n)
        keep["notes"] = notes
    return keep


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
            "sourceNote": r["sourceNote"],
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
        for field in ("note", "sourceNote"):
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
    before_urls = json.loads(json.dumps(beats))
    source_list = compact_sources(beats)
    assert expand_sources(beats, source_list) == before_urls, "source list round trip failed"
    BUILD_EXTRA["source_list"] = source_list
    BUILD_EXTRA["audit"], BUILD_EXTRA["legacy"], BUILD_EXTRA["dropped"] = audit, legacy, dropped
    return {
        "doctorIndex": 1,
        "doctor": "1st Doctor",
        "eraRange": "FIRST DOCTOR: all beats from the research candidate (conformed_candidate.csv), "
                    "including variant and non-plot rows.",
        "datasetType": "conformed",
        "sourceList": source_list,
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
    a = ap.parse_args()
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
