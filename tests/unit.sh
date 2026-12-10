#!/usr/bin/env bash
set -euo pipefail
schav_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
source "$schav_root/tests/lib/provenance.sh"
schav_init_run unit unit
trap 'printf "%s\n" "$?" > "$SCHAV_RUN_DIR/exit-code.txt"' EXIT
utils_image_id=$(schav_resolve_and_record_image schav/utils:0.1.0)
mkdir -p "$SCHAV_RUN_DIR/tmp"
schav_patterns=("${@:-test_*.py}")
printf 'unit_artifacts: %s\n' "$SCHAV_RUN_DIR"
docker run --rm --pull=never --network none --cpus 2 --memory 2g --user "$(id -u):$(id -g)" \
    -v "$schav_root:$schav_root:ro" -v "$SCHAV_RUN_DIR:$SCHAV_RUN_DIR" \
    -w "$SCHAV_RUN_DIR" -e "TMPDIR=$SCHAV_RUN_DIR/tmp" -e PYTHONDONTWRITEBYTECODE=1 \
    --entrypoint /bin/bash "$utils_image_id" -euo pipefail -c '
      python3 "$1/tests/fixtures/make_fixtures.py" --out "$PWD/fixtures"
      source_root=$1
      shift
      for pattern in "$@"; do
        python3 -m unittest discover -s "$source_root/tests/unit" -p "$pattern" -v
      done
    ' bash "$schav_root" "${schav_patterns[@]}" 2>&1 | tee "$SCHAV_RUN_DIR/fast-checks.log"
