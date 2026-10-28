#!/usr/bin/env bash
set -euo pipefail
schav_source=$1
export NXF_SYNTAX_PARSER=v2
printf "executor { cpus = 4; memory = '4 GB' }\n" > run-resources.config
nextflow -c "$schav_source/nextflow.config" -c "$PWD/run-resources.config" run "$schav_source/tests/metadata/contracts.nf" \
    --max_cpus 1 --max_memory '512 MB' --max_time '30min' > metadata.log 2>&1
cat metadata.log
bash -n read-commands.sh
bash read-commands.sh
if bash read-failure.sh > read-failure.log 2>&1; then
    echo 'ERROR: contextual read failure unexpectedly succeeded' >&2
    exit 1
fi
grep -F 'Read evidence failed' read-failure.log
nextflow -c "$schav_source/nextflow.config" -c "$PWD/run-resources.config" run "$schav_source/main.nf" -preview \
    --max_cpus 1 --max_memory '512 MB' --max_time '30min' > preview.log 2>&1
env -u NXF_SYNTAX_PARSER nextflow -log unset-parser.nextflow.log -c "$schav_source/nextflow.config" config "$schav_source" -flat > unset-parser.config 2> unset-parser.log
grep -F 'Using config parser v2' unset-parser.nextflow.log
grep -F "manifest.nextflowVersion = '!>=26.04.6'" unset-parser.config
grep -F 'process.resourceLimits = ' unset-parser.config
grep -F 'docker.enabled = true' unset-parser.config
grep -F 'process.errorStrategy = '\''terminate'\''' unset-parser.config
printf 'metadata helper batch passed\n'
