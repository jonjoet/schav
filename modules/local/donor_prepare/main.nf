process PREPARE_DONOR_REFERENCE {
    tag "${meta.preparation_key}"
    label 'process_single'

    input:
    tuple val(meta), path(fasta, stageAs: 'input/donors'), path(annotation, stageAs: 'input/annotation')

    output:
    tuple val(meta), path('donors.fasta'), path('donors.inventory.json'), emit: prepared
    tuple val(meta), path('donors.annotation.source.gff3'), path('donors.annotation.features.gff3'), optional: true, emit: annotation

    script:
    def flags = (meta.compressed ? '--compressed ' : '') +
        (meta.gff_compressed ? '--gff-compressed ' : '') +
        (meta.allow_unmatched_gff_seqids ? '--allow-unmatched ' : '')
    def annotationArg = annotation ? '--gff input/annotation' : ''
    """
    python3 "${projectDir}/bin/prepare_donor_reference.py" --fasta input/donors ${annotationArg} ${flags} \\
        --out-fasta donors.fasta --out-inventory donors.inventory.json
    """
}
