include { PREPARE_READ_FRAME_FILES; INDEX_ROTATED_READ_FASTA } from '../../modules/local/prepare_read_frames/main'

def frameMetadata(meta, frame) {
    return meta + [origin_frame: frame, coordinate_assembly: groovy.json.JsonOutput.toJson(
        frame == 'original' ? meta.assembly_key : ['rotated', meta.assembly_key])]
}

workflow PREPARE_READ_FRAMES {
    take:
    targets
    main:
    PREPARE_READ_FRAME_FILES(targets)
    INDEX_ROTATED_READ_FASTA(PREPARE_READ_FRAME_FILES.out.rotated)
    originals = PREPARE_READ_FRAME_FILES.out.original.map { meta, fasta, fai, frame_map ->
        tuple(frameMetadata(meta, 'original'), fasta, fai, frame_map)
    }
    rotated = INDEX_ROTATED_READ_FASTA.out.prepared.map { meta, fasta, fai, frame_map ->
        tuple(frameMetadata(meta, 'rotated'), fasta, fai, frame_map)
    }
    emit:
    frames = originals.mix(rotated)
}
