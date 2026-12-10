#!/usr/bin/env bash
set -euo pipefail
schav_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
source "$schav_root/tests/lib/provenance.sh"
schav_init_run bundle-contract unit
trap 'printf "%s\n" "$?" > "$SCHAV_RUN_DIR/exit-code.txt"' EXIT
browser_image_id=$(schav_resolve_and_record_image schav/browser-test:4.3.0)
mkdir -p "$SCHAV_RUN_DIR/tmp"
printf 'bundle_contract_artifacts: %s\n' "$SCHAV_RUN_DIR"
docker run --rm --pull=never --network none --cpus 2 --memory 2g --user "$(id -u):$(id -g)" \
    -v "$schav_root:$schav_root:ro" -v "$SCHAV_RUN_DIR:$SCHAV_RUN_DIR" \
    -w "$SCHAV_RUN_DIR" -e "TMPDIR=$SCHAV_RUN_DIR/tmp" \
    --entrypoint node "$browser_image_id" \
    --test "$schav_root/tests/node/bundle_contract.mjs" 2>&1 | tee "$SCHAV_RUN_DIR/fast-checks.log"
