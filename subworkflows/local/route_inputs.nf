include { targetMeta } from './prepare_inputs'

def routeInputs(plan, prepared) {
    def assets = prepared.collectEntries { row -> [(groovy.json.JsonOutput.toJson(row[0].assembly_key)): row] }
    def samples = plan.samples.collectEntries { [(it.sample): it] }
    def selected = { group, sample, operation -> plan.selected_analyses.any {
        it.group == group && it.sample == sample && it.operation == operation
    } }
    def comparisons = []
    def summary = []
    def donors = []
    plan.groups.each { group ->
        def getAssets = { assembly -> assembly == null ? null : assets[groovy.json.JsonOutput.toJson(assembly.assembly_key)] }
        def reference = getAssets.call(group.reference)
        def donor = getAssets.call(group.donor)
        def members = plan.assignments.findAll { it.group == group.group }
        if (selected.call(group.group, '', 'donors_to_reference')) {
            def meta = targetMeta(group.reference, group.group, group.order) + [donor_warnings: group.donor.warnings]
            donors << tuple(meta, reference[1], reference[2], donor[1], donor[2], donor[3])
        }
        members.each { assignment ->
            def sample = samples[assignment.sample]
            def observed = getAssets.call(sample.assembly)
            if (reference != null && observed != null) {
                def meta = [group: group.group, sample: sample.sample, order: assignment.order,
                    reference_key: group.reference.assembly_key, query_key: sample.assembly.assembly_key, origin_frame: 'original']
                def pair = tuple(meta, reference[1], reference[2], reference[0].contigs, observed[1], observed[2], observed[0].contigs)
                if (selected.call(group.group, sample.sample, 'assembly_comparison')) comparisons << pair
                if (selected.call(group.group, '', 'assembly_summary')) summary << pair
            }
            if (selected.call(group.group, sample.sample, 'donors_to_assembly')) {
                def meta = targetMeta(sample.assembly, group.group, assignment.order) + [donor_warnings: group.donor.warnings]
                donors << tuple(meta, observed[1], observed[2], donor[1], donor[2], donor[3])
            }
        }
    }
    return [comparisons: comparisons, summary: summary, donors: donors]
}

def groupProductInputs(plan, prepared, comparisons, summaries, donors) {
    def byKey = prepared.collectEntries { row -> [(groovy.json.JsonOutput.toJson(row[0].assembly_key)): row] }
    return plan.groups.findAll { it.group in plan.produced_groups }.collect { group ->
        def members = plan.assignments.findAll { it.group == group.group }.collect { it.sample }
        def keys = (group.reference == null ? [] : [group.reference.assembly_key]) + members.collect { ['observed', it] } +
            (group.donor == null ? [] : [group.donor.assembly_key])
        def logical = keys.collect { byKey[groovy.json.JsonOutput.toJson(it)] }.findAll { it != null }
        def assets = logical.collectMany { row -> [row[1], row[2]] + row[3] }.unique { it.toString() }
        def staged = { path -> String.format('assets/%04d/%s', assets.findIndexOf { it.toString() == path.toString() } + 1, path.fileName.toString()) }
        def own = { rows -> rows.findAll { it[0].group == group.group }.sort { a, b ->
            def first = (a[0].target == 'reference' ? 0 : 1) <=> (b[0].target == 'reference' ? 0 : 1)
            first ?: ((a[0].order ?: 0) <=> (b[0].order ?: 0))
        } }
        def comp = own.call(comparisons)
        def summary = own.call(summaries)
        def placements = own.call(donors)
        def described = { rows, prefix -> rows.withIndex().collect { row, index ->
            [meta: row[0], directory: String.format('%s/%04d/%s', prefix, index + 1, row[1].fileName.toString())]
        } }
        def meta = [group: group.group, order: group.order, bundle_enabled: plan.options.jbrowse_bundle, origin_frame: 'original']
        def job = [group: group.group, sample_order: members, options: plan.options,
            selected_analyses: plan.selected_analyses.findAll { it.group == group.group },
            assemblies: logical.collect { row -> [meta: row[0], fasta: staged.call(row[1]), fai: staged.call(row[2]), annotation_files: row[3].collect { staged.call(it) }] },
            comparisons: described.call(comp, 'comparison_inputs'), summaries: described.call(summary, 'summary_inputs'), donors: described.call(placements, 'donor_inputs')]
        tuple(meta, groovy.json.JsonOutput.toJson(job), assets, comp.collect { it[1] }, summary.collect { it[1] }, placements.collect { it[1] })
    }
}
