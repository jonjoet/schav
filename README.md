# SCHAV

SCHAV (Sequence comparison, heterogeneity analysis, and validation) is a
Nextflow pipeline that compares assemblies with a group reference, locates
donor sequences and calculates coverage and base composition from Oxford
Nanopore (ONT) or Illumina reads. It publishes alignment files, tables and a
portable JBrowse bundle for each group.

You can inspect reads against the reference or the sample's own assembly.
SCHAV leaves interpretation to the reviewer. Read variant calling is deferred.

## Install and launch

Use Linux, Docker with permission to run containers, and Nextflow **26.04.6 or
newer** with parser v2 (the default on 26.04). Every task uses Docker with the
caller's UID/GID and bash. No host Python, samtools, minimap2 or JBrowse CLI is
needed. From the SCHAV repo root, build the local utility image. The browser
image is used only by the browser and bundle tests.

```bash
docker build -t schav/utils:0.1.0 containers/schav-utils
# Optional; build sequentially.
docker build -t schav/browser-test:4.3.0 containers/schav-browser-test
```

Third-party process images use pinned digests. The launcher resolves
`schav/utils:0.1.0` once and all utils tasks use its full local Docker image ID
with `--pull=never`. Leave `docker.registry` empty or unset so Nextflow can use
the bare ID. Docker pulls public pinned images as needed. All images require bash.

### Try it without your own data

From the repository root, set an absolute output directory **outside the
checkout**. The [unit tests](tests/README.md#unit-tests) need only Git, Docker
and the utility image. The [synthetic demo](tests/README.md#synthetic-demo)
also runs Nextflow and generates its own inputs.

```bash
export SCHAV_RUN_BASE="$HOME/schav-runs"
tests/unit.sh
tests/capstone.sh
```

Each command prints its own run directory. In the demo, open
`results/final_outputs/coexist/coexist.jbrowse/` or inspect
`coexist/comparisons/A/reference.full.vcf.gz` under `results/final_outputs/`.
The [fixture](tests/fixtures/README.md) has a single-base change at reference
position 6001. The [acceptance check](tests/integration/accept_read_capstone.py)
verifies that position and writes `acceptance.json` in the run directory.

### Run with your own data

Copy [the example YAML](assets/params.example.yaml) and its three example tables,
replace the illustrative `/data/` paths with your own files, then launch from
a separate work directory. The example tables contain no sequence data.

```bash
/absolute/path/schav/run.sh /absolute/path/run.yaml \
    --max_cpus 4 --max_memory '4 GB'
```

Use `run.sh` for pipeline runs. The launcher preserves the launch directory for
Nextflow's `work/`. Table paths resolve beside the YAML through native
`-params-file`; file cells resolve beside their table. CLI overrides YAML, which
overrides config. Absolute table paths need no base. No glob expansion or
download occurs.
`outdir` defaults to `results` relative to launch. Populated `final_outputs/` is
refused; choose a fresh destination. Failed-validation reports may be overwritten.

**Before launching or resuming**

- Use a local or shared work filesystem visible to Docker. Packaging follows
  links through a read-only mount of the work directory. Avoid apostrophes in
  that path. Batch, S3 and Fusion are unsupported by this setup
  ([PR #19](https://github.com/jonjoet/schav/pull/19)).
- After a code update, start a fresh run without `-resume`. Changes to scripts
  in `bin/` may leave task hashes unchanged, so Nextflow can reuse stale results
  ([#18](https://github.com/jonjoet/schav/issues/18)). Separately, unchanged
  inputs can trigger redundant work ([#20](https://github.com/jonjoet/schav/issues/20)).
- Check that each group has both its requested analysis files and its
  `<group>.jbrowse/` directory when enabled. The two publishers write to
  overlapping paths. Depending on their order, a fresh run may lose the bundle
  or a resumed run may omit analysis files
  ([#17](https://github.com/jonjoet/schav/issues/17#issuecomment-7595519344)).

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
The example tables illustrate reference/own targets, reference-only reads,
observed-only samples, ONT and Illumina single/paired input. For coverage only,
set `read_composition: false`; for own targets only, set `reads_to_reference: false`.
Set both read consumers false for M1-only work. `bundle_rotated_reads: true` adds
rotated browser coordinates without changing two-frame calculation. All switches
are run-wide YAML keys or `--<name> true|false` CLI overrides.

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
Mapping/compression/indexing failures propagate nonzero status, retain tool stderr
in Nextflow work storage and identify the group/sample/read input/target/frame.

## Options and selection

| Boolean option | Default | Meaning |
| --- | --- | --- |
| `assembly_comparison` | true | Independent NucDiff comparisons, both frames and synteny. |
| `assembly_summary` | true | Independent minimap2 alignments and one combined BAM/group; independent of comparison. |
| `review_regions` | true | Query review; requires enabled comparison. |
| `donors_to_reference`, `donors_to_assembly` | true | Independent donor targets, neither requiring the other. |
| `jbrowse_bundle` | true | Presentation; disabling retains external evidence. |
| `allow_unmatched_gff_seqids` | false | Preserve unknown annotation seqids with warnings. |
| `sequence_end_filter` | false | Generate sequence-end VCF annotations and filtered companions, and open filtered review tracks when available. |
| `save_intermediates` | false | Publish raw/conversion diagnostics and per-sample BAMs. |
| `reads_to_reference`, `reads_to_assembly` | true | Independent reference/own-assembly read targets. |
| `read_coverage`, `read_composition` | true | Independent M2 consumers on both technologies. |
| `bundle_rotated_reads` | false | Include rotated BAM/FASTA in a separate browser coordinate view; never disables two-frame calculation. |
| `read_freebayes`, `read_clonal`, `read_sv` | true | Unavailable in M2; SV applies only to ONT. |

| Numeric option | Default | Allowed values |
| --- | --- | --- |
| `nucmer_minmatch` | 150 | Positive integer. |
| `sequence_end_window` | 5000 | Integer `>= 1` in bp, with no upper bound, when `sequence_end_filter=true`. Ignored when off. |
| `region_flank`, `region_coalesce_dist` | 3000 | Nonnegative bp. |
| `region_min_struct_size` | 50 | Nonnegative event size. |
| `region_cap` | 25 | Nonnegative count; zero keeps no review regions. |
| `vcf_sv_threshold` | 50 | Nonnegative literal/symbolic indel threshold. |
| `donor_near_full_fraction` | 0.95 | Fraction in `(0,1]`. |
| `donor_min_alignment_score` | 200 | Positive integer. |

Unknown options and invalid boolean/numeric/resource values fail before tasks.
With the end filter off, the window is neither validated nor used.
`pipeline_info/params.json`, `pipeline_info/inputs.normalized.json` and the group
inventory (`bundle_input.json`) record `sequence_end_window: null` even when
a value was supplied.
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
“no runnable analyses in milestone 2” before preparation. Invalid input anywhere
fails the whole run before analysis. Inspect `pipeline_info/validation.json`,
`pipeline_info/inputs.normalized.json` and selection first. Validation is the only
initially scheduled process.

## Products and coordinates

Under `final_outputs/<group>/`:

| Location | Products |
| --- | --- |
| `comparisons/<sample>/` | Query/reference `differences.tsv`, `full` and `structural` VCFs (`.vcf.gz` and `.tbi`), `alignment.delta` and both-frame `blocks.gff3`. With `review_regions=true`, query `review_regions.bed`, `review_summary.json` and indexed BED. With `sequence_end_filter=true`, both frames also have `filtered.full` and `filtered.structural` VCFs and indexes, and review adds the corresponding query `filtered.*` products when enabled. |
| `comparisons/` | `assemblies.bam`/`.bam.bai`, `assemblies.manifest.tsv` with sample, RG, original contig and reversible temporary mapping QNAME. |
| `donors/reference/`, `donors/observed/<sample>/` | Full/focused BAM/index, `full.placements.tsv`, `focused.placements.tsv`, `differences.tsv`, full/focused `placements.gff3` plus `.gz`/`.gz.tbi`, `placement_inventory.json`, `alignment_policy.json`. |
| `donors/` | `donors.fasta`/`.fasta.fai` and optional `donors.annotation.source.gff3` with indexed companions. |
| `reads/<sample>/<read_input>/<target>/` | Full indexed `original.bam`; circles also retain indexed `rotated.bam` and `rotated.fasta`/`.fai`; `frames.tsv`, `read_evidence.json`; enabled `coverage.bw`, indexed `composition.counts.tsv.gz`, `composition.depth.bw`, and defined `composition.{A,C,G,T,ref,nonref}.bw`. Target is `reference` or `observed`. |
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
Read diagnostics use `<group>/reads/<sample>/<read_input>/<target>/<frame>/`:
raw pileup, per-frame counts and mosdepth diagnostics. Full BAMs/frame metadata
remain deliverables independently of `save_intermediates`.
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
navigation may clamp it. When enabled, end filtering runs before padding. For
linear inclusive `[start,end]` on length L, exclude only if `end-1 <= window` or
`L-start <= window`. Circular events always survive in filtered companions with
`END_CONTEXT=internal` and `TOPOLOGY=circular`, including all-circular comparisons.
Complete inventories retain every event. VCFs include `END_DISTANCE`, `END_SIDE`,
`END_CONTEXT`, `TOPOLOGY` and their INFO header lines only when the filter is on.
Runs with the switch off publish complete products only. To get filtered
products and tracks from such a run, rerun with `sequence_end_filter=true`.

## Read policies and circular coordinates

Reads never map to donors or another sample's assembly. Mapping keeps complete
target FASTA context and native mapper output, including unmapped, secondary and
supplementary records. ONT uses minimap2 `-ax map-ont`; Illumina uses `-ax sr -B4`,
with `--frag=no` for declared single-end input. Consumers use full BAMs independently.

Coverage uses mosdepth mask **1796** (unmapped, secondary, QC-fail and duplicates
excluded), retains supplementary records and MAPQ0, adds no BQ cutoff, and uses
native proper-pair overlap correction. Composition uses samtools 1.22.1
`mpileup -aa -A -B -d 0 -q 1 -Q 1 --ff 1796 --reverse-del`: MAPQ1/BQ1, BAQ off,
no depth cap, anomalous pairs included and native eligible proper-pair overlap
adjustment. Anomalous overlaps may count twice; these are not molecule counts.

The all-position table retains `contig,pos,ref,source_frame,pileup_depth,acgt_depth`,
forward/reverse A/C/G/T/N/DEL/SKIP counts, and A/C/G/T/ref/nonref fractions. `pos`
is one-based original coordinate. Fractions divide by A+C+G+T across strands;
N, deletions and skips stay separate outside that denominator. D=0 makes every
fraction empty; ambiguous REF makes only ref/nonref empty. Defined zero is numeric
zero. Missing fractions become browser gaps. A metric undefined everywhere has
no BigWig/track and an explicit JSON reason; depth and complete counts remain.
`pileup_depth` is not mosdepth depth or caller DP.

For circular length L, shift `s=L//2` gives `seq[s:]+seq[:s]`. Original frame owns
zero-based `[L//4,(3*L)//4)`; rotated supplies its complement, translated back.
At L=10 original owns one-based 3–7; at L=11 it owns 3–8. Whole count rows and
coverage intervals come from one owner with no frame sums/averages. Each contig
rotates independently within complete assembly context. Outputs retain original
FAI order and uncovered depth zero; alphabetical sorting is only for BigWig conversion.

Full BAMs keep native frame coordinates and may disagree with selected summary
tracks near an origin. Ownership guarantees one row per coordinate, not one
contribution per molecule. Long/short-circle and multi-lap placements can lose
or duplicate query contributions. Reads are not trimmed, split, lap-normalized,
corrected or rejected. The synthetic demo records mapped alignments and
clipping in `long-read-observations.tsv`. See the [read interface](docs/interfaces/read-evidence.md).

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
summary, otherwise the first pair. Observed views open annotations and, when
`review_regions=true`, the complete review track with the end filter off or the
filtered review track with it on. Both-frame VCFs start closed. Donor BAM/GFF
normally start closed. Runnable donor placements open focused GFF and
annotations when the group has neither a runnable
assembly comparison nor an assembly summary, including alongside read coverage.
Donor BAM remains closed.
Reference groups start on reference evidence, otherwise the first observed target
with evidence. Observed-only groups start in assignment order, without overlay;
available observed coordinates without selected evidence say so. Donor sources stay separate.

Read coverage opens as distinguishable labelled absolute-depth lines per
sample/input, initially linear. Use the native **Score → Scale type → Log scale**
track menu; there is no pipeline log option. Reference overlays share only that
group's inputs; own-assembly overlays contain only that sample's inputs. Relevant
annotations open. Read BAMs/composition start closed, with ref/nonref fractions
first on demand, then A/C/G/T details and supporting ACGT depth. Selected summaries
always use original coordinates.

Only original BAMs enter bundles by default. `bundle_rotated_reads=true` adds
rotated BAMs and their own indexed FASTA, closed, without original GFFs misassigned.
External circle products retain both frames regardless. Read, group, and bundle
packaging use file symlinks to resolved inputs in Nextflow work directories.
Publishing dereferences those links to create regular, portable files.

Native multisample synteny renders using independent reference deltas; combined
BAM and per-pair synteny remain available. Circular origin-crossing GFF features
retain supplied coordinates and are searchable, but display only the segment up
to the sequence end; the wrapped portion is not shown. No coordinate rewriting
or custom renderer is applied. See the [Milestone 1 browser review](docs/reviews/2026-10-22-milestone-1.md).

## Versions, limitations and checks

M1 uses NucDiff 2.0.3/nucmer 3.1 and minimap2 2.30-r1287/samtools 1.22.1
(linked HTSlib 1.23.1). Reads pin minimap2 2.31/samtools 1.23.1, mosdepth 0.3.14,
composition samtools/HTSlib 1.22.1, UCSC BigWig 482, indexing HTSlib 1.22.1;
utils Python 3.12.12 and JBrowse 4.3.0.
JBrowse bundles embed the checked-in [software_versions.yml](assets/software_versions.yml),
which lists build tags and recipes for the two local images. The pipeline run
adds the actual `utils_image_id` to `pipeline_info/software_versions.yml`.
See the [container locks](docs/containers/README.md) and [test recipes](tests/README.md).

| Date | Revision | Verification |
| --- | --- | --- |
| 2026-12-14 | `b2db976` | 67 Docker unit tests passed. |
| 2026-12-10 | `13e6b6d` (same tree as `b2db976`) | [PR #19](https://github.com/jonjoet/schav/pull/19) reports 10 Node checks passed and synthetic acceptance passed with 215 completed tasks and no failures. |
| 2026-10-28 | `5f82e34` harness, `1215765` bundle builder, `29b2526` analysis | [Milestone 2 review](docs/reviews/2026-10-28-milestone-2.md) records five passing browser scenarios and independent review. |
| 2026-10-22 | `f39f9e3` | [Milestone 1 review](docs/reviews/2026-10-22-milestone-1.md) records a passing 78-task synthetic run and ten passing Playwright scenarios. |

M2 excludes read callers, supplied per-base tracks, effect annotation,
parent/expected verdicts, cross-target donor effects, reference review summaries,
assembly rotation, joint MSA and sample-to-sample alignment. Supplied origins and
ordinary NucDiff split labels remain visible. Preparation shares sources without
cross-group mapping deduplication.

See the [documentation index](docs/README.md), [read interface](docs/interfaces/read-evidence.md), [frozen donor interface](docs/interfaces/donor-evidence.md)
and [third-party notices](THIRD_PARTY_LICENSES.txt).

## License

SCHAV is released under the [MIT License](LICENSE). Code adapted from other
projects is listed, with its notices, in [third-party notices](THIRD_PARTY_LICENSES.txt).
