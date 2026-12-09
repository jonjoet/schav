include { RENAME_ASSEMBLY_QUERY } from '../../modules/local/rename_assembly_query/main'
include { ALIGN_ASSEMBLY } from '../../modules/local/align_assembly/main'
include { MERGE_ASSEMBLY_BAMS } from '../../modules/local/merge_assembly_bams/main'

workflow ASSEMBLY_SUMMARY {
    take:
    pairs
    options
    main:
    RENAME_ASSEMBLY_QUERY(pairs)
    ALIGN_ASSEMBLY(RENAME_ASSEMBLY_QUERY.out.mapping, options)
    by_group = ALIGN_ASSEMBLY.out.bam.map { meta, bam, bai, manifest -> tuple(meta.group, [meta, bam, bai, manifest]) }
        .groupTuple().map { group, rows ->
            def ordered = rows.sort { a, b -> a[0].order <=> b[0].order }
            tuple([group: group, origin_frame: 'original'], ordered.collect { it[1] }, ordered.collect { it[2] }, ordered.collect { it[3] })
        }
    MERGE_ASSEMBLY_BAMS(by_group)
    emit:
    products = MERGE_ASSEMBLY_BAMS.out.products
}
