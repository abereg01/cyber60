#!/usr/bin/env bash
# Headphone hanger firmware: host tests, then a PlatformIO build in Docker.
#   ./fw-build.sh          tests + build   (first build downloads ~600 MB; cache on the pool, not /tmp)
#   ./fw-build.sh test     host tests only
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
CACHE=${HANGER_PIO_CACHE:-/srv/mergerfs/pool/docker/appdata/zmk-west/.cache/pio-hanger}
export DOCKER_CONFIG=${DOCKER_CONFIG:-/srv/mergerfs/pool/docker/appdata/.docker-config}
echo "==> host tests"
docker run --rm -v "$HERE/fw":/w:ro -w /w gcc:13 sh -c 'for t in test/*.cpp; do g++ -std=c++17 -Wall -Wextra -Isrc "$t" -o /tmp/t && /tmp/t || exit 1; done'
[ "${1:-all}" = test ] && exit 0
echo "==> firmware build"
mkdir -p "$CACHE/home" "$CACHE/work"
docker run --rm --network host --user "$(id -u):$(id -g)" -e HOME=/pio -e PLATFORMIO_CORE_DIR=/pio/core \
    -v "$CACHE/home":/pio -v "$HERE/fw":/src:ro -v "$CACHE/work":/work -w /work python:3.12-slim sh -c '
    export PATH=$PATH:/pio/.local/bin
    pip install --quiet --user platformio >/dev/null 2>&1 || pip install --user platformio
    rm -rf /work/* && cp -r /src/. /work/ && pio run 2>&1 | tail -25'
echo "firmware.bin: $CACHE/work/.pio/build/xiao/firmware.bin"
