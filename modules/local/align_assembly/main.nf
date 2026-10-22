process ALIGN_ASSEMBLY {
    tag "${meta.group}/${meta.sample}"
    label 'process_medium'
    input:
    tuple val(meta), path(reference, stageAs: 'reference/sequence.fasta'), path(reference_fai, stageAs: 'reference/sequence.fasta.fai'),
        path(query, stageAs: 'query/mapping.fasta'), path(manifest, stageAs: 'input/assembly.manifest.tsv')
    val options
    output:
    tuple val(meta), path('assembly.bam'), path('assembly.bam.bai'), path('assembly.manifest.tsv'), emit: bam
    script:
    def threads = Math.max(1, task.cpus - 1)
    """
    minimap2 -t ${threads} -ax asm5 -R '@RG\\tID:rg_${meta.sample}\\tSM:${meta.sample}' reference/sequence.fasta query/mapping.fasta \\
        | samtools sort -@ 0 -m 256M -o assembly.bam -
    samtools index assembly.bam
    samtools quickcheck assembly.bam
    cp -L input/assembly.manifest.tsv assembly.manifest.tsv
    """
}
