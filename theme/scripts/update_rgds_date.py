#!/usr/bin/env python3
"""Update the DSi status date before EmulationStation loads its theme."""

from datetime import datetime
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

theme_xml = Path(sys.argv[1])
tree = ET.parse(theme_xml)
root = tree.getroot()
date_labels = [
    element for element in root.iter("text")
    if element.get("name") in {"e_rgds_date", "e_rgds_date_bold"}
]
if not date_labels:
    raise SystemExit("The DSi date label was not found in the active theme")
date_value = datetime.now().strftime("%d/%m")
if all((label.findtext("text") or "") == date_value for label in date_labels):
    raise SystemExit(0)  # same day: no write (runs at every boot; SD writes are slow)
for date_label in date_labels:
    date_text = date_label.find("text")
    if date_text is None:
        date_text = ET.SubElement(date_label, "text")
    date_text.text = date_value
ET.indent(root, space="    ")
tree.write(theme_xml, encoding="UTF-8", xml_declaration=True)
