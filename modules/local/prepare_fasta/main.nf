process PREPARE_FASTA {
    tag "${meta.preparation_key}"
    label 'process_single'
    label 'utils'

    input:
    tuple val(meta), path(source, stageAs: 'input/sequence')

    output:
    tuple val(meta), path('sequence.fasta'), emit: prepared

    script:
    def flags = meta.compressed ? '--compressed' : ''
    """
    python3 "${projectDir}/bin/prepare_fasta.py" --source input/sequence --out sequence.fasta ${flags}
    """
}

process INDEX_FASTA {
    tag "${meta.preparation_key}"
    label 'process_single'
    input:
    tuple val(meta), path(fasta, stageAs: 'sequence.fasta')
    output:
    tuple val(meta), path('sequence.fasta'), path('sequence.fasta.fai'), emit: prepared
    script:
    """
    samtools faidx sequence.fasta
    """
}
