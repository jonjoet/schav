// Pure preflight boundary; cap grammar is also checked in config's late closures.
def failureMessage(failure) {
    return failure.cause == null ? failure.message : failureMessage(failure.cause)
}

def renderValue(value) {
    if (value instanceof CharSequence) {
        return value.toString().replace('\\', '\\\\').replace("'", "\\'")
            .replace('\r', '\\r').replace('\n', '\\n').replace('\t', '\\t')
    }
    return groovy.json.JsonOutput.toJson(value)
}

def resourceCpu(value) {
    def message = "ERROR: --max_cpus must be an integer >= 1 (maximum 2147483647); received '" + renderValue(value) + "'."
    def text = value == null ? '' : value.toString().trim()
    if (!(value instanceof Boolean) && text ==~ /^[0-9]+$/) {
        def number = new BigInteger(text)
        if (number >= 1 && number <= 2147483647) return number.intValue()
    }
    throw new IllegalArgumentException(message)
}

def resourceQuantity(name, value) {
    def memory = name == 'max_memory'
    def message = (memory
        ? "ERROR: --max_memory must be a positive memory quantity with units, e.g. '512 MB' or '8 GB'; received '"
        : "ERROR: --max_time must be a positive duration with units, e.g. '30min' or '12h'; received '") + renderValue(value) + "'."
    try {
        if (memory && value instanceof nextflow.util.MemoryUnit) {
            if (value.toBytes() >= 1) return value
        } else if (!memory && value instanceof nextflow.util.Duration) {
            if (value.toMillis() >= 1) return value
        } else if (value instanceof CharSequence) {
            def text = value.toString().trim()
            // Check exact magnitude before native conversion, which can saturate a long.
            def tokens = text =~ /([+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+))\s*([A-Za-z]+)/
            def total = BigDecimal.ZERO
            def end = 0
            def count = 0
            tokens.each { match ->
                def position = text.indexOf(match[0], end)
                if (!text.substring(end, position).trim().isEmpty()) throw new IllegalArgumentException(message)
                def scale = memory
                    ? new nextflow.util.MemoryUnit('1 ' + match[2]).toBytes()
                    : new nextflow.util.Duration('1' + match[2]).toMillis()
                total += new BigDecimal(match[1]) * scale
                end = position + match[0].length()
                count += 1
            }
            if (count == 0 || (memory && count != 1) || !text.substring(end).trim().isEmpty() ||
                total < 1 || total > new BigDecimal('9223372036854775807')) {
                throw new IllegalArgumentException(message)
            }
            def result = memory ? new nextflow.util.MemoryUnit(text) : new nextflow.util.Duration(text)
            def resolved = memory ? result.toBytes() : result.toMillis()
            // The exact total above guards range, not conversion. Native parsing
            // rounds quantities (each duration token separately) and can lose
            // floating-point precision near Long.MAX_VALUE. Preserve that result.
            if (resolved >= 1) return result
        }
    } catch (Exception ignored) {
        throw new IllegalArgumentException(message)
    }
    throw new IllegalArgumentException(message)
}

def validateResources(values) {
    return [cpus: resourceCpu(values.max_cpus),
            memory: resourceQuantity('max_memory', values.max_memory),
            time: resourceQuantity('max_time', values.max_time)]
}

def normalizeBoolean(name, value) {
    if (value instanceof Boolean) return value
    if (value instanceof CharSequence) {
        def text = value.toString().trim().toLowerCase(java.util.Locale.ROOT)
        if (text == 'true') return true
        if (text == 'false') return false
    }
    throw new IllegalArgumentException('ERROR: --' + name + ' must be a boolean (true or false)' +
        "; received '" + renderValue(value) + "'.")
}

def booleanNames() {
    return ['assembly_comparison', 'assembly_summary', 'review_regions',
        'donors_to_reference', 'donors_to_assembly', 'jbrowse_bundle',
        'allow_unmatched_gff_seqids', 'sequence_end_filter', 'save_intermediates', 'bundle_rotated_reads',
        'reads_to_reference', 'reads_to_assembly', 'read_coverage', 'read_composition',
        'read_freebayes', 'read_clonal', 'read_sv']
}

def integerMinima() {
    return [sequence_end_window: 1, nucmer_minmatch: 1, region_flank: 0,
        region_coalesce_dist: 0, region_min_struct_size: 0, region_cap: 0,
        vcf_sv_threshold: 0, donor_min_alignment_score: 1]
}

def normalizeOptions(values) {
    def minima = integerMinima()
    def allowed = booleanNames() + minima.keySet() +
        ['groups', 'assignments', 'reads', 'input_base', 'outdir', 'max_cpus',
         'max_memory', 'max_time', 'donor_near_full_fraction']
    def unknown = values.keySet().findAll { name -> !(name in allowed) }
    if (unknown) throw new IllegalArgumentException('ERROR: unknown SCHAV option(s): ' + unknown.sort().join(', '))
    def options = booleanNames().collectEntries { name -> [(name): normalizeBoolean(name, values[name])] }
    if (!options.sequence_end_filter) {
        minima.remove('sequence_end_window')
        options.sequence_end_window = null
    }
    minima.each { name, minimum ->
        def value = values[name]
        def text = value == null ? '' : value.toString().trim()
        def unbounded = name == 'sequence_end_window'
        if (value instanceof Boolean || !(text ==~ /^[0-9]+$/) ||
            new BigInteger(text) < minimum || (!unbounded && new BigInteger(text) > 2147483647)) {
            throw new IllegalArgumentException("ERROR: --${name} must be an integer >= ${minimum}" +
                (unbounded ? '' : ' (maximum 2147483647)') + "; received '" + renderValue(value) + "'.")
        }
        options[name] = unbounded ? new BigInteger(text) : new BigInteger(text).intValue()
    }
    def fraction = values.donor_near_full_fraction
    try {
        if (fraction == null || fraction instanceof Boolean) throw new IllegalArgumentException()
        def number = new BigDecimal(fraction.toString().trim())
        if (number <= 0 || number > 1) throw new IllegalArgumentException()
        options.donor_near_full_fraction = number
    } catch (Exception ignored) {
        throw new IllegalArgumentException("ERROR: --donor_near_full_fraction must be in (0,1]; received '" + renderValue(fraction) + "'.")
    }
    return options
}
