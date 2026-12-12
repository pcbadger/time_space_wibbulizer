#!/usr/bin/env python3
"""
Graph Lord — Automatic Project & Dataset ZIP Bundler
====================================================
Scans the current directory (or a specified input directory) for exported
Graph Lord files (including `.md` files whose filenames contain titles like
`graph_lord_3rd_doctor_telemetry_dataset_...md` or `spinoffs`, `.html`, `.css`,
and `.json`), extracts clean JSON/HTML/CSS payloads, organises them into the
standard Graph Lord folder structure (`index.html`, `allthemes.css`,
`data/doctor_01.json`..`doctor_15.json`, and `data/spinoffs.json`), and
packages everything into `graph_lord_bundle.zip`.

Usage:
    python build_graph_lord_archive.py
    python build_graph_lord_archive.py --input ./downloads --output graph_lord_bundle.zip
"""

import argparse
import json
import os
import re
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


SPINOFFS_SLOT = 16

DOCTOR_INDEX_PATTERNS: List[Tuple[re.Pattern, int]] = [
    (re.compile(r"\b(1st|first)[_\-\s]*doctor\b", re.IGNORECASE), 1),
    (re.compile(r"\b(2nd|second)[_\-\s]*doctor\b", re.IGNORECASE), 2),
    (re.compile(r"\b(3rd|third)[_\-\s]*doctor\b", re.IGNORECASE), 3),
    (re.compile(r"\b(4th|fourth)[_\-\s]*doctor\b", re.IGNORECASE), 4),
    (re.compile(r"\b(5th|fifth)[_\-\s]*doctor\b", re.IGNORECASE), 5),
    (re.compile(r"\b(6th|sixth)[_\-\s]*doctor\b", re.IGNORECASE), 6),
    (re.compile(r"\b(7th|seventh)[_\-\s]*doctor\b", re.IGNORECASE), 7),
    (re.compile(r"\b(8th|eighth)[_\-\s]*doctor\b", re.IGNORECASE), 8),
    (re.compile(r"\b(war|9th|ninth)[_\-\s]*doctor", re.IGNORECASE), 9),
    (re.compile(r"\b(10th|tenth)[_\-\s]*doctor\b", re.IGNORECASE), 10),
    (re.compile(r"\b(11th|eleventh)[_\-\s]*doctor\b", re.IGNORECASE), 11),
    (re.compile(r"\b(12th|twelfth)[_\-\s]*doctor\b", re.IGNORECASE), 12),
    (re.compile(r"\b(13th|thirteenth)[_\-\s]*doctor", re.IGNORECASE), 13),
    (re.compile(r"\b(14th|fourteenth)[_\-\s]*doctor\b", re.IGNORECASE), 14),
    (re.compile(r"\b(15th|fifteenth)[_\-\s]*doctor\b", re.IGNORECASE), 15),
    (re.compile(r"\b(spin[_\-\s]*offs?|spinoffs?|doctorless|sarah[_\-\s]*jane)\b", re.IGNORECASE), SPINOFFS_SLOT),
    (re.compile(r"doctor[_\-\s]*0?([1-9]|1[0-6])\b", re.IGNORECASE), -1),
]


def strip_markdown_fences(raw_text: str, lang_hints: Tuple[str, ...]) -> str:
    """Extracts the inner payload if wrapped in ```lang ... ``` markdown fences."""
    text = raw_text.strip()
    fence_pattern = re.compile(
        r"^```(?:" + "|".join(re.escape(h) for h in lang_hints) + r")?\s*\n(.*?)\n```(?:eof)?\s*$",
        re.DOTALL | re.IGNORECASE,
    )
    match = fence_pattern.match(text)
    if match:
        return match.group(1).strip()

    # Fallback: locate first fenced block anywhere in the markdown file
    inner_match = re.search(
        r"```(?:" + "|".join(re.escape(h) for h in lang_hints) + r")?\s*\n(.*?)\n```",
        text,
        re.DOTALL | re.IGNORECASE,
    )
    if inner_match:
        return inner_match.group(1).strip()

    return text


def unescape_markdown_artifacts(text: str) -> str:
    """Cleans escaped brackets/tildes/asterisks if markdown export escaped JSON/CSS."""
    cleaned = text
    cleaned = cleaned.replace(r"\[", "[").replace(r"\]", "]")
    cleaned = cleaned.replace(r"\~", "~").replace(r"\*", "*")
    cleaned = cleaned.replace(r"\_", "_")
    return cleaned


def detect_doctor_index(filename: str, parsed_json: Optional[Dict[str, Any]] = None) -> Optional[int]:
    """Determines the dataset slot (1..15 = Doctors, 16 = Spin-Offs) from JSON metadata or exported filename."""
    if isinstance(parsed_json, dict):
        dataset_type = str(parsed_json.get("datasetType", "")).strip().lower()
        if dataset_type == "test":
            return None  # working test datasets (datasetType "test") are are never bundled into a Doctor slot (conformed files such as data/doctor_01.json bundle normally)
        if dataset_type in ("spinoff", "spinoffs", "spin-off", "spin-offs"):
            return SPINOFFS_SLOT

        doc_idx = parsed_json.get("doctorIndex")
        if isinstance(doc_idx, int) and 1 <= doc_idx <= SPINOFFS_SLOT:
            return doc_idx

        doc_name = str(parsed_json.get("doctor", ""))
        for pat, idx in DOCTOR_INDEX_PATTERNS:
            m = pat.search(doc_name)
            if m:
                return int(m.group(1)) if idx == -1 else idx

        # Detect Spin-Offs dataset when `doctor` key is omitted and beats carry `series`
        beats = parsed_json.get("beats")
        if not doc_name and isinstance(beats, list) and len(beats) > 0:
            first_beat = beats[0]
            if isinstance(first_beat, dict) and first_beat.get("series") and not first_beat.get("doctor"):
                return SPINOFFS_SLOT

    normalized_name = filename.replace("_", " ").replace("-", " ")
    for pat, idx in DOCTOR_INDEX_PATTERNS:
        m = pat.search(normalized_name)
        if m:
            return int(m.group(1)) if idx == -1 else idx

    return None


def try_parse_doctor_dataset(path: Path) -> Optional[Tuple[int, Dict[str, Any]]]:
    """Attempts to parse a Doctor or Spin-Offs telemetry JSON from a .json or exported .md file."""
    try:
        raw = path.read_text(encoding="utf-8")
    except Exception:
        return None

    candidate = strip_markdown_fences(raw, ("json", "markdown", "md"))
    parsed = None
    for attempt in (candidate, unescape_markdown_artifacts(candidate)):
        try:
            parsed = json.loads(attempt)
            break
        except json.JSONDecodeError:
            # Try isolating outermost { ... } object
            start = attempt.find("{")
            end = attempt.rfind("}")
            if start != -1 and end != -1 and end > start:
                try:
                    parsed = json.loads(attempt[start : end + 1])
                    break
                except json.JSONDecodeError:
                    pass

    if not isinstance(parsed, dict) or "beats" not in parsed:
        return None

    doc_idx = detect_doctor_index(path.name, parsed)
    if doc_idx is None:
        return None

    return doc_idx, parsed


def select_best_html(html_candidates: List[Path]) -> Optional[Tuple[Path, str]]:
    """Selects the latest Graph Lord HTML file (preferring v11 > v10 > v9 > v8)."""
    if not html_candidates:
        return None

    def version_score(p: Path) -> Tuple[int, float]:
        m = re.search(r"v(\d+)", p.name.lower())
        ver = int(m.group(1)) if m else 0
        return (ver, p.stat().st_mtime)

    best_path = max(html_candidates, key=version_score)
    raw = best_path.read_text(encoding="utf-8")
    clean_html = strip_markdown_fences(raw, ("html",))
    return best_path, clean_html


def collect_css_files(css_candidates: List[Path]) -> str:
    """Merges theme CSS files (preferring unified `graph_lord_themes` / `allthemes`)."""
    if not css_candidates:
        return ""

    # Deduplicate by filename preference: if unified theme file exists, prefer it; otherwise merge split files
    unified = [
        p for p in css_candidates
        if "allthemes" in p.name.lower() or (
            "themes" in p.name.lower() and "1_3_4" not in p.name.lower() and "8_9_11" not in p.name.lower()
        )
    ]
    chosen = unified if unified else sorted(css_candidates, key=lambda p: p.name)

    chunks: List[str] = []
    for p in chosen:
        raw = p.read_text(encoding="utf-8")
        clean_css = unescape_markdown_artifacts(strip_markdown_fences(raw, ("css", "markdown", "md")))
        chunks.append(f"/* Source: {p.name} */\n{clean_css}")

    return "\n\n".join(chunks)


def build_archive(input_dir: Path, output_zip: Path) -> None:
    all_files = [p for p in input_dir.iterdir() if p.is_file()]

    datasets: Dict[int, Tuple[Path, Dict[str, Any]]] = {}
    html_candidates: List[Path] = []
    css_candidates: List[Path] = []
    guide_candidates: List[Path] = []

    for path in sorted(all_files, key=lambda p: p.stat().st_mtime):
        lower = path.name.lower()

        if lower.endswith(".html") or ("graph_lord_v" in lower and lower.endswith(".md")):
            html_candidates.append(path)
            continue

        if lower.endswith(".css") or ("theme" in lower and lower.endswith(".md") and "guide" not in lower):
            css_candidates.append(path)
            continue

        if lower.endswith(".json") or lower.endswith(".md"):
            ds = try_parse_doctor_dataset(path)
            if ds is not None:
                doc_idx, parsed = ds
                # Newer file overrides older export for the same Doctor / Spin-Offs slot
                datasets[doc_idx] = (path, parsed)
            elif "guide" in lower or "audit" in lower or "proposals" in lower or lower.endswith(".csv"):
                guide_candidates.append(path)

    best_html = select_best_html(html_candidates)
    merged_css = collect_css_files(css_candidates)

    manifest_files: List[str] = []
    with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        if best_html:
            html_path, html_content = best_html
            zf.writestr("index.html", html_content)
            zf.writestr(html_path.name if html_path.suffix == ".html" else f"{html_path.stem}.html", html_content)
            print(f"[HTML] Packed {html_path.name} -> index.html")
        else:
            print("[WARN] No Graph Lord HTML file found in input directory.")

        if merged_css:
            zf.writestr("allthemes.css", merged_css)
            zf.writestr("themes/allthemes.css", merged_css)
            print(f"[CSS]  Packed theme stylesheet -> allthemes.css ({len(merged_css):,} bytes)")
        else:
            print("[WARN] No Graph Lord CSS theme file found in input directory.")

        for doc_idx in sorted(datasets.keys()):
            src_path, parsed = datasets[doc_idx]
            is_spinoffs = doc_idx == SPINOFFS_SLOT
            target_filename = "spinoffs.json" if is_spinoffs else f"doctor_{doc_idx:02d}.json"
            target_rel = f"data/{target_filename}"
            manifest_files.append(target_filename)
            zf.writestr(target_rel, json.dumps(parsed, indent=2, ensure_ascii=False))
            beat_count = len(parsed.get("beats", []))
            label = "Spin-Offs" if is_spinoffs else f"Doctor {doc_idx:02d}"
            print(f"[JSON] {label}: {src_path.name} -> {target_rel} ({beat_count} beats)")

        if manifest_files:
            zf.writestr("data/manifest.json", json.dumps({"datasets": manifest_files}, indent=2))

        for guide_path in guide_candidates:
            zf.writestr(f"docs/{guide_path.name}", guide_path.read_text(encoding="utf-8"))
            print(f"[DOCS] Packed {guide_path.name} -> docs/{guide_path.name}")

    has_spinoffs = SPINOFFS_SLOT in datasets
    doc_count = len(datasets) - (1 if has_spinoffs else 0)
    print(f"\nDone! Created archive: {output_zip.resolve()}")
    print(f"Total datasets bundled: {len(datasets)} ({doc_count} Doctors + {'1 Spin-Offs' if has_spinoffs else '0 Spin-Offs'})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Bundle Graph Lord HTML, CSS, and exported Doctor/Spin-Off JSON/MD datasets into a ZIP archive.")
    parser.add_argument("--input", "-i", type=Path, default=Path("."), help="Directory containing your exported Graph Lord files (default: current directory)")
    parser.add_argument("--output", "-o", type=Path, default=Path("graph_lord_bundle.zip"), help="Output ZIP archive path (default: graph_lord_bundle.zip)")
    args = parser.parse_args()

    if not args.input.exists() or not args.input.is_dir():
        raise SystemExit(f"Input directory not found: {args.input}")

    build_archive(args.input, args.output)


if __name__ == "__main__":
    main()