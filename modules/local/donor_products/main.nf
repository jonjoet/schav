process DONOR_PRODUCTS {
    tag "${meta.group}:${meta.target}:${meta.sample}"
    label 'process_single'
    label 'utils'

    input:
    tuple val(meta), path(paf, stageAs: 'input/full.paf'), path(donor_fai, stageAs: 'donors/*'),
        path(annotation_files, stageAs: 'annotation/*'), path(policy, stageAs: 'input/policy.json')
    val near_full_fraction

    output:
    tuple val(meta), path('products'), emit: evidence
    tuple val(meta), path('focus_keys.tsv'), emit: focus_keys

    script:
    def metadata = groovy.json.JsonOutput.toJson(meta)
    def annotation = annotation_files ? "--donor-gff '${annotation_files[0]}'" : ''
    """
    cat > target.json <<'END_TARGET'
    ${metadata}
    END_TARGET
    summarize_donor_placements.py --paf ${paf} --target-meta target.json \\
        --donor-fai ${donor_fai} ${annotation} --alignment-policy ${policy} \\
        --near-full-fraction ${near_full_fraction} \\
        --out-dir products --out-focus-keys focus_keys.tsv
    """
}

process INDEX_DONOR_PRODUCTS {
    tag "${meta.group}:${meta.target}:${meta.sample}"
    label 'process_single'
    container 'quay.io/biocontainers/htslib@sha256:ff9d466929dc2d587128afc213fc4516d936ccc5e7fa39f39d3769f76b471293'

    input:
    tuple val(meta), path(text_products, stageAs: 'input/products'),
        path(full_bam, stageAs: 'input/full.bam'), path(full_bai, stageAs: 'input/full.bam.bai'),
        path(focused_bam, stageAs: 'input/focused.bam'), path(focused_bai, stageAs: 'input/focused.bam.bai')

    output:
    tuple val(meta), path('products'), emit: products

    script:
    """
    set -euo pipefail
    cp -RL ${text_products} products
    cp -L ${full_bam} products/full.bam
    cp -L ${full_bai} products/full.bam.bai
    cp -L ${focused_bam} products/focused.bam
    cp -L ${focused_bai} products/focused.bam.bai
    for mode in full focused; do
        bgzip -c products/\${mode}.placements.gff3 > products/\${mode}.placements.gff3.gz
        tabix -f -p gff products/\${mode}.placements.gff3.gz
    done
    """
}
