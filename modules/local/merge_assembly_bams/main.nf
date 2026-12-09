process MERGE_ASSEMBLY_BAMS {
    tag "${meta.group}"
    label 'process_low'
    input:
    tuple val(meta), path(bams, stageAs: 'bams/????/*'), path(indexes, stageAs: 'indexes/????/*'), path(manifests, stageAs: 'manifests/????/*')
    output:
    tuple val(meta), path('products'), emit: products
    script:
    """
    mkdir products
    samtools merge -@ 0 -f products/assemblies.bam bams/*/*.bam
    samtools index products/assemblies.bam
    samtools quickcheck products/assemblies.bam
    awk 'FNR == 1 && NR != 1 {next} {print}' manifests/*/*.tsv > products/assemblies.manifest.tsv
    """
}
