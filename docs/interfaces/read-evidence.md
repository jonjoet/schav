# M2 read evidence interface

Frozen at phase 1 by GPT-6.1 Sol (`gpt-6.1-sol`), following the approved
[M2 plan](../plans/2026-10-28-milestone-2-plan.md). This is an implementation
checkpoint. Phase 2 implements mapping, native coverage/pileup, streaming count
conversion/frame selection, indexing/BigWigs and full-key external publication.
Phase 3 adds portable read inventory, tracks, native defaults and optional rotated
coordinates. Integrated mapping/rendering remains unverified until phase 4;
read bundles are no longer withheld.

## Selection and identity

`reads_to_reference`, `reads_to_assembly`, `read_coverage`, `read_composition`
default true. `bundle_rotated_reads=false` controls browser asset inclusion
only. There is no `coverage_log_scale` parameter; browser controls provide scale.
Caller switches remain default true with unavailable-M2 selection warnings.
Only selected coverage/composition creates read jobs, one shared mapping per
logical group/sample/read-input/target/frame. Both consumers disabled means no
mapping-only analysis. Read work contributes to bundle eligibility before that
decision, including reference-only and observed-plus-reads groups.

Metadata has `group`, `sample`, `read_input`, `technology`, `target`,
`assembly_key`, `coordinate_assembly`, `order`, `read_order`, `origin_frame`,
`contigs`. `order` is assignment order; `read_order` is reads-table order.
`target` is `reference|observed`, always the group reference or sample's own
assembly. A reference job retains the read sample, not the blank target sample.
Each contig retains `seqid,length,topology` in FASTA/FAI order. Donors never enter
read routing. Repeated sample assignments retain separate group-owned outputs.

Logical job key: JSON `[group,sample,read_input,target]`; frame key appends
`origin_frame`. `readGroupId()` encodes the job key as `read.` plus UTF-8 JSON
base64url without padding, suitable for SAM RG ID. SM is the original sample,
PL is `ONT|ILLUMINA`. Do not concatenate user IDs to construct keys.
Frame preparation key is JSON `[group,assembly_key]`, shared across that target's
read inputs. Original coordinate identity is compact JSON `assembly_key`;
rotated is compact JSON `["rotated",assembly_key]`. Original and rotated frame
metadata never replaces read sample/input/technology with target identity.

## Explicit file channels

`routeInputs(plan, prepared)` retains M1 outputs and adds `reads` and `read_targets`:

```text
read_targets: (target_meta, fasta, fai)              # once per logical target
reads:        (read_meta, reads[], fasta, fai, enabled_consumers)
PREPARE_READ_FRAMES output: (target_frame_meta, fasta, fai, frame_map)
readFrameInputs(reads, frames):
  (read_frame_meta, reads[], fasta, fai, frame_map, enabled_consumers)
aligned:           (read_frame_meta, bam, bai, fasta, fai, frame_map)
frame coverage:    (read_frame_meta, per_base_bed_gz)
frame composition: (read_frame_meta, counts_tsv_gz)
final products:    (meta_without_frame, products_directory)
```

`reads[]` resolves normalized file IDs to actual Nextflow path objects: R1 then
R2 for paired Illumina, one path otherwise. Mapping modules must stage each path
in its own numbered directory so equal basenames cannot collide. The original
and rotated frame file tuples carry their own FAI and the same `frames.tsv`.
Frames must be exactly `original` for linear targets, or `original,rotated` for
circular targets. `READ_EVIDENCE` consumes these contracts.

`groupProductInputs(..., reads=[])` adds a seventh tuple field containing explicit
read product directories staged under `read_inputs/????/*`. Its job JSON has
`reads: [{meta,directory}]`; Python inventory emits the same descriptors with
bundle-relative `data/reads/<sample>/<read_input>/<target>` paths. Inventory
checks every selected read product by the full four-part key; a directory may
contain a valid empty scientific result. The analytical producer must validate
the individual required files and metadata before emitting its directory.
No discovery of published results is permitted. Finished immutable read payloads
can use local hardlinks from resolved regular files with ordinary copy fallback
on any link failure. Published portable copies/modes stay unchanged. No linked
payload mutates and no mount capability is probed.

## Frame files and arithmetic

`frames.tsv` is tab-separated with columns
`contig,length,shift,original_start,original_end`. For a circular contig of length
L, shift is `L//2`, original ownership is `[L//4,(3*L)//4)`, and the rotated frame
owns its complement. All map coordinates are zero-based half-open. Original p
maps to rotated r=`(p-shift)%L`; r maps to p=`(r+shift)%L`. Linear rows have shift
0 and original ownership `[0,L)`, and no rotated FASTA is created.

`rotated.fasta` keeps all contigs together in original order with unchanged IDs
and descriptions. Each circular contig independently becomes `seq[s:]+seq[:s]`.
Lengths 1–3 follow the same arithmetic; at L=1 rotated owns the only position.
Current inputs have one topology per FASTA; mixed topology remains deferred.
Frame preparation currently materializes one sequence contig at a time (the
`shortcut:` comment records its memory limit/upgrade trigger). Genomic-table
selection streams with the three task-local spools in the approved plan.
It selects whole rows/intervals from exactly one owning frame, never sums them.
Zero-filled coverage and final tables retain FAI order; alphabetical sorting
occurs only immediately before BigWig conversion.

## Analytical and product contract

Full BAMs preserve mapper output. ONT uses `minimap2 -ax map-ont`; Illumina uses
`minimap2 -ax sr -B4`, adding `--frag=no` for declared single-end input.
Coverage uses native mosdepth overlap correction, mask 1796, MAPQ0 and no BQ
cutoff. Composition uses samtools 1.22.1
`mpileup -aa -A -B -d 0 -q 1 -Q 1 --ff 1796 --reverse-del -f <frame.fa> <full.bam>`.
The two consumers are independent. First-record-only FASTQ preflight is unchanged;
later malformed input must fail via checked tools/pipefail and retained contextual
stderr. No whole-read-file scans, hashes or new mate reconciliation.

Composition columns, in order:

```text
contig pos ref source_frame pileup_depth acgt_depth
A_fwd A_rev C_fwd C_rev G_fwd G_rev T_fwd T_rev
N_fwd N_rev DEL_fwd DEL_rev SKIP_fwd SKIP_rev
A_fraction C_fraction G_fraction T_fraction ref_fraction nonref_fraction
```

These are tab-separated columns. Final `pos` is one-based original position;
`source_frame` records the row's owning frame. D is the sum of A/C/G/T strands.
Base fractions are count/D; canonical ref/nonref are REF/D and (D-REF)/D.
D=0 makes all fractions empty; ambiguous REF makes only ref/nonref empty.
Defined zero is numeric 0. Preserve integer counts and depth at every position.

Under `final_outputs/<group>/reads/<sample>/<read_input>/<target>/`:

| Files | Condition |
| --- | --- |
| `original.bam`, `original.bam.bai`, `frames.tsv`, `read_evidence.json` | Every selected read consumer. |
| `rotated.bam`, `rotated.bam.bai`, `rotated.fasta`, `rotated.fasta.fai` | Every circular target, independently of bundle option. |
| `coverage.bw` | Coverage enabled. |
| `composition.counts.tsv.gz`, `composition.counts.tsv.gz.tbi`, `composition.depth.bw` | Composition enabled, including empty-depth results. |
| `composition.{A,C,G,T,ref,nonref}.bw` | Each metric with any defined positions; otherwise omit and record reason. |

`read_evidence.json` must record schema version, full logical identity, enabled
consumers, frames/coordinate ownership, consumer policies, product availability
(with a reason for each undefined metric), exact commands and observed tool
versions/images. Raw pileup, frame counts and mosdepth diagnostics publish only
with `save_intermediates`, under
`intermediates/<group>/reads/<sample>/<read_input>/<target>/<frame>/`.
Image sources and runtime-verification status are in
[container locks](../containers/README.md).

Circular ownership guarantees one selected row per coordinate, not one count per
molecule. Native supplementary alignments and full read sequences remain intact;
no trimming, lap normalization, rejection or correction is introduced. Native
overlap expectations were derived from mosdepth v0.3.14 `coverage()` and HTSlib
1.22.1 `overlap_push()`/`tweak_overlap_quality()` before native testing. Both
require proper-pair eligibility: flags 99/147 give overlap depth 1, while otherwise
identical flags 97/145 give depth 2 in both consumers. Q30 A versus Q10 C keeps
A at Q24 in eligible mpileup overlaps. Source URLs and exact fixtures live in
`tests/fixtures/make_read_fixtures.py`. Long-read behavior is evaluated only from
phase 4's single capstone retained frame tables; no standalone mapper run is used.

## Browser inventory and native controls

Read descriptors add `enabled_consumers`, `metrics`, `frames`, `coverage_policy`
and `composition_policy` from read JSON. Selected consumers are checked by full
key and availability. Default bundles copy an explicit allowlist: original
BAM/index, frame/provenance metadata, enabled selected tracks and counts. They
never copy an entire external read directory. `bundle_rotated_reads=true` adds
rotated BAM/index and one rotated FASTA/index per logical target, with coordinate
key `["rotated",assembly_key]` and no original annotation. Manifest files retain
owners, frames and checksums. Selected tables/BigWigs always belong to original.

Native MultiWiggleAdapter/MultiQuantitativeTrack/MultiLinearWiggleDisplay coverage
uses `defaultRendering=multiline`, `scaleType=linear` and distinct sample/input
source labels/colors. Reference overlays contain that group's inputs; observed
overlays contain only the own sample. Coverage/annotations open; read BAMs and
composition stay closed, with ref/nonref first, then A/C/G/T and ACGT depth on
demand. Undefined metrics omit their track. Observed-only defaults follow assignment
order without cross-sample overlay. M1 visible summary/review/donor behavior stays:
runnable donor placements open focused GFF and annotations when neither a runnable
assembly comparison nor an assembly summary exists, including alongside reads.
Donor BAM stays closed.

Pinned Web 4.3.0 source-map entries `SharedWiggleConfigSchema` and
`SharedWiggleMixin.scoreTrackMenuItems()` declare linear/log, the linear default
and native Score → Scale type → Linear scale / Log scale controls. The multi-line
model composes that mixin. Source support is confirmed; the phase 4 recipe still
must click the native controls and inspect rendering.
