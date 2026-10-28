include { readQuote; readFailure; pileupCommand; readProvenance } from '../../../subworkflows/local/read_commands'

process READ_PILEUP {
    tag "${meta.group}:${meta.sample}:${meta.read_input}:${meta.target}:${meta.origin_frame}"
    label 'process_low'
    input:
    tuple val(meta), path(bam, stageAs: 'full.bam'), path(bai, stageAs: 'full.bam.bai'),
        path(fasta, stageAs: 'frame.fasta'), path(fai, stageAs: 'frame.fasta.fai'), path(frame_map, stageAs: 'frames.tsv')
    output:
    tuple val(meta), path('full.pileup.gz'), path('frame.fasta'), path('frame.fasta.fai'), emit: pileup
    tuple val(meta), path('pileup.provenance.json'), emit: provenance
    script:
    def command = pileupCommand('frame.fasta', 'full.bam')
    def provenance = readProvenance('READ_PILEUP', meta, [command, ['gzip', '-1n']],
        [[name: 'samtools', version: '__SAMTOOLS__', image: task.container.toString()], [name: 'htslib', version: '__HTSLIB__', image: task.container.toString()],
         [name: 'gzip', version: '__GZIP__', image: task.container.toString()]])
    """
    ${readFailure(meta)}
    ${command.collect { readQuote(it) }.join(' ')} 2> pileup.stderr.log | gzip -1n > full.pileup.gz
    cat > pileup.provenance.json <<'PROVENANCE'
    ${provenance}
    PROVENANCE
    samtools --version > tool-version.txt
    samtools_version=\$(sed -n '1s/samtools //p' tool-version.txt)
    htslib_version=\$(sed -n '2s/Using htslib //p' tool-version.txt)
    gzip_version=\$(gzip --help 2>&1 | sed -n '1p' | cut -d ' ' -f1,2)
    sed -i "s/__SAMTOOLS__/\$samtools_version/;s/__HTSLIB__/\$htslib_version/;s/__GZIP__/\$gzip_version/" pileup.provenance.json
    """
}

process FRAME_COMPOSITION {
    tag "${meta.group}:${meta.sample}:${meta.read_input}:${meta.target}:${meta.origin_frame}"
    label 'process_single'
    label 'utils'
    input:
    tuple val(meta), path(pileup, stageAs: 'full.pileup.gz'), path(fasta, stageAs: 'frame.fasta'), path(fai, stageAs: 'frame.fasta.fai')
    output:
    tuple val(meta), path('counts.tsv.gz'), emit: counts
    tuple val(meta), path('composition.provenance.json'), emit: provenance
    script:
    """
    ${readFailure(meta)}
    python3 "${projectDir}/bin/read_composition.py" --pileup full.pileup.gz --fasta frame.fasta --fai frame.fasta.fai --frame ${meta.origin_frame} --out counts.tsv.gz
    python3 -c 'import json,platform; print(json.dumps({"stage":"FRAME_COMPOSITION","commands":[["python3","read_composition.py","--pileup","full.pileup.gz","--fasta","frame.fasta","--fai","frame.fasta.fai","--frame","${meta.origin_frame}","--out","counts.tsv.gz"]],"tools":[{"name":"python","version":platform.python_version(),"image":"${task.container}"}]}))' > composition.provenance.json
    """
}
