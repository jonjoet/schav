include { readQuote; readFailure; coverageCommand; readProvenance } from '../../../subworkflows/local/read_commands'

process READ_COVERAGE {
    tag "${meta.group}:${meta.sample}:${meta.read_input}:${meta.target}:${meta.origin_frame}"
    label 'process_low'
    input:
    tuple val(meta), path(bam, stageAs: 'full.bam'), path(bai, stageAs: 'full.bam.bai'),
        path(fasta, stageAs: 'frame.fasta'), path(fai, stageAs: 'frame.fasta.fai'), path(frame_map, stageAs: 'frames.tsv')
    output:
    tuple val(meta), path('coverage.per-base.bed.gz'), emit: coverage
    tuple val(meta), path('coverage.provenance.json'), emit: provenance
    tuple val(meta), path('coverage.*'), emit: diagnostics
    script:
    def command = coverageCommand(Math.max(0, (task.cpus as int) - 1), 'full.bam')
    def provenance = readProvenance('READ_COVERAGE', meta, [command], [[name: 'mosdepth', version: '__MOSDEPTH__', image: task.container.toString()]])
    """
    ${readFailure(meta)}
    ${command.collect { readQuote(it) }.join(' ')} 2> mosdepth.stderr.log
    cat > coverage.provenance.json <<'PROVENANCE'
    ${provenance}
    PROVENANCE
    tool_version=\$(mosdepth --version | sed 's/mosdepth //')
    sed -i "s/__MOSDEPTH__/\$tool_version/" coverage.provenance.json
    """
}
