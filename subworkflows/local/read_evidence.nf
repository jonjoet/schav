include { PREPARE_READ_FRAMES } from './prepare_read_frames'
include { readFrameInputs; readJobKey; readFrameKey } from './route_inputs'
include { ALIGN_READS } from '../../modules/local/read_align/main'
include { READ_COVERAGE } from '../../modules/local/read_coverage/main'
include { READ_PILEUP; FRAME_COMPOSITION } from '../../modules/local/read_composition/main'
include { SELECT_READ_FRAMES; INDEX_READ_COUNTS; READ_BIGWIGS; READ_PRODUCTS; SAVE_READ_DIAGNOSTICS } from '../../modules/local/read_products/main'

def readProductInputs(aligned, coverage, composition, provenance, options) {
    def cov = coverage.collectEntries { [(readFrameKey(it[0])): it[1]] }
    def counts = composition.collectEntries { [(readFrameKey(it[0])): it[1]] }
    return aligned.groupBy { readJobKey(it[0]) }.values().collect { rows ->
        rows.sort { it[0].origin_frame }
        def meta = rows[0][0].findAll { key, value -> key != 'origin_frame' }
        meta.coordinate_assembly = groovy.json.JsonOutput.toJson(meta.assembly_key)
        def assets = []
        def staged = { path ->
            def index = assets.findIndexOf { it.toString() == path.toString() }
            if (index < 0) { assets << path; index = assets.size() - 1 }
            String.format('assets/%04d/%s', index + 1, path.fileName.toString())
        }
        def frames = rows.collectEntries { row ->
            def frame = row[0].origin_frame
            def paths = [bam: staged.call(row[1]), bai: staged.call(row[2]), fasta: staged.call(row[3]),
                fai: staged.call(row[4]), frame_map: staged.call(row[5])]
            if (options.read_coverage) paths.coverage = staged.call(cov[readFrameKey(row[0])])
            if (options.read_composition) paths.counts = staged.call(counts[readFrameKey(row[0])])
            [(frame): paths]
        }
        def job = [meta: meta, frames: frames, enabled_consumers: ['read_coverage', 'read_composition'].findAll { options[it] },
            provenance: provenance.findAll { readJobKey(it[0]) == readJobKey(meta) }.collect { staged.call(it[1]) }]
        tuple(meta, groovy.json.JsonOutput.toJson(job), assets)
    }
}

workflow READ_EVIDENCE {
    take:
    requests
    targets
    options
    main:
    PREPARE_READ_FRAMES(targets)
    framed = requests.toList().map { [rows: it] }.combine(PREPARE_READ_FRAMES.out.frames.toList().map { [rows: it] })
        .flatMap { reads, frames -> readFrameInputs(reads.rows, frames.rows) }
    ALIGN_READS(framed)
    READ_COVERAGE(ALIGN_READS.out.aligned.filter { options.read_coverage })
    READ_PILEUP(ALIGN_READS.out.aligned.filter { options.read_composition })
    FRAME_COMPOSITION(READ_PILEUP.out.pileup)
    provenance = ALIGN_READS.out.provenance.mix(READ_COVERAGE.out.provenance, READ_PILEUP.out.provenance, FRAME_COMPOSITION.out.provenance)
    jobs = ALIGN_READS.out.aligned.toList().map { [rows: it] }
        .combine(READ_COVERAGE.out.coverage.toList().map { [rows: it] })
        .combine(FRAME_COMPOSITION.out.counts.toList().map { [rows: it] })
        .combine(provenance.toList().map { [rows: it] })
        .flatMap { aligned, coverage, counts, records -> readProductInputs(aligned.rows, coverage.rows, counts.rows, records.rows, options) }
    SELECT_READ_FRAMES(jobs)
    INDEX_READ_COUNTS(SELECT_READ_FRAMES.out.selected)
    READ_BIGWIGS(SELECT_READ_FRAMES.out.selected)
    package_input = jobs.map { meta, json, assets -> tuple(readJobKey(meta), meta, json, assets) }
        .join(SELECT_READ_FRAMES.out.selected.map { meta, selected -> tuple(readJobKey(meta), selected) }, failOnDuplicate: true, failOnMismatch: true)
        .join(INDEX_READ_COUNTS.out.counts.map { meta, counts -> tuple(readJobKey(meta), counts) }, failOnDuplicate: true, failOnMismatch: true)
        .join(READ_BIGWIGS.out.bigwigs.map { meta, bigwigs -> tuple(readJobKey(meta), bigwigs) }, failOnDuplicate: true, failOnMismatch: true)
        .map { key, meta, json, assets, selected, counts, bigwigs -> tuple(meta, json, assets, selected, bigwigs, counts) }
    READ_PRODUCTS(package_input)
    diagnostics = READ_COVERAGE.out.diagnostics.map { meta, files -> tuple(meta, files instanceof List ? files : [files]) }
        .mix(READ_PILEUP.out.pileup.map { meta, pileup, fasta, fai -> tuple(meta, [pileup]) },
             FRAME_COMPOSITION.out.counts.map { meta, counts -> tuple(meta, [counts]) })
        .filter { options.save_intermediates }
        .map { meta, files -> tuple(readFrameKey(meta), meta, files) }.groupTuple()
        .map { key, metas, files -> tuple(metas[0], files.flatten()) }
    SAVE_READ_DIAGNOSTICS(diagnostics)
    emit:
    products = READ_PRODUCTS.out.products
}
