// Shared command construction keeps pinned native checks and workflow execution identical.
def readQuote(value) {
    return "'" + value.toString().replace("'", "'\\''") + "'"
}

def readFailure(meta) {
    def identity = groovy.json.JsonOutput.toJson([meta.group, meta.sample, meta.read_input, meta.target, meta.origin_frame])
    return 'trap ' + readQuote('rc=$?; echo ' + readQuote('Read evidence failed ' + identity + '; see task stderr logs') + ' >&2; exit $rc') + ' ERR'
}

def pileupCommand(fasta, bam) {
    return ['samtools', 'mpileup', '-aa', '-A', '-B', '-d', '0', '-q', '1', '-Q', '1', '--ff', '1796', '--reverse-del', '-f', fasta, bam]
}

def coverageCommand(threads, bam) {
    return ['mosdepth', '--flag', '1796', '--threads', threads.toString(), 'coverage', bam]
}

def mappingCommand(meta, reads, fasta, threads, rg) {
    def preset = meta.technology == 'ont' ? ['-ax', 'map-ont'] : ['-ax', 'sr', '-B4'] + (reads.size() == 1 ? ['--frag=no'] : [])
    return ['minimap2'] + preset + ['-t', threads.toString(), '-R', rg, fasta] + reads.collect { it.toString() }
}

def readProvenance(stage, meta, commands, tools) {
    return groovy.json.JsonOutput.toJson([stage: stage, origin_frame: meta.origin_frame, commands: commands, tools: tools])
}
