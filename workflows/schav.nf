include { VALIDATE_INPUTS } from '../modules/local/validate_inputs/main'
include { discoverInputs } from '../subworkflows/local/input_bootstrap'
include { publishAndDecide } from '../subworkflows/local/validation_gate'

workflow SCHAV {
    take:
    values
    options
    destination

    main:
    def staged = discoverInputs(values, java.nio.file.Paths.get(workflow.launchDir.toString()))
    VALIDATE_INPUTS(groovy.json.JsonOutput.toJson(staged.manifest),
        groovy.json.JsonOutput.toJson(options), staged.table_files, staged.input_files)
    validated_plan = VALIDATE_INPUTS.out.reports.map { normalized, validation, selection ->
        def decision = publishAndDecide(normalized, validation, selection,
            "${destination}/pipeline_info/inputs.normalized.json",
            "${destination}/pipeline_info/validation.json", "${destination}/summary/selection.tsv")
        decision.report.warnings.each { message -> log.warn message }
        if (decision.report.unavailable_release_rows > 0)
            log.warn "${decision.report.unavailable_release_rows} requested read operations unavailable in milestone 1; see ${destination}/summary/selection.tsv"
        if (!decision.valid)
            throw new IllegalArgumentException("Input validation failed; see ${destination}/pipeline_info/validation.json: " + decision.report.errors.join('; '))
        if (!decision.runnable)
            throw new IllegalArgumentException("no runnable analyses in milestone 1; see ${destination}/summary/selection.tsv")
        // Downstream modules will consume only this gated plan. Rebind file IDs
        // to their source Paths, never to a previous container's staging paths.
        decision.plan
    }

    emit:
    plan = validated_plan
}
