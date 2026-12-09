process FILTER_FOCUSED_DONOR_BAM {
    tag "${meta.group}:${meta.target}:${meta.sample}"
    label 'process_single'
    container 'quay.io/biocontainers/mulled-v2-66534bcbb7031a148b13e2ad42583020b9cd25c4@sha256:1eee808af2175f335e64d34fcb9e3875a3222d59c404ca9bce5d26c6384bd89c'

    input:
    tuple val(meta), path(bam, stageAs: 'input/full.bam'), path(bai, stageAs: 'input/full.bam.bai'),
        path(focus_keys, stageAs: 'input/focus_keys.tsv')

    output:
    tuple val(meta), path('focused.bam'), path('focused.bam.bai'), emit: alignments

    script:
    def index_cpus = Math.max(0, (task.cpus as int) - 1)
    """
    set -euo pipefail
    samtools view --no-PG -h ${bam} \\
        | filter_donor_sam.awk ${focus_keys} - \\
        | samtools view --no-PG -b -o focused.bam -
    samtools index -@ ${index_cpus} focused.bam focused.bam.bai
    samtools quickcheck focused.bam
    """
}
