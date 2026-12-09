include { validateResources; normalizeOptions; normalizeBoolean; resourceCpu; resourceQuantity; failureMessage } from '../../subworkflows/local/parameter_contract'
include { publishAndDecide; requireFreshDestination } from '../../subworkflows/local/validation_gate'
include { discoverInputs } from '../../subworkflows/local/input_bootstrap'
include { logicalAssemblies; preparationRequests; targetMeta; PREPARE_INPUTS } from '../../subworkflows/local/prepare_inputs'
include { routeInputs; groupProductInputs } from '../../subworkflows/local/route_inputs'

def rejects(action, message) {
    def rejected = false
    try {
        action.call()
    } catch (Exception failure) {
        assert failureMessage(failure).contains(message): failureMessage(failure)
        rejected = true
    }
    assert rejected: 'expected rejection: ' + message
}

def statusCase(root, valid, runnable) {
    def input = new File(root, 'input')
    input.mkdirs()
    def data = [schema_version: 1, valid: valid, runnable: runnable,
        plan: valid ? [groups: [], options: [sequence_end_window: new BigInteger('214748364812345678901234567890')]] : null]
    def normalized = new File(input, 'inputs.normalized.json')
    normalized.text = groovy.json.JsonOutput.toJson(data)
    def validation = new File(input, 'validation.json')
    validation.text = groovy.json.JsonOutput.toJson(data + [warnings: [], errors: []])
    def selection = new File(input, 'selection.tsv')
    selection.text = 'group\tsample\tread_input\ttarget\toperation\tselection\treason\tdetail\n'
    def dest = new File(root, 'published')
    def result = publishAndDecide(normalized, validation, selection,
        new File(dest, 'pipeline_info/inputs.normalized.json'), new File(dest, 'pipeline_info/validation.json'), new File(dest, 'summary/selection.tsv'))
    assert result.valid == valid && result.runnable == runnable
    if (valid) assert result.plan.options.sequence_end_window == new BigInteger('214748364812345678901234567890')
    assert new File(dest, 'pipeline_info/inputs.normalized.json').text == normalized.text
    assert new File(dest, 'pipeline_info/validation.json').text == validation.text
    assert new File(dest, 'summary/selection.tsv').text == selection.text
    return [normalized, validation, selection]
}

workflow {
    def values = params.keySet().collectEntries { name -> [(name): params[name]] }
    assert validateResources(values + [max_cpus: 1, max_memory: '512 MB', max_time: '30min']).cpus == 1
    rejects({ resourceCpu(0) }, '--max_cpus must be an integer >= 1')
    rejects({ resourceQuantity('max_memory', 512) }, 'with units')
    rejects({ resourceQuantity('max_time', '1') }, 'with units')
    assert !normalizeBoolean('assembly_summary', ' FaLsE ')
    rejects({ normalizeBoolean('assembly_summary', 'maybe') }, 'must be a boolean')
    assert !normalizeOptions(values + [assembly_summary: ' FaLsE ']).assembly_summary
    rejects({ normalizeOptions(values + [unknown_schav_option: true]) }, 'unknown SCHAV option')
    [0, -0.1, 1.01, 'NaN', null].each { fraction ->
        rejects({ normalizeOptions(values + [donor_near_full_fraction: fraction]) }, 'must be in (0,1]')
    }
    assert normalizeOptions(values + [region_cap: 0]).region_cap == 0
    def hugeWindow = normalizeOptions(values + [sequence_end_window: '214748364812345678901234567890']).sequence_end_window
    assert hugeWindow instanceof BigInteger && hugeWindow.toString() == '214748364812345678901234567890'
    assert new groovy.json.JsonSlurperClassic().parseText(groovy.json.JsonOutput.toJson([window: hugeWindow])).window == hugeWindow
    def root = new File(workflow.launchDir.toString(), 'gate-cases')
    statusCase(new File(root, 'success'), true, true)
    statusCase(new File(root, 'invalid'), false, false)
    def artifacts = statusCase(new File(root, 'no-analysis'), true, false)
    def blocker = new File(root, 'blocker')
    blocker.text = 'file prevents publication'
    rejects({ publishAndDecide(artifacts[0], artifacts[1], artifacts[2],
        new File(blocker, 'normalized.json'), new File(root, 'never-validation.json'), new File(root, 'never-selection.tsv')) }, 'blocker')
    assert !new File(root, 'never-selection.tsv').exists()
    requireFreshDestination(new File(root, 'success/published'))
    def finals = new File(root, 'existing/final_outputs/g')
    finals.mkdirs()
    rejects({ requireFreshDestination(new File(root, 'existing')) }, 'populated final_outputs')

    def discovery = new File(workflow.launchDir.toString(), 'discovery')
    discovery.mkdirs()
    new File(discovery, 'ref, space.fasta').text = '>seq:1\nACGT\n'
    new File(discovery, 'groups.csv').text = '\uFEFFgroup,reference_fasta,reference_gff,reference_topology,donor_fasta,donor_gff\r\ng,"./ref, space.fasta",,linear,missing.fasta,\r\n'
    def staged = discoverInputs([groups: 'groups.csv', input_base: discovery.toString()], java.nio.file.Paths.get(workflow.launchDir.toString()))
    assert staged.table_files.size() == 1
    assert staged.input_files.size() == 1
    assert staged.manifest.files.size() == 2
    assert staged.manifest.files[0].spelling == './ref, space.fasta'
    assert staged.manifest.files[0].staged == 'inputs/0001/ref, space.fasta'
    assert staged.manifest.files[1].error.contains('missing')
    def blankCsv = new File(discovery, 'blank.csv')
    blankCsv.text = 'group,reference_fasta,reference_gff,reference_topology,donor_fasta,donor_gff\ng,"./ref, space.fasta",,linear,,\n\ng2,"./ref, space.fasta",,linear,,\n'
    def rawBlankRows = file(blankCsv.toString(), glob: false).splitCsv(header: false, sep: ',', quote: '"', strip: false)
    def groovyRows = rawBlankRows.withIndex().findAll { row, index -> row[0] in ['g', 'g2'] }.collect { row, index -> index + 1 }
    def blankStaged = discoverInputs([groups: blankCsv.toString()], java.nio.file.Paths.get(discovery.toString()))
    assert blankStaged.manifest.files.collect { it.row } == [2, 3]: 'record numbering excludes blank lines and counts the header as record 1'
    new File(workflow.launchDir.toString(), 'csv-blank-numbering.json').text = groovy.json.JsonOutput.prettyPrint(groovy.json.JsonOutput.toJson([
        groovy_splitCsv_rows: groovyRows, python_csv_raw_rows: [2, 4],
        disagree: groovyRows != [2, 4], normalized_nonempty_records: blankStaged.manifest.files.collect { it.row },
        diagnostic_numbering: 'record N (blank lines not counted); header is record 1'])) + '\n'
    def missing = discoverInputs([groups: 'absent.tsv', input_base: discovery.toString()], java.nio.file.Paths.get(workflow.launchDir.toString()))
    assert missing.table_files == [] && missing.manifest.tables[0].error
    def noBase = discoverInputs([groups: 'groups.csv'], java.nio.file.Paths.get(discovery.toString()))
    assert noBase.table_files == [] && noBase.manifest.tables[0].error.contains('--input_base')
    def absolute = discoverInputs([groups: new File(discovery, 'groups.csv').toString()], java.nio.file.Paths.get(workflow.launchDir.toString()))
    assert absolute.table_files.size() == 1 && absolute.input_files.size() == 1
    def contigs = [[seqid: 'seq:1', length: 4, topology: 'circular']]
    def ref = [assembly_key: ['reference', 'g'], owner_kind: 'reference', sample: '',
        fasta_id: 'f1', gff_id: null, contigs: contigs]
    def observed = ref + [assembly_key: ['observed', 's'], owner_kind: 'observed', sample: 's']
    def plan = [groups: [[group: 'g', reference: ref, donor: null], [group: 'g2', reference: ref + [assembly_key: ['reference', 'g2']], donor: null]],
        samples: [[sample: 's', assembly: observed]],
        files: [f1: [source: new File(discovery, 'ref, space.fasta').toString(), compressed: false]]]
    assert logicalAssemblies(plan).size() == 3
    assert preparationRequests(plan).fastas.size() == 1
    assert preparationRequests(plan).annotations == []
    def target = targetMeta(observed, 'g', 0)
    assert target.target == 'observed' && target.sample == 's' && target.group == 'g'
    assert target.coordinate_assembly == '["observed","s"]'
    assert target.origin_frame == 'original' && target.contigs == contigs
    assert !observed.containsKey('target')
    def donor = ref + [assembly_key: ['donor', 'g'], owner_kind: 'donor', group: 'g', warnings: ['linear donor warning']]
    plan.groups[0].donor = donor
    plan.options = normalizeOptions(values)
    plan.assignments = [[group: 'g', sample: 's', order: 0]]
    plan.produced_groups = ['g']
    plan.selected_analyses = [[group: 'g', sample: 's', operation: 'assembly_comparison'],
        [group: 'g', sample: '', operation: 'assembly_summary'], [group: 'g', sample: '', operation: 'donors_to_reference'],
        [group: 'g', sample: 's', operation: 'donors_to_assembly']]
    def source = java.nio.file.Paths.get(discovery.toString(), 'ref, space.fasta')
    def assets = [[ref + [group: 'g'], source, source, []], [observed, source, source, []], [donor, source, source, []]]
    def routes = routeInputs(plan, assets)
    assert routes.comparisons.size() == 1 && routes.summary.size() == 1 && routes.donors.size() == 2
    assert routes.donors[0][0].sample == '' && routes.donors[0][0].target == 'reference'
    assert routes.donors[1][0].sample == 's' && routes.donors[1][0].target == 'observed'
    assert routes.donors.every { it[5] == [] && it[0].donor_warnings == ['linear donor warning'] }
    def products = groupProductInputs(plan, assets, [], [], [])
    assert products.size() == 1 && products[0][0].group == 'g'
    def job = new groovy.json.JsonSlurper().parseText(products[0][1])
    assert job.sample_order == ['s'] && job.assemblies.size() == 3
    assert job.assemblies.every { it.annotation_files == [] && it.fasta.startsWith('assets/0001/') }
    new File(workflow.launchDir.toString(), 'metadata-ok.txt').text = 'parameter, staging and synchronous gate checks passed; no task scheduled\n'
}
