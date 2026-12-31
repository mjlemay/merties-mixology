#!/usr/bin/env python3
"""Imports the champagne flute's model and texture from the shared models folder into the mod.

A fresh export from Blockbench loses two things the flute needs to look like glass, so this puts
them back, in the source file as well as the mod's copy:
  - every face is marked transparent, so the game blends it instead of drawing it solid;
  - every box is double sided, so the inside of the glass shows through.

It also checks the fluid box, because the Fizz on the Crucible Seltzer is placed from it: the box
must keep its name, and the Fizz's offsets in Crucible_Seltzer.json assume where it sits.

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

# The node the Fizz targets, and where its box sits: the box's center and size in model units.
# Measured in game: the Fizz attaches at the center of this box, and its PositionOffset in
# Crucible_Seltzer.json is in blocks from there, at 64 units per block when held and 32 when
# placed. In practice the bubbles appear about 1.3 units higher than that sum says, so the offsets
# aim that much lower to start them half a unit above the bottom of the box. If the box changes
# height, change them to match, then update these.
FLUID_NODE = "fluid--C1"
FLUID_CENTER = {"x": 1, "y": 13.5, "z": 1}
FLUID_SIZE = {"x": 4, "y": 5, "z": 4}


def find_node(nodes, name):
    for node in nodes:
        if node.get("name") == name:
            return node
        found = find_node(node.get("children", []), name)
        if found:
            return found
    return None


def fluid_warnings(model):
    fluid = find_node(model["nodes"], FLUID_NODE)
    if not fluid:
        names = re.findall(r'"name": "([^"]*)"', json.dumps(model))
        return [f'No box named "{FLUID_NODE}"; the Fizz will not find the fluid. Boxes: {", ".join(names)}']
    warnings = []
    shape = fluid["shape"]
    if shape["offset"] != FLUID_CENTER:
        warnings.append(f"The fluid box has moved: center {shape['offset']}, expected {FLUID_CENTER}.")
    if shape["settings"]["size"] != FLUID_SIZE:
        warnings.append(f"The fluid box has changed size: {shape['settings']['size']}, expected {FLUID_SIZE}.")
    return warnings


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SOURCE
    model_path = os.path.join(source, NAME + ".blockymodel")
    with open(model_path) as handle:
        text = handle.read()

    text, faces = re.subn(r'("angle":\s*-?\d+)(?!\s*,\s*"transparent")', r'\1, "transparent": true', text)
    text, boxes = re.subn(r'"doubleSided":\s*false', '"doubleSided": true', text)
    model = json.loads(text)
    if faces or boxes:
        with open(model_path, "w") as handle:
            handle.write(text)

    shutil.copyfile(model_path, os.path.join(RESOURCES, "Items", NAME + ".blockymodel"))
    shutil.copyfile(
        os.path.join(source, NAME + ".png"), os.path.join(RESOURCES, "BlockTextures", NAME + ".png")
    )
    print(f"Imported {NAME}: marked {faces} faces transparent and made {boxes} boxes double sided.")

    warnings = fluid_warnings(model)
    for warning in warnings:
        print("WARNING: " + warning)
    if warnings:
        sys.exit("The Fizz needs attention before this is deployed.")


if __name__ == "__main__":
    main()
