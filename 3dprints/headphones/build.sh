#!/usr/bin/env bash
# Headphone hanger under the desk: model, print files, report.json, renders.
#   ./build.sh          everything (Docker on OMV; renders use clipsnag:local's headless Chromium)
#   ./build.sh model    model + print files + report.json only
# hanger.py holds every dimension at its top. report.json: every check must stay 0.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
TOOLS=$HERE/../tools
WORK=${HANGER_CACHE:-/srv/mergerfs/pool/docker/appdata/zmk-west/.cache/headphones}
GUIDE_IMG=$HERE/../../guides/headphones/img
export DOCKER_CONFIG=${DOCKER_CONFIG:-/srv/mergerfs/pool/docker/appdata/.docker-config}
docker image inspect cadtools:local >/dev/null 2>&1 ||
    docker build --network=host -t cadtools:local -f "$TOOLS/Dockerfile.cadtools" "$TOOLS"

echo "==> model"
rm -rf "$WORK" && mkdir -p "$WORK"
docker run --rm -e MPLCONFIGDIR=/tmp --user "$(id -u):$(id -g)" -v "$HERE":/src:ro -v "$HERE/../knob":/knob:ro \
    -v "$WORK":/out cadtools:local python3 /src/hanger.py /out >"$HERE/report.json"
cat "$HERE/report.json"
mkdir -p "$HERE/print" && cp "$WORK"/print/*.stl "$HERE/print/"
[ "${1:-all}" = model ] && exit 0

echo "==> renders"
mkdir -p "$HERE/renders" "$GUIDE_IMG"
for spec in "$WORK"/spec-*.json; do
    docker run --rm --network host --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$TOOLS":/t:ro -v "$WORK":/out \
        -v "$HERE/renders":/renders -w /app clipsnag:local node /t/render.js "/out/$(basename "$spec")" | grep -E '^wrote|rror' || true
done
cp "$HERE"/renders/*.png "$GUIDE_IMG/"
