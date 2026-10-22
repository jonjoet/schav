process DONOR_SAM_TO_PAF {
    tag "${meta.group}:${meta.target}:${meta.sample}"
    label 'process_single'
    label 'utils'

    input:
    tuple val(meta), path(canonical_sam, stageAs: 'input/canonical.sam'),
        path(donor_fai, stageAs: 'donors/*'), path(target_fai, stageAs: 'target/*'),
        path(annotation_files, stageAs: 'annotation/*'), path(policy, stageAs: 'input/policy.json')

    output:
    tuple val(meta), path('full.paf'), path(donor_fai), path(annotation_files), path(policy), emit: evidence
    tuple val(meta), path('paf_identity.tsv'), emit: identity

    script:
    """
    sam_to_paf.py --sam ${canonical_sam} --donor-fai ${donor_fai} \\
        --target-fai ${target_fai} --out-paf full.paf --out-identity paf_identity.tsv
    """
}
