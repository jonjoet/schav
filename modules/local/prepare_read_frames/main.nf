process PREPARE_READ_FRAME_FILES {
    tag "${meta.group}:${meta.assembly_key}"
    label 'process_single'
    label 'utils'
    input:
    tuple val(meta), path(fasta, stageAs: 'original.fasta'), path(fai, stageAs: 'original.fasta.fai')
    output:
    tuple val(meta), path('original.fasta'), path('original.fasta.fai'), path('frames.tsv'), emit: original
    tuple val(meta), path('rotated.fasta'), path('frames.tsv'), optional: true, emit: rotated
    script:
    def encoded = groovy.json.JsonOutput.toJson(meta).bytes.encodeBase64().toString()
    """
    printf '%s' '${encoded}' | base64 -d > frame_meta.json
    python3 "${projectDir}/bin/read_frames.py" --fasta original.fasta --meta frame_meta.json
    """
}

process INDEX_ROTATED_READ_FASTA {
    tag "${meta.group}:${meta.assembly_key}"
    label 'process_single'
    input:
    tuple val(meta), path(fasta, stageAs: 'rotated.fasta'), path(frame_map, stageAs: 'frames.tsv')
    output:
    tuple val(meta), path('rotated.fasta'), path('rotated.fasta.fai'), path('frames.tsv'), emit: prepared
    script:
    """
    samtools faidx rotated.fasta
    """
}
