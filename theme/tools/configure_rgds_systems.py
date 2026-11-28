"""Narrow the existing ROCKNIX Nintendo 3DS system to the requested formats."""

from pathlib import Path
import re

path = Path("/storage/.config/emulationstation/es_systems.cfg")
backup = path.with_name("es_systems.cfg.rgds-backup")
current = path.read_text(encoding="utf-8")
if not backup.exists():
    backup.write_text(current, encoding="utf-8")
source = backup.read_text(encoding="utf-8")

blocks = list(re.finditer(r"<system>.*?</system>", source, re.DOTALL))
match = next((item for item in blocks if "<name>3ds</name>" in item.group(0)), None)
if match is None:
    raise SystemExit("The existing ROCKNIX 3DS system definition was not found")

block = match.group(0)
new_block, count = re.subn(
    r"<extension>.*?</extension>",
    "<extension>.3ds .cia</extension>",
    block,
    count=1,
    flags=re.DOTALL,
)
if count != 1:
    raise SystemExit("The extension list was not found in the 3DS definition")
new_block = new_block.replace("<fullname>Nintendo 3DS</fullname>", "<fullname>3DS</fullname>")

path.write_text(source[: match.start()] + new_block + source[match.end() :], encoding="utf-8")
