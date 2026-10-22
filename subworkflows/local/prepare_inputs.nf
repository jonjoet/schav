include { PREPARE_FASTA; INDEX_FASTA } from '../../modules/local/prepare_fasta/main'
include { PREPARE_GFF } from '../../modules/local/prepare_gff/main'
include { PREPARE_DONOR_REFERENCE } from '../../modules/local/donor_prepare/main'
include { INDEX_DONOR_REFERENCE } from '../../modules/local/donor_index/main'
include { INDEX_TRACKS } from '../../modules/local/index_tracks/main'

def logicalAssemblies(plan) {
    return plan.groups.collectMany { group -> [group.reference, group.donor].findAll { it != null } } +
        plan.samples.collect { it.assembly }.findAll { it != null }
}

def preparationRequests(plan) {
    def assemblies = logicalAssemblies(plan)
    def donorIds = assemblies.findAll { it.owner_kind == 'donor' }.collect { it.fasta_id }.toSet()
    def fastas = assemblies.collect { it.fasta_id }.unique().collect { id ->
        def source = plan.files[id]
        tuple([preparation_key: id, compressed: source.compressed, is_donor: id in donorIds],
            file(source.source, glob: false))
    }
    def annotations = assemblies.collect { it.gff_id }.findAll { it != null }.unique().collect { id ->
        def source = plan.files[id]
        tuple([preparation_key: id, compressed: source.compressed], file(source.source, glob: false))
    }
    return [fastas: fastas, annotations: annotations]
}

def targetMeta(assembly, group, order) {
    return [group: group, sample: assembly.owner_kind == 'observed' ? assembly.sample : '',
        target: assembly.owner_kind == 'observed' ? 'observed' : 'reference',
        assembly_key: assembly.assembly_key,
        coordinate_assembly: groovy.json.JsonOutput.toJson(assembly.assembly_key),
        order: order, origin_frame: 'original', contigs: assembly.contigs]
}

workflow PREPARE_INPUTS {
    take:
    plan

    main:
    requests = plan.map { preparationRequests(it) }
    fastas = requests.flatMap { it.fastas }.branch {
        donor: it[0].is_donor
        ordinary: true
    }
    // Annotations prepare independently by file ID; they are attached to each
    // logical owner after preparation, so a reused FASTA never chooses a GFF.
    PREPARE_DONOR_REFERENCE(fastas.donor)
    INDEX_DONOR_REFERENCE(PREPARE_DONOR_REFERENCE.out.prepared)
    PREPARE_FASTA(fastas.ordinary)
    INDEX_FASTA(PREPARE_FASTA.out.prepared)
    PREPARE_GFF(requests.flatMap { it.annotations })
    INDEX_TRACKS(PREPARE_GFF.out.prepared)
    fasta_files = INDEX_FASTA.out.prepared.mix(INDEX_DONOR_REFERENCE.out.prepared.map { meta, fasta, fai, inventory -> tuple(meta, fasta, fai) })
    prepared = fasta_files.toList().map { [rows: it] }
        .combine(INDEX_TRACKS.out.annotation.toList().map { [rows: it] })
        .combine(plan).flatMap { fastaRows, annotationRows, normalized ->
            def byFasta = fastaRows.rows.collectEntries { meta, fasta, fai -> [(meta.preparation_key): [fasta, fai]] }
            def byAnnotation = annotationRows.rows.collectEntries { meta, source, compressed, index ->
                [(meta.preparation_key): [source, compressed, index]]
            }
            logicalAssemblies(normalized).collect { assembly ->
                def assets = byFasta[assembly.fasta_id]
                tuple(assembly, assets[0], assets[1], assembly.gff_id == null ? [] : byAnnotation[assembly.gff_id])
            }
        }

    emit:
    assemblies = prepared
    donor_provenance = INDEX_DONOR_REFERENCE.out.prepared.map { meta, fasta, fai, inventory -> tuple(meta, inventory) }
}
