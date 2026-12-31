#!/usr/bin/env python3
"""Imports the champagne flute's model and texture from the shared models folder into the mod.

A fresh export from Blockbench loses two things the flute needs to look like glass, so this puts
them back, in the source file as well as the mod's copy:
  - every face is marked transparent, so the game blends it instead of drawing it solid;
  - every box is double sided, so the inside of the glass shows through.

Usage: import-flute.py [path to the folder holding mm_champagne_flute.blockymodel and .png]
Then ./deploy.sh.
"""
import json
import os
import re
import shutil
import sys

NAME = "mm_champagne_flute"
DEFAULT_SOURCE = os.path.join(os.path.dirname(__file__), "..", "..", "models")
RESOURCES = os.path.join(os.path.dirname(__file__), "..", "src", "main", "resources", "Common")


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SOURCE
    model_path = os.path.join(source, NAME + ".blockymodel")
    with open(model_path) as handle:
        text = handle.read()

    text, faces = re.subn(r'("angle":\s*-?\d+)(?!\s*,\s*"transparent")', r'\1, "transparent": true', text)
    text, boxes = re.subn(r'"doubleSided":\s*false', '"doubleSided": true', text)
    json.loads(text)  # Fail here, before writing anything, if the edits broke the file.
    if faces or boxes:
        with open(model_path, "w") as handle:
            handle.write(text)

    shutil.copyfile(model_path, os.path.join(RESOURCES, "Items", NAME + ".blockymodel"))
    shutil.copyfile(
        os.path.join(source, NAME + ".png"), os.path.join(RESOURCES, "BlockTextures", NAME + ".png")
    )
    print(f"Imported {NAME}: marked {faces} faces transparent and made {boxes} boxes double sided.")


if __name__ == "__main__":
    main()
