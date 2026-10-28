#!/usr/bin/env bash
set -euo pipefail
schav_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
source "$schav_root/tests/lib/provenance.sh"
schav_init_run read-native unit
trap 'printf "%s\n" "$?" > "$SCHAV_RUN_DIR/exit-code.txt"' EXIT
mkdir -p "$SCHAV_RUN_DIR/tmp"
printf 'native_artifacts: %s\n' "$SCHAV_RUN_DIR"
curl -fsSL https://raw.githubusercontent.com/brentp/mosdepth/v0.3.14/mosdepth.nim -o "$SCHAV_RUN_DIR/mosdepth-v0.3.14.nim"
curl -fsSL https://raw.githubusercontent.com/samtools/htslib/1.22.1/sam.c -o "$SCHAV_RUN_DIR/htslib-1.22.1-sam.c"
sha256sum "$SCHAV_RUN_DIR/mosdepth-v0.3.14.nim" "$SCHAV_RUN_DIR/htslib-1.22.1-sam.c" > "$SCHAV_RUN_DIR/native-source.sha256"
schav_docker=(docker run --rm --cpus 2 --memory 2g --user "$(id -u):$(id -g)" --network none
    -v "$schav_root:$schav_root:ro" -v "$SCHAV_RUN_DIR:$SCHAV_RUN_DIR" -w "$SCHAV_RUN_DIR"
    -e "TMPDIR=$SCHAV_RUN_DIR/tmp" -e PYTHONDONTWRITEBYTECODE=1 --entrypoint /bin/bash)
{
    "${schav_docker[@]}" schav/utils@sha256:1a382fede064855a39ead32a269e0406490632c590fa7128b3383e8e0091b4fc -euo pipefail -c \
        'python3 "$1/tests/fixtures/make_read_fixtures.py" --kind native --out "$PWD"' bash "$schav_root"
    "${schav_docker[@]}" quay.io/biocontainers/samtools:1.22.1--h96c455f_0@sha256:23dc2c29f457a448a0d341fb97b2632a2c8004925214cb6420562a5b12adf8a2 -euo pipefail -c '
        samtools --version > samtools-version.txt
        samtools faidx reference.fasta
        samtools sort -@ 0 -o full.bam reads.sam
        samtools index full.bam
        samtools quickcheck -v full.bam
        samtools view full.bam > full.export.sam
        samtools mpileup -aa -A -B -d 0 -q 1 -Q 1 --ff 1796 --reverse-del -f reference.fasta full.bam 2> pileup.stderr.log | gzip -1n > full.pileup.gz
      '
    "${schav_docker[@]}" quay.io/biocontainers/mosdepth:0.3.14--h87be163_2@sha256:63f50e21185f5ce50fb0b6c6d3b3d4b7e50ab19356096f1045ca2538b739793c -euo pipefail -c '
        mosdepth --version > mosdepth-version.txt
        mosdepth --flag 1796 --threads 1 coverage full.bam 2> mosdepth.stderr.log
      '
    "${schav_docker[@]}" schav/utils@sha256:1a382fede064855a39ead32a269e0406490632c590fa7128b3383e8e0091b4fc -euo pipefail -c \
        'python3 "$1/tests/integration/accept_read_native.py" "$PWD"' bash "$schav_root"
    "${schav_docker[@]}" quay.io/biocontainers/htslib@sha256:ff9d466929dc2d587128afc213fc4516d936ccc5e7fa39f39d3769f76b471293 -euo pipefail -c '
        bgzip --version > bgzip-version.txt
        tabix --version > tabix-version.txt
        gzip -dc counts.tsv.gz | bgzip -c > composition.counts.tsv.gz
        tabix -s 1 -b 2 -e 2 composition.counts.tsv.gz
        tabix composition.counts.tsv.gz z_exact:10-10 > counts-query.tsv
        test "$(cut -f1,2 counts-query.tsv)" = "$(printf "z_exact\t10")"
      '
    "${schav_docker[@]}" quay.io/biocontainers/ucsc-bedgraphtobigwig:482--hdc0a859_0@sha256:40ace9b457123ecd48fc58497b3bf1a1e7c39938f36752bcc8d4bf7a488ec31a -euo pipefail -c '
        cut -f1,2 reference.fasta.fai > chrom.sizes
        for graph in coverage.normalized composition.depth composition.A composition.C composition.G composition.T composition.ref composition.nonref; do
            LC_ALL=C sort -k1,1 -k2,2n "$graph.bedgraph" > "$graph.sorted.bedgraph"
            bedGraphToBigWig "$graph.sorted.bedgraph" chrom.sizes "$graph.bw" 2> "$graph.stderr.log"
            test -s "$graph.bw"
        done
        printf "BGZF/tabix and eight BigWig conversions passed; no BigWig reader used\n"
      '
} 2>&1 | tee "$SCHAV_RUN_DIR/fast-checks.log"
