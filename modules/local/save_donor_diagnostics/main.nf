process SAVE_DONOR_DIAGNOSTICS {
    tag "${meta.group}/${meta.target}/${meta.sample}"
    label 'process_single'
    label 'utils'
    input:
    tuple val(meta), path(artifacts, stageAs: 'input/*')
    output:
    path('diagnostics'), emit: saved
    script:
    """
    mkdir diagnostics
    cp -L input/* diagnostics/
    """
}
