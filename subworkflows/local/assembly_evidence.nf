include { NUCDIFF } from '../../modules/local/nucdiff/main'
include { ASSEMBLY_PRODUCTS } from '../../modules/local/assembly_products/main'
include { INDEX_ASSEMBLY_PRODUCTS } from '../../modules/local/index_assembly_products/main'

workflow ASSEMBLY_EVIDENCE {
    take:
    pairs
    options
    main:
    NUCDIFF(pairs, options)
    ASSEMBLY_PRODUCTS(NUCDIFF.out.evidence, options)
    INDEX_ASSEMBLY_PRODUCTS(ASSEMBLY_PRODUCTS.out.products)
    emit:
    products = INDEX_ASSEMBLY_PRODUCTS.out.products
}
