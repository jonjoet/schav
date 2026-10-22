process RENAME_ASSEMBLY_QUERY {
    tag "${meta.group}/${meta.sample}"
    label 'process_single'
    label 'utils'
    input:
    tuple val(meta), path(reference, stageAs: 'reference/sequence.fasta'), path(reference_fai, stageAs: 'reference/sequence.fasta.fai'),
        val(reference_contigs), path(query, stageAs: 'input/sequence.fasta'), path(query_fai, stageAs: 'input/sequence.fasta.fai'), val(query_contigs)
    output:
    tuple val(meta), path(reference), path(reference_fai), path('mapping.fasta'), path('assembly.manifest.tsv'), emit: mapping
    script:
    def encoded = groovy.json.JsonOutput.toJson(meta).bytes.encodeBase64().toString()
    """
    printf '%s' '${encoded}' | base64 -d > meta.json
    python3 "${projectDir}/bin/rename_assembly_query.py" --meta meta.json
    """
}
