#!/usr/bin/env bash
# The whole desk for the guides: needs the light bar's and the knob's builds first
# (3dprints/lightbar/build.sh, 3dprints/knob/build.sh). Writes guides/img/skrivbordet*.png.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../.." && pwd)
TOOLS=$ROOT/3dprints/3d/tools
LB=${LIGHTBAR_CACHE:-/srv/mergerfs/pool/docker/appdata/zmk-west/.cache/lightbar}
KN=${KNOB_CACHE:-/srv/mergerfs/pool/docker/appdata/zmk-west/.cache/knob}/case
WORK=${SCENE_CACHE:-/srv/mergerfs/pool/docker/appdata/zmk-west/.cache/desk-scene}
export DOCKER_CONFIG=${DOCKER_CONFIG:-/srv/mergerfs/pool/docker/appdata/.docker-config}
rm -rf "$WORK" && mkdir -p "$WORK/renders"
docker run --rm --user "$(id -u):$(id -g)" -v "$HERE":/src:ro -v "$WORK":/scene -v "$LB":/lb:ro -v "$KN":/knob:ro \
    cadtools:local python3 /src/desk.py /scene /lb /knob
docker run --rm --network host --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$TOOLS":/t:ro -v "$WORK":/scene \
    -v "$LB":/lb:ro -v "$KN":/knob:ro -v "$WORK/renders":/renders -w /app clipsnag:local \
    node /t/render.js /scene/spec-desk.json | grep -E '^wrote|rror' || true
mkdir -p "$ROOT/guides/img"
cp "$WORK"/renders/skrivbordet*.png "$ROOT/guides/img/"
docker run --rm --user "$(id -u):$(id -g)" -v "$TOOLS":/t:ro -v "$ROOT/guides/img":/r cadtools:local \
    python3 /t/crop.py /r skrivbordet skrivbordet-hoger
