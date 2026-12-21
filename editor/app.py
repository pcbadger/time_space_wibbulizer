"""Graph Lord beat desk. Run python editor/app.py from a working copy."""
import copy
import csv
import datetime
import getpass
import importlib.util
import io
import urllib.parse
import json
import math
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import webbrowser
import zipfile

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from copy import deepcopy
from editor.chronology import (CLASSFIELDS, EXTRA, CHECKS, TAGS, KEY, RANK, LABELS, SOURCES, LOOM,
                        read_docs, expand, validate)
from editor.deployment import snapshot, changes, publish
from editor.timeline import classify, is_anchor, resolve, project, range_sourced, RATINGS, LIMITS, LINKS, LEVELS
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = Path(__file__).resolve().parents[1]
DOC = Path("docs/eyespider_combined_list")
SCRIPTS = Path("exchanges/all_doctors_first_pass/eyespider/scripts")
FIELDS = "year yearLabel dateConfidence location y note friends foes monsters mainlineOrder v2.dateStatus v2.dateSource v2.locationStatus v2.locationSource".split()
FIELDS.extend(EXTRA)
FIELDS.extend(CLASSFIELDS)
FIELDS.extend(RATINGS + LIMITS + LINKS + ("v2.seamlessAfter","v2.seamlessBefore"))
NUMBERS = set(LIMITS) | {"year", "y", "mainlineOrder"}
HEADER = ["beat id", "field", "new value (JSON)", "reason"]
TOKEN = secrets.token_hex(16)


def rows(path):
    if path.exists():
        with path.open(encoding="utf-8-sig", newline="") as f:
            yield from csv.DictReader(f)


def load_beats(root, docs=None):
    beats = {}
    for name,doc in (docs or read_docs(root)).items():
        path = Path(name)
        for b in doc["beats"]:
            v = b.get("v2", {})
            if v.get("parked") or str(b.get("plotScope") or "main").lower().startswith(("non", "variant")):
                continue
            if "pre-hartnell" in str(v.get("masterGroup", "")).lower():
                continue
            k = str(b["id"])
            if k in beats:
                raise ValueError("Duplicate beat ID " + k)
            flat = {f: v.get(f[3:]) if f.startswith("v2.") else b.get(f) for f in FIELDS}
            who = KEY.get(b.get("doctor"))
            for tagname in TAGS:
                flat['flags.'+tagname] = tagname in b.get('flags',[])
            for f in CHECKS:
                flat[f] = bool(flat[f])
            family = v.get("timelineStory") or v.get("masterRow")
            if k in SOURCES or k in (LOOM,'256c'):
                family = None
            flat.update(classes=v.get('classes') or {},classSources=v.get('classSources') or {},branchId=b.get('branchId') or v.get('branchId'),storyId=b.get('storyId'),btId=v.get('btId'),who=who,sharedWith=v.get('sharedWith'),rank=RANK.get(who,999),base=v.get('timelineBase'),
                        fullTV=is_anchor(b),family=family, id=k, title=b.get("title", ""), doctor=b.get("doctor") or path.stem,
                        media=classify(b), dataset=path.name, gold=is_anchor(b), order=v.get("masterOrder"),
                        group=LABELS.get(who) or v.get("masterGroup") or b.get("doctor"), anchor=b.get("afterTV"),
                        pass2=bool(v.get("pass2Cast")), weak=v.get("placement") == "default" or bool(v.get("unknownLocationProxy")),
                        prior=v.get("dateBeforeAHistory"), precision=v.get("datePrecision"))
            if flat["gold"]:
                flat["v2.orderRating"] = "high"
            beats[k] = flat
    return beats


class StructUndo:
    """One undoable delete or split: restores the input file exactly as it was and re-adds the beat to the desk."""
    def __init__(self, restore):
        self.restore = restore


DROP_FILE = DOC / "dropped_new_beats_v1.csv"
SPLIT_FILE = DOC / "split_beats_v1.json"
DATE_DETAIL = re.compile(r"^(date(?!Source|Status|Before)|year(From|To|Low|High|Min|Max|Start|End|Range|Bounds))")
BOUND_KEY = re.compile(r"^year(From|To|Low|High|Min|Max|Start|End|Range|Bounds)")
LINK_FIELDS = ("v2.afterBeat", "v2.beforeBeat")


class Desk:
    def __init__(self, root):
        self.root = root
        self.csv = root / DOC / "beat_corrections_v1.csv"
        self.docs = read_docs(root)
        self.beats = load_beats(root,self.docs)
        self.approved = None
        self.archive = None
        self.history = []
        self.undo = []
        self._eff = None
        self.changes = []
        self.proposals = {r["beat id"]: r for r in rows(root / DOC / "present_day_interp_v1.csv")}
        self.cast_fills = {r["beat id"] for r in rows(root / DOC / "pass2_cast_v1.csv")}
        in_data = self.all_ids()                                     # every dataset, not only the Doctors the desk shows
        self._seen = {rel: self._file_bytes(rel) for rel in (DROP_FILE, SPLIT_FILE)}
        self._seen_data = self._data_sig()
        # Pending = still in the built data. Rows for beats the desk does not show (spin-offs, variants) are pending too; only editable beats are hidden.
        self.pending_drops = [r for r in rows(root / DROP_FILE) if r["beat id"] in in_data] if (root / DROP_FILE).exists() else []
        for r in self.pending_drops:
            self.beats.pop(r["beat id"], None)
        dropped = {r["beat id"] for r in rows(root / DROP_FILE)}       # an entry whose beat was dropped later, or whose host is gone, is not pending
        self.pending_splits = [s for s in self.split_entries() if "SPL-%s-%d" % (s["host"], s["n"]) not in in_data | dropped and s["host"] in in_data]
        latest = {}
        line_numbers = {}
        for number, row in enumerate(rows(self.csv), 2):
            k, field = row["beat id"], row["field"]
            if k in self.beats and field in FIELDS:
                try:
                    value = json.loads(row[HEADER[2]])
                except json.JSONDecodeError as error:
                    raise ValueError(f"Correction record {number}, {k} {field}: {error}") from error
                line_numbers[k, field] = number
                latest[k, field] = (value, row["reason"])
                if row["reason"].startswith("[Desk "):
                    self.history.append([k, field, value, row["reason"]])
        for k in self.cast_fills & self.beats.keys():
            self.beats[k]["pass2"] = True
        for (k, field), (value, reason) in latest.items():
            b = self.beats[k]
            if b[field] != value:
                b.setdefault("differences", {})[field] = value
                if reason.startswith("[Desk "):
                    b.setdefault("original", {})[field] = b[field]
                    del b["differences"][field]
                    b[field] = value
        try:
            resolve(self.beats)
        except (ValueError, TypeError) as error:
            relevant = [f"{n}: {k} {field}" for (k, field), n in line_numbers.items()
                        if latest[k, field][1].startswith("[Desk ") and
                        field in (*LIMITS, *LINKS, "year", "mainlineOrder", "v2.seamlessBefore", "v2.seamlessAfter")]
            raise ValueError(f"{error}\nCheck beat_corrections_v1.csv records (header = 1)\n" +
                             "\n".join(relevant)) from error
        if not self.beats or not self.csv.exists():
            raise ValueError("Run from a full Graph Lord checkout with built data and corrections.")

    def raw_beat(self, key):
        for name, doc in self.docs.items():
            for raw in doc["beats"]:
                if str(raw["id"]) == key:
                    return raw, name
        raise ValueError("Unknown beat " + key)

    def all_ids(self):
        ids = set()
        for path in (self.root / "data").glob("*.json"):
            doc = json.loads(path.read_text(encoding="utf-8")) if path.name != "manifest.json" else {}
            ids |= {str(b["id"]) for b in (doc.get("beats", []) if isinstance(doc, dict) else [])}
        return ids

    def allocated_ids(self):
        """Every beat ID ever allocated: built data, the ID registry (retired IDs too), and drop rows. A removed split can never reuse one."""
        ids = self.all_ids() | {r["beat id"] for r in rows(self.root / DROP_FILE)}
        reg = self.root / "docs/migration/beat_ids_v1.csv"
        if reg.exists():
            with reg.open(encoding="utf-8-sig", newline="") as fh:
                ids |= {r[1] for r in list(csv.reader(fh))[1:] if len(r) > 1}
        return ids

    def split_entries(self):
        path = self.root / SPLIT_FILE
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []

    def story_of_split(self, s):
        """Prediction only (the build decides). Follows scripts/story_register_v1.py: a story is one series, clean title and medium family; Prose folds into
        Novel or Short story of the same title; titles ruled separate or beats with no medium cannot be matched here, so they say verify after build."""
        key = lambda x: re.sub(r"[^a-z0-9]", "", re.sub(r"^(doctor who and|dr\.? who and)\s+", "", (x or "").strip().lower()))
        PREFIX = {"Sarah Jane Smith": "SJ", "Torchwood": "TW", "Gallifrey": "GAL", "UNIT": "UNIT", "Bernice Summerfield": "BS", "Companions' adventures": "CA",
                  "Adric": "CA", "Rose Tyler": "RT", "Memory Tardis (Tales of the Tardis)": "MT", "K9 (Australian series)": "K9"}   # keep in step with the register script
        SEPARATE = {key(x) for x in ("The Daleks", "The Gift", "The Revenants", "Return of the Daleks", "The Return of the Daleks")}
        series = lambda fname, b: (PREFIX.get((b.get("v2") or {}).get("masterGroup"), "XX") if fname == "spinoffs.json" else "DW")
        try:
            host_raw, host_file = self.raw_beat(s["host"])
        except ValueError:
            return "unknown host"
        k, ser = key(s["title"]), series(host_file, host_raw)
        if k in SEPARATE:
            return "uncertain: verify after build (title ruled separate per Doctor and medium)"
        same = []
        for p in sorted((self.root / "data").glob("*.json")):
            if p.name == "manifest.json":
                continue
            for b in json.loads(p.read_text(encoding="utf-8")).get("beats", []):
                if key(b.get("title")) == k and series(p.name, b) == ser:
                    same.append(b)
        media = lambda b: (b.get("v2") or {}).get("media")
        fs = {media(b) for b in same} - {None, "None"}
        mine = media(host_raw)
        if mine in (None, "None"):
            return "uncertain: verify after build (the host has no medium)"
        def fold(m):
            return ("Novel" if "Novel" in fs else "Short story") if m == "Prose" and fs & {"Novel", "Short story"} else m
        mine = fold(mine)
        ids = {b.get("storyId") for b in same if media(b) not in (None, "None") and fold(media(b)) == mine and b.get("storyId")}
        if any(media(b) in (None, "None") for b in same) and not ids:
            return "uncertain: verify after build (a matching beat has no medium)"
        if not ids:
            return "new story"
        return next(iter(ids)) if len(ids) == 1 else "ambiguous: verify after build (%s)" % ", ".join(sorted(ids))

    def structure_pending(self):
        return {"drops": [[r["beat id"], r["title"], r["reason"]] for r in self.pending_drops],
                "splits": [["SPL-%s-%d" % (s["host"], s["n"]), s["host"], s["title"], s.get("note", ""), s.get("dateConfidence", ""), self.story_of_split(s)] for s in self.pending_splits],
                "conflicts": [["SPL-%s-%d" % (s["host"], s["n"]), s["host"]] for s in self.pending_splits if s["host"] in {r["beat id"] for r in self.pending_drops}]}

    def _file_bytes(self, rel):
        p = self.root / rel
        return p.read_bytes() if p.exists() else None

    def _data_sig(self):
        out = {}
        for p in sorted((self.root / "data").glob("*.json")):
            s = p.stat(); out[p.name] = (s.st_size, s.st_mtime_ns)
        return out

    def _guard_files(self, built=True):
        """Refuse when the drop or split file was changed outside this desk (a build, a hand edit): the desk's picture is stale."""
        for rel in (DROP_FILE, SPLIT_FILE):
            if self._file_bytes(rel) != self._seen.get(rel):
                raise ValueError("%s changed outside the editor (a build or another edit). Restart the editor before deleting or splitting." % rel.name)
        if built and self._data_sig() != self._seen_data:
            raise ValueError("The built data changed outside the editor (a build or deploy). Restart the editor before deleting, splitting or undoing.")

    def _write(self, rel, data):
        """Atomic write (temp file then replace); remembers the bytes so a later outside change is detected."""
        p = self.root / rel
        tmp = p.with_name(p.name + ".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, p)
        self._seen[rel] = data

    def references_to(self, key):
        """Every effective inbound reference to a beat: all datasets (any field holding the ID, sourceIds, splitFrom, branch anchors),
        the desk's current values, saved corrections, the branch table and pending splits."""
        found = []
        def scan(owner, node, path):
            if isinstance(node, dict):
                for k, v in node.items():
                    scan(owner, v, path + "." + str(k) if path else str(k))
            elif isinstance(node, list):
                for v in node:
                    scan(owner, v, path)
            elif isinstance(node, str) and node == key and path != "id" and owner != key:
                found.append((owner, path))
        for p in (self.root / "data").glob("*.json"):
            if p.name == "manifest.json":
                continue
            for b in json.loads(p.read_text(encoding="utf-8")).get("beats", []):
                scan(str(b["id"]), b, "")
        for owner, b in self.beats.items():
            for f in LINK_FIELDS:
                if b.get(f) == key and owner != key:
                    found.append((owner, f))
        for r in rows(self.csv):
            try:
                if r["beat id"] != key and json.loads(r[HEADER[2]]) == key:
                    found.append((r["beat id"], r["field"]))
            except (json.JSONDecodeError, KeyError):
                pass
        bt = self.root / "docs/migration/divergent_branches_v1.csv"
        if bt.exists():
            for r in rows(bt):
                if key in r.values():
                    found.append(("branch " + r.get("branch id", "?"), "branch table"))
        for s in self.split_entries():
            if s["host"] == key and "SPL-%s-%d" % (s["host"], s["n"]) != key:
                found.append(("SPL-%s-%d" % (s["host"], s["n"]), "pending or recorded split of this beat"))
        seen, out = set(), []
        for x in found:
            if x not in seen:
                seen.add(x); out.append(x)
        return out

    def delete_beat(self, request):
        """Delete = one row in dropped_new_beats_v1.csv (the sanctioned route). Everything is validated before anything is written."""
        self.check_branch()
        self._guard_files()
        key, reason = str(request.get("id")), (request.get("reason") or "").strip()
        b = self.beats.get(key)
        if b is None:
            raise ValueError("Unknown beat " + key)
        if not reason:
            raise ValueError("Give a reason for deleting this beat.")
        if key.startswith("GL-"):
            raise ValueError("Editor-created beats cannot be deleted here.")
        if b["gold"] or b.get("v2.boundary") or b.get("v2.fixedAnchor") or b.get("fullTV"):
            raise ValueError("Protected, boundary, fixed-anchor and full TV beats cannot be deleted.")
        refs = self.references_to(key)
        if refs:
            raise ValueError("Beat %s is still referenced by %s. Resolve those first." % (key, "; ".join("%s (%s)" % x for x in refs[:5])))
        stamp = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        buf = io.StringIO(newline="")
        csv.writer(buf, lineterminator="\n").writerow([key, b.get("title") or key, "%s (Desk %s %s)" % (reason, stamp, getpass.getuser())])
        before = self._file_bytes(DROP_FILE)
        if before is None:
            raise ValueError("dropped_new_beats_v1.csv is missing.")
        after = before + (b"" if before.endswith(b"\n") else b"\n") + buf.getvalue().encode()
        trial = dict(self.beats); trial.pop(key)
        resolve(trial)                                               # candidate state must resolve before anything is persisted
        self._write(DROP_FILE, after)
        row = [r for r in rows(self.root / DROP_FILE)][-1]
        self.pending_drops.append(row)
        removed = self.beats.pop(key)
        resolve(self.beats)
        def restore():
            self._guard_files()
            if self._file_bytes(DROP_FILE) != after:
                raise ValueError("dropped_new_beats_v1.csv changed after this delete; undo refused. Restart the editor.")
            self._write(DROP_FILE, before)
            self.pending_drops.remove(row)
            self.beats[key] = removed
            resolve(self.beats)
        self.undo.append(StructUndo(restore))
        self.changes.append([key, "deleted", b.get("title"), None, reason]); self.history.append([key, "deleted", None, reason])
        self.approved = None; self.archive = None
        return self.state()

    def split_beat(self, request):
        """Split = one entry in split_beats_v1.json (the sanctioned route): a new beat SPL-<host>-<n> inheriting cast, era, flags and branch from the host.
        Date and place keep the host's uncertainty unless entered; entered values are 'unverified (editor entry)' and become 'owner' only when ruled."""
        self.check_branch()
        self._guard_files()
        key, reason = str(request.get("id")), (request.get("reason") or "").strip()
        h = self.beats.get(key)
        if h is None:
            raise ValueError("Unknown beat " + key)
        if key.startswith(("GL-", "SPL-")):
            raise ValueError("Split a story beat; editor-created and split beats cannot be split here.")
        if key in {r["beat id"] for r in self.pending_drops}:
            raise ValueError("That beat is pending deletion.")
        title = (request.get("title") or "").strip()
        if not title or title == h.get("title") or len(title) > 200:
            raise ValueError("Give the new beat its own title (different from the host).")
        if not reason:
            raise ValueError("Give a reason for the split.")
        def number(name, default):
            v = request.get(name)
            if v in (None, ""):
                return default
            if type(v) not in (int, float) or not math.isfinite(v):
                raise ValueError("Expected a number for " + name)
            return v
        raw, _ = self.raw_beat(key)
        rv = raw.get("v2", {})
        # One effective host snapshot with saved edits applied (the desk's flat record, then its range midpoint) for every copied date and place field
        mid = h.get("midpoint")
        eff_year = mid if mid is not None else h["year"]
        eff_label = ("%s to %s (midpoint)" % (h["v2.yearFrom"] if h.get("v2.yearFrom") is not None else h["year"], h.get("v2.yearTo"))) if mid is not None else (h.get("yearLabel") or raw.get("yearLabel") or "%s CE" % h["year"])
        eff_conf = "inferred" if mid is not None else (h.get("dateConfidence") or raw.get("dateConfidence") or "unknown")
        eff_status = "interpolated" if mid is not None else (h.get("v2.dateStatus") or rv.get("dateStatus") or "unknown")
        eff_loc_status = h.get("v2.locationStatus") or rv.get("locationStatus") or "unknown"
        year, y = number("year", eff_year), number("y", h["y"])
        if y is None or year is None:
            raise ValueError("The host has no year or band; enter them.")
        location = (request.get("location") or "").strip()
        label_in = (request.get("yearLabel") or "").strip()
        # Date and place are judged separately. Date = year and label; place = location text and band (y).
        date_copied = year == eff_year and (not label_in or label_in == eff_label)
        place_copied = (not location or location == (h.get("location") or "")) and y == h["y"]
        ruled = request.get("ownerRuled") is True
        used = [s["n"] for s in self.split_entries() if s["host"] == key] + [int(re.fullmatch(r"SPL-.+-(\d+)", x).group(1)) for x in
                self.allocated_ids() if re.fullmatch(r"SPL-%s-\d+" % re.escape(key), x)]
        stamp = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        who = "Desk %s %s" % (stamp, getpass.getuser())
        entry = {"host": key, "n": max(used + [1]) + 1, "title": title, "location": location or h.get("location") or "",
                 "y": y, "year": year,
                 "yearLabel": eff_label if date_copied else (label_in or "%s CE (editor entry)" % year),
                 "band basis": (rv.get("bandBasis") or "copied from host (editor split)") if place_copied else "entered in the editor split",
                 "setting": "", "source": "Editor split (%s)" % who, "page": "Editor", "tier": "editor", "provenance": "editor",
                 "note": "%s (%s)" % (reason, who),
                 "dateConfidence": "owner" if ruled else eff_conf if date_copied else "unverified (editor entry)",
                 "locationConfidence": "owner" if ruled else (raw.get("locationConfidence") or "unknown") if place_copied else "unverified (editor entry)",
                 "dateStatus": eff_status if date_copied else "editor entry, unverified",
                 "locationStatus": eff_loc_status if place_copied else "editor entry, unverified"}
        if date_copied:   # every date detail of the host travels with the date: precision, bounds (yearFrom/yearTo and others), offsets
            extra = {k: copy.deepcopy(v) for k, v in rv.items() if DATE_DETAIL.match(k)}
            if mid is None:   # no active range: drop stale raw bounds, and the range precision they implied (a saved edit may have cleared them)
                had_bounds = any(BOUND_KEY.match(k) for k in extra)
                extra = {k: v for k, v in extra.items() if not BOUND_KEY.match(k)}
                if had_bounds and extra.get("datePrecision") == "range":
                    extra.pop("datePrecision")
                if had_bounds and extra.get("datePrecisionForced") == "range":
                    extra.pop("datePrecisionForced")
            if mid is not None:
                extra.update(yearFrom=h["v2.yearFrom"] if h.get("v2.yearFrom") is not None else h["year"], yearTo=h.get("v2.yearTo"), datePrecision="range")
            if extra:
                entry["v2Extra"] = extra
        path = self.root / SPLIT_FILE
        before = self._file_bytes(SPLIT_FILE) or b"[]"
        after = json.dumps(json.loads(before) + [entry], indent=1, ensure_ascii=False).encode("utf-8")
        self._write(SPLIT_FILE, after)
        self.pending_splits.append(entry)
        def restore():
            self._guard_files()
            if self._file_bytes(SPLIT_FILE) != after:
                raise ValueError("split_beats_v1.json changed after this split; undo refused. Restart the editor.")
            self._write(SPLIT_FILE, before)
            self.pending_splits.remove(entry)
        self.undo.append(StructUndo(restore))
        self.changes.append([key, "split", None, "SPL-%s-%d" % (key, entry["n"]), reason]); self.history.append([key, "split", entry["title"], reason])
        self.approved = None; self.archive = None
        return self.state()

    def branch_ids(self):
        # Selectable branches: only rows of the CSV table. branch_table() also lists unregistered IDs for inspection; those are not selectable.
        path = self.root / "docs/migration/divergent_branches_v1.csv"
        return {r["branch id"] for r in rows(path)} if path.exists() else set()

    def check_classes(self, edits):
        """Validate the final effective state (all datasets, saved corrections, this save) with the builder's own projection,
        so a save the build would reject is refused before any CSV write. Covers branch-only edits, story peers outside the desk,
        undo, batches and the story/beat override table."""
        if not any(fields for fields in edits.values()):
            return
        if self._eff is None:
            self._eff = {}
            for path in sorted((self.root / "data").glob("*.json")):
                if path.name == "manifest.json":
                    continue
                doc = json.loads(path.read_text(encoding="utf-8"))
                for b in doc.get("beats", []) if isinstance(doc, dict) else []:
                    v = b.get("v2") or {}
                    self._eff[str(b["id"])] = {"id": b["id"], "storyId": b.get("storyId"), "flags": b.get("flags", []), "branchId": b.get("branchId"),
                        "v2": {k: x for k, x in v.items() if k in ("btId", "doctorsPresent", "branchId") or k.startswith("cls_")}}
        beats = deepcopy(self._eff)
        def put(key, f, value):
            b = beats.get(str(key))
            if b is None:
                return
            if f.startswith("v2."):
                b["v2"][f[3:]] = value
            else:
                b[f] = value
        for r in rows(self.csv):                                   # corrections already saved but not yet built
            if r["field"] == "branchId" or r["field"].startswith("v2.cls_"):
                put(r["beat id"], r["field"], json.loads(r["new value (JSON)"]))
        for key, fields in edits.items():
            for f, v in fields.items():
                put(key, f, v)
        script = self.root / SCRIPTS / "story_classes_v1.py"
        if not script.exists():                                      # test roots carry only data; use this checkout's copy
            script = Path(__file__).resolve().parents[1] / SCRIPTS / "story_classes_v1.py"
        spec = importlib.util.spec_from_file_location("story_classes_v1", script)
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        try:
            module.project(list(beats.values()), module.load_overrides(self.root / "docs/migration/story_classifications_v1.csv"))
        except ValueError as error:
            raise ValueError("Refused, the build would reject this: %s" % error) from error

    def branch_table(self):
        # Read-only: docs/migration/divergent_branches_v1.csv is edited as a CSV. Counts are live from the loaded data.
        path = self.root / "docs/migration/divergent_branches_v1.csv"
        count = {}
        for doc in self.docs.values():
            for raw in doc["beats"]:
                x = raw.get("branchId") or (raw.get("v2") or {}).get("branchId")
                if x:
                    count[x] = count.get(x, 0) + 1
        out = []
        for r in rows(path) if path.exists() else []:
            g = lambda prefix: next((v for k, v in r.items() if k.startswith(prefix)), "")   # named columns, tolerant of header suffixes
            out.append([g("branch id"), g("display name"), count.get(g("branch id"), 0), g("splits from"), g("end state"), g("rejoin"), g("description"), g("evidence")])
        known = {r[0] for r in out}
        out += [[k, "(not in the table yet)", n, "", "", "", "", ""] for k, n in sorted(count.items()) if k not in known]
        return out

    def state(self):
        bounds = validate(self.beats) or {}
        return dict(doctors=LABELS,boundaries={k:{side:bounds[k,side]['id'] if (k,side) in bounds else None
                    for side in ('start','end')} for k in LABELS},beats=list(self.beats.values()), proposals=self.proposals,
                    history=self.history[-200:], undo=len(self.undo), changes=self.changes, structure=self.structure_pending(),
                    branches=self.branch_table())

    def check_branch(self):
        # The existing builder handles both top-level and v2.* fields in file order.
        if (self.root / ".git").exists():
            try:
                branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=self.root, text=True).strip()
            except (OSError, subprocess.CalledProcessError) as error:
                raise ValueError("Cannot verify the work branch. Check Git is installed and on PATH.") from error
            if branch in ("", "main", "master"):
                raise ValueError("Switch to a work branch before saving.")

    def save(self, request):
        self.check_branch()
        undoing = request.get("undo")
        if undoing and not self.undo:
            raise ValueError("Nothing to undo in this session.")
        if undoing and isinstance(self.undo[-1], StructUndo):
            self.undo[-1].restore()                                    # raises (and keeps the entry) if the files changed outside
            self.undo.pop()
            self.changes.append([None, "undo", None, None, "Undo of a delete or split"])
            self.approved = None; self.archive = None
            return self.state()
        edits = self.undo[-1] if undoing else expand(self.beats,request["edits"])
        stamp = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        reason = "[Desk %s %s] %s" % (stamp, getpass.getuser(), "Undo" if undoing else request.get("reason") or "Manual edit")
        changes, reverse = [], {}
        for key, fields in edits.items():
            b = self.beats[key]
            for f, new in fields.items():
                if f in RATINGS and new not in LEVELS and not undoing:
                    raise ValueError("Unknown confidence")
                if not undoing and ((b["gold"] and f=="mainlineOrder") or (b["fullTV"] and f=="v2.orderRating")):
                    raise ValueError("Full TV episode order is fixed.")
                if f not in FIELDS:
                    raise ValueError("Unsupported field " + f)
                if f == "branchId" and new and not undoing and new not in self.branch_ids():
                    raise ValueError("Unknown branch " + str(new) + " (only branches in divergent_branches_v1.csv can be assigned)")
                if f in ("friends", "foes") and key in self.cast_fills and new:
                    raise ValueError("This cast is filled after corrections by pass2_cast_v1.csv.")
                if f in ("year", "y") and new is None and not undoing:
                    raise ValueError("Enter a numeric " + f + ".")
                if new is not None:
                    if f in EXTRA:
                        pass  # checked by expand before any writes
                    elif f.startswith("v2.seamless"):
                        if not isinstance(new, bool):
                            raise ValueError("Expected a checkbox")
                    elif f in NUMBERS:
                        if type(new) not in (float, int) or not math.isfinite(new):
                            raise ValueError("Expected a finite number for " + f)
                    elif not isinstance(new, str):
                        raise ValueError("Expected text for " + f)
                if new != b[f]:
                    reverse.setdefault(key, {})[f] = b[f]
                    changes.append([key, f, b[f], new])
            # Changing the bounds of a sourced range leaves the old source describing other years: the same save must also state the new basis.
            if not undoing and any(f in ("v2.yearFrom", "v2.yearTo") and new != b[f] for f, new in fields.items()) \
                    and range_sourced({"dateStatus": b["v2.dateStatus"], "dateSource": b["v2.dateSource"]}) \
                    and not any(f in ("v2.dateSource", "v2.dateStatus") and new != b[f] for f, new in fields.items()):
                raise ValueError(key + ": the range bounds changed on a sourced date. Also enter the new date source (or change the status) so the old source is not left describing other years.")
        if not changes:
            raise ValueError("No changes to save.")
        candidate = {k: dict(b, **edits.get(k, {})) for k, b in self.beats.items()}
        resolve(candidate)
        self.check_classes({k: {f: v for f, v in fields.items() if f == "branchId" or f.startswith("v2.cls_")} for k, fields in edits.items()})
        if not undoing:
            for k,b in candidate.items():
                prior = self.beats[k]
                if b['slot'] == prior['slot']:
                    continue
                if prior['gold'] or b['gold']:
                    raise ValueError('A protected beat cannot be moved')
                if b['slot'] is not None and any(x < b['slot'] < y for x,y in b['blocked']):
                    raise ValueError('Move would break a seamless connection')
        if not undoing:
            for key, fields in edits.items():
                value = fields.get('mainlineOrder')
                if candidate[key]['gold'] and value is not None:
                    raise ValueError('Protected position')
                if value is not None and any(b['id']!=key and b['group']==candidate[key]['group'] and b['slot']==value for b in candidate.values()):
                    raise ValueError('That timeline position is occupied')
                if value is not None and any(a < value < z for a,z in candidate[key]['blocked']):
                    raise ValueError('Quick move would break a seamless connection.')
        buf = io.StringIO(newline="")
        writer = csv.writer(buf)
        for k, f, old, new in changes:
            writer.writerow([k, f, json.dumps(new, ensure_ascii=False), reason])
        with self.csv.open("rb+") as out:
            if next(csv.reader([out.readline().decode("utf-8-sig")])) != HEADER:
                raise ValueError("Unexpected corrections header.")
            out.seek(-1, 2)
            prefix = b"" if out.read(1) in (b"\n", b"\r") else b"\n"
            out.seek(0, 2)
            out.write(prefix + buf.getvalue().encode())
        for k, f, old, new in changes:
            b = self.beats[k]
            b.setdefault("original", {}).setdefault(f, old)
            b[f] = new
            b.get("differences", {}).pop(f, None)
            self.history.append([k, f, new, reason])
            self.changes.append([k, f, old, new, reason])
        resolve(self.beats)
        self.approved = None
        self.archive = None
        if undoing:
            self.undo.pop()
        else:
            self.undo.append(reverse)
        return self.state()

    def export(self, name):
        if name not in {b["dataset"] for b in self.beats.values()}:
            raise ValueError("Unknown dataset")
        doc = deepcopy(self.docs[name])
        gone = {r["beat id"] for r in self.pending_drops}
        doc["beats"] = [b for b in doc["beats"] if str(b["id"]) not in gone]
        return project(doc, self.beats, overlay=True).encode()

    def deploy(self, request):
        self.check_branch()
        self._guard_files(built=False)
        if self.pending_drops or self.pending_splits:
            raise ValueError("Deleted and split beats are pending; they are applied by the build chain, not by this deploy.")
        if not self.approved or request.get("confirm") != "yes" or request.get("preview") != self.approved[0]:
            raise ValueError("Confirm a passed preview first.")
        _, expected = self.approved
        self.approved = None
        result = publish(self.root, self.archive, self.csv, expected)
        self._seen_data = self._data_sig()
        return result

    def preview(self):
        self._guard_files(built=False)
        if self.pending_drops or self.pending_splits:
            return {"ok": False, "download": False, "preview": None, "changed": [], "conflicts": [],
                    "log": "Deleted and split beats change the beat set and the ID registry, so they are applied by the build chain "
                           "(build, ID registry, review), not by this deploy. Pending: %d deletes, %d splits. Ask Clive to build them; "
                           "ordinary corrections can deploy again once they are in the data." % (len(self.pending_drops), len(self.pending_splits))}
        expected = snapshot(self.root, self.csv)
        self.approved = None
        self.archive = None
        # Only the builder's input directories are needed. Never point GL_REPO at the checkout.
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp)
            # docs/migration holds the ID crosswalk the builder writes into the data; optional so older checkouts still build.
            for sub in [DOC, Path("data/archive_v1"), Path("docs/migration")]:
                if sub.name != "migration" or (self.root / sub).exists():
                    shutil.copytree(self.root / sub, dest / sub)
            folder = SCRIPTS.parents[1]
            (dest / folder).mkdir(parents=True)
            for file in (self.root / folder).glob("doctor_*_first_pass_v*.csv"):
                shutil.copy(file, dest / folder)
            script = self.root / SCRIPTS / "build_v2.py"
            result = subprocess.run([sys.executable, "-I", str(script)], cwd=dest,
                                    env=dict(os.environ, GL_REPO=str(dest)), capture_output=True,
                                    encoding="utf-8", errors="replace", timeout=180)
            log = result.stdout + result.stderr
            if result.returncode:
                return {"ok": False, "log": log[-2800:]}
            built = load_beats(dest)
            checks = {(k, f): self.beats[k][f] for k, f, *_ in self.changes}
            for k, b in self.beats.items():
                for f in b.get("original", {}):
                    checks.setdefault((k, f), b[f])
                # Compare saved constraints with their resolved output, including
                # the original range start retained alongside the midpoint.
                if b["midpoint"] is not None:
                    start = b["v2.yearFrom"] if b["v2.yearFrom"] is not None else b["year"]
                    checks[k, "v2.yearFrom"] = start
                    checks[k, "year"] = b["midpoint"]
                    checks[k, "yearLabel"] = "%s to %s (midpoint)" % (start, b["v2.yearTo"])
                    if not range_sourced({"dateStatus": b["v2.dateStatus"], "dateSource": b["v2.dateSource"]}):
                        checks[k, "v2.dateStatus"] = "interpolated"
                        checks[k, "v2.dateSource"] = "Editor range midpoint"
                        checks[k, "dateConfidence"] = "inferred"
                if not b["gold"] and any(b.get(f) for f in (*LINKS, "v2.seamlessAfter", "v2.seamlessBefore")):
                    checks[k, "mainlineOrder"] = b["slot"]
            conflicts = [[k, f, val, built.get(k, {}).get(f)] for (k, f), val in checks.items()
                         if k not in built or built[k][f] != val]
            resolve(built)
            out = io.BytesIO()
            with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
                for path in (dest / "data").glob("doctor_[0-9][0-9].json"):
                    archive.writestr(path.name, path.read_bytes())
            self.archive = out.getvalue()
            audit = re.search(r"audit problems:\s*(\d+)", log)
            passed = bool(audit and audit[1] == "0" and not conflicts)
            pending = []
            if passed:
                pending = [p.name for p in changes(self.root, self.archive)]
                if pending:
                    self.approved = (secrets.token_hex(16), expected)
            first = self.root / "data" / "doctor_01.json"
            migration = "doctor_16.json" in pending and not json.loads(first.read_text(encoding="utf-8-sig")).get("timelineRevision")
            return {"migration": migration, "download": True, "ok": passed, "preview": self.approved[0] if self.approved else None, "changed": pending, "conflicts": conflicts,
                    "log": (audit[0] if audit else "No audit count") + "\n" + log[-1500:]}


class Handler(BaseHTTPRequestHandler):
    def send(self, data, mime="application/json", status=200):
        buf = (json.dumps(data, allow_nan=False) if mime == "application/json" else data).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(buf)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(buf)

    def do_GET(self):
        if self.headers.get("Host") != self.server.address:
            return self.send_error(403)
        if getattr(self.server, "startup_error", None):
            return self.send(self.server.startup_error, "text/plain", 409)
        if self.path.split("?")[0] == "/":
            page = Path(__file__).with_name("index.html").read_text(encoding="utf8")
            self.send(page.replace("__TOKEN__", TOKEN), "text/html")
        elif self.path == "/build.zip" or re.fullmatch(r"/doctor_[0-9]{2}\.json", self.path):
            archive = self.path == "/build.zip"
            data = self.server.desk.archive if archive else self.server.desk.export(self.path[1:])
            if not data:
                return self.send_error(404)
            self.send_response(200)
            self.send_header("Content-Type", "application/zip" if archive else "application/json")
            self.send_header("Content-Disposition", "attachment; filename=" + self.path[1:])
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif self.path.startswith("/raw/"):
            try:
                raw, _ = self.server.desk.raw_beat(urllib.parse.unquote(self.path[5:]))
            except ValueError:
                return self.send_error(404)
            self.send(json.dumps(raw, indent=2, ensure_ascii=False), "text/plain")
        elif self.path == "/state":
            self.send(self.server.desk.state())
        else:
            self.send_error(404)

    def do_POST(self):
        if self.headers.get("Host") != self.server.address or self.headers.get("X-Desk") != TOKEN:
            return self.send_error(403)
        try:
            if getattr(self.server, "startup_error", None):
                return self.send({"error": self.server.startup_error}, status=409)
            payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if self.path == "/save":
                self.send(self.server.desk.save(payload))
            elif self.path == "/delete":
                self.send(self.server.desk.delete_beat(payload))
            elif self.path == "/split":
                self.send(self.server.desk.split_beat(payload))
            elif self.path == "/deploy":
                self.send(self.server.desk.deploy(payload))
            elif self.path == "/preview":
                self.send(self.server.desk.preview())
            else:
                self.send_error(404)
        except Exception as e:
            self.send({"error": str(e)}, status=400)


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        try:
            server.desk = Desk(ROOT)
        except ValueError as error:
            server.startup_error = f"Editor paused. Correct the input and restart. No edits applied.\n{error}"
            print(server.startup_error, flush=True)
        server.address = "127.0.0.1:%s" % server.server_port
        url = "http://" + server.address + "/"
        print("Graph Lord editor", url, flush=True)
        if "--no-browser" not in sys.argv:
            webbrowser.open(url)
        server.serve_forever()
