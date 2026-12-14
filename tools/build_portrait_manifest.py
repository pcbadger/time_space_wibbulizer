"""Generate the optional portrait manifest from local image files."""
import json
from pathlib import Path

folder = Path(__file__).resolve().parents[1] / 'assets' / 'portraits'
folder.mkdir(parents=True, exist_ok=True)
files = sorted(p.name for p in folder.iterdir() if p.is_file() and p.suffix.lower() in {'.png', '.jpg', '.jpeg', '.webp', '.gif'})
(folder / 'manifest.json').write_text(json.dumps(files, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'{len(files)} portraits indexed')
