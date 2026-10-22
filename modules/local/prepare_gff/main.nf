process PREPARE_GFF {
    tag "${meta.preparation_key}"
    label 'process_single'

    input:
    tuple val(meta), path(source, stageAs: 'input/annotation')

    output:
    tuple val(meta), path('annotation.source.gff3'), path('annotation.features.gff3'), emit: prepared

    script:
    def compressed = meta.compressed ? '--compressed' : ''
    """
    python3 "${projectDir}/bin/prepare_gff.py" --source input/annotation ${compressed} \\
        --out-source annotation.source.gff3 --out-features annotation.features.gff3
    """
}
