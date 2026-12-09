# Frozen milestone 1 donor interface

Phase A implements source validation/preparation. The task-4 worker consumes the
following contract and owns only the files named in plan §10. Config/router and
shared preparation changes return to the primary implementer.

## Metadata and channels

`targetMeta()` in `subworkflows/local/prepare_inputs.nf` returns a new map:

```text
{group, sample, target: reference|observed, assembly_key,
 coordinate_assembly, order, origin_frame: original,
 contigs: [{seqid, length, topology: linear|circular}]}
```

`sample` is empty for a reference. `assembly_key` is `["reference",group]` or
`["observed",sample]`; `coordinate_assembly` is its compact JSON array string.
The router attaches `donor_warnings` (the normalized group's donor `warnings`
list) to `target_meta` so `alignment_policy.json` retains header warnings with
original source/donor IDs. Metadata is immutable by convention: clone to attach
values. The join key is `[group,target,sample]`, never an underscore concatenation.
The donor source key is `["donor",group]`. Preparation uses file IDs independently
of ownership, indexes each normalized FASTA once and reattaches logical owners.

```text
prepared: tuple(assembly_meta, fasta, fai, annotation_files)
donor input: tuple(target_meta, target_fasta, target_fai, donor_fasta,
                   donor_fai, donor_annotation_files)
donor output: tuple(target_meta, product_directory)
```

`annotation_files` is exactly `[]` when absent; otherwise it is
`[annotation.source.gff3, annotation.gff3.gz, annotation.gff3.gz.tbi]`, as actual
Nextflow paths. Use element 0 to parse supplied features; stop at `##FASTA`.
Unmatched seqids are retained in that source/index but cannot cover a missing
donor. No placeholder annotation. Shared donor preparation/indexing belongs to
the primary. The source-only donor preparation inventory has no annotation
counts in the routed path; each logical owner's annotations prepare independently.
Donor bases, IDs and origins remain unchanged; all donors place linearly.

Suggested workflow name: `DONOR_EVIDENCE`, taking `targets` and normalized
`options`, emitting `products`. Relevant typed options:
`donor_min_alignment_score` positive integer (default 200),
`donor_near_full_fraction` in `(0,1]` (default 0.95), and
`save_intermediates` Boolean (default false). Numeric/Boolean policy is solely
the early Groovy layer. Paths must be staged channel dependencies.

## Canonical alignment and exact selection

Use minimap2 `-a -x asm5 -N 100 -p 0.0 -s <score> --secondary=yes
--secondary-seq -Y --eqx --cs=long`, with configured threads. Add MD with
`samtools calmd`, preserving cs, to one canonical SAM. Derive both full sorted BAM
and PAF from that stream. Do not realign for PAF/focused evidence.

Port `sam_to_paf.py` unchanged in scientific semantics from gcev `ff07be6`:
12 mandatory PAF columns, `cg:Z`, `sf:i` (original SAM flags), `ac:Z` (alignment
class), `is:i` (secondary), `su:i` (supplementary), copied MD/cs/scoring/SA/tp
tags, authoritative donor/target FAI lengths and exact SAM `@SQ`/target FAI order
checks. Preserve its deterministic identity TSV (`query_name,sam_flag,target_name,
target_start,target_end,donor_start,donor_end,cigar,cs,md,paf_sha256`).

Focus-key TSV header is exactly (tab-separated):

```text
donor_id sam_flag contig sam_pos cigar placement_id chain_id
```

The exact record key is `(donor_id,sam_flag,contig,sam_pos,cigar)`, where SAM POS
is one-based. Keep the gcev AWK error handling for duplicate, missing and multiply
matched keys. Select every member of selected `end_to_end`/`near_full` chains,
including supplementary split members and differences, excluding partial chains.
No overlap approximation. SAM→PAF/TSV/JSON uses utils; BAM filtering uses samtools.

## Products and coordinates

Return one directory containing `full.bam`, `full.bam.bai`, `focused.bam`,
`focused.bam.bai`, `full.placements.tsv`, `focused.placements.tsv`,
`differences.tsv`, `full.placements.gff3`, `focused.placements.gff3`,
both GFF `.gz`/`.gz.tbi` companions, `placement_inventory.json`,
`alignment_policy.json`. The primary publishes to
`final_outputs/<group>/donors/reference/` or `donors/observed/<sample>/` and
handles shared config/router wiring. The worker may define a pinned-HTSlib
indexing process inside its assigned modules for the mandatory placement GFF
indexes; propose its config wiring instead of editing shared config.

Every TSV below prefixes the retained gcev fields with
`group,sample,target,coordinate_assembly`. `frame` values become
`reference`/`observed`. The following lists are exact ordered columns, written
comma-separated here for readability; actual outputs use tabs.

`full.placements.tsv`:

```text
group,sample,target,coordinate_assembly,placement_id,chain_id,donor_id,frame,contig,start,end,strand,donor_start,donor_end,is_secondary,is_supplementary,alignment_class,sam_flag,edit_distance,alignment_score,max_segment_score,primary_chain_score,secondary_chain_score,chaining_anchor_count,ambiguous_bases,minimap_divergence,repetitive_seed_length,placement_rank,chain_rank,donor_length,segment_donor_span,donor_span,aligned_fraction,donor_head_clipping,donor_tail_clipping,terminal_clipping,aligned_bases,alignment_block_length,matching_bases,identity,mismatch_count,insertion_bases,deletion_bases,difference_count,difference_details,features_fully_covered,features_partially_covered,features_missed,span_status,sequence_status,placement_status,mapq,cigar,cs
```

`focused.placements.tsv` (chain inventory, also including not-found/partial rows
with `selected_for_focused_tracks=false`):

```text
group,sample,target,coordinate_assembly,donor_id,frame,chain_id,selected_for_focused_tracks,focus_reason,placement_status,span_status,sequence_status,segment_count,near_full_chain_count,partial_chain_count,placement_ids,alignment_classes,regions,donor_length,donor_span,aligned_fraction,matching_bases,alignment_block_length,identity,difference_count,features_fully_covered,features_partially_covered,features_missed
```

`differences.tsv`:

```text
group,sample,target,coordinate_assembly,placement_id,chain_id,donor_id,frame,kind,donor_start,donor_end,target_contig,target_start,target_end,donor_allele,target_allele
```

All donor/target intervals in these TSVs and focused `regions` JSON are zero-based
half-open. GFF intervals are one-based inclusive. SAM POS is one-based. Assembly
difference TSVs use a separate one-based-inclusive convention. Preserve exact
gcev chain grouping/ranking, evidence columns and allele meaning. Empty/no-match
evidence is valid and must retain headers/indexes. No cross-target placement-effect
classification or comparison is authorized.
