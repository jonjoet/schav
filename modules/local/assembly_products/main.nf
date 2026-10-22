process ASSEMBLY_PRODUCTS {
    tag "${meta.group}/${meta.sample}"
    label 'process_single'
    label 'utils'

    input:
    tuple val(meta), path(raw, stageAs: 'raw'), path(reference, stageAs: 'reference/sequence.fasta'), path(reference_fai, stageAs: 'reference/sequence.fasta.fai'),
        val(reference_contigs), path(query, stageAs: 'query/sequence.fasta'), path(query_fai, stageAs: 'query/sequence.fasta.fai'), val(query_contigs)
    val options

    output:
    tuple val(meta), path('products'), emit: products

    script:
    def job = groovy.json.JsonOutput.toJson([meta: meta, options: options, reference_contigs: reference_contigs, query_contigs: query_contigs]).bytes.encodeBase64().toString()
    """
    printf '%s' '${job}' | base64 -d > job.json
    python3 "${projectDir}/bin/assembly_products.py" --job job.json
    """
}
