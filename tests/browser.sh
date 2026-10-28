#!/usr/bin/env bash
set -euo pipefail
schav_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
schav_results=$(realpath -e -- "$1")
source "$schav_root/tests/lib/provenance.sh"
schav_init_run browser probe
trap 'printf "%s\n" "$?" > "$SCHAV_RUN_DIR/exit-code.txt"' EXIT
printf 'browser_artifacts: %s\n' "$SCHAV_RUN_DIR"
docker run --rm --network none --cpus 2 --memory 2g --user "$(id -u):$(id -g)" --shm-size=512m \
    -v "$schav_root:$schav_root:ro" -v "$schav_results:$schav_results:ro" -v "$SCHAV_RUN_DIR:$SCHAV_RUN_DIR" \
    -w "$SCHAV_RUN_DIR" --entrypoint node \
    schav/browser-test@sha256:af4db8267645556f47b841ad0ffcf568716fba7a5960afdcfd494ed3541b5276 \
    "$schav_root/tests/browser/inspect_reads.mjs" "$schav_results" "$SCHAV_RUN_DIR" \
    2>&1 | tee "$SCHAV_RUN_DIR/browser.log"
