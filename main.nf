#!/usr/bin/env nextflow
include { validateResources; normalizeOptions; failureMessage } from './subworkflows/local/parameter_contract'
include { requireFreshDestination } from './subworkflows/local/validation_gate'
include { SCHAV } from './workflows/schav'

workflow {
    if (System.getenv('NXF_SYNTAX_PARSER') != null && System.getenv('NXF_SYNTAX_PARSER') != 'v2')
        error 'ERROR: SCHAV supports NXF_SYNTAX_PARSER=v2 only (or genuinely unset on Nextflow 26.04)'
    def utilsImageId = System.getenv('SCHAV_UTILS_IMAGE_ID')
    def hasUtilsImageId = utilsImageId ==~ /sha256:[0-9a-f]{64}/
    if (!workflow.preview && !hasUtilsImageId)
        error 'ERROR: Missing or invalid SCHAV_UTILS_IMAGE_ID. Launch with run.sh /absolute/path/run.yaml'
    def maxima = [:]
    def options = [:]
    try {
        maxima = validateResources(params)
        options = normalizeOptions(params)
        requireFreshDestination(params.outdir)
    } catch (Exception failure) {
        error failureMessage(failure)
    }
    log.info "Effective per-task maxima: ${maxima.cpus} CPUs, ${maxima.memory}, ${maxima.time}"
    log.info "Nextflow ${workflow.nextflow.version}; parser ${System.getenv('NXF_SYNTAX_PARSER') ?: 'v2 (default)'}"
    log.info 'SCHAV milestone 2: assembly, donor and read coverage/composition evidence'
    def info = new File(params.outdir.toString(), 'pipeline_info')
    info.mkdirs()
    new File(info, 'params.json').text = groovy.json.JsonOutput.prettyPrint(groovy.json.JsonOutput.toJson(
        params.keySet().collectEntries { name -> [(name): params[name]] } + options)) + '\n'
    def versions = new File(info, 'software_versions.yml')
    java.nio.file.Files.copy(java.nio.file.Paths.get(projectDir.toString(), 'assets/software_versions.yml'),
        versions.toPath(), java.nio.file.StandardCopyOption.REPLACE_EXISTING)
    versions.append("nextflow_engine: '${workflow.nextflow.version}'\nnextflow_parser: 'v2'\n")
    if (hasUtilsImageId)
        versions.append("utils_image_id: '${utilsImageId}'\n")
    SCHAV(params, options, file(params.outdir, glob: false).toAbsolutePath().toString())

    workflow.onComplete = {
        def reportFile = new File(params.outdir.toString(), 'pipeline_info/validation.json')
        if (reportFile.isFile()) {
            def report = new groovy.json.JsonSlurperClassic().parse(reportFile)
            if (report.unavailable_release_rows > 0)
                log.warn "Completion: ${report.unavailable_release_rows} requested read operations unavailable in milestone 2; see ${params.outdir}/summary/selection.tsv"
            def normalized = new File(params.outdir.toString(), 'pipeline_info/inputs.normalized.json')
            if (normalized.isFile()) {
                def data = new groovy.json.JsonSlurperClassic().parse(normalized)
                if (data.plan != null) {
                    log.info 'Groups with M2 analysis selected: ' + data.plan.produced_groups.join(', ')
                    log.info 'Groups with no M2 analysis: ' + data.plan.groups_without_analysis.join(', ')
                }
            }
        }
    }
}
