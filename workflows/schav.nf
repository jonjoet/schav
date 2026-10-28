include { VALIDATE_INPUTS } from '../modules/local/validate_inputs/main'
include { discoverInputs } from '../subworkflows/local/input_bootstrap'
include { publishAndDecide } from '../subworkflows/local/validation_gate'
include { PREPARE_INPUTS } from '../subworkflows/local/prepare_inputs'
include { routeInputs; groupProductInputs } from '../subworkflows/local/route_inputs'
include { ASSEMBLY_EVIDENCE } from '../subworkflows/local/assembly_evidence'
include { ASSEMBLY_SUMMARY } from '../subworkflows/local/assembly_summary'
include { GROUP_PRODUCTS } from '../modules/local/group_products/main'
include { JBROWSE_BUNDLING } from '../subworkflows/local/jbrowse_bundle'
include { DONOR_EVIDENCE } from '../subworkflows/local/donor_evidence'
include { SAVE_DONOR_DIAGNOSTICS } from '../modules/local/save_donor_diagnostics/main'
include { READ_EVIDENCE } from '../subworkflows/local/read_evidence'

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
            log.warn "${decision.report.unavailable_release_rows} requested read operations unavailable in milestone 2; see ${destination}/summary/selection.tsv"
        if (!decision.valid)
            throw new IllegalArgumentException("Input validation failed; see ${destination}/pipeline_info/validation.json: " + decision.report.errors.join('; '))
        if (!decision.runnable)
            throw new IllegalArgumentException("no runnable analyses in milestone 2; see ${destination}/summary/selection.tsv")
        if (options.jbrowse_bundle && decision.plan.selected_analyses.any { it.operation in ['read_coverage', 'read_composition'] })
            log.warn 'M2 phase 2 checkpoint: external read products enabled; bundles for groups with read products await phase 3 browser integration'
        decision.plan
    }
    PREPARE_INPUTS(validated_plan)
    prepared_rows = PREPARE_INPUTS.out.assemblies.toList().map { [rows: it] }
    routed = prepared_rows.combine(validated_plan).map { prepared, plan -> routeInputs(plan, prepared.rows) }
    ASSEMBLY_EVIDENCE(routed.flatMap { it.comparisons }, options)
    ASSEMBLY_SUMMARY(routed.flatMap { it.summary }, options)
    DONOR_EVIDENCE(routed.flatMap { it.donors }, options)
    READ_EVIDENCE(routed.flatMap { it.reads }, routed.flatMap { it.read_targets }, options)
    diagnostics = DONOR_EVIDENCE.out.canonical.mix(DONOR_EVIDENCE.out.paf,
        DONOR_EVIDENCE.out.identities, DONOR_EVIDENCE.out.focus_keys)
        .filter { meta, artifact -> options.save_intermediates }
        .map { meta, artifact -> tuple([meta.group, meta.target, meta.sample], [meta, artifact]) }
        .groupTuple().map { key, rows -> tuple(rows[0][0], rows.collect { it[1] }.sort { it.fileName.toString() }) }
    SAVE_DONOR_DIAGNOSTICS(diagnostics)
    group_inputs = prepared_rows.combine(ASSEMBLY_EVIDENCE.out.products.toList().map { [rows: it] })
        .combine(ASSEMBLY_SUMMARY.out.products.toList().map { [rows: it] })
        .combine(DONOR_EVIDENCE.out.products.toList().map { [rows: it] })
        .combine(READ_EVIDENCE.out.products.toList().map { [rows: it] }).combine(validated_plan)
        .flatMap { prepared, comparisons, summaries, donors, reads, plan ->
            groupProductInputs(plan, prepared.rows, comparisons.rows, summaries.rows, donors.rows, reads.rows)
        }
    GROUP_PRODUCTS(group_inputs)
    JBROWSE_BUNDLING(GROUP_PRODUCTS.out.bundle)

    emit:
    plan = validated_plan
    donor_targets = routed.flatMap { it.donors }
    groups = GROUP_PRODUCTS.out.bundle
    bundles = JBROWSE_BUNDLING.out.bundles
}
