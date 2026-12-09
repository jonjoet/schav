process NUCDIFF {
    tag "${meta.group}/${meta.sample}"
    label 'process_low'

    input:
    tuple val(meta), path(reference, stageAs: 'reference/sequence.fasta'), path(reference_fai, stageAs: 'reference/sequence.fasta.fai'),
        val(reference_contigs), path(query, stageAs: 'query/sequence.fasta'), path(query_fai, stageAs: 'query/sequence.fasta.fai'), val(query_contigs)
    val options

    output:
    tuple val(meta), path('raw'), path(reference), path(reference_fai), val(reference_contigs),
        path(query), path(query_fai), val(query_contigs), emit: evidence

    script:
    """
    mkdir raw
    nucdiff reference/sequence.fasta query/sequence.fasta raw alignment --proc ${task.cpus} --nucmer_opt '--minmatch ${options.nucmer_minmatch}'
    """
}
