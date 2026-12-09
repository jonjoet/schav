include { readFailure; readProvenance } from '../../../subworkflows/local/read_commands'

process SELECT_READ_FRAMES {
    tag "${meta.group}:${meta.sample}:${meta.read_input}:${meta.target}"
    label 'process_single'
    label 'utils'
    input:
    tuple val(meta), val(job_json), path(assets, stageAs: 'assets/????/*')
    output:
    tuple val(meta), path('selected'), emit: selected
    script:
    def encoded = job_json.bytes.encodeBase64().toString()
    """
    ${readFailure(meta)}
    printf '%s' '${encoded}' | base64 -d > job.json
    python3 "${projectDir}/bin/select_read_frames.py" --job job.json --out selected
    python3 -c 'import json,platform; print(json.dumps({"stage":"SELECT_READ_FRAMES","commands":[["python3","select_read_frames.py","--job","job.json","--out","selected"]],"tools":[{"name":"python","version":platform.python_version(),"image":"${task.container}"}]}))' > selected/provenance.json
    """
}

process INDEX_READ_COUNTS {
    tag "${meta.group}:${meta.sample}:${meta.read_input}:${meta.target}"
    label 'process_single'
    input:
    tuple val(meta), path(selected, stageAs: 'selected')
    output:
    tuple val(meta), path('indexed'), emit: counts
    script:
    """
    ${readFailure(meta)}
    mkdir indexed
    if [ -f selected/composition.counts.tsv ]; then
        bgzip -c selected/composition.counts.tsv > indexed/composition.counts.tsv.gz 2> bgzip.stderr.log
        tabix -s 1 -b 2 -e 2 indexed/composition.counts.tsv.gz 2> tabix.stderr.log
        bgzip --version > bgzip-version.txt
        tabix --version > tabix-version.txt
        bgzip_version=\$(sed -n '1s/.* //p' bgzip-version.txt)
        tabix_version=\$(sed -n '1s/.* //p' tabix-version.txt)
        printf '{"stage":"INDEX_READ_COUNTS","commands":[["bgzip","-c","selected/composition.counts.tsv"],["tabix","-s","1","-b","2","-e","2","indexed/composition.counts.tsv.gz"]],"tools":[{"name":"bgzip","version":"%s","image":"${task.container}"},{"name":"tabix","version":"%s","image":"${task.container}"}]}\n' "\$bgzip_version" "\$tabix_version" > indexed/provenance.json
    else
        printf '{"stage":"INDEX_READ_COUNTS","commands":[],"tools":[]}\n' > indexed/provenance.json
    fi
    """
}

process READ_BIGWIGS {
    tag "${meta.group}:${meta.sample}:${meta.read_input}:${meta.target}"
    label 'process_single'
    input:
    tuple val(meta), path(selected, stageAs: 'selected')
    output:
    tuple val(meta), path('bigwigs'), emit: bigwigs
    script:
    """
    ${readFailure(meta)}
    mkdir bigwigs
    cut -f1,2 selected/sequence.fasta.fai > chrom.sizes
    printf '{"stage":"READ_BIGWIGS","commands":[["cut","-f1,2","selected/sequence.fasta.fai"]' > bigwigs/provenance.json
    for metric in coverage composition.depth composition.A composition.C composition.G composition.T composition.ref composition.nonref; do
        if [ -s "selected/\$metric.bedgraph" ]; then
            LC_ALL=C sort -k1,1 -k2,2n "selected/\$metric.bedgraph" > "\$metric.sorted.bedgraph"
            bedGraphToBigWig "\$metric.sorted.bedgraph" chrom.sizes "bigwigs/\$metric.bw" 2> "\$metric.stderr.log"
            printf ',["env","LC_ALL=C","sort","-k1,1","-k2,2n","selected/%s.bedgraph"],["bedGraphToBigWig","%s.sorted.bedgraph","chrom.sizes","bigwigs/%s.bw"]' "\$metric" "\$metric" "\$metric" >> bigwigs/provenance.json
        fi
    done
    printf '],"tools":[{"name":"ucsc-bedgraphtobigwig","version":"482","image":"${task.container}"}]}\n' >> bigwigs/provenance.json
    """
}

process READ_PRODUCTS {
    tag "${meta.group}:${meta.sample}:${meta.read_input}:${meta.target}"
    label 'process_single'
    label 'utils'
    input:
    tuple val(meta), val(job_json), path(assets, stageAs: 'assets/????/*'), path(selected, stageAs: 'selected'),
        path(bigwigs, stageAs: 'bigwigs'), path(counts, stageAs: 'indexed')
    output:
    tuple val(meta), path('products'), emit: products
    script:
    def encoded = job_json.bytes.encodeBase64().toString()
    """
    ${readFailure(meta)}
    printf '%s' '${encoded}' | base64 -d > job.json
    python3 "${projectDir}/bin/read_products.py" --job job.json --selected selected --bigwigs bigwigs --counts indexed --out products --image '${task.container}'
    """
}

process SAVE_READ_DIAGNOSTICS {
    tag "${meta.group}:${meta.sample}:${meta.read_input}:${meta.target}:${meta.origin_frame}"
    label 'process_single'
    label 'utils'
    input:
    tuple val(meta), path(artifacts, stageAs: 'artifacts/*')
    output:
    tuple val(meta), path('diagnostics/*'), emit: diagnostics
    script:
    """
    ${readFailure(meta)}
    mkdir diagnostics
    cp -L artifacts/* diagnostics/
    """
}
