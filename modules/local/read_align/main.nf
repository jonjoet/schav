include { readGroupId } from '../../../subworkflows/local/route_inputs'
include { readQuote; readFailure; mappingCommand; readProvenance } from '../../../subworkflows/local/read_commands'

process ALIGN_READS {
    tag "${meta.group}:${meta.sample}:${meta.read_input}:${meta.target}:${meta.origin_frame}"
    label 'process_high'
    input:
    tuple val(meta), path(reads, stageAs: 'reads?/*'), path(fasta, stageAs: 'frame.fasta'),
        path(fai, stageAs: 'frame.fasta.fai'), path(frame_map, stageAs: 'frames.tsv'), val(enabled_consumers)
    output:
    tuple val(meta), path('full.bam'), path('full.bam.bai'), path('frame.fasta'), path('frame.fasta.fai'), path('frames.tsv'), emit: aligned
    tuple val(meta), path('mapping.provenance.json'), emit: provenance
    script:
    def total = task.cpus as int
    def sortThreads = total <= 2 ? 0 : Math.max(1, total.intdiv(3))
    def alignThreads = total <= 2 ? 1 : Math.max(1, total - 1 - sortThreads)
    def rg = '@RG\\tID:' + readGroupId(meta) + '\\tSM:' + meta.sample + '\\tPL:' + (meta.technology == 'ont' ? 'ONT' : 'ILLUMINA')
    def command = mappingCommand(meta, reads instanceof List ? reads : [reads], 'frame.fasta', alignThreads, rg)
    def sort = ['samtools', 'sort', '-@', sortThreads.toString(), '-T', 'sort_tmp', '-o', 'full.bam', '-']
    def provenance = readProvenance('ALIGN_READS', meta, [command, sort, ['samtools', 'index', 'full.bam'], ['samtools', 'quickcheck', '-v', 'full.bam']],
        [[name: 'minimap2', version: '__MINIMAP__', image: task.container.toString()], [name: 'samtools', version: '__SAMTOOLS__', image: task.container.toString()]])
    """
    ${readFailure(meta)}
    ${command.collect { readQuote(it) }.join(' ')} 2> minimap2.stderr.log | ${sort.collect { readQuote(it) }.join(' ')} 2> sort.stderr.log
    samtools index full.bam 2> index.stderr.log
    samtools quickcheck -v full.bam 2> quickcheck.stderr.log
    cat > mapping.provenance.json <<'PROVENANCE'
    ${provenance}
    PROVENANCE
    minimap_version=\$(minimap2 --version)
    samtools_version=\$(samtools --version | sed -n '1s/samtools //p')
    sed -i "s/__MINIMAP__/\$minimap_version/;s/__SAMTOOLS__/\$samtools_version/" mapping.provenance.json
    """
}
