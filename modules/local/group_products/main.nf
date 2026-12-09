process GROUP_PRODUCTS {
    tag "${meta.group}"
    label 'process_single'
    label 'utils'
    input:
    tuple val(meta), val(job_json), path(assets, stageAs: 'assets/????/*'), path(comparisons, stageAs: 'comparison_inputs/????/*'),
        path(summaries, stageAs: 'summary_inputs/????/*'), path(donors, stageAs: 'donor_inputs/????/*'),
        path(reads, stageAs: 'read_inputs/????/*')
    output:
    tuple val(meta), path('bundle_input.json'), path('products'), path('bundle_assets'), emit: bundle
    script:
    def encoded = job_json.bytes.encodeBase64().toString()
    """
    printf '%s' '${encoded}' | base64 -d > job.json
    python3 "${projectDir}/bin/group_products.py" --job job.json
    """
}
