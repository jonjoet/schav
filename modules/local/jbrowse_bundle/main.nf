process JBROWSE_BUNDLE {
    tag "${meta.group}"
    label 'process_low'
    input:
    tuple val(meta), path(manifest, stageAs: 'bundle_input.json'), path(products, stageAs: 'input/????/*')
    path versions, stageAs: 'software_versions.yml'
    output:
    tuple val(meta), path("${meta.group}.jbrowse"), emit: bundle
    script:
    """
    node "${projectDir}/bin/build_jbrowse_bundle.mjs" --manifest bundle_input.json \\
        --versions software_versions.yml --out '${meta.group}.jbrowse'
    """
}
