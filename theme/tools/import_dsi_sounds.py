from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[1]
source = root.parent / "SOUNDS"
target = root / "assets" / "sounds" / "originals"
target.mkdir(parents=True, exist_ok=True)
for item in source.iterdir():
    if item.is_file():
        shutil.copy2(item, target / item.name)
print(f"Imported {len(list(target.iterdir()))} DSi sound assets into {target}")
