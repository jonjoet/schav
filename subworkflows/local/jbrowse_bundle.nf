include { JBROWSE_BUNDLE } from '../../modules/local/jbrowse_bundle/main'

workflow JBROWSE_BUNDLING {
    take:
    groups
    main:
    inputs = groups.filter { meta, manifest, products, assets -> meta.bundle_enabled }
        .map { meta, manifest, products, assets -> tuple(meta, manifest, [products, assets]) }
    JBROWSE_BUNDLE(inputs, file("${projectDir}/assets/software_versions.yml", glob: false))
    emit:
    bundles = JBROWSE_BUNDLE.out.bundle
}
