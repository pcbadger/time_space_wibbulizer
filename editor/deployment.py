"""Publish only the reviewed local Doctor files after verifying a complete backup."""
from .chronology import read_docs
import hashlib
import io
import json
import os
import tempfile
import zipfile
from datetime import datetime, timezone


def snapshot(root, corrections):
    files = sorted((root / 'data').glob('*.json')) + [corrections]
    return {p.name: hashlib.sha256(p.read_bytes()).digest() for p in files}


def changes(root, archive):
    changed = {}
    expected_docs = read_docs(root)
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        if sorted(z.namelist()) != sorted(expected_docs):
            raise ValueError('Expected a complete Doctor preview')
        for name in z.namelist():
            path = root / 'data' / name
            if path.parent != root / 'data' or path.is_symlink() or (not path.is_file() and name != 'doctor_16.json'):
                raise ValueError('Unexpected output file ' + name)
            content = z.read(name)
            old = json.loads(path.read_text(encoding='utf-8-sig')) if path.exists() else None
            new = json.loads(content)
            if sorted(str(x['id']) for x in expected_docs[name]['beats']) != sorted(str(x['id']) for x in new['beats']):
                raise ValueError('Beat IDs changed in ' + name)
            if old != new:
                changed[path] = content
    return changed


def publish(root, archive, corrections, expected):
    data = root / 'data'
    folder = data / 'archive'
    if folder.is_symlink():
        raise ValueError('Archive must be a local folder')
    folder.mkdir(exist_ok=True)
    name = datetime.now(timezone.utc).strftime('before-deploy-%Y%m%d-%H%M%S-%f.zip')
    if snapshot(root, corrections) != expected:
        raise ValueError('Data or edits changed. Preview again.')
    files = changes(root, archive)
    with tempfile.TemporaryDirectory(dir=data) as work:
        from pathlib import Path
        temp = Path(work)
        for path, content in files.items():
            (temp / path.name).write_bytes(content)
        with zipfile.ZipFile(temp / name, 'x', zipfile.ZIP_DEFLATED) as z:
            for path in sorted(data.glob('*.json')):
                z.write(path, path.name)
        with zipfile.ZipFile(temp / name) as z:
            if {k: hashlib.sha256(z.read(k)).digest() for k in z.namelist()} != {
                    k: v for k, v in expected.items() if k.endswith('.json')}:
                raise ValueError('Backup verification failed')
        (temp / name).rename(folder / name)
        if snapshot(root, corrections) != expected:
            raise ValueError('Inputs changed during backup. Preview again.')
        written = []
        try:
            for path in files:
                os.replace(temp / path.name, path)
                written.append(path)
                if path.read_bytes() != files[path]:
                    raise IOError('Readback failed for ' + path.name)
        except Exception:
            with zipfile.ZipFile(folder / name) as z:
                for path in written:
                    if path.name not in expected:
                        path.unlink(missing_ok=True)
                        continue
                    (temp / path.name).write_bytes(z.read(path.name))
                    os.replace(temp / path.name, path)
            raise
    return {'backup': 'data/archive/' + name, 'changed': [p.name for p in files]}
