# SCHAV — assembly, donor and read evidence

Milestone 1 compares each observed assembly independently with its group reference,
summarizes assembly alignments in a combined BAM, and places optional donor
molecules independently on references and observed assemblies. It publishes
reusable evidence and a portable JBrowse bundle per group.
There are no automated biological validation verdicts.

**Milestone 2 phase 1 checkpoint:** read selection, routing, frame preparation and
the [product interface](docs/interfaces/read-evidence.md) are implemented. Read
mapping, analytical products and browser integration are pending. A run selecting
coverage/composition stops explicitly after writing validation/selection reports;
it cannot publish incomplete M2 evidence. To run accepted M1 work at this checkpoint,
set `read_coverage=false` and `read_composition=false`. The approved [M2
plan](docs/plans/2026-10-28-milestone-2-plan.md), [M1
plan](docs/plans/2026-10-22-milestone-1-plan.md) and [requirements
handback](docs/discussions/2026-10-21-requirements-handback.md) govern scope.

## Install and launch

Use Linux, Docker with permission to run containers, and Nextflow **26.04.6 or
newer** with parser v2 (the default on 26.04). Every task uses Docker with the
caller's UID/GID and bash. No host Python, samtools, minimap2 or JBrowse CLI is
needed. Build the local utility image first; the browser image is verification only:

```bash
docker build -t schav/utils:0.1.0 containers/schav-utils
# Optional; build sequentially.
docker build -t schav/browser-test:4.3.0 containers/schav-browser-test
```

Process references are digest-qualified. Compare local builds with the recorded
image IDs in [container locks](docs/containers/README.md); changed package
repositories can require a deliberate lock update. Public pinned images are
pulled by Docker. All images require bash.

Copy [the example YAML](assets/params.example.yaml) and its three example tables,
replace the illustrative `/data/` paths, then launch from a separate work directory:

```bash
/absolute/path/schav/run.sh /absolute/path/run.yaml \
    --max_cpus 4 --max_memory '4 GB'
```

The launcher preserves the launch directory for Nextflow's `work/`. Table paths
resolve beside the YAML through native `-params-file`; file cells resolve beside
their table. CLI overrides YAML, which overrides config. Direct Nextflow invocation
with relative table paths must include `--input_base /absolute/yaml-directory`.
Absolute table paths need no base. No glob expansion or download occurs.
`outdir` defaults to `results` relative to launch. Populated `final_outputs/` is
refused; choose a fresh destination. Failed-validation reports may be overwritten.

`max_cpus`, `max_memory`, `max_time` are per-task ceilings. Memory/time need units,
e.g. `4 GB`, `30min`. Defaults are launch-host CPU/RAM minus two (minimum one),
and `168h`, without worker/cgroup detection. To cap aggregate local scheduling,
pass `-c /path/limits.config` with `executor { cpus = 4; memory = '4 GB' }`.
The recorded [resource contract](docs/interfaces/cc-resource-v1.md) describes tiers.
Only parser v2 is supported; the launcher sets `NXF_SYNTAX_PARSER=v2`.

## Input schemas and topology

CSV/TSV is selected by extension. Use these exact headers in any order; unknown
or duplicate columns, wrong widths and duplicate keys fail. Tables may be omitted
or header-only. Empty/whitespace cells mean absent; `NA`, `none`, `-` are literal
values. UTF-8 BOM, CRLF and quoted cells work. IDs use `[A-Za-z0-9_-]+` and are
case-sensitive.
Table diagnostics use “record N (blank lines not counted)”: the header is record
1, and blank lines do not advance the record number. These are not physical lines.

| Table | Columns | Keys/relationships |
| --- | --- | --- |
| `groups` | `group, reference_fasta, reference_gff, reference_topology, donor_fasta, donor_gff` | Unique group; reference/donors optional. Reference-plus-donor needs no sample. |
| `assignments` | `sample, group, assembly_fasta, assembly_gff, topology` | Unique `(sample,group)`; group must exist. Assembly optional. Repeated sample declarations must agree, including absence. |
| `reads` | `sample, read_input, technology, file, mate_file` | Unique `(sample,read_input)`; sample must have an assignment. `file` required. `mate_file` optional only for `illumina`; technologies exactly `ont`, `illumina`. |

FASTA/GFF may be plain or gzip. Reference/observed FASTA requires explicit
`linear` or `circular` topology for all its contigs. GFF/topology without FASTA
fails. FASTA IDs remain the first header tokens; require unique nonempty DNA-IUPAC
sequences. Sequence names need not use the sample-ID alphabet. Source reuse is
recognized by normalized path/filesystem identity, without merging logical owners.

GFF3 requires positive ordered bounds. Linear features end within the contig.
Circular features may cross the supplied origin unchanged: `9500–10200` on a
10 kb circle is valid, with start within the molecule and span at most its length.
No rotation, wrapping or splitting occurs. Source GFF retains embedded FASTA;
indexed derivatives use its feature section. Missing annotation contigs are allowed.
Unknown feature seqids normally fail; `allow_unmatched_gff_seqids=true` preserves
them with file/line/feature warnings and skips bounds checks needing their lengths.

Donor FASTA may contain several molecules; donor GFF is optional. Donors are
always placed linearly with original bases, IDs and origins. Headers declaring
`circular=true` or `topology=circular` warn and remain linear; warnings persist
in placement provenance. Source annotations stay in donor coordinates.

All supplied inputs validate even for disabled work. Read checks cover readability,
gzip magic/header and the first FASTQ record only, plus paired technology/path
rules. Later corruption is outside this bounded check.

## Options and selection

| Boolean option | Default | Meaning |
| --- | --- | --- |
| `assembly_comparison` | true | Independent NucDiff comparisons, both frames and synteny. |
| `assembly_summary` | true | Independent minimap2 alignments and one combined BAM/group; independent of comparison. |
| `review_regions` | true | Query review; requires enabled comparison. |
| `donors_to_reference`, `donors_to_assembly` | true | Independent donor targets, neither requiring the other. |
| `jbrowse_bundle` | true | Presentation; disabling retains external evidence. |
| `allow_unmatched_gff_seqids` | false | Preserve unknown annotation seqids with warnings. |
| `sequence_end_filter` | false | Prefer filtered review tracks; retain all complete/filtered products. |
| `save_intermediates` | false | Publish raw/conversion diagnostics and per-sample BAMs. |
| `reads_to_reference`, `reads_to_assembly` | true | Independent reference/own-assembly read targets. |
| `read_coverage`, `read_composition` | true | Independent M2 consumers on both technologies; execution pending at phase 1. |
| `bundle_rotated_reads` | false | Include rotated BAM/FASTA in the future read bundle; never disables two-frame calculation. |
| `read_freebayes`, `read_clonal`, `read_sv` | true | Unavailable in M2; SV applies only to ONT. |

| Numeric option | Default | Allowed values |
| --- | --- | --- |
| `nucmer_minmatch` | 150 | Positive integer. |
| `sequence_end_window` | 5000 | Nonnegative bp, arbitrary-size integer. |
| `region_flank`, `region_coalesce_dist` | 3000 | Nonnegative bp. |
| `region_min_struct_size` | 50 | Nonnegative event size. |
| `region_cap` | 25 | Nonnegative count; zero keeps no review regions. |
| `vcf_sv_threshold` | 50 | Nonnegative literal/symbolic indel threshold. |
| `donor_near_full_fraction` | 0.95 | Fraction in `(0,1]`. |
| `donor_min_alignment_score` | 200 | Positive integer. |

Unknown options and invalid boolean/numeric/resource values fail before tasks.
Booleans accept case-insensitive trimmed true/false. `summary/selection.tsv` has
eight tab-separated columns: `group sample read_input target operation selection
reason detail`. These are selected/skipped decisions in input order, not task
success. Reasons: `disabled`, `missing_input`, `disabled_prerequisite`,
`unsupported_technology`, `unavailable_release`, `no_runnable_analysis`.
Reference donor work occurs once/group; missing reads do not invent input IDs.

Unavailable callers warn at startup/completion, whether default-on or explicit.
Coverage/composition contribute to produced-group and bundle selection, including
read-only reference groups and observed-plus-reads groups. Mapping is selected
only as a dependency of either consumer; unavailable callers alone create no
mapping job. If nothing is selected, reports are retained and the run fails with
“no runnable analyses in milestone 2” before preparation. The phase 1 checkpoint
stops selected read work separately as described above. Invalid input anywhere
fails the whole run before analysis. Inspect `pipeline_info/validation.json`,
`pipeline_info/inputs.normalized.json` and selection first. Validation is the only
initially scheduled process.

## Products and coordinates

Under `final_outputs/<group>/`:

| Location | Products |
| --- | --- |
| `comparisons/<sample>/` | Query/reference `differences.tsv`; each frame's `full`, `structural`, `filtered.full`, `filtered.structural` VCFs (`.vcf.gz`/`.tbi`); query complete/filtered `review_regions.bed`, `review_summary.json`, indexed BED companions; `alignment.delta`, both-frame `blocks.gff3`. |
| `comparisons/` | `assemblies.bam`/`.bam.bai`, `assemblies.manifest.tsv` with sample, RG, original contig and reversible temporary mapping QNAME. |
| `donors/reference/`, `donors/observed/<sample>/` | Full/focused BAM/index, `full.placements.tsv`, `focused.placements.tsv`, `differences.tsv`, full/focused `placements.gff3` plus `.gz`/`.gz.tbi`, `placement_inventory.json`, `alignment_policy.json`. |
| `donors/` | `donors.fasta`/`.fasta.fai` and optional `donors.annotation.source.gff3` with indexed companions. |
| `<group>.jbrowse/` | Config, checksum/ownership manifest, portable Desktop templates/resolvers, named presets, local data and native text indexes. |

Reference/query annotations publish as `comparisons/reference.annotation.source.gff3`
and `comparisons/<sample>/query.annotation.source.gff3` with indexed companions,
only where the corresponding comparison directory exists. Donor-only groups have
no artificial comparisons directory. Reference/query FASTAs are not copied under
comparisons. Bundles carry coordinate FASTA/index/annotations under
`data/assemblies/{reference,observed/<sample>,donors}/`. Without bundling, use the
external evidence with sources recorded in normalized JSON.

`intermediates/` exists only when requested: per-sample BAM/index under
`<group>/assembly_summary/<sample>/`; raw NucDiff under assembly_comparison;
donor canonical SAM/PAF/identity/focus keys under
`<group>/donor_evidence/reference/` or `observed/<sample>/`. Native work is retained.
`pipeline_info/` holds validation, normalized inputs, parameters, versions and
native trace/report/timeline. Selection decisions differ from task execution.

Assembly TSV intervals are **1-based inclusive**, with `group`, `sample`,
`coordinate_assembly`, `frame=query|reference` and opposite-assembly `other_*`.
TSV alleles retain biological reference/observed meaning in both frames. VCF REF
instead matches its owning FASTA; query alleles and insertion/deletion operations
are frame-aware. Structural VCF means everything except exact literal SNP/MNP
substitutions, including small indels. Empty results retain valid headers.

Donor placement/difference TSV and focused `regions` JSON use **0-based half-open**
intervals; GFF and SAM POS use **1-based inclusive** coordinates. Donor TSVs carry
`group,sample,target,coordinate_assembly` and `frame=reference|observed`.
Assembly keys are compact JSON arrays, e.g. `["reference","group"]`,
`["observed","sample"]`; `origin_frame=original` records unchanged origins.
All output TSVs use plain tab-separated cells without CSV quoting; JSON cells
remain raw JSON. Read them with tab splitting or CSV quoting disabled.

Full donor evidence retains partial, secondary and split placements. Focused
BAM/GFF selects end-to-end/near-full chains, including differences and every
supplementary member of selected chains. Focused TSV still inventories partial
and not-found chains with `selected_for_focused_tracks=false`. No match is valid.
Membership uses exact canonical SAM record keys without realignment.

Query review selects sufficiently large events, pads/coalesces and caps by largest
member size with deterministic ties. External BED upper padding remains unbounded;
navigation may clamp it. End filtering precedes padding: for linear inclusive
`[start,end]` on length L, exclude only if `end-1 <= window` or `L-start <= window`.
Circular events remain `END_CONTEXT=internal` with separate `TOPOLOGY=circular`
and survive filtered companions. Complete inventories are never filtered in place.

## View a portable bundle

Move the whole `<group>.jbrowse` folder together. Data are relative regular local
copies; no external data or analytics. The target is **JBrowse Desktop/Web 4.3.0**.
For Desktop run `./resolve-local.sh` (Windows: `resolve-local.cmd`), then open
`<group>.local.jbrowse`. Regenerate after moving. Portable templates contain the
deliberate root placeholder; generated local sessions contain absolute paths.
Named presets include `./resolve-local.sh view.observed.A` and `view.synteny.A`.
For Web serve a pinned local 4.3.0 runtime and bundle with byte-range support,
then load `?config=<served-bundle>/config.json`; presets have `.config.json` too.

Combined reference SNP/assembly-alignment coverage opens when generated; coverage
is not read depth or copy number. Detailed alignments use the same BAM. A single
comparison opens its synteny pair; multiple comparisons prefer the combined
summary, otherwise the first pair. Observed presets restore review/annotation.
Both-frame VCFs start closed. Donor BAM/GFF normally start closed; if donors are
the group's only runnable evidence, focused GFF and annotations open, never BAM.
Reference groups start on reference evidence, otherwise the first observed target
with evidence. Observed-only groups start in assignment order, without overlay;
available observed coordinates without M1 evidence say so. Donor sources stay separate.

Native multisample synteny renders using independent reference deltas; combined
BAM and per-pair synteny remain available. Circular origin-crossing GFF features
retain supplied coordinates and are searchable, but display only the segment up
to the sequence end; the wrapped portion is not shown. No coordinate rewriting
or custom renderer is applied. The verification handoff records exact evidence.

## Versions, limitations and checks

NucDiff 2.0.3/nucmer 3.1; minimap2 2.30-r1287; samtools 1.22.1 (linked HTSlib
1.23.1); indexing HTSlib 1.22.1; Python 3.12.12; JBrowse 4.3.0.
Exact image identities/recipes: [software_versions.yml](assets/software_versions.yml),
[container locks](docs/containers/README.md). [Tests](tests/README.md) give fixture
and verification recipes. Task-7 evidence is retained under
`~/qbk-code/tmp/schav-m1-task7/`, with exact paths in the completion handoff and
matching `RUN.txt` per run; historical Phase A/B evidence applies only to its SHA.

M1 excludes read mapping/calling, supplied per-base tracks, effect annotation,
parent/expected verdicts, cross-target donor effects, reference review summaries,
assembly rotation, joint MSA and sample-to-sample alignment. Supplied origins and
ordinary NucDiff split labels remain visible. Portable copying duplicates bytes;
preparation shares sources, without cross-group computation deduplication.
Real-data/full-size work is a separate user decision.

See the [documentation index](docs/README.md), [read interface](docs/interfaces/read-evidence.md), [frozen donor interface](docs/interfaces/donor-evidence.md)
and [third-party notices](THIRD_PARTY_LICENSES.txt).
