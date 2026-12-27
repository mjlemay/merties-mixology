#!/usr/bin/env python3
"""Builds the drink animation sets (see SETS) from the vanilla Item set.

Third person: every standing, moving, jumping, falling and flying animation is copied from the
vanilla Item set with the right arm held still in a "carrying a full cup" pose: the upper arm a
little forward and the forearm bent up until it is level, so the cup stays upright.
Every third-person animation also moves the drink in the hand by the set's shift, so it lines up
with the mouth when drinking.

Drinking ("Consume") uses the vanilla potion drinking animation in both views.
First person is otherwise left as vanilla, unless the set has a first-person shift: then every
first-person animation is copied with the drink moved in the hand by that shift.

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

# The Toast, in the same degrees as above. The arm points up past level, and the wrist bends back
# down by whatever keeps the hand level with the ground and the drink upright. About 6 degrees on
# the upper arm moves the hand up or down by one pixel.
TOAST_UPPER_ARM_FORWARD_DEGREES = 119
TOAST_FOREARM_FORWARD_DEGREES = 15
# How far the raised arm swings out to the player's right, away from the body.
TOAST_ARM_OUTWARD_DEGREES = 15
# How far the level hand then turns back in toward the body, measured from where the arm points.
TOAST_WRIST_INWARD_DEGREES = 30
# First person: the arm tips up from its vanilla idle angle by this much, turning at the shoulder,
# so the hand rises without the cut-off end of the arm coming into view.
TOAST_FPS_ARM_FORWARD_DEGREES = 35
# First person: how far the whole arm also moves from its vanilla idle spot on screen. Positive y
# is up, positive z is away from the camera. Much more than this shows the end of the arm.
TOAST_FPS_ARM_SHIFT = (0, 4, 6)

# One animation set per way of holding a drink: set name -> (folder suffix for its animations,
# where the drink sits in the hand in third person, the same for first person). Each position is
# added to the vanilla item position in every animation of that view: negative x moves the drink
# sideways toward the body's center line, positive y moves it back along the hand toward the wrist,
# z is across the palm, which is up and down while the drink is carried (negative is lower).
# A set with no first-person shift uses the vanilla first-person animations as they are.
# The last entry is a further third-person shift used only while drinking.
NO_SHIFT = (0, 0, 0)
SETS = {
    "Mixology_Drink": ("", (-2, 2, 0), NO_SHIFT, NO_SHIFT),
    # The solo cup already lines up with the mouth at the vanilla position.
    "Mixology_Solo_Cup": ("SoloCup", NO_SHIFT, NO_SHIFT, NO_SHIFT),
    # The champagne flute is tall, so it sits lower in the hand than the other stemmed glasses.
    # While drinking it is held further out from the hand, which brings it up to the mouth, and a
    # little lower in the hand and 2 toward the body's center line so its rim does not go into the face. Checked in game: 3 lower in
    # the hand with nothing outward put it at the neck.
    "Mixology_Flute": ("Flute", (-2, 2, -2.5), (0, 0, -4), (-2, -3, -1.5)),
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
TOAST_FILE = "Toast.blockyanim"
TOAST_FPS_FILE = "Toast_FPS.blockyanim"
# Copied from the animation set inside the vanilla Potion_Template item.
DRINK_ANIMATION = {
    "FirstPerson": VANILLA_PREFIX + "Attacks/Drink/Drink_FPS.blockyanim",
    "ThirdPerson": VANILLA_PREFIX + "Attacks/Drink/Drink.blockyanim",
    "Speed": 1,
    "Looping": True,
}


def forward(degrees):
    """A turn that swings an arm bone forward from hanging down: about the negative X axis."""
    half = math.radians(degrees) / 2
    return (-math.sin(half), 0, 0, math.cos(half))


def outward(degrees):
    """A turn about the upright (Y) axis that swings a raised right arm out to the player's right.

    Checked in game: a positive turn about Y swings the raised arm in toward the body, so outward
    is the negative direction.
    """
    half = math.radians(-degrees) / 2
    return (0, math.sin(half), 0, math.cos(half))


def combine(*turns):
    """One turn equal to the given turns (x, y, z, w), where each is made inside the one before."""
    x, y, z, w = turns[0]
    for bx, by, bz, bw in turns[1:]:
        x, y, z, w = (
            w * bx + x * bw + y * bz - z * by,
            w * by - x * bz + y * bw + z * bx,
            w * bz + x * by - y * bx + z * bw,
            w * bw - x * bx - y * by - z * bz,
        )
    return (x, y, z, w)


def undo(turn):
    x, y, z, w = turn
    return (-x, -y, -z, w)


def first_turn(node):
    """The turn in a bone's first orientation keyframe, or no turn if it has none."""
    if not node or not node["orientation"]:
        return (0, 0, 0, 1)
    delta = node["orientation"][0]["delta"]
    return tuple(delta[axis] for axis in "xyzw")


def keyframes(turn):
    return [
        {
            "time": 0,
            # "or 0" writes a zero as a plain 0, not 0.0 or -0.0, as the vanilla files do.
            "delta": {axis: round(value, 6) or 0 for axis, value in zip("xyzw", turn)},
            "interpolationType": "smooth",
        }
    ]


def forward_turn(degrees):
    return keyframes(forward(degrees))


def shift_position(node, shift):
    """Moves every position keyframe of a node by shift. Returns whether anything moved."""
    if not node or not node["position"]:
        return False
    for keyframe in node["position"]:
        for axis, amount in zip("xyz", shift):
            keyframe["delta"][axis] = round(keyframe["delta"][axis] + amount, 4)
    return any(shift)


def toast_third_person(assets, shift):
    """The vanilla idle with the right arm raised and the wrist bent level, so the drink is upright."""
    animation = json.loads(assets.read("Common/" + VANILLA_PREFIX + "Idle.blockyanim"))
    nodes = animation["nodeAnimations"]
    nodes.setdefault("R-Arm", empty_node())["orientation"] = keyframes(
        combine(outward(TOAST_ARM_OUTWARD_DEGREES), forward(TOAST_UPPER_ARM_FORWARD_DEGREES))
    )
    nodes.setdefault("R-Forearm", empty_node())["orientation"] = forward_turn(TOAST_FOREARM_FORWARD_DEGREES)
    # The hand should end up level (90 degrees forward) and turned inward. Its own turn is what is
    # left after taking away the forward turns the upper arm and forearm have already made.
    arm_forward = forward(TOAST_UPPER_ARM_FORWARD_DEGREES + TOAST_FOREARM_FORWARD_DEGREES)
    nodes.setdefault("R-Hand", empty_node())["orientation"] = keyframes(
        combine(undo(arm_forward), outward(-TOAST_WRIST_INWARD_DEGREES), forward(90))
    )
    shift_position(nodes.get("R-Attachment"), shift)
    return animation


def toast_first_person(assets, shift):
    """The vanilla first-person idle, held still, with the arm tipped up and the drink kept as it was."""
    animation = json.loads(assets.read("Common/" + VANILLA_PREFIX + "Idle_FPS.blockyanim"))
    nodes = animation["nodeAnimations"]
    if not shift_position(nodes.get("R-Arm"), TOAST_FPS_ARM_SHIFT):
        sys.exit("The vanilla first-person idle no longer positions the right arm; the Toast needs a new base.")
    arm, forearm, hand = (first_turn(nodes.get(bone)) for bone in ("R-Arm", "R-Forearm", "R-Hand"))
    tip_up = forward(TOAST_FPS_ARM_FORWARD_DEGREES)
    nodes["R-Arm"]["orientation"] = keyframes(combine(tip_up, arm))
    nodes.setdefault("R-Forearm", empty_node())["orientation"] = keyframes(forearm)
    # The hand turns back by exactly what the arm tipped, so the drink stays as upright as in the idle.
    arm_and_forearm = combine(arm, forearm)
    nodes.setdefault("R-Hand", empty_node())["orientation"] = keyframes(
        combine(undo(arm_and_forearm), undo(tip_up), arm_and_forearm, hand)
    )
    shift_first_person_item(nodes, shift)
    return animation


def shift_first_person_item(nodes, shift):
    """Moves the item in a first-person animation, giving it a position if it has none of its own."""
    attachment = nodes.setdefault("R-Attachment", empty_node())
    if not attachment["position"]:
        attachment["position"] = [
            {"time": 0, "delta": {"x": 0, "y": 0, "z": 0}, "interpolationType": "smooth"}
        ]
    shift_position(attachment, shift)


def write_first_person(assets, vanilla, target_folder, animation_folder, shift):
    """Copies a vanilla first-person animation with the item moved. Returns the copy's asset path."""
    animation = json.loads(assets.read("Common/" + vanilla))
    shift_first_person_item(animation["nodeAnimations"], shift)
    file_name = vanilla[len(VANILLA_PREFIX):].replace("/", "_")
    write_animation(target_folder, file_name, animation)
    return animation_folder + "/" + file_name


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
    for set_name, (suffix, shift, first_person_shift, drinking_shift) in SETS.items():
        build_set(assets, item_set, set_name, suffix, shift, first_person_shift, drinking_shift)


def build_set(assets, item_set, set_name, suffix, shift, first_person_shift, drinking_shift):
    animation_folder = ANIMATION_ROOT + "ThirdPerson" + suffix
    first_person_folder = ANIMATION_ROOT + "FirstPerson" + suffix
    target_folder = os.path.join(RESOURCES, "Common", animation_folder)
    first_person_target = os.path.join(RESOURCES, "Common", first_person_folder)
    for folder in (target_folder, first_person_target):
        shutil.rmtree(folder, ignore_errors=True)
        os.makedirs(folder)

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
                shifted = shift_position(nodes.get("R-Attachment"), shift)
                if posed:
                    nodes.setdefault("R-Arm", empty_node())["orientation"] = forward_turn(UPPER_ARM_FORWARD_DEGREES)
                    nodes.setdefault("R-Forearm", empty_node())["orientation"] = forward_turn(FOREARM_FORWARD_DEGREES)
                if not posed and not shifted:
                    # Nothing to change (eating has no item position of its own); keep the vanilla file.
                    written[(vanilla, posed)] = vanilla
                else:
                    file_name = vanilla[len(VANILLA_PREFIX):].replace("/", "_")
                    write_animation(target_folder, file_name, animation)
                    written[(vanilla, posed)] = animation_folder + "/" + file_name
            changed[view] = written[(vanilla, posed)]
        vanilla = entry.get("FirstPerson")
        if any(first_person_shift) and vanilla and vanilla.startswith(VANILLA_PREFIX):
            changed["FirstPerson"] = write_first_person(
                assets, vanilla, first_person_target, first_person_folder, first_person_shift
            )
        if changed != entry:
            animations[name] = changed

    # Drinking uses the vanilla potion animation instead of the eating one the Item set has.
    drink = dict(DRINK_ANIMATION)
    animation = json.loads(assets.read("Common/" + drink["ThirdPerson"]))
    # The potion animation puts the item at its own spot in the hand, so it needs the shift too.
    while_drinking = tuple(a + b for a, b in zip(shift, drinking_shift))
    if shift_position(animation["nodeAnimations"].get("R-Attachment"), while_drinking):
        write_animation(target_folder, "Attacks_Drink_Drink.blockyanim", animation)
        drink["ThirdPerson"] = animation_folder + "/Attacks_Drink_Drink.blockyanim"
    if any(first_person_shift):
        drink["FirstPerson"] = write_first_person(
            assets, drink["FirstPerson"], first_person_target, first_person_folder, first_person_shift
        )
    animations["Consume"] = drink

    write_animation(target_folder, TOAST_FILE, toast_third_person(assets, shift))
    write_animation(first_person_target, TOAST_FPS_FILE, toast_first_person(assets, first_person_shift))
    animations["Toast"] = {
        "ThirdPerson": animation_folder + "/" + TOAST_FILE,
        "ThirdPersonMoving": animation_folder + "/" + TOAST_FILE,
        "FirstPerson": first_person_folder + "/" + TOAST_FPS_FILE,
        # Seconds to ease into and out of the pose; the same as the holiday popper's offer.
        "BlendingDuration": 0.2,
        "Looping": True,
    }

    set_path = os.path.join(RESOURCES, "Server", "Item", "Animations", set_name + ".json")
    os.makedirs(os.path.dirname(set_path), exist_ok=True)
    with open(set_path, "w") as handle:
        json.dump({"Parent": "Item", "Animations": animations}, handle, indent=2)
        handle.write("\n")
    count = len(os.listdir(target_folder)) + len(os.listdir(first_person_target))
    print(f"Wrote {count} animations and {len(animations)} entries to {set_name}.json")


if __name__ == "__main__":
    main()
