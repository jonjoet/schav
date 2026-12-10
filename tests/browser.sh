#!/usr/bin/env bash
set -euo pipefail
schav_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
schav_results=$(realpath -e -- "$1")
source "$schav_root/tests/lib/provenance.sh"
schav_init_run browser probe
trap 'printf "%s\n" "$?" > "$SCHAV_RUN_DIR/exit-code.txt"' EXIT
browser_image_id=$(schav_resolve_and_record_image schav/browser-test:4.3.0)
printf 'browser_artifacts: %s\n' "$SCHAV_RUN_DIR"
printf 'results: %s\n' "$schav_results" > "$SCHAV_RUN_DIR/bundle-input.txt"
if [[ -f "$schav_results/BUNDLE_PROVENANCE.txt" ]]; then
    cp "$schav_results/BUNDLE_PROVENANCE.txt" "$SCHAV_RUN_DIR/BUNDLE_PROVENANCE.txt"
fi
docker run --rm --pull=never --network none --cpus 2 --memory 2g --user "$(id -u):$(id -g)" --shm-size=512m \
    -v "$schav_root:$schav_root:ro" -v "$schav_results:$schav_results:ro" -v "$SCHAV_RUN_DIR:$SCHAV_RUN_DIR" \
    -w "$SCHAV_RUN_DIR" --entrypoint node \
    "$browser_image_id" \
    "$schav_root/tests/browser/inspect_reads.mjs" "$schav_results" "$SCHAV_RUN_DIR" \
    2>&1 | tee "$SCHAV_RUN_DIR/browser.log"
