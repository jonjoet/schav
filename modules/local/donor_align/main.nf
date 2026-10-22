/*
 * MIT License
 *
 * Copyright (c) 2026 Jonathan Turner
 *
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to deal
 * in the Software without restriction, including without limitation the rights
 * to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 * copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 *
 * The above copyright notice and this permission notice shall be included in all
 * copies or substantial portions of the Software.
 *
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 * OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
 * SOFTWARE.
 */
process ALIGN_DONORS {
    tag "${meta.group}:${meta.target}:${meta.sample}"
    label 'process_high'

    container 'quay.io/biocontainers/mulled-v2-66534bcbb7031a148b13e2ad42583020b9cd25c4@sha256:1eee808af2175f335e64d34fcb9e3875a3222d59c404ca9bce5d26c6384bd89c'

    input:
    tuple val(meta), path(target_fasta, stageAs: 'target/*'),
        path(target_fai, stageAs: 'target/*'),
        path(donor_fasta, stageAs: 'donors/*'),
        path(donor_fai, stageAs: 'donors/*'),
        path(annotation_files, stageAs: 'annotation/*')
    val min_score

    output:
    tuple val(meta), path("full.canonical.sam"), path(donor_fai),
        path(target_fai), path(annotation_files), path("full.alignment_policy.json"), emit: canonical
    tuple val(meta), path("full.bam"), path("full.bam.bai"), emit: alignments

    script:
    def alignCpus = Math.max(1, (task.cpus as int) - 1)
    def sortCpus = Math.max(0, (task.cpus as int) - 1)
    def indexCpus = Math.max(0, (task.cpus as int) - 1)
    """
    set -euo pipefail

    # minimap2 2.30 suppresses cs when --MD is requested.  Preserve cs from the
    # one alignment invocation, then add MD without realignment; this post-calmd
    # SAM is the single alignment authority for both BAM and PAF.
    minimap2 -a -x asm5 -N 100 -p 0.0 -s ${min_score} \\
        --secondary=yes --secondary-seq -Y --eqx --cs=long \\
        -t ${alignCpus} ${target_fasta} ${donor_fasta} \\
        | samtools calmd - ${target_fasta} > full.canonical.sam

    samtools sort -@ ${sortCpus} -o full.bam full.canonical.sam
    samtools index -@ ${indexCpus} full.bam full.bam.bai
    samtools quickcheck full.bam

    # Coordinate-frame guard: the BAM/SAM sequence dictionary must be exactly
    # the FAI of the target assembly, including contig order.
    awk -F '\t' 'BEGIN { OFS="\t" } { print \$1, \$2 }' ${target_fai} > expected.sq
    samtools view -H full.bam | awk -F '\t' '
        /^@SQ/ {
            sn=""; ln=""
            for (i=2; i<=NF; i++) {
                if (\$i ~ /^SN:/) sn=substr(\$i,4)
                if (\$i ~ /^LN:/) ln=substr(\$i,4)
            }
            print sn "\t" ln
        }
    ' > observed.sq
    diff -u expected.sq observed.sq

    # Exact mapped-record identity between the canonical SAM and sorted BAM.
    awk -F '\t' '!/^@/ && int(\$2 / 4) % 2 == 0' full.canonical.sam \\
        | LC_ALL=C sort > canonical.mapped.sam
    samtools view -F 4 full.bam | LC_ALL=C sort > bam.mapped.sam
    diff -u canonical.mapped.sam bam.mapped.sam

    # Browser display requires every retained alignment class to carry the full
    # donor sequence.  The donor FAI is the independent length authority.
    awk -F '\t' '
        NR == FNR { length_by_donor[\$1]=\$2; next }
        !/^@/ && int(\$2 / 4) % 2 == 0 {
            if (!(\$1 in length_by_donor)) {
                print "ERROR: mapped record " \$1 " is absent from donor FAI" > "/dev/stderr"
                failed=1
            } else if (\$10 == "*" || length(\$10) != length_by_donor[\$1]) {
                print "ERROR: mapped record " \$1 " does not retain full donor sequence" > "/dev/stderr"
                failed=1
            }
        }
        END { if (failed) exit 2 }
    ' ${donor_fai} full.canonical.sam

    observed_minimap2_version=\$(minimap2 --version 2>&1)
    case "\${observed_minimap2_version}" in
        ''|*[!0-9A-Za-z._+-]*)
            echo "ERROR: unsafe minimap2 version string: \${observed_minimap2_version}" >&2
            exit 2
            ;;
    esac
    cat > full.alignment_policy.json <<-'END_POLICY'
    {
      "minimap2_version": "__MINIMAP2_VERSION__",
      "preset": "asm5",
      "max_secondary": 100,
      "secondary_score_ratio": 0.0,
      "minimum_peak_dp_score": ${min_score},
      "secondary": true,
      "secondary_sequence": true,
      "supplementary_soft_clipping": true,
      "eqx": true,
      "cs": "long",
      "md_added_by": "samtools calmd",
      "downstream_mapq_or_span_filter": false,
      "additional_args": ""
    }
    END_POLICY
    sed -i "s/__MINIMAP2_VERSION__/\${observed_minimap2_version}/" \
        full.alignment_policy.json

    """
}
