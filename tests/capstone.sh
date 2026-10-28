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
    "$schav_root/tests/fixtures/make_read_fixtures.py" --kind capstone --out "$schav_case_root/fixtures"
cd "$schav_case_root"
mkdir -p "$schav_case_root/tmp"
TMPDIR="$schav_case_root/tmp" NXF_TEMP="$schav_case_root/tmp" NXF_VER=26.04.6 \
    NXF_OPTS="-Xmx768m -Djava.io.tmpdir=$schav_case_root/tmp" NXF_DISABLE_CHECK_LATEST=true "$schav_root/run.sh" "$schav_case_root/fixtures/run.yaml" \
    -c "$schav_case_root/run-resources.config" \
    --outdir "$schav_case_root/results" --max_cpus 4 --max_memory '4 GB' \
    2>&1 | tee "$schav_case_root/nextflow.log"
docker run --rm --network none --cpus 2 --memory 2g --user "$(id -u):$(id -g)" \
    -v "$schav_case_root:$schav_case_root" -w "$schav_case_root" \
    --entrypoint /bin/bash quay.io/biocontainers/mulled-v2-66534bcbb7031a148b13e2ad42583020b9cd25c4:b411340b52d82a9c276d87c7a3dcffc880be762f-0@sha256:966a1318a02cc3cda1785ccf62a4db2390e88dd48f303befa6c4a0a89a241a49 \
    -euo pipefail -c '
      shopt -s globstar nullglob
      minimap2 --version > mapper-version.txt
      samtools --version > mapper-samtools-version.txt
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
    "$schav_root/tests/integration/accept_read_capstone.py" "$schav_case_root" \
    2>&1 | tee "$schav_case_root/acceptance.log"
