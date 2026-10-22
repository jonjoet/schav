#!/usr/bin/env bash
set -euo pipefail
schav_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
source "$schav_root/tests/lib/provenance.sh"
schav_init_run capstone capstone
schav_case_root=$SCHAV_RUN_DIR
trap 'printf "%s\n" "$?" > "$schav_case_root/exit-code.txt"' EXIT
printf 'capstone_artifacts: %s\n' "$schav_case_root"
printf "executor { cpus = 4; memory = '4 GB' }\n" > "$schav_case_root/run-resources.config"
docker run --rm --network none --cpus 2 --memory 2g --user "$(id -u):$(id -g)" \
    -v "$schav_root:$schav_root:ro" -v "$schav_case_root:$schav_case_root" \
    --entrypoint python3 schav/utils@sha256:1a382fede064855a39ead32a269e0406490632c590fa7128b3383e8e0091b4fc \
    "$schav_root/tests/fixtures/make_fixtures.py" --out "$schav_case_root/fixtures"
NXF_SYNTAX_PARSER=v2 SCHAV_NXF_DOCKER_MODE=tasks "$schav_root/tests/lib/nextflow_docker.sh" \
    -c "$schav_case_root/run-resources.config" run "$schav_root/main.nf" \
    -params-file "$schav_case_root/fixtures/run.yaml" --input_base "$schav_case_root/fixtures" \
    --outdir "$schav_case_root/results" --max_cpus 4 --max_memory '4 GB' \
    2>&1 | tee "$schav_case_root/nextflow.log"
docker run --rm --network none --cpus 2 --memory 2g --user "$(id -u):$(id -g)" \
    -v "$schav_case_root:$schav_case_root" -w "$schav_case_root" \
    --entrypoint /bin/bash quay.io/biocontainers/mulled-v2-66534bcbb7031a148b13e2ad42583020b9cd25c4@sha256:1eee808af2175f335e64d34fcb9e3875a3222d59c404ca9bce5d26c6384bd89c \
    -euo pipefail -c '
      shopt -s globstar nullglob
      for bam in results/final_outputs/**/*.bam; do
        samtools quickcheck "$bam"
        test -f "$bam.bai"
        samtools idxstats "$bam" > /dev/null
        out="bam-checks/${bam#results/final_outputs/}.sam"
        mkdir -p "$(dirname "$out")"
        samtools view -h "$bam" > "$out"
      done
    ' 2>&1 | tee "$schav_case_root/bam-checks.log"
docker run --rm --network none --cpus 2 --memory 2g --user "$(id -u):$(id -g)" \
    -v "$schav_root:$schav_root:ro" -v "$schav_case_root:$schav_case_root" \
    -e PYTHONDONTWRITEBYTECODE=1 --entrypoint python3 \
    schav/utils@sha256:1a382fede064855a39ead32a269e0406490632c590fa7128b3383e8e0091b4fc \
    "$schav_root/tests/integration/accept_capstone.py" "$schav_case_root" \
    2>&1 | tee "$schav_case_root/acceptance.log"
