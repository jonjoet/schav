process INDEX_DONOR_REFERENCE {
    tag "${meta.preparation_key}"
    label 'process_single'

    input:
    tuple val(meta), path(fasta, stageAs: 'input/donors.fasta'), path(inventory, stageAs: 'input/donors.inventory.json')

    output:
    tuple val(meta), path('donors.fasta'), path('donors.fasta.fai'), path('donors.inventory.json'), emit: prepared

    script:
    """
    cp -L input/donors.fasta donors.fasta
    cp -L input/donors.inventory.json donors.inventory.json
    samtools faidx donors.fasta
    """
}
