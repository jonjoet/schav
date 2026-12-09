process INDEX_ASSEMBLY_PRODUCTS {
    tag "${meta.group}/${meta.sample}"
    label 'process_single'

    input:
    tuple val(meta), path(products, stageAs: 'input')

    output:
    tuple val(meta), path('products'), emit: products

    script:
    """
    mkdir products
    cp -L input/* products/
    for vcf in products/*.vcf; do
        bgzip -c "\$vcf" > "\$vcf.gz"
        tabix -f -p vcf "\$vcf.gz"
        rm "\$vcf"
    done
    for bed in products/*.bed; do
        [ -f "\$bed" ] || continue
        bgzip -c "\$bed" > "\$bed.gz"
        tabix -f -p bed "\$bed.gz"
    done
    """
}
