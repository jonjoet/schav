#!/usr/bin/env bash
set -euo pipefail
if [[ $# -lt 1 ]]; then
    echo 'Usage: run.sh /absolute/path/run.yaml [Nextflow options]' >&2
    exit 2
fi
schav_config=$(realpath -e -- "$1")
shift
schav_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
export NXF_SYNTAX_PARSER=v2
exec "${NEXTFLOW:-nextflow}" run "$schav_root/main.nf" -params-file "$schav_config" --input_base "$(dirname -- "$schav_config")" "$@"
