#!/usr/bin/env python3
"""Builds the Mixology_Drink animation set from the vanilla Item set.

Third person: every standing, moving, jumping, falling and flying animation is copied from the
vanilla Item set with the right arm held still in a "carrying a full cup" pose: the upper arm a
little forward and the forearm bent up until it is level, so the cup stays upright.
Swimming, climbing and attack animations are left as vanilla.

Drinking ("Consume") uses the vanilla potion drinking animation in both views.
First person is otherwise left as vanilla.

Usage: build-drink-animations.py [path to the game's Assets.zip]
Run it again after changing a number below or after a game update, then ./deploy.sh.
"""
import json
import math
import os
import shutil
import sys
import zipfile

# Degrees each bone turns forward from hanging straight down. The cup is upright when the two add
# up to 90. More on the upper arm pushes the hand forward and up; more on the forearm tucks it in.
UPPER_ARM_FORWARD_DEGREES = 20
FOREARM_FORWARD_DEGREES = 70

# Animations whose names start with one of these keep the vanilla arm movement.
KEEP_VANILLA_PREFIXES = ("Swim", "Climb")
# Only these kinds of animation are posed; one-off actions (Build, Consume, Throw, ...) are not.
POSED_PREFIXES = ("Idle", "Walk", "Run", "Sprint", "Crouch", "Jump", "Fall", "Fly", "Fluid")

DEFAULT_ASSETS = os.path.expanduser(
    "~/Library/Application Support/Hytale/install/release/package/game/latest/Assets.zip"
)
RESOURCES = os.path.join(os.path.dirname(__file__), "..", "src", "main", "resources")
ANIMATION_FOLDER = "Characters/Animations/Items/MertiesMixology/ThirdPerson"
VANILLA_PREFIX = "Characters/Animations/Items/Main_Handed/Item/"
SET_NAME = "Mixology_Drink"
# Copied from the animation set inside the vanilla Potion_Template item.
DRINK_ANIMATION = {
    "FirstPerson": VANILLA_PREFIX + "Attacks/Drink/Drink_FPS.blockyanim",
    "ThirdPerson": VANILLA_PREFIX + "Attacks/Drink/Drink.blockyanim",
    "Speed": 1,
    "Looping": True,
}


def forward_turn(degrees):
    # "Forward" for an arm bone is a turn about the negative X axis.
    half = math.radians(degrees) / 2
    return [
        {
            "time": 0,
            "delta": {"x": round(-math.sin(half), 6), "y": 0, "z": 0, "w": round(math.cos(half), 6)},
            "interpolationType": "smooth",
        }
    ]


def empty_node():
    return {"position": [], "orientation": [], "shapeStretch": [], "shapeVisible": [], "shapeUvOffset": []}


def main():
    assets = zipfile.ZipFile(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_ASSETS)
    item_set = json.loads(assets.read("Server/Item/Animations/Item.json"))

    target_folder = os.path.join(RESOURCES, "Common", ANIMATION_FOLDER)
    shutil.rmtree(target_folder, ignore_errors=True)
    os.makedirs(target_folder)

    animations = {}
    written = {}
    for name, entry in item_set["Animations"].items():
        third_person = entry.get("ThirdPerson")
        if name.startswith(KEEP_VANILLA_PREFIXES) or not name.startswith(POSED_PREFIXES):
            continue
        if not third_person or not third_person.startswith(VANILLA_PREFIX):
            continue
        if third_person not in written:
            animation = json.loads(assets.read("Common/" + third_person))
            nodes = animation["nodeAnimations"]
            nodes.setdefault("R-Arm", empty_node())["orientation"] = forward_turn(UPPER_ARM_FORWARD_DEGREES)
            nodes.setdefault("R-Forearm", empty_node())["orientation"] = forward_turn(FOREARM_FORWARD_DEGREES)
            file_name = third_person[len(VANILLA_PREFIX):].replace("/", "_")
            with open(os.path.join(target_folder, file_name), "w") as handle:
                json.dump(animation, handle, indent=2)
                handle.write("\n")
            written[third_person] = ANIMATION_FOLDER + "/" + file_name
        posed = dict(entry)
        posed["ThirdPerson"] = written[third_person]
        animations[name] = posed

    # Drinking uses the vanilla potion animation instead of the eating one the Item set has.
    animations["Consume"] = dict(DRINK_ANIMATION)

    set_path = os.path.join(RESOURCES, "Server", "Item", "Animations", SET_NAME + ".json")
    os.makedirs(os.path.dirname(set_path), exist_ok=True)
    with open(set_path, "w") as handle:
        json.dump({"Parent": "Item", "Animations": animations}, handle, indent=2)
        handle.write("\n")
    print(f"Wrote {len(written)} animations and {len(animations)} entries to {SET_NAME}.json")


if __name__ == "__main__":
    main()
