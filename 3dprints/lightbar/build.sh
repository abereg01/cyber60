#!/usr/bin/env bash
# Monitor light bar, 700 mm: STLs + 3MF + renders. Reads Jade's original files and the Brio stand (3DView) from original/ or the repo root (not in git).
#   ./build.sh          print files, report.json, renders (renders/ is gitignored; the guide's copies go to guides/lightbar/img/)
#   ./build.sh model    print files + report.json only
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../.." && pwd)
TOOLS=$HERE/../tools
WORK=${LIGHTBAR_CACHE:-/srv/mergerfs/pool/docker/appdata/zmk-west/.cache/lightbar}
export DOCKER_CONFIG=${DOCKER_CONFIG:-/srv/mergerfs/pool/docker/appdata/.docker-config}
docker image inspect cadtools:local >/dev/null 2>&1 ||
    docker build --network=host -t cadtools:local -f "$TOOLS/Dockerfile.cadtools" "$TOOLS"
IN=$HERE/original
[ -f "$IN/Monitor_Light_Bar.3mf" ] || IN=$ROOT
rm -rf "$WORK" && mkdir -p "$WORK"
docker run --rm -e MPLCONFIGDIR=/tmp --user "$(id -u):$(id -g)" -v "$HERE":/src:ro -v "$IN":/in:ro -v "$WORK":/out cadtools:local \
    python3 /src/lightbar.py /in /out >"$HERE/report.json"
cp "$WORK"/lightbar-pod.stl "$WORK"/lightbar-cap.stl "$WORK"/lightbar-radar-window.stl "$WORK"/lightbar-clamp-cam.stl "$HERE/"
cp "$WORK"/lightbar-tube-175.stl "$WORK"/lightbar-tube-middle.stl "$WORK"/lightbar-diffuser-233.stl "$WORK"/Monitor+Light+Bar+-+Diffuser-700.stl "$WORK"/Monitor_Light_Bar-700.3mf "$HERE/"
cat "$HERE/report.json"
# the pod's wires (wiring.py borrows the knob's wire geometry), checked against every part
docker run --rm -e MPLCONFIGDIR=/tmp --user "$(id -u):$(id -g)" -v "$HERE":/src:ro -v "$HERE/../knob":/knob:ro -v "$WORK":/out \
    cadtools:local python3 /src/wiring.py /out | tail -3
cp "$WORK"/wiring/report.json "$HERE/wiring-report.json"
[ "${1:-all}" = model ] && exit 0

echo "==> renders"
mkdir -p "$HERE/renders"
for spec in "$WORK"/spec-*.json; do
    docker run --rm --network host --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$TOOLS":/t:ro \
        -v "$WORK":/out -v "$HERE/renders":/renders -w /app clipsnag:local \
        node /t/render.js "/out/$(basename "$spec")" | grep -E '^wrote|rror' || true
done
docker run --rm --user "$(id -u):$(id -g)" -v "$TOOLS":/t:ro -v "$HERE/renders":/r cadtools:local \
    python3 /t/crop.py /r pod-window pod-cutaway pod-exploded pod-section bar-whole bar-monitor bar-pod-end cam-mount cam-section cam-exploded usb-middle usb-wiring pod-wiring pod-wiring-under
# the build guide (Swedish) shows these copies, which are in git
mkdir -p "$ROOT/guides/lightbar/img"
for f in pod-window pod-cutaway pod-exploded pod-section bar-whole bar-monitor bar-pod-end cam-mount cam-section cam-exploded usb-middle usb-wiring pod-wiring pod-wiring-under; do cp "$HERE/renders/$f.png" "$ROOT/guides/lightbar/img/"; done
ls "$HERE/renders"
