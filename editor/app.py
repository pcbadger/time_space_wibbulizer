"""Graph Lord beat desk. Run python editor/app.py from a working copy."""
import csv
import datetime
import getpass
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
from editor.chronology import (EXTRA, CHECKS, TAGS, KEY, RANK, LABELS, SOURCES, LOOM,
                        read_docs, expand, validate)
from editor.deployment import snapshot, changes, publish
from editor.timeline import classify, is_anchor, resolve, project, RATINGS, LIMITS, LINKS, LEVELS
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = Path(__file__).resolve().parents[1]
DOC = Path("docs/eyespider_combined_list")
SCRIPTS = Path("exchanges/all_doctors_first_pass/eyespider/scripts")
FIELDS = "year yearLabel dateConfidence location y note friends foes monsters mainlineOrder v2.dateStatus v2.dateSource v2.locationStatus v2.locationSource".split()
FIELDS.extend(EXTRA)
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
            flat.update(storyId=b.get('storyId'),btId=v.get('btId'),who=who,sharedWith=v.get('sharedWith'),rank=RANK.get(who,999),base=v.get('timelineBase'),
                        fullTV=is_anchor(b),family=family, id=k, title=b.get("title", ""), doctor=b.get("doctor") or path.stem,
                        media=classify(b), dataset=path.name, gold=is_anchor(b), order=v.get("masterOrder"),
                        group=LABELS.get(who) or v.get("masterGroup") or b.get("doctor"), anchor=b.get("afterTV"),
                        pass2=bool(v.get("pass2Cast")), weak=v.get("placement") == "default" or bool(v.get("unknownLocationProxy")),
                        prior=v.get("dateBeforeAHistory"), precision=v.get("datePrecision"))
            if flat["gold"]:
                flat["v2.orderRating"] = "high"
            beats[k] = flat
    return beats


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
        self.changes = []
        self.proposals = {r["beat id"]: r for r in rows(root / DOC / "present_day_interp_v1.csv")}
        self.cast_fills = {r["beat id"] for r in rows(root / DOC / "pass2_cast_v1.csv")}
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

    def raw_save(self, request):
        """Edit one beat as raw JSON. Each changed top-level field (and each changed v2 field) becomes one corrections row,
        exactly as the builder already reads them. A removed field is written as null. IDs cannot change."""
        self.check_branch()
        key = str(request.get("id"))
        old, name = self.raw_beat(key)
        if key.startswith("GL-"):
            raise ValueError("Editor-created beats cannot take corrections; edit them in the editor fields.")
        try:
            new = json.loads(request.get("json", ""))
        except json.JSONDecodeError as error:
            raise ValueError("Not valid JSON: %s" % error) from error
        if not isinstance(new, dict) or not isinstance(new.get("v2", {}), dict):
            raise ValueError("Expected one beat object (with v2 as an object).")
        for locked in ("id", "storyId"):
            if new.get(locked) != old.get(locked):
                raise ValueError(locked + " cannot be changed here.")
        if new.get("v2", {}).get("btId") != old.get("v2", {}).get("btId"):
            raise ValueError("v2.btId cannot be changed here.")
        edits = {}
        for f in set(old) | set(new):
            if f in ("v2", "id"):
                continue
            if old.get(f) != new.get(f):
                edits[f] = new.get(f)
        for f in set(old.get("v2", {})) | set(new.get("v2", {})):
            if old.get("v2", {}).get(f) != new.get("v2", {}).get(f):
                edits["v2." + f] = new.get("v2", {}).get(f)
        if not edits:
            raise ValueError("No changes to save.")
        stamp = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        reason = "[Desk %s %s] Raw JSON: %s" % (stamp, getpass.getuser(), request.get("reason") or "Manual raw edit")
        # Dry run on copies first: nothing is written if the beat no longer resolves.
        trial = json.loads(json.dumps(old)); trial.update({k: v for k, v in new.items() if k != "v2"}); trial["v2"] = new.get("v2", {})
        flat = load_beats(self.root, {name: {"beats": [trial]}}).get(key)
        candidate = {k: dict(b) for k, b in self.beats.items()}
        if flat is not None and key in candidate:
            candidate[key].update({f: flat[f] for f in FIELDS if f in flat})
        resolve(candidate)
        buf = io.StringIO(newline="")
        writer = csv.writer(buf)
        for f, v in edits.items():
            writer.writerow([key, f, json.dumps(v, ensure_ascii=False), reason])
        with self.csv.open("rb+") as out:
            if next(csv.reader([out.readline().decode("utf-8-sig")])) != HEADER:
                raise ValueError("Unexpected corrections header.")
            out.seek(-1, 2)
            prefix = b"" if out.read(1) in (b"\n", b"\r") else b"\n"
            out.seek(0, 2)
            out.write(prefix + buf.getvalue().encode())
        old.clear(); old.update(trial)
        if flat is not None and key in self.beats:
            b = self.beats[key]
            for f in FIELDS:
                if f in flat and b.get(f) != flat[f]:
                    b.setdefault("original", {}).setdefault(f, b.get(f))
                    self.changes.append([key, f, b.get(f), flat[f], reason]); self.history.append([key, f, flat[f], reason])
                    b[f] = flat[f]
            resolve(self.beats)
        for f, v in edits.items():
            if not (f in FIELDS):
                self.changes.append([key, f, None, v, reason]); self.history.append([key, f, v, reason])
        self.approved = None
        self.archive = None
        return self.state()

    def state(self):
        bounds = validate(self.beats) or {}
        return dict(doctors=LABELS,boundaries={k:{side:bounds[k,side]['id'] if (k,side) in bounds else None
                    for side in ('start','end')} for k in LABELS},beats=list(self.beats.values()), proposals=self.proposals,
                    history=self.history[-200:], undo=len(self.undo), changes=self.changes)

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
        if not changes:
            raise ValueError("No changes to save.")
        candidate = {k: dict(b, **edits.get(k, {})) for k, b in self.beats.items()}
        resolve(candidate)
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
        return project(doc, self.beats, overlay=True).encode()

    def deploy(self, request):
        self.check_branch()
        if not self.approved or request.get("confirm") != "yes" or request.get("preview") != self.approved[0]:
            raise ValueError("Confirm a passed preview first.")
        _, expected = self.approved
        self.approved = None
        return publish(self.root, self.archive, self.csv, expected)

    def preview(self):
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
            elif self.path == "/rawsave":
                self.send(self.server.desk.raw_save(payload))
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
