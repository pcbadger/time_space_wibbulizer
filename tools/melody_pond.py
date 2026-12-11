#!/usr/bin/env python3
"""
Graph Lord — Melody-to-Telemetry JSON Composer
==============================================
Scans Graph Lord per-Doctor JSON datasets (`doctor_01.json` .. `doctor_15.json`)
strictly in sequential order (never reordering, duplicating, or inventing beats)
to find a subsequence of story beats whose spatial `y` coordinates play a
desired musical melody in Graph Lord's Web Audio sonification engine (`🎼`).

How Graph Lord maps spatial `y` to musical pitches (from `graph_lord_v11.html`):
    Band -03 (y ≈ -3.0): C3  (130.81 Hz)
    Band -02 (y ≈ -2.0): D3  (146.83 Hz)
    Band -01 (y ≈ -1.0): E3  (164.81 Hz)
    Band  00 (y ≈  0.0): G3  (196.00 Hz)
    Band  01 (y ≈  1.0): A3  (220.00 Hz)
    Band  02 (y ≈  2.0): B3  (246.94 Hz)
    Band  03 (y ≈  3.0): C4  (261.63 Hz)
    Band  04 (y ≈  4.0): D4  (293.66 Hz)
    Band  05 (y ≈  5.0): E4  (329.63 Hz)
    Band  06 (y ≈  6.0): F#4 (369.99 Hz)  <-- Closest match for F / F# in Graph Lord's C-Lydian scale!
    Band  07 (y ≈  7.0): G4  (392.00 Hz)
    Band  08 (y ≈  8.0): A4  (440.00 Hz)
    Band  09 (y ≈  9.0): B4  (493.88 Hz)
    Band  10 (y ≈ 10.0): C5  (523.25 Hz)
    Band  11 (y ≈ 11.0): D5  (587.33 Hz)
    Band  12 (y ≈ 12.0): E5  (659.25 Hz)
    Band  13 (y ≈ 13.0): G5  (783.99 Hz)

Usage Examples:
    # Run with the example tune A,F,G,G,E,B,C across ./data/doctor_*.json:
    python compose_melody_json.py --notes "A,F,G,G,E,B,C" --data-dir ./data --output melody_telemetry.json

    # Octave-specific notes also work (e.g. A3, F#4, G4, E4, B3, C4):
    python compose_melody_json.py --notes "A3,F#4,G4,G4,E4,B3,C4" --data-dir ./data

    # Load a melody from a text, CSV, or JSON file:
    python compose_melody_json.py --notes-file my_tune.txt --data-dir ./data --output melody_telemetry.json

    # Allow adjacent-band fallback if an exact pitch class isn't found before the end:
    python compose_melody_json.py --notes "A,F,G,G,E,B,C" --allow-near
"""

import argparse
import json
import math
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Exact 17-note scale table used by `telemetrySynth.scaleFreqs` in graph_lord_v11.html
# Index 0 corresponds to Band -03 (y ≈ -3), Index 16 corresponds to Band 13 (y ≈ 13)
GRAPH_LORD_SCALE: List[Dict[str, Any]] = [
    {"band": -3, "note": "C3",  "pitch_class": "C",  "freq": 130.81, "label": "-03 Vortex & Dimensions"},
    {"band": -2, "note": "D3",  "pitch_class": "D",  "freq": 146.83, "label": "-02 Pocket Universes"},
    {"band": -1, "note": "E3",  "pitch_class": "E",  "freq": 164.81, "label": "-01 Parallel Earths"},
    {"band":  0, "note": "G3",  "pitch_class": "G",  "freq": 196.00, "label": "00 Totter's Lane"},
    {"band":  1, "note": "A3",  "pitch_class": "A",  "freq": 220.00, "label": "01 Greater London"},
    {"band":  2, "note": "B3",  "pitch_class": "B",  "freq": 246.94, "label": "02 Home Counties"},
    {"band":  3, "note": "C4",  "pitch_class": "C",  "freq": 261.63, "label": "03 England"},
    {"band":  4, "note": "D4",  "pitch_class": "D",  "freq": 293.66, "label": "04 United Kingdom"},
    {"band":  5, "note": "E4",  "pitch_class": "E",  "freq": 329.63, "label": "05 Europe"},
    {"band":  6, "note": "F#4", "pitch_class": "F#", "freq": 369.99, "label": "06 Earth (Global)"},
    {"band":  7, "note": "G4",  "pitch_class": "G",  "freq": 392.00, "label": "07 Earth Orbit"},
    {"band":  8, "note": "A4",  "pitch_class": "A",  "freq": 440.00, "label": "08 The Moon"},
    {"band":  9, "note": "B4",  "pitch_class": "B",  "freq": 493.88, "label": "09 Inner Solar System"},
    {"band": 10, "note": "C5",  "pitch_class": "C",  "freq": 523.25, "label": "10 Outer Solar System"},
    {"band": 11, "note": "D5",  "pitch_class": "D",  "freq": 587.33, "label": "11 Human Empire"},
    {"band": 12, "note": "E5",  "pitch_class": "E",  "freq": 659.25, "label": "12 Alien Worlds"},
    {"band": 13, "note": "G5",  "pitch_class": "G",  "freq": 783.99, "label": "13 Gallifrey"},
]

# Approximate frequencies for standard chromatic note names (for closest-frequency matching)
NOTE_TO_MIDI: Dict[str, int] = {
    "C": 0, "B#": 0,
    "C#": 1, "DB": 1,
    "D": 2,
    "D#": 3, "EB": 3,
    "E": 4, "FB": 4,
    "F": 5, "E#": 5,
    "F#": 6, "GB": 6,
    "G": 7,
    "G#": 8, "AB": 8,
    "A": 9,
    "A#": 10, "BB": 10,
    "B": 11, "CB": 11,
}


def remap_legacy_space_y(raw_y: Any) -> float:
    """Matches `remapLegacySpaceY` in graph_lord_v11.html."""
    val = float(raw_y if raw_y is not None else 0.0)
    if val >= 16.0:
        return val - 19.0
    if val >= 15.0:
        return val - 17.0
    if 14.0 <= val < 15.0:
        return val - 1.0
    return val


def beat_to_scale_entry(beat: Dict[str, Any]) -> Dict[str, Any]:
    """Computes the exact scale note entry that Graph Lord will play for a given beat."""
    raw_y = beat.get("y", beat.get("yVal", 0.0))
    y_norm = remap_legacy_space_y(raw_y)
    y_clamped = max(-3.5, min(13.9, y_norm))
    band_idx = max(0, min(len(GRAPH_LORD_SCALE) - 1, round(y_clamped + 3)))
    return GRAPH_LORD_SCALE[band_idx]


def parse_target_note(token: str) -> Tuple[str, Optional[int], float]:
    """
    Parses a note token like 'A', 'F', 'F#4', 'Bb3', or 'G5'.
    Returns: (normalized_pitch_class, optional_octave, target_freq_hz)
    """
    clean = token.strip().upper()
    m = re.match(r"^([A-G](?:#|B)?)(-?\d+)?$", clean)
    if not m:
        raise ValueError(f"Invalid note token '{token}'. Use note names like A, F, G, E, B, C or A3, F#4, G4.")

    raw_pc = m.group(1)
    octave_str = m.group(2)
    midi_pc = NOTE_TO_MIDI[raw_pc]

    # Normalize flats/enharmonics to Graph Lord's scale pitch classes (C, D, E, F#, G, A, B)
    enharmonic_map = {
        "B#": "C", "DB": "C#", "EB": "D#", "FB": "E",
        "E#": "F", "GB": "F#", "AB": "G#", "BB": "A#", "CB": "B"
    }
    norm_pc = enharmonic_map.get(raw_pc, raw_pc)

    # Default to octave 4 if no octave number is specified
    octave = int(octave_str) if octave_str is not None else 4
    midi_num = (octave + 1) * 12 + midi_pc
    freq_hz = 440.0 * (2.0 ** ((midi_num - 69) / 12.0))
    return norm_pc, (int(octave_str) if octave_str is not None else None), freq_hz


def note_matches_scale(target_pc: str, target_octave: Optional[int], target_freq: float, scale_entry: Dict[str, Any]) -> bool:
    """
    Checks whether a beat's Graph Lord scale note closely matches the requested note:
    - If an octave was specified (e.g. 'G4'), requires exact note match (or F4 -> F#4 in Band 06).
    - If no octave was specified (e.g. 'A', 'F', 'G'), matches any octave of that pitch class,
      treating F as F# (Band 06 Earth, 369.99 Hz) since Graph Lord uses a C-Lydian scale (F# instead of F natural).
    """
    entry_note = scale_entry["note"].upper()
    entry_pc = scale_entry["pitch_class"].upper()

    # Map natural F to F# (the closest pitch in Graph Lord's C-Lydian scale: 349.23 Hz vs 369.99 Hz)
    effective_pc = "F#" if target_pc == "F" else target_pc

    if target_octave is not None:
        desired_full = f"{effective_pc}{target_octave}"
        return entry_note == desired_full

    return entry_pc == effective_pc


def semitone_distance(freq_a: float, freq_b: float) -> float:
    """Returns pitch distance in semitones between two frequencies."""
    return abs(12.0 * math.log2(max(1e-6, freq_a) / max(1e-6, freq_b)))


def load_notes_from_file(notes_path: Path) -> List[str]:
    """
    Reads a sequence of musical notes from a .txt, .csv, or .json file.
    - JSON files can be a list of strings (["A", "F", "G"]) or an object with a "notes" key.
    - Text/CSV files support comma, whitespace, or newline separation and `#` comments.
    """
    if not notes_path.exists():
        raise FileNotFoundError(f"Notes file not found: {notes_path}")

    raw = notes_path.read_text(encoding="utf-8").strip()
    if not raw:
        return []

    if notes_path.suffix.lower() == ".json":
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            parsed = parsed.get("notes", parsed.get("melody", []))
        if not isinstance(parsed, list):
            raise ValueError("JSON notes file must contain a list of note strings or a {'notes': [...]} object.")
        return [str(tok).strip() for tok in parsed if str(tok).strip()]

    tokens: List[str] = []
    for line in raw.splitlines():
        # Strip inline `#` comments
        cleaned_line = line.split("#", 1)[0].strip()
        if not cleaned_line:
            continue
        for tok in re.split(r"[,\s;]+", cleaned_line):
            if tok.strip():
                tokens.append(tok.strip())
    return tokens


def load_ordered_doctor_beats(data_dir: Path, include_variants: bool = False) -> List[Dict[str, Any]]:
    """
    Loads `doctor_01.json` through `doctor_15.json` in sequential Doctor order,
    preserving the exact beat order inside each file without moving or sorting anything.
    """
    all_beats: List[Dict[str, Any]] = []
    for doc_num in range(1, 16):
        json_path = data_dir / f"doctor_{doc_num:02d}.json"
        if not json_path.exists():
            continue
        parsed = json.loads(json_path.read_text(encoding="utf-8"))
        beats = parsed.get("beats", []) if isinstance(parsed, dict) else parsed
        for beat in beats:
            if not isinstance(beat, dict):
                continue
            flags = beat.get("flags", []) if isinstance(beat.get("flags"), list) else []
            is_variant = bool(beat.get("isVariant") or ("variant" in flags) or beat.get("branchId"))
            if not include_variants and is_variant:
                continue
            all_beats.append(beat)
    return all_beats


def compose_melody_beats(
    notes_list: List[str],
    ordered_beats: List[Dict[str, Any]],
    allow_near_fallback: bool = False,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Greedily walks `ordered_beats` forward in sequence (pointer `cursor` only moves forward),
    copying the first beat that matches each note in `notes_list`.
    Never moves beats out of sequence or fabricates new beats.
    Stops gracefully if the JSONs run out before `notes_list` finishes.
    """
    selected_beats: List[Dict[str, Any]] = []
    match_log: List[Dict[str, Any]] = []
    cursor = 0
    total_beats = len(ordered_beats)

    for step_idx, token in enumerate(notes_list, start=1):
        if cursor >= total_beats:
            print(f"[STOP] Ran out of story beats at note {step_idx}/{len(notes_list)} ('{token}').")
            break

        target_pc, target_octave, target_freq = parse_target_note(token)
        found_idx: Optional[int] = None
        match_mode = "exact"

        # 1. Forward scan for the first beat matching the target note
        for idx in range(cursor, total_beats):
            scale_entry = beat_to_scale_entry(ordered_beats[idx])
            if note_matches_scale(target_pc, target_octave, target_freq, scale_entry):
                found_idx = idx
                break

        # 2. Optional closest-frequency fallback within the next lookahead window if enabled
        if found_idx is None and allow_near_fallback:
            best_dist = float("inf")
            for idx in range(cursor, min(total_beats, cursor + 40)):
                scale_entry = beat_to_scale_entry(ordered_beats[idx])
                dist = semitone_distance(target_freq, scale_entry["freq"])
                if dist < best_dist:
                    best_dist = dist
                    found_idx = idx
            if found_idx is not None:
                match_mode = f"near ({best_dist:.1f} semitones)"

        if found_idx is None:
            print(f"[STOP] No remaining beat matched note {step_idx}/{len(notes_list)} ('{token}') from beat #{cursor + 1} onward.")
            break

        chosen_beat = json.loads(json.dumps(ordered_beats[found_idx]))  # Deep copy original beat untouched
        scale_entry = beat_to_scale_entry(chosen_beat)

        # Annotate note field gently so you can see which melody note this beat plays when inspecting
        orig_note = chosen_beat.get("note", "")
        chosen_beat["note"] = f"[Melody Step {step_idx}: '{token}' → {scale_entry['note']} ({scale_entry['freq']} Hz)] {orig_note}".strip()

        selected_beats.append(chosen_beat)
        match_log.append({
            "step": step_idx,
            "requested_note": token,
            "played_note": scale_entry["note"],
            "freq_hz": scale_entry["freq"],
            "match_mode": match_mode,
            "beat_index_in_corpus": found_idx,
            "id": chosen_beat.get("id"),
            "doctor": chosen_beat.get("doctor"),
            "title": chosen_beat.get("title"),
            "y": chosen_beat.get("y"),
            "band": scale_entry["label"],
        })

        # Advance cursor strictly past the chosen beat so sequence order is never violated
        cursor = found_idx + 1

    return selected_beats, match_log


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build a Graph Lord JSON telemetry file whose story beats play a target musical melody in sequence."
    )
    parser.add_argument(
        "--notes", "-n",
        type=str,
        default=None,
        help="Comma-separated list of musical notes (e.g. 'A,F,G,G,E,B,C' or 'A3,F#4,G4,G4,E4,B3,C4')",
    )
    parser.add_argument(
        "--notes-file", "-f",
        type=Path,
        default=None,
        help="Path to a .txt, .csv, or .json file containing the target melody notes",
    )
    parser.add_argument(
        "--data-dir", "-d",
        type=Path,
        default=DEFAULT_DATA_DIR,
        help="Folder containing doctor_01.json .. doctor_15.json (default: ../data relative to tools/)",
    )
    parser.add_argument(
        "--output", "-o",
        type=Path,
        default=Path("melody_telemetry.json"),
        help="Output JSON file path (default: melody_telemetry.json)",
    )
    parser.add_argument(
        "--include-variants",
        action="store_true",
        help="Include divergent/variant branches (off by default so the main sequential canon timeline is used)",
    )
    parser.add_argument(
        "--allow-near",
        action="store_true",
        help="If an exact note isn't found before the end, pick the closest pitch within the next 40 beats",
    )
    args = parser.parse_args()

    if args.notes_file is not None:
        notes_list = load_notes_from_file(args.notes_file)
    elif args.notes is not None:
        notes_list = [tok.strip() for tok in re.split(r"[,\s;]+", args.notes) if tok.strip()]
    else:
        notes_list = ["A", "F", "G", "G", "E", "B", "C"]

    if not notes_list:
        raise SystemExit("Please provide at least one note via --notes or --notes-file.")

    if args.data_dir.exists():
        search_dir = args.data_dir
    elif Path("./data").exists():
        search_dir = Path("./data")
    else:
        search_dir = Path(".")
    ordered_beats = load_ordered_doctor_beats(search_dir, include_variants=args.include_variants)
    if not ordered_beats:
        raise SystemExit(f"No doctor_01.json..doctor_15.json files found in {search_dir.resolve()}.")

    selected_beats, match_log = compose_melody_beats(
        notes_list=notes_list,
        ordered_beats=ordered_beats,
        allow_near_fallback=args.allow_near,
    )

    output_payload = {
        "datasetType": "melody",
        "eraRange": f"Musical Telemetry Sequence ({len(selected_beats)}/{len(notes_list)} notes matched): {', '.join(notes_list)}",
        "melodyRequested": notes_list,
        "melodyMatchedCount": len(selected_beats),
        "beats": selected_beats,
    }

    args.output.write_text(json.dumps(output_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"\nComposed melody file: {args.output.resolve()}")
    print(f"Matched {len(selected_beats)} of {len(notes_list)} requested notes from {len(ordered_beats)} sequential beats:\n")
    for entry in match_log:
        print(
            f"  {entry['step']:02d}. Req: {entry['requested_note']:<4} -> Played: {entry['played_note']:<4} "
            f"({entry['freq_hz']:>6.2f} Hz | Band {entry['band']}) | "
            f"[{entry['doctor']}] {entry['id']}: {entry['title']}"
        )


if __name__ == "__main__":
    main()