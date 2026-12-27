#!/usr/bin/env python3
"""Builds the drink animation sets (see SETS) from the vanilla Item set.

Third person: every standing, moving, jumping, falling and flying animation is copied from the
vanilla Item set with the right arm held still in a "carrying a full cup" pose: the upper arm a
little forward and the forearm bent up until it is level, so the cup stays upright.
Every third-person animation also moves the drink in the hand by the set's shift, so it lines up
with the mouth when drinking.

Drinking ("Consume") uses the vanilla potion drinking animation in both views.
First person is otherwise left as vanilla.

The Toast ("Toast") is a held pose with the arm forward and up and the drink a little above the
head. Third person is built per set from the numbers below; first person is the vanilla idle with
the arm moved up the screen.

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

# The Toast, in the same degrees as above. The two add up to more than 90, which would tip the drink
# back toward the player, so the drink is turned forward in the hand by the difference.
TOAST_UPPER_ARM_FORWARD_DEGREES = 125
TOAST_FOREARM_FORWARD_DEGREES = 15
# First person: how far the arm moves from its vanilla idle spot on screen. Positive x is toward
# the center of the screen, positive y is up, positive z is away from the camera.
TOAST_FPS_ARM_SHIFT = (4, 16, 9)

# One animation set per way of holding a drink: set name -> (folder for its third-person
# animations, where the drink sits in the hand). The position is added to the vanilla item position
# in every third-person animation: negative x moves the drink sideways toward the body's center
# line, positive y moves it back along the hand toward the wrist, z is across the palm.
SETS = {
    "Mixology_Drink": ("ThirdPerson", (-2, 2, 0)),
    # The solo cup already lines up with the mouth at the vanilla position.
    "Mixology_Solo_Cup": ("ThirdPersonSoloCup", (0, 0, 0)),
}

# These kinds of animation hold the arm in the carrying pose. Swimming, climbing and one-off
# actions (Build, Throw, ...) keep the vanilla arm movement and only get the shift above.
POSED_PREFIXES = ("Idle", "Walk", "Run", "Sprint", "Crouch", "Jump", "Fall", "Fly", "Fluid")
# Left completely alone: these move the item themselves.
SKIPPED_PREFIXES = ("Spyglass",)

DEFAULT_ASSETS = os.path.expanduser(
    "~/Library/Application Support/Hytale/install/release/package/game/latest/Assets.zip"
)
RESOURCES = os.path.join(os.path.dirname(__file__), "..", "src", "main", "resources")
ANIMATION_ROOT = "Characters/Animations/Items/MertiesMixology/"
VANILLA_PREFIX = "Characters/Animations/Items/Main_Handed/Item/"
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


def shift_attachment(attachment, shift):
    """Moves every item position keyframe by shift. Returns whether anything moved."""
    if not attachment or not attachment["position"]:
        return False
    for keyframe in attachment["position"]:
        for axis, amount in zip("xyz", shift):
            keyframe["delta"][axis] = round(keyframe["delta"][axis] + amount, 4)
    return any(shift)


def toast_third_person(assets, shift):
    """The vanilla idle with the right arm raised and the drink kept upright."""
    animation = json.loads(assets.read("Common/" + VANILLA_PREFIX + "Idle.blockyanim"))
    nodes = animation["nodeAnimations"]
    nodes["R-Arm"]["orientation"] = forward_turn(TOAST_UPPER_ARM_FORWARD_DEGREES)
    nodes["R-Forearm"]["orientation"] = forward_turn(TOAST_FOREARM_FORWARD_DEGREES)
    nodes.setdefault("R-Hand", empty_node())["orientation"] = []
    attachment = nodes.setdefault("R-Attachment", empty_node())
    shift_attachment(attachment, shift)
    attachment["orientation"] = forward_turn(
        90 - TOAST_UPPER_ARM_FORWARD_DEGREES - TOAST_FOREARM_FORWARD_DEGREES
    )
    return animation


def toast_first_person(assets):
    """The vanilla first-person idle with the arm moved up the screen."""
    animation = json.loads(assets.read("Common/" + VANILLA_PREFIX + "Idle_FPS.blockyanim"))
    for keyframe in animation["nodeAnimations"]["R-Arm"]["position"]:
        for axis, amount in zip("xyz", TOAST_FPS_ARM_SHIFT):
            keyframe["delta"][axis] = round(keyframe["delta"][axis] + amount, 4)
    return animation


def write_animation(folder, file_name, animation):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, file_name), "w") as handle:
        json.dump(animation, handle, indent=2)
        handle.write("\n")


def empty_node():
    return {"position": [], "orientation": [], "shapeStretch": [], "shapeVisible": [], "shapeUvOffset": []}


def main():
    assets = zipfile.ZipFile(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_ASSETS)
    item_set = json.loads(assets.read("Server/Item/Animations/Item.json"))
    # One first-person Toast shared by every set; it sits outside the folders build_set clears.
    write_animation(
        os.path.join(RESOURCES, "Common", ANIMATION_ROOT + "FirstPerson"),
        "Toast_FPS.blockyanim",
        toast_first_person(assets),
    )
    for set_name, (folder, shift) in SETS.items():
        build_set(assets, item_set, set_name, ANIMATION_ROOT + folder, shift)


def build_set(assets, item_set, set_name, animation_folder, shift):
    target_folder = os.path.join(RESOURCES, "Common", animation_folder)
    shutil.rmtree(target_folder, ignore_errors=True)
    os.makedirs(target_folder)

    animations = {}
    written = {}
    for name, entry in item_set["Animations"].items():
        if name.startswith(SKIPPED_PREFIXES):
            continue
        posed = name.startswith(POSED_PREFIXES)
        changed = dict(entry)
        for view in ("ThirdPerson", "ThirdPersonMoving"):
            vanilla = entry.get(view)
            if not vanilla or not vanilla.startswith(VANILLA_PREFIX):
                continue
            if (vanilla, posed) not in written:
                animation = json.loads(assets.read("Common/" + vanilla))
                nodes = animation["nodeAnimations"]
                shifted = shift_attachment(nodes.get("R-Attachment"), shift)
                if posed:
                    nodes.setdefault("R-Arm", empty_node())["orientation"] = forward_turn(UPPER_ARM_FORWARD_DEGREES)
                    nodes.setdefault("R-Forearm", empty_node())["orientation"] = forward_turn(FOREARM_FORWARD_DEGREES)
                if not posed and not shifted:
                    # Nothing to change (eating has no item position of its own); keep the vanilla file.
                    written[(vanilla, posed)] = vanilla
                else:
                    file_name = vanilla[len(VANILLA_PREFIX):].replace("/", "_")
                    with open(os.path.join(target_folder, file_name), "w") as handle:
                        json.dump(animation, handle, indent=2)
                        handle.write("\n")
                    written[(vanilla, posed)] = animation_folder + "/" + file_name
            changed[view] = written[(vanilla, posed)]
        if changed != entry:
            animations[name] = changed

    # Drinking uses the vanilla potion animation instead of the eating one the Item set has.
    drink = dict(DRINK_ANIMATION)
    animation = json.loads(assets.read("Common/" + drink["ThirdPerson"]))
    # The potion animation puts the item at its own spot in the hand, so it needs the shift too.
    if shift_attachment(animation["nodeAnimations"].get("R-Attachment"), shift):
        with open(os.path.join(target_folder, "Attacks_Drink_Drink.blockyanim"), "w") as handle:
            json.dump(animation, handle, indent=2)
            handle.write("\n")
        drink["ThirdPerson"] = animation_folder + "/Attacks_Drink_Drink.blockyanim"
    animations["Consume"] = drink

    write_animation(target_folder, "Toast.blockyanim", toast_third_person(assets, shift))
    animations["Toast"] = {
        "ThirdPerson": animation_folder + "/Toast.blockyanim",
        "ThirdPersonMoving": animation_folder + "/Toast.blockyanim",
        "FirstPerson": ANIMATION_ROOT + "FirstPerson/Toast_FPS.blockyanim",
        "BlendingDuration": 0.2,
        "Looping": True,
    }

    set_path = os.path.join(RESOURCES, "Server", "Item", "Animations", set_name + ".json")
    os.makedirs(os.path.dirname(set_path), exist_ok=True)
    with open(set_path, "w") as handle:
        json.dump({"Parent": "Item", "Animations": animations}, handle, indent=2)
        handle.write("\n")
    count = len(os.listdir(target_folder))
    print(f"Wrote {count} animations and {len(animations)} entries to {set_name}.json")


if __name__ == "__main__":
    main()
