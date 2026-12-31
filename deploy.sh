#!/bin/bash
# Deploys the mod to the local Hytale Mods folder.
#
#   ./deploy.sh             Build the jar and deploy it. The game treats a jar as read only.
#   ./deploy.sh --editable  Deploy the assets as a plain folder instead, so the in-game asset
#                           editor can change them (for example to generate an item icon).
#   ./deploy.sh --pull      Copy what the asset editor changed in that folder back into the repo.
#
# Only one of the jar and the folder is ever deployed, so the pack never loads twice. Deploying
# the jar pulls the folder's changes back first, so editor work is never thrown away.
set -e

MODS="$HOME/Library/Application Support/Hytale/UserData/Mods"
EDITABLE="$MODS/merties-mixology"
RESOURCES="src/main/resources"

pull_editable() {
    if [ -d "$EDITABLE" ]; then
        # The folder's manifest has no plugin class, so it must not replace the repo's.
        rsync -a --exclude manifest.json --exclude .DS_Store "$EDITABLE/" "$RESOURCES/"
        echo "✓ Pulled asset editor changes from $EDITABLE into $RESOURCES"
    fi
}

remove_jars() {
    # Includes legacy-named jars, so only one version ever loads.
    rm -f "$MODS"/merties_mixology-*.jar "$MODS"/MertiesMixologyPlugin-*.jar
}

case "${1:-}" in
--pull)
    if [ ! -d "$EDITABLE" ]; then
        echo "Nothing to pull: $EDITABLE does not exist. Run ./deploy.sh --editable first."
        exit 1
    fi
    pull_editable
    ;;
--editable)
    pull_editable
    remove_jars
    rm -rf "$EDITABLE"
    mkdir -p "$EDITABLE"
    rsync -a --exclude .DS_Store "$RESOURCES/" "$EDITABLE/"
    # A folder holds no compiled code, so its manifest must not name a plugin class.
    python3 - "$EDITABLE/manifest.json" <<'PY'
import json
import sys

path = sys.argv[1]
manifest = json.load(open(path))
manifest.pop("Main", None)
json.dump(manifest, open(path, "w"), indent=4)
PY
    echo "✓ Deployed an editable copy to $EDITABLE"
    echo "  When you are done in the asset editor, run ./deploy.sh --pull (or ./deploy.sh)."
    ;;
"")
    pull_editable
    echo "Building Merties Mixology..."
    ./gradlew updatePluginManifest build

    VERSION=$(grep '^version' gradle.properties | sed 's/version *= *//' | tr -d ' ')
    JAR="build/libs/merties_mixology-${VERSION}.jar"

    echo "Deploying ${JAR}..."
    remove_jars
    rm -rf "$EDITABLE"
    cp "$JAR" "$MODS/"

    echo "✓ Deployed merties_mixology-${VERSION}.jar to $MODS"
    ;;
*)
    echo "Usage: ./deploy.sh [--editable | --pull]"
    exit 1
    ;;
esac
