include { ALIGN_DONORS } from '../../modules/local/donor_align/main'
include { DONOR_SAM_TO_PAF } from '../../modules/local/donor_sam_to_paf/main'
include { DONOR_PRODUCTS; INDEX_DONOR_PRODUCTS } from '../../modules/local/donor_products/main'
include { FILTER_FOCUSED_DONOR_BAM } from '../../modules/local/donor_focus_bam/main'

def donorTargetKey(meta) {
    return [meta.group, meta.target, meta.sample]
}

workflow DONOR_EVIDENCE {
    take:
    targets
    options

    main:
    ALIGN_DONORS(targets, options.donor_min_alignment_score)
    DONOR_SAM_TO_PAF(ALIGN_DONORS.out.canonical)
    DONOR_PRODUCTS(DONOR_SAM_TO_PAF.out.evidence, options.donor_near_full_fraction)

    full = ALIGN_DONORS.out.alignments.map { meta, bam, bai ->
        tuple(donorTargetKey(meta), bam, bai)
    }
    keys = DONOR_PRODUCTS.out.focus_keys.map { meta, keys ->
        tuple(donorTargetKey(meta), meta, keys)
    }
    focus_input = keys.join(full, failOnDuplicate: true, failOnMismatch: true)
        .map { key, meta, keys, bam, bai -> tuple(meta, bam, bai, keys) }
    FILTER_FOCUSED_DONOR_BAM(focus_input)

    texts = DONOR_PRODUCTS.out.evidence.map { meta, products ->
        tuple(donorTargetKey(meta), meta, products)
    }
    focused = FILTER_FOCUSED_DONOR_BAM.out.alignments.map { meta, bam, bai ->
        tuple(donorTargetKey(meta), bam, bai)
    }
    complete = texts.join(full, failOnDuplicate: true, failOnMismatch: true)
        .join(focused, failOnDuplicate: true, failOnMismatch: true)
        .map { key, meta, texts, bam, bai, focus_bam, focus_bai ->
            tuple(meta, texts, bam, bai, focus_bam, focus_bai)
        }
    INDEX_DONOR_PRODUCTS(complete)

    emit:
    products = INDEX_DONOR_PRODUCTS.out.products
    canonical = ALIGN_DONORS.out.canonical.map { meta, sam, donor_fai, target_fai, annotation, policy -> tuple(meta, sam) }
    paf = DONOR_SAM_TO_PAF.out.evidence.map { meta, paf, donor_fai, annotation, policy -> tuple(meta, paf) }
    identities = DONOR_SAM_TO_PAF.out.identity
    focus_keys = DONOR_PRODUCTS.out.focus_keys
}
