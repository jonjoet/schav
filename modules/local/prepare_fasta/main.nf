process PREPARE_FASTA {
    tag "${meta.preparation_key}"
    label 'process_single'

    input:
    tuple val(meta), path(source, stageAs: 'input/sequence')

    output:
    tuple val(meta), path('sequence.fasta'), path('sequence.fasta.fai'), emit: prepared

    script:
    def copy = meta.compressed ? 'gzip -dc input/sequence' : 'cat input/sequence'
    """
    ${copy} > sequence.fasta
    samtools faidx sequence.fasta
    """
}
