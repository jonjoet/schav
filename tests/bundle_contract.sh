#!/usr/bin/env bash
set -euo pipefail
schav_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
source "$schav_root/tests/lib/provenance.sh"
schav_init_run bundle-contract unit
trap 'printf "%s\n" "$?" > "$SCHAV_RUN_DIR/exit-code.txt"' EXIT
mkdir -p "$SCHAV_RUN_DIR/tmp"
printf 'bundle_contract_artifacts: %s\n' "$SCHAV_RUN_DIR"
docker run --rm --network none --cpus 2 --memory 2g --user "$(id -u):$(id -g)" \
    -v "$schav_root:$schav_root:ro" -v "$SCHAV_RUN_DIR:$SCHAV_RUN_DIR" \
    -w "$SCHAV_RUN_DIR" -e "TMPDIR=$SCHAV_RUN_DIR/tmp" \
    --entrypoint node schav/browser-test@sha256:af4db8267645556f47b841ad0ffcf568716fba7a5960afdcfd494ed3541b5276 \
    --test "$schav_root/tests/node/bundle_contract.mjs" 2>&1 | tee "$SCHAV_RUN_DIR/fast-checks.log"
