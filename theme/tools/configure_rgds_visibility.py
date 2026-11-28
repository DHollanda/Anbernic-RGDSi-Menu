"""Show the empty 3DS system while keeping unrelated empty systems hidden."""

from pathlib import Path
import xml.etree.ElementTree as ET

BASE = Path("/storage/.config/emulationstation")
systems_path = BASE / "es_systems.cfg"
settings_path = BASE / "es_settings.cfg"
systems = ET.parse(systems_path).getroot()
backup = settings_path.with_name("es_settings.cfg.rgds-backup")
if not backup.exists():
    backup.write_bytes(settings_path.read_bytes())
settings = ET.parse(backup).getroot()

def setting(name):
    return next((item for item in settings if item.get("name") == name), None)

hidden_setting = setting("HiddenSystems")
currently_hidden = set((hidden_setting.get("value", "") if hidden_setting is not None else "").split(";"))
currently_hidden.discard("")
systems_without_folder = {
    system.findtext("name", "")
    for system in systems.findall("system")
    if system.findtext("name", "") not in {"3ds", "favorites", "recent", "lastplayed"}
    and not any(Path(entry.text or "").is_dir() for entry in system.findall("path"))
}
hidden = sorted(currently_hidden | systems_without_folder)

if hidden_setting is None:
    hidden_setting = ET.SubElement(settings, "string", {"name": "HiddenSystems"})
hidden_setting.set("value", ";".join(name for name in hidden if name))

load_empty = setting("LoadEmptySystems")
if load_empty is None:
    load_empty = ET.SubElement(settings, "bool", {"name": "LoadEmptySystems"})
load_empty.set("value", "true")

ET.indent(settings, space="    ")
tree = ET.ElementTree(settings)
tree.write(settings_path, encoding="UTF-8", xml_declaration=True)
