process PREPARE_DONOR_REFERENCE {
    tag "${meta.preparation_key}"
    label 'process_single'

    input:
    tuple val(meta), path(fasta, stageAs: 'input/donors')

    output:
    tuple val(meta), path('donors.fasta'), path('donors.inventory.json'), emit: prepared

    script:
    def flags = meta.compressed ? '--compressed' : ''
    """
    python3 "${projectDir}/bin/prepare_donor_reference.py" --fasta input/donors ${flags} \\
        --out-fasta donors.fasta --out-inventory donors.inventory.json
    """
}
