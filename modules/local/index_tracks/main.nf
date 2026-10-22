process INDEX_TRACKS {
    tag "${meta.preparation_key}"
    label 'process_single'

    input:
    tuple val(meta), path(source, stageAs: 'input/source.gff3'), path(features, stageAs: 'input/features.gff3')

    output:
    tuple val(meta), path('annotation.source.gff3'), path('annotation.gff3.gz'), path('annotation.gff3.gz.tbi'), emit: annotation

    script:
    """
    cp -L input/source.gff3 annotation.source.gff3
    bgzip -c input/features.gff3 > annotation.gff3.gz
    tabix -f -p gff annotation.gff3.gz
    """
}
