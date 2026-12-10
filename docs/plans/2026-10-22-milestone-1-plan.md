# Milestone 1 implementation plan: assembly and donor evidence

Prepared 2026-10-22 by GPT-6 Astra (`gpt-6-astra`). Status: proposed implementation
plan, awaiting independent review, revision and user approval. No implementation
is authorized by this document alone.

**Revision 2 — 2026-10-22:** incorporates the user's rulings after independent
Opus 5.5 review: container-first validation with retained failure reports, bounded
read checks, linear-donor warnings, explicit process/image boundaries and circular
filter semantics, corrected fixture anchors, leaner publication, parser-v2/resource
contract reuse from gcev `ff07be6`, and a concrete opt-in donor worktree split.

**Revision 3 — 2026-10-22:** fixes validator option/staging contracts, conditional annotation publication, donor-preparation ownership and gate-check batching; parser fallback and resource-contract status await a separate ruling and are unchanged.

**Revision 4 — 2026-10-22:** applies the user's v2-only parser ruling, pins the proposed shared resource contract by hash with approved-revision adoption, and retains gcev validation after assessing typed parameters.

Source baseline: SCHAV `4c6300cdbe29244e05ad4b55e446a0f8c940d172`, branch
`docs/design-handoff-2026-10-12`. Revision 2 gcev reuse baseline is
`ff07be697a62591c2368c833efcd3036fe28b955` (PR #1, branch
`claude/ecstatic-thompson-w5cfoh`), verified in the clean read-only worktree
`~/qbk-code/cc_gcev/.worktrees/qbk-polly/parser-v2/feature`. Revision 1 used
gcev `002b0aa33199058f212de172afe1ae3855ae1049`; comparison confirms `bin/` is
unchanged and the only changed modules are `build_report` and
`finalize_donor_manifest`. Scientific-script reuse still holds. Infrastructure,
config, options-passing subworkflows and test helpers now use `ff07be6`.
The quickalign input-pattern baseline remains
quickalign `7e66592af3f8e4d2b56799f0a3e3e93622888437` in `~/qbk-code/quickalign`.
No source checkout changes, pipeline runs, container operations or experiments
were performed for this plan. Historical test results are not acceptance evidence.

## 1. Scope and governing requirements

Implement [M1 and the shared requirements](2026-10-17-milestone-overview.md), as
refined by the complete [requirements handback](../discussions/2026-10-21-requirements-handback.md),
including its transcript-check clarification. Those decisions are settled. The
[16-case matrix](../discussions/2026-10-13-architecture-record.md#assembly-alone-correction-and-full-input-matrix--discussion-2026-10-17)
governs input validity independently of which operations M1 implements or enables.

Deliver independent observed/reference comparisons, both coordinate frames of
complete difference TSV/VCF evidence, query-only review BED/JSON products,
per-sample synteny, combined reference-aligned assembly BAM evidence, full/focused
donor placements, annotations in their own coordinates, and one portable JBrowse
bundle per group with available M1 evidence. External data remain useful without
JBrowse. Reference-plus-donor groups need no sample; observed-only donor groups
need no invented reference. No parent/expected biological verdicts.

Reads are accepted and validated but not analysed in M1. For valid requests for
unavailable read work, emit startup and completion warnings and selection TSV
entries; run available M1 work. Default-on and explicit enables behave identically.
If no enabled analysis can run anywhere, write the selection report and stop
before indexing, alignment or bundle generation, with nonzero exit status and an
explicit “no runnable analyses in milestone 1” message. A valid read-only group
in a mixed run receives its selection entries but no empty, apparently complete
bundle. Completion lists produced groups and groups with no M1 analysis. Invalid
inputs anywhere still fail the whole run before analysis.

Out of scope: M2/M3 read analysis, supplied per-base tracks, effect annotation,
parent/expected comparisons, HTML/IGV reports, crosstabs (including intermediates),
joint MSA, implicit sample-to-sample alignment, special donor-origin alignment,
mixed-topology input overrides, assembly rotation (#8), cross-frame placement
effects (#7), reference review summaries (#9), and parked circular-adjacency VCF
design. Retain supplied origins and NucDiff's ordinary split alignments/labels;
do not apply the later read rotation/ownership algorithm to assembly differences.

Ponytail lite choice: direct scripts and a few DSL2 subworkflows, one implementer,
no plugin framework, generalized workflow registry, custom browser plugin or new
reporting system. Accepted products and checks are not optional simplifications.

## 2. Invocation, options and selection report

### Public invocation and defaults

Use `run.sh /absolute/path/run.yaml [Nextflow options]` as the documented entry.
The launcher resolves the YAML filename and passes it to Nextflow's native
`-params-file` parser, plus an internal `--input_base` containing the YAML's
directory. It must not change the launch directory: work/evidence stay where the
operator launched the run. Do not write a new YAML parser. Direct Nextflow use
must supply `--input_base` when using relative table paths; absolute paths work
without it. Table-cell paths always resolve beside their table. Use no shell
evaluation of YAML values. Native Nextflow option precedence applies.

The accepted YAML keys are `groups`, `assignments`, `reads`; unused keys can be
omitted. `outdir` defaults to `results`. All analysis/display switches below are
run-wide booleans, using exactly these spellings in YAML or `--<name>` arguments.
Reject unknown SCHAV options and invalid booleans/numeric values in the single
early Groovy parameter layer specified in §3.

| Parameter | Default | Effect |
| --- | --- | --- |
| `assembly_comparison` | `true` | NucDiff, both TSV/VCF frames and per-sample synteny for each reference/assembly pair. |
| `assembly_summary` | `true` | Independently align assemblies to the reference and produce the combined BAM/SNP-coverage view. Does not require NucDiff. |
| `review_regions` | `true` | Derive query review products when comparison is enabled. If comparison is disabled, record the disabled prerequisite; do not secretly run it. |
| `donors_to_reference` | `true` | One placement calculation per group reference with donors. |
| `donors_to_assembly` | `true` | Placement on each supplied observed assembly with group donors. |
| `jbrowse_bundle` | `true` | Package available evidence; disabling it does not suppress external analysis products. |
| `allow_unmatched_gff_seqids` | `false` | Accept extra GFF seqids with explicit seqid/feature warnings; preserve the supplied records. |
| `sequence_end_filter` | `false` | Prefer the filtered companion review/difference tracks in presentation. Full evidence is always retained. **2026-12-10:** Only enabled runs generate filtered companions and end annotation. |
| `sequence_end_window` | `5000` | Nonnegative bp cutoff, preserving gcev's inclusive whole-interval/single-end rule. **2026-12-10:** Enabled runs require an integer `>= 1` in bp. Off runs ignore this option. |
| `save_intermediates` | `false` | Publish additional diagnostics, never a crosstab. Does not remove files required for accepted products. |
| `reads_to_reference`, `reads_to_assembly` | `true` each | Independent requested read targets, reserved and reported in M1. |
| `read_coverage`, `read_composition`, `read_freebayes`, `read_clonal`, `read_sv` | `true` each | Selection only in M1. No mapper/caller implementation or caller/model configuration. |

Keep gcev's useful numeric spellings/defaults: `nucmer_minmatch=150`,
`region_flank=3000`, `region_coalesce_dist=3000`, `region_min_struct_size=50`,
`region_cap=25`, `vcf_sv_threshold=50`, `donor_near_full_fraction=0.95`, and
`donor_min_alignment_score=200`. Region integers allow zero, including cap zero;
minmatch and alignment score are positive integers; donor fraction is in `(0,1]`.
Do not expose arbitrary command fragments as a public option. Reusing names and
defaults limits porting mistakes and makes the old selection policy recognizable.

For selection purposes coverage/composition/FreeBayes/clonal apply to ONT and
Illumina; SV applies to ONT. `read_clonal` deliberately does not choose the future
Illumina caller. Unsupported technology/operation combinations receive
`unsupported_technology`, not a promise of future support. Disabled target switches
disable their dependent read operations. No placeholder read output directories.

### Selection TSV contract

`summary/selection.tsv`, tab-separated UTF-8, header:

```text
group sample read_input target operation selection reason detail
```

These are eight tab-separated columns, not space-separated output. `target` is
`reference`, `observed`, or blank for a group-wide operation. `sample` is blank for
group reference donor work/combined BAM/bundling; `read_input` is blank for M1
operations. Row scope is `(group,sample,read_input,target,operation)`; preserve
group and assignment order, with a fixed operation order. Include selected rows
(`selection=selected`, blank reason) and skipped rows (`selection=skipped`). This
describes decisions, not task status, retries or success. Operation values use
the analysis/bundle parameter names above in their listed order; read-target
switches gate the individual read-operation rows rather than adding mapper jobs.

Reason codes: `disabled`, `missing_input`, `disabled_prerequisite`,
`unavailable_release`, `unsupported_technology`, `no_runnable_analysis`.
Use precedence: own/target switch disabled; absent required input; disabled
prerequisite; technology unsupported; release unavailable; selected. Human detail
identifies the missing input, disabled switch or unavailable milestone. Report
read operations once per actual read input and target candidate; absent reads
need only one missing-input row per sample/target/operation, with no invented
read-input ID.
The reference donor row occurs once per group, never once per sample.

Warnings summarize all `unavailable_release` rows at startup and completion,
including failure completion where possible, and point to the TSV. Native
`pipeline_info/trace.tsv` remains the task execution record. Do not conflate a
valid empty result (no donor match, no differences) with a skipped operation.

## 3. Input validation before scheduling analysis

Make `VALIDATE_INPUTS` the first and only initially scheduled pipeline process,
running standard-library `bin/validate_inputs.py` in `schav/utils:0.1.0`. Early
Groovy parameter/resource checks use the shared contract in §4; they do not run
Python or validate biological file contents. This Groovy layer alone rejects
unknown SCHAV option names and invalid booleans or out-of-range numeric parameters
(including `donor_near_full_fraction` outside `(0,1]`), before scheduling
`VALIDATE_INPUTS` or any analysis. Pass its normalized options and numeric
parameters as JSON to `VALIDATE_INPUTS`; Python uses these typed values to build
`selection.tsv` and the normalized plan, without a second parameter-validation
policy. Unit tests run directly in the same utils container without launching
Nextflow or aligners. No host Python install.

Light Groovy bootstrap code resolves table paths against `input_base`, reads only
enough CSV/TSV structure to discover known file columns, and resolves their paths
beside the source table. Pass the raw tables and every discoverable readable
input as actual Nextflow `path` inputs, with collision-free staged names such as
`tables/0001.tsv` and `inputs/0001/<basename>`. Pass a JSON staging manifest with
table/row/column, original spelling, resolved source path, same-file identity
when checkable, and container-local staged path. Plain absolute strings in JSON
do not cause Docker mounts and are insufficient. Do not mount whole home/data
trees or copy large read payloads merely for validation; normal read-only staging
and the matching Nextflow Docker mounts suffice.

Missing/unreadable paths and table-discovery errors become bootstrap-error
records in that manifest, not failed `path` inputs that prevent the validator
from producing its reports. Stage only existing readable regular files; use empty
file lists when appropriate. The validator re-reads original staged table text
and owns schema, relationship and content rules below; bootstrap discovery never
creates a runnable plan. For every nonempty file cell it parses, the validator
must find a matching table/row/column and source-spelling entry in the staging
manifest; an absent or mismatched entry is a validation error, including any
disagreement caused by quoting or a BOM. Open only the entry's staged path,
never its original/resolved source path, and never fall back to opening an
unlisted file. Bootstrap-error entries remain errors, not readable inputs.
Retain source-path identity separately from staged names
so repeated declarations, aliases and relative paths keep their accepted meaning.

The process always emits `inputs.normalized.json`, `validation.json` and
`selection.tsv` for expected validation failures as well as success. JSON has
`schema_version: 1` and explicit `valid`/`runnable` status; invalid input has
`plan: null` and no selected analyses (a header-only selection TSV is sufficient).
Expected input errors are report data and the process exits zero so Nextflow can
collect them; an unexpected process/tool crash remains a task failure. A single
workflow gate consumes these outputs. Implement its copy-and-decide logic as
one pure Groovy function (ordinary file APIs, no Nextflow process/channel APIs),
with explicit artifact and destination arguments. It synchronously copies reports to
`pipeline_info/inputs.normalized.json`, `pipeline_info/validation.json` and
`summary/selection.tsv`, then checks status. Do not rely on asynchronous
`publishDir` finishing before an immediate workflow error. Failed publication
also stops the workflow; the task outputs remain inspectable in work storage.
The function returns the status decision only after copying; the workflow wrapper
then emits the plan or raises the workflow error. Exercise the function inside
the existing metadata-only helper batch in §8, without an extra pipeline run.

Only after report publication and `valid=true,runnable=true` does the gate emit
the normalized JSON for routing. Every analysis/preparation/bundle channel derives
from that one emission; no raw-table channel can bypass it. Downstream paths are
rebound to actual Nextflow `path` objects using validated file IDs and the source
mapping, never assumed to be readable from a prior container's staging directory.
On invalid input or no runnable M1 analysis, emit no plan and fail the workflow
nonzero after printing the report location and relevant warnings. Resource/engine
errors that prevent any task from starting use the shared early diagnostics;
this does not promise a container report when Docker itself cannot start.

Validate all provided input, even for disabled or unavailable operations:

1. Parse CSV/TSV with the standard `csv` module, separator chosen by extension.
   Require the accepted header names (order may vary), reject duplicate/unknown
   columns, bad row widths and duplicate identities. Accept UTF-8 BOM, CRLF,
   quoted paths, omitted tables and header-only tables. Only empty/whitespace
   cells are absent; `NA`, `none`, `-` remain literal values and must validate.
2. Validate group/sample/read-input IDs against `[A-Za-z0-9_-]+`, case-sensitive.
   Group rows are unique; assignment keys `(sample,group)` and read keys
   `(sample,read_input)` are unique even if their rows are identical. Every
   assignment names a defined group; every read sample has an assignment.
3. Expand `~`, normalize relative paths against the correct base and require
   readable regular local files. No automatic glob expansion or downloads.
   Repeated sample assembly/GFF/topology declarations must agree, including
   absence; normalized-path equality or `samefile` is sufficient. Do not use
   content hashes to turn different input files into the same identity.
4. GFF/topology without its FASTA fails. Reference and observed FASTAs require
   explicit `linear` or `circular`; no default or inference from descriptions.
   Parse FASTA IDs as the first header token, retain them unchanged, require
   unique nonempty sequences and DNA IUPAC bases. FASTA IDs are sequence names,
   not restricted to the sample/group ID alphabet. Support plain/gzip FASTA and
   GFF input by streaming; index an uncompressed staged FASTA downstream.
   Copy each FASTA's declared topology to every contig's metadata.
5. Donor FASTA is optional and may have several molecules; donor GFF is optional.
   Donors use ordinary linear placement with no origin manipulation. Remove
   gcev's mandatory-donor-GFF and parent-plus-query requirements. Donors are always
   linear. A header declaring `circular=true` or `topology=circular` is a mistake:
   warn with file/donor ID, retain the sequence and place it linearly. Replace
   the `CIRCULAR_HEADER_RE` rejection in `prepare_donor_reference.py` with that
   warning, and carry the warning in validation/placement provenance. Do not
   infer donor topology or change coordinates from header metadata.
6. Validate GFF3 feature structure, positive ordered coordinates and known-contig
   bounds. Missing FASTA contigs are allowed. For declared circular sequences,
   require `1 <= start <= L`, `start <= end`, and `end-start+1 <= L`. Thus
   9500–10200 on length 10000 is accepted, but a feature spanning more than a
   full molecule is rejected. Do not wrap, split, clip or rotate records. For linear
   sequences require `end <= L`. Under the unmatched-seqid opt-in, still check
   feature syntax, but skip bounds checks that need an unknown length. Emit the
   file/line, seqid and feature ID (or line/type if ID absent) in validation
   warnings. Keep unmatched records in source and browser annotations. An
   embedded `##FASTA` tail is not a feature table; retain the source file and
   index only its feature section. Annotation declarations never override the
   authoritative topology table.
7. Choose technology tokens `ont` and `illumina` (document exactly these).
   `file` is required on read rows; `mate_file` is allowed only for Illumina,
   must differ from `file`, and denotes one pair. Single-file Illumina is valid;
   no interleaved-input mode or automatic lane concatenation. Check each file is
   readable, a gzipped file has a valid gzip header, and the first FASTQ record
   is well formed (header, separator, nonempty sequence, matching quality length).
   Stop after that record; do not stream the full FASTQ or validate its complete
   gzip trailer. Later corruption is outside this M1 check. No paired-read
   mapping/name reconciliation. M2 planning consideration: keep heavy read-file
   handling limited there too; this plan does not design M2 validation.
8. Apply the matrix to every assignment using that sample's assembly/reads and
   the group's reference/donors. Apply it with no assembly/reads to groups with
   no assignments. A header-only set does not grant an exception. Any invalid
   combination aborts everything; collect actionable table/row/file errors.
   Only after validity succeeds apply switches and release capabilities.

The matrix can be a small explicit constant with 16 unit cases, not a rules
engine. Using bit order `reference,donors,assembly,reads`, accepted values are
`0011,0110,0111,1001,1010,1011,1100,1101,1110,1111`; the other six fail. Valid
`0011`/`1001` are unavailable-only M1 runs, not invalid-input errors.

Do not split validation into per-sample processes that let another sample start
alignment before a later failure. Refuse a populated `outdir/final_outputs/`
only, not an outdir containing validation reports or `pipeline_info/`; those must
remain reusable after a failed validation attempt. Native trace/report/timeline
(and DAG if enabled) have `overwrite=true`. A completed analysis's post-review
verification still uses a fresh outdir; native work cache remains reusable.

## 4. DSL2 structure, containers and interface contracts

### Layout and flow

```text
main.nf                         shared parameter contract, SCHAV invocation, completion
workflows/schav.nf               single validation gate, routing, group collection
subworkflows/local/
  parameter_contract.nf         gcev ff07be6 resources/Boolean normalization
  prepare_inputs.nf             FASTA indexes and optional annotation preparation
  assembly_evidence.nf          NucDiff -> two TSV/VCF frames -> query review
  donor_evidence.nf             independent target -> canonical alignment -> products
  jbrowse_bundle.nf             group manifest -> portable bundle
modules/local/<operation>/main.nf
bin/                            validator and directly reused/adapted small scripts
conf/base.config                cc-resource-v1 tiers/limits and Docker defaults
conf/modules.config             exact containers, commands and publication paths
conf/test.config                generated synthetic fixture paths, small resources
assets/                         YAML and CSV/TSV examples
tests/fixtures/make_fixtures.py  seeded data generator and expected manifest
tests/unit/                     small standard-library checks
tests/lib/                      adapted nextflow_docker.sh and provenance.sh
tests/acceptance.py              assertions on the one completed small run
tests/browser/                  one Playwright inspection recipe
```

Individual process boundaries: `VALIDATE_INPUTS`, `PREPARE_FASTA`, `PREPARE_GFF`,
`NUCDIFF`, `ASSEMBLY_PRODUCTS` (normalization/VCF/review),
`RENAME_ASSEMBLY_QUERY`, `ALIGN_ASSEMBLY`, `MERGE_ASSEMBLY_BAMS`, `ALIGN_DONORS`,
`DONOR_SAM_TO_PAF`, `DONOR_PRODUCTS`, `FILTER_FOCUSED_DONOR_BAM`, `INDEX_TRACKS`,
`JBROWSE_BUNDLE`. `RENAME_ASSEMBLY_QUERY` namespaces only the temporary mapping
FASTA headers and writes the reversible name map in utils; original assembly
FASTA/IDs remain the comparison and browser authority. `DONOR_SAM_TO_PAF` runs
`sam_to_paf.py` in utils on the canonical SAM and donor/target FAI, as in gcev.
`DONOR_PRODUCTS` uses utils for TSV/GFF/JSON and focus-key generation; it cannot
write BAM. `FILTER_FOCUSED_DONOR_BAM` runs gcev's `filter_donor_sam.awk` between
`samtools view` commands, then indexes/quickchecks, in the pinned minimap2/samtools
image. Its inputs are the full BAM/index plus exact selected-record keys.
Small adjacent Python transformations can share a process;
do not copy every gcev staging module just to preserve its file count. The process
boundary follows tool/container needs and useful caching. Every declared file
dependency travels on a channel, never by reading another task's publishDir.

### Identity and channels

Use immutable metadata maps and explicit composite join keys; do not join on
sample alone or assume contig names are globally unique. Example record shapes:

```text
group = {group, order}
assembly = {assembly_key, owner_kind: reference|observed|donor,
            group, sample, order, origin_frame: original,
            contigs: [{seqid, length, topology}]}
pair = {group, sample, order, reference_key, query_key, origin_frame: original}
target = {group, sample, target: reference|observed, assembly_key,
          origin_frame: original, contigs: [...]}

prepared: tuple(assembly_meta, fasta, fai, annotation_files)
comparison input: tuple(pair_meta, reference_fasta, reference_fai,
                         reference_contigs, query_fasta, query_fai, query_contigs)
comparison output: tuple(pair_meta, product_directory)
assembly BAM: tuple(pair_meta, bam, bai)
donor input: tuple(target_meta, target_fasta, target_fai, donor_fasta,
                   donor_fai, donor_annotation_files)
donor output: tuple(target_meta, product_directory)
bundle input: tuple(group_meta, manifest_json, staged_product_files)
```

`annotation_files` is an empty list when absent, otherwise the explicit source
and prepared file paths; never null in a `path` input, never require a fabricated
biological annotation. Internal `assembly_key` is a tuple such as
`["reference",group]`, `["observed",sample]`, `["donor",group]`. Serialize keys
as JSON arrays or use delimiter-safe namespaces, not ambiguous underscore joins.
JBrowse assembly/track IDs use a namespaced encoding; labels show the exact
user IDs. Preserve input order separately from completion order.

Join comparisons by `(group,sample)`; donor products by
`(group,target,sample-or-empty)`; aggregate bundles by group. Sequence identity
is `(assembly_key,seqid)`. Reuse of a FASTA never merges coordinate views or groups.
For prepared sample assets, no group is intrinsic: attach the group on routing
into a group-specific operation, without mutating the shared metadata.

Index each distinct normalized FASTA once per run; keep logical owner metadata
separate from this preparation key. Reuse a sample's prepared assembly between
groups. Place donors once on a group's reference and once on each eligible
observed target. Do not add cross-group alignment memoization: Nextflow's cache
and cheap shared preparation suffice. Track descriptors retain group, sample,
coordinate assembly, seqid inventory, topology and `origin_frame=original`; there are
no rotated products in M1.

### Config and version pins

Adopt gcev `ff07be6`'s `cc-resource-v1` policy and code from
`docs/plans/2026-10-04-resource-contract.md`, `nextflow.config` and
`subworkflows/local/parameter_contract.nf`; do not port main's `check_max()` or
invent different scaling rules. Require DSL2, pin Nextflow `26.04.6` for
verification and set `manifest.nextflowVersion = '!>=26.04.6'` (hard floor).
SCHAV supports parser v2 only; the launcher selects `NXF_SYNTAX_PARSER=v2`.
Direct invocation may leave it genuinely unset, which defaults to v2 on 26.04;
v1 is unsupported and has no fallback or verification batch. V2-only syntax is
allowed where useful; retain the single entry workflow rather than `-entry` routing.
Record actual engine/parser. Base configuration enables Docker with
`docker.runOptions = '-u $(id -u):$(id -g)'`; disable Conda/Singularity.
`standard` and `docker` both select this configuration; `test` only adds small
fixture/resource settings and remains Docker-backed. No local-tool profile.
Keep `max_cpus`, `max_memory`, `max_time`: defaults are detected CPUs minus two
(floor one), whole host-memory GiB minus two (floor one, JVM fallback), and 168 h,
as in the shared contract. These are launch-host heuristics, not scheduler/cgroup
capacity guarantees. Reuse late closure-valued `process.resourceLimits`, the
single/low/medium/high tiers and their explicit ceiling clamps. Label validation
and small serial scripts `process_single`; retain suitable gcev labels for
ported processes. Use explicit small caps in `test`, not a new production policy.

The contract document at `ff07be6` has SHA-256
`2a00165b10f57ba9812aac12debb47abb35c2c716b10d48858ad4b3c194ff398`.
It is still marked **proposed**, and gcev PR #1 is open as reported in the user's
ruling. SCHAV follows this resource contract as it stands and adopts any approved
revision: update the recorded source/hash and affected implementation together,
without silently following an unapproved branch change. The user's v2-only ruling
supersedes its parser-fallback restriction for SCHAV; resource parameter names,
defaults, tiers and semantics remain unchanged. Keep the lean verification scope
in §8 rather than importing the contract's full cross-repository test matrix.

Typed `Integer`/`MemoryUnit`/`Duration` parameters plus `process.resourceLimits`
could remove generic type conversion, and [native precedence](https://docs.seqera.io/nextflow/cli#pipeline-parameters)
still puts CLI over params-file over config, but the contract additionally fixes
exact diagnostic templates and original-value rendering, rejection of bare
quantities/null/overflow, native quantity rounding after exact range checks,
and MiB truncation followed by integer tier ceilings.
Keep gcev's `parameter_contract.nf` and late resource-limit conversions: the
[typed-parameter documentation](https://docs.seqera.io/nextflow/typed-parameters#overriding-parameters)
does not establish equivalent diagnostics or conversion behavior, so replacing
these checks with typed params is not a demonstrated conforming simplification.

Reuse `validateResources`, `normalizeBoolean` and `normalizeOptions` before any
task; replace only the Boolean inventory with SCHAV's flags. Keep the contract's
CPU/unit/range diagnostics, typed quantities, positive caps and case-insensitive
trimmed Boolean normalization. Pass normalized options explicitly through
subworkflows, as the branch now does; no Groovy truthiness of strings or global
params mutation. Native config/YAML/CLI precedence supplies effective values;
late limit closures see overrides. SCHAV biological input rules stay in the
container validator, not this parameter helper. Do not import unrelated nullable
reorientation or gcev input-mode checks. The known obsolete host path in gcev's
`run.sh` is not portable: keep the documented `NEXTFLOW`/PATH launcher here.
Use terminate-on-error without automatic retry loops. Images must provide bash.

| Work | Exact baseline container/tool selection |
| --- | --- |
| NucDiff | `quay.io/biocontainers/nucdiff:2.0.3--pyh864c0ab_1`; NucDiff 2.0.3, gcev command `--nucmer_opt '--minmatch 150'` by default. Record the bundled nucmer version. |
| Assembly/donor mapping, BAM sorting/merging/focused filtering, FASTA indexes | `quay.io/biocontainers/mulled-v2-66534bcbb7031a148b13e2ad42583020b9cd25c4:eb7d926a9d7da1ab8e5427cd947dbbb8795eabab-0`; minimap2 2.30, samtools 1.22.1, exactly gcev's donor alignment/focused-BAM image. |
| Track compression/indexing | `quay.io/biocontainers/htslib:1.22.1--h566b1c6_0`. |
| JBrowse packaging | `quay.io/biocontainers/jbrowse2:4.3.0--hdfd78af_0`; JBrowse CLI/Web/Desktop target 4.3.0. |
| Validation, SAM→PAF, query FASTA header renaming, other Python transformations and unit tests | New local `schav/utils:0.1.0`, Dockerfile based on exact `python:3.12.12-slim-bookworm`; standard library scripts and procps only. No samtools/BAM writing or gcev Jinja/report dependencies. |
| Browser verification | Adapt `containers/gcev-browser-test/Dockerfile` at `ff07be6`: `mcr.microsoft.com/playwright:v1.55.0-noble`, `playwright@1.55.0`, `@jbrowse/cli@4.3.0`, `jbrowse create /opt/jbrowse --tag v4.3.0 --force`. Local SCHAV test-image name; retain UID/GID at execution. |

During implementation's image preparation, record resolved image digests and
observed transitive tool versions in the durable container documentation and
`pipeline_info/software_versions.yml`; use digest-qualified process references
once resolved. Do not invent digests in this plan. Freeze the local utility
image's build recipe/base digest and record its image ID. No runtime tool installs
and no mutable `latest` tags. Availability of the selected images remains to be
checked during implementation; failure follows the stop rule below.

Pin **JBrowse 4.3.0**, not an unspecified 4.3 patch. It matches the inspected gcev
code/container and has an official release, reducing migration variables. Its
[release notes](https://github.com/GMOD/jbrowse-components/releases/tag/v4.3.0)
also describe a multi-level synteny configuration fix; that is a reason to attempt
the accepted view, not proof our view works. Do not silently upgrade during
verification. Native trace/report/timeline go under `pipeline_info/`, alongside
resolved parameters, normalized inputs and versions, all with `overwrite=true`
(DAG too if enabled). This permits retry after validation failure in the same
outdir; only populated `final_outputs/` triggers the destination refusal.

## 5. Products, formats and storage

The accepted group-first layout remains authoritative. Use these inner names:

| Location below `final_outputs/<group>/` | Contents |
| --- | --- |
| `comparisons/<sample>/` | `query.differences.tsv`, `reference.differences.tsv`; `query.full.vcf.gz`, `query.structural.vcf.gz`, `reference.full.vcf.gz`, `reference.structural.vcf.gz`, each with `.tbi`; `query.filtered.full.vcf.gz`, `query.filtered.structural.vcf.gz`, and equivalent `reference.filtered.*`, each with `.tbi`; `query.review_regions.bed`, `query.review_summary.json`, `query.filtered.review_regions.bed`, `query.filtered.review_summary.json`; indexed `.bed.gz`/`.tbi` companions for browser use; `alignment.delta`, `query.blocks.gff3`, `reference.blocks.gff3`. Per-sample assembly BAMs are intermediates only. Filtered availability follows the [2026-12-10 companion decision](#sequence-end-companions-2026-12-10). |
| `comparisons/` | `assemblies.bam`, `assemblies.bam.bai`, `assemblies.manifest.tsv` identifying sample/read-group/source-contig names. No fake sample directory for group products. |
| `donors/reference/` or `donors/observed/<sample>/` | `full.bam`/`.bam.bai`, `focused.bam`/`.bam.bai`; `full.placements.tsv`, `focused.placements.tsv`, `differences.tsv`; `full.placements.gff3`, `focused.placements.gff3`, both also `.gz`/`.gz.tbi`; `placement_inventory.json`, `alignment_policy.json`. |
| `<group>.jbrowse/` | `config.json`, `manifest.json`, portable Desktop resolver/template files and bundle README; regular local data files under `data/assemblies/`, `data/comparisons/`, `data/donors/`. Text indexes if used by retained native search. |

Prepared assemblies in the bundle use `data/assemblies/reference/`,
`data/assemblies/observed/<sample>/`, `data/assemblies/donors/`, each with
`sequence.fasta`, `sequence.fasta.fai` and, when supplied, `annotation.source.gff3`
plus indexed `annotation.gff3.gz`/`.tbi`. Keep a plain unmodified feature source
including unmatched seqids; indexing may reorder features and omit the embedded
FASTA tail from the indexed derivative, but must not change/drop feature records.
Do not additionally publish input reference/query FASTAs or indexes under
`comparisons/`: the bundle carries coordinate assets and normalized JSON records
original sources. With `jbrowse_bundle=false`, external evidence is used with
those recorded input sources; it does not trigger another FASTA copy. Publish
supplied reference/query annotations at the external paths
`comparisons/reference.annotation.source.gff3` and
`comparisons/<sample>/query.annotation.source.gff3`, with indexed
`.annotation.gff3.gz`/`.tbi` derivatives, only when the respective comparison
folder exists for enabled assembly evidence. Never create a comparison folder
just to publish annotations: donor-only groups have no `comparisons/` folder.
Otherwise rely on the annotation copies in the bundle (or the recorded input
sources when the bundle is disabled). Retain the prepared donor source
`donors/donors.fasta`/`.fasta.fai` and supplied donor
annotations as `donors/donors.annotation.source.gff3`,
`donors/donors.annotation.gff3.gz`/`.tbi` for donor product reuse.

Published bundle paths refer only within the bundle. Publish one real copy of
each needed analysis file and reuse it for multiple displays. The external
analysis files and portable bundle therefore duplicate some bytes.
Work-directory intermediates may link to staged inputs as described in the
[packaging links plan](2026-12-10-packaging-links-plan.md). This layout rules out
cross-bundle storage services and content-addressed caching. Prepared inputs and
indexes are shared through channels.
The group bundle can be moved alone. Manifest entries use relative paths, roles,
owning assemblies, tool versions and streaming checksums (reuse gcev's bounded
hashing); no private absolute source paths in browser config.

No reference-frame review BED, JSON or browser review track. Full/filtered are
views of evidence, not alternative analyses. Produce filtered companion products
even for circular-only inputs and even when not preferred initially. This small
derivation keeps the selector behavior independent of file availability.
`sequence_end_filter=true` changes the preferred review view; VCF tracks still
start closed. Empty results retain valid headers, empty review BED plus JSON
counts, and valid empty BAM/index where applicable. Do not copy gcev's behavior
of deleting structural files when they have zero records.

#### Sequence-end companions, 2026-12-10

This decision supersedes the always-available selector behavior above. Create
filtered companions and their tracks only with `sequence_end_filter=true`,
including all-circular comparisons that pass every event through. The window
then defaults to 5000 bp and must be an integer `>= 1`. With the switch off,
publish complete evidence without end annotation and ignore the window without
validation. VCF end INFO fields and their headers are emitted only when enabled.
Adding filtered tracks to an off run requires rerunning with the filter on.

### Difference and review contracts

Keep gcev's normalization and VCF allele semantics, but replace role/classification
fields with explicit ownership. Canonical TSV columns, in order:

```text
variant_id group sample coordinate_assembly frame chrom start end
other_assembly other_chrom other_start other_end vtype vclass size
ref_allele alt_allele is_novel caller raw_category annotation
```

One tab-separated header. `frame` is `query` or `reference` here (coordinate owner,
distinct from metadata's `origin_frame`); intervals are 1-based inclusive.
`other_*` denotes the opposite assembly, avoiding gcev's confusing `ref_*` label
on reference-frame rows. Alleles retain biological meaning: `ref_allele` belongs
to the group reference, `alt_allele` to the observed query. VCF REF must instead
match the FASTA owning that VCF. gcev's `construct_record` already swaps alleles
by frame, and `frame_operation` already flips INS/DEL for query coordinates;
preserve both, with no second allele or operation swap. Adapt renamed TSV fields
and change `target` to `reference` in the writer's frame option and `expected_frame`
guard (and corresponding frame comparisons). These are naming changes, not new
conversion semantics. IDs are deterministic and unique within the
group/sample/frame; do not assert a one-to-one cross-frame event reconciliation.
Preserve every normalized NucDiff event/category, including symbolic markers when
exact alleles are unavailable, and distinguish these from read calls.

Structural/indel VCF means all records except exact literal SNP/MNP substitutions,
using gcev's `is_literal_substitution` predicate, not merely `size >= 50`.
The 50 bp VCF threshold controls literal-versus-symbolic indel representation.
Complete TSVs/VCFs are never end-filtered in place.

`bin/review_regions.py` consumes `query.differences.tsv` directly. Every input row
is already a difference: delete the crosstab/diff-vs-axis selection test. Preserve
gcev `collect_regions`, `coalesce`, `cap_regions` behavior: size `>=` threshold;
convert `[start,end]` to `[start-1,end)` (order reversed endpoints as gcev does);
pad with lower bound clamped to zero; merge within the coalesce distance on each
contig; score a merged region by the largest member's event size; cap by descending
score with the existing deterministic coordinate/name ties; return BED order.
Keep gcev's unbounded upper padding in the external BED, rather than silently
changing its selection semantics; display navigation may clamp to sequence length.
Names become `difference_<vtype>`; no intended/parent/expected classifications.

Summary JSON fields: `schema_version`, `group`, `sample`, `coordinate_assembly`,
`frame=query`, `n_difference_events`, `events_by_vtype`, `events_by_vclass`,
`candidate_regions`, `regions_coalesced`, `regions_merged`, `total_regions`,
`regions_overflow`, `regions_capped`, `cap`, and `selection_parameters`.
Filtered JSON additionally records `source_events`, `excluded_end_events` and
the sequence-end policy/topology provenance. Its difference counts refer to the
eligible subset, while the unfiltered summary describes the complete inventory.

End filtering is applied to source event intervals before padding/merging/capping,
using the topology of that file's coordinate contig. For a linear interval
`[start,end]` on length `L`, exclude iff `end-1 <= window` OR `L-start <= window`.
An interval merely touching an end window is not enough. Extend
`SequenceEndContext` to take the owning contig's explicit topology map; upstream
gcev has no topology argument. After the existing source-interval checks, circular
contigs emit `END_CONTEXT=internal`, with `TOPOLOGY=circular` recorded separately
in VCF metadata and summary provenance. Linear contigs use the unchanged rule and
`TOPOLOGY=linear`. Do not emit a new `END_CONTEXT=circular` value: gcev's
`split_vcf` rejects anything except `end_proximal`/`internal`. Keep existing
distance/side values as represented-coordinate diagnostics, not biological ends.
The [2026-12-10 companion decision](#sequence-end-companions-2026-12-10) makes
these VCF annotations conditional on the enabled switch.
The same classifier feeds VCF creation and review eligibility, so circular
events survive filtered VCF, BED and JSON companions consistently and
`excluded_end_events=0` for a circular-only input. This does not wrap assembly
variants or import the origin-crossing GFF bounds into VCF conversion.

### Donor and BAM contracts

For donors, retain the gcev canonical SAM policy: minimap2 `-a -x asm5 -N 100
-p 0.0 -s 200 --secondary=yes --secondary-seq -Y --eqx --cs=long`, with configured
score/threads; add MD via `samtools calmd` without losing cs. Derive full BAM and
PAF from that same stream, then summarize each target independently. Keep gcev's
chain grouping, ranking, exact differences and evidence columns. Prefix its
`TSV_FIELDS`, `FOCUSED_FIELDS`, `DIFFERENCE_FIELDS` with `group,sample,target,
coordinate_assembly`; replace `frame` values parent/query by reference/observed.
No cross-target placement-effect classification or comparison is added.
Retain gcev's zero-based half-open donor/target intervals in placement and
difference TSVs (and the focused table's `regions` JSON); GFF intervals are
one-based inclusive and SAM POS is one-based. Document these alongside the
one-based assembly-difference TSV convention; do not silently shift reused data.

`focused.placements.tsv` remains a chain inventory, including partial/not-found
rows with `selected_for_focused_tracks=false`. Focused BAM/GFF contain only
selected `end_to_end`/`near_full` chains (fraction 0.95), whether exact or carrying
differences. Preserve all selected chain members, including supplementary members
of a near-full split chain; exclude partial chains, not all split alignments.
Use exact canonical-record keys `(donor_id,sam_flag,contig,sam_pos,cigar)` to select
BAM records, retaining gcev's placement/chain identifiers in the key file. No
second alignment or overlap-based membership approximation. Unmatched optional
donor GFF seqids are preserved in annotation files but cannot contribute coverage
on a nonexistent donor; absent annotations give empty feature lists.

For the assembly summary, align each query independently with minimap2 `-ax asm5`
to the supplied reference, sort/index, then merge within its group. First run
`RENAME_ASSEMBLY_QUERY` in utils on a temporary mapping copy and emit its name
map; `ALIGN_ASSEMBLY` then uses the minimap2/samtools image and adds a unique BAM
RG (`SM=sample`). Thus every query contig has a reversible namespaced QNAME
without requiring Python in the mapper image or BAM writing in utils. Do not
change reference SQ names, genomic coordinates or original query FASTA IDs.
Keep split and secondary records rather than inventing a new evidence filter.
Record flags and
mapper settings; the display's coverage is assembly-alignment coverage, not read
depth or copy number. This is new small glue around the reused mapper/container,
not an existing gcev combined-assembly module or a joint MSA.

`intermediates/` exists only with `save_intermediates=true`: organize by
group/operation/sample-or-target and retain raw NucDiff GFF/coords/logs, canonical
donor SAM/PAF, focus-key TSV and other diagnostic conversion files. Files needed
for delta synteny, normalized evidence, complete/focused products and manifests
remain final products regardless. Native work directories are not cleaned up.
Per-sample assembly BAM/index publication is specifically
`intermediates/<group>/assembly_summary/<sample>/assembly.bam` and `.bam.bai`,
only with `save_intermediates=true`; the combined `comparisons/assemblies.bam`
and its index are always normal outputs when assembly summary is enabled.

## 6. Specific reuse map

Paths in this table are relative to gcev `ff07be6` unless marked
quickalign. Port only the needed pieces; neither reuse checkout is a write target.

| Product | Source to read/port | Required adaptation |
| --- | --- | --- |
| Infrastructure/resource policy | `docs/plans/2026-10-04-resource-contract.md` (`cc-resource-v1`, hash/status/adoption policy in §4), `nextflow.config`, `main.nf`, `subworkflows/local/parameter_contract.nf`, `conf/modules.config` | Reuse hard engine floor, native late resource limits, tiers, effective-cap validation and explicit normalized options. Support v2 only; omit v1 compatibility gates. Replace public flag inventory/profiles/publication paths; do not import old host launcher paths or gcev biological input checks. |
| Verification launcher/provenance | `tests/lib/nextflow_docker.sh`, `tests/lib/provenance.sh` | Preserve pinned engine, metadata/no-socket vs real-task/socket modes, matching host/container paths, UID/GID, isolated evidence/cache and source snapshot. Rename environment/function prefixes to SCHAV; hash actual retained SCHAV contract/fixture inputs, without requiring the omitted large resource-vector suite. |
| Input table pattern | quickalign `subworkflows/local/utils_quickalign/main.nf`: `readSheet`, `resolveInput`, `planRun`; `assets/params.example.yaml` | Reuse table-relative path discovery for staging, not its schemas, cross-product, header-only rejection or display-density policies. Container Python owns biological input validation; shared Groovy contract owns resource/Boolean normalization. |
| Comparison | `subworkflows/local/structural_comparison.nf`, `modules/local/nucdiff/main.nf`, `conf/modules.config` | One group/sample pair; generic reference; stage equal basenames in distinct reference/query directories; retain both frame outputs and delta. |
| Normalized differences | `bin/normalize_nucdiff.py`: `classify`, `parse_gff`, `write_tsv` | Retain category mapping, add ownership columns above; remove unused `parent_status`/role terms. |
| Full/structural VCFs | `bin/variants_to_vcf.py`: `construct_record`, `frame_operation`, `write_vcf`; `bin/split_igv_vcf.py`: `is_literal_substitution`, `split_vcf` | Reuse existing allele/operation swaps; adapt direct TSV names and target→reference naming/guard; preserve empty outputs and accepted END_CONTEXT values. |
| Query review regions | `bin/edit_analysis.py`: `event_query_interval0`, `collect_regions`, `coalesce`, `cap_regions`, `summarize` | Rename to `review_regions.py`; direct query TSV; generic counts; no crosstab producer, flags or schema. |
| Sequence-end companions | `bin/sequence_end_context.py`: `SequenceEndContext.classify`, `annotate_review`; VCF split logic | Add topology input; circular emits internal plus separate topology provenance in all consumers; preserve linear rule. |
| Donor sources | `bin/prepare_donor_reference.py`: `CIRCULAR_HEADER_RE`; `modules/local/donor_prepare/main.nf`, `donor_index/main.nf` | Optional GFF/unmatched-seqid policy, no parent/query requirement; replace circular-header rejection with warn-and-keep-linear. |
| Full donor alignment | `modules/local/donor_align/main.nf`, `donor_sam_to_paf/main.nf`; `bin/sam_to_paf.py` | Preserve canonical SAM, cs/MD, FAI authority and identity checks; use generic target metadata. |
| Placement/focused selection | `bin/summarize_donor_placements.py`: `read_paf`, `build_split_chains`, `annotate_frame`, `focused_decision`, `build_focused_chain_table`, `write_focus_keys`, `write_gff`, `write_differences`; `modules/local/donor_focus_bam/main.nf`; `bin/filter_donor_sam.awk` | One target per invocation; preserve chain logic in utils and explicit FILTER_FOCUSED_DONOR_BAM in the samtools image; adapt optional annotations. |
| Assembly BAM summary | Donor alignment module's sort/calmd/index pattern and pinned mapper image | Separate assembly alignment command and new per-sample RG/QNAME handling + merge. Do not apply donor near-full selection to assemblies. |
| Synteny | `modules/local/jbrowse_stage_delta/main.nf`; `bin/build_jbrowse_bundle.mjs`: `syntenyTrack`, `copyDeltas` | Pair-specific query/reference DeltaAdapter tracks; paths/IDs distinguish every sample; no role singleton or all-to-all alignment. |
| Bundle | `subworkflows/local/jbrowse_bundle.nf`; `bin/build_jbrowse_bundle.mjs`: `buildConfig`, `copyAssemblies`, `copyRegions`, `copyFrameTracks`, `copyDonorEvidence`, `writeResolvers`, `sha256File`, `writeManifest`; indexing modules | Group manifest input, optional evidence/annotations, independent observed views, new defaults. Remove parent/expected assumptions, mandatory default pair, legacy IGV/read/generated-report text. Retain portable resolvers, relative paths and streaming hashes. |
| Focused checks | `tests/unit/test_edit_analysis.py`, `test_sequence_end_context.py`, `test_donor_placement.py`, `test_filter_donor_sam.py`, `test_sam_to_paf.py`, relevant `test_bin.py` cases | Select a few meaningful boundary/chain/frame cases, adapt to new interfaces; do not transplant the whole gcev test suite. |
| Browser verifier | `containers/gcev-browser-test/Dockerfile`, `tests/browser/static_server.mjs`, `tests/browser/jbrowse_bundle_smoke.mjs` | Reuse pinned Playwright/Web 4.3.0 runtime, range-capable local server, screenshots/logs and navigation checks; adapt groups/tracks/defaults and consolidate duplicate server code rather than introduce another harness. |

Branch comparison also found `options` added to `JBROWSE_BUNDLING` and
`VISUALIZATION_TRACKS`, plus lower-case Boolean rendering in
`conf/modules.config`; use these signatures/normalization rather than revision
1's main-based plumbing. The unchanged science scripts still require the SCHAV
adaptations listed here. Neither changed report/finalize module is required as
a new M1 product.

Check source licenses and preserve applicable notices when porting. Do not copy
private provenance into public queries or upload bundles. PR17 is not needed for
M1; its read-analysis implementation stays untouched.

## 7. JBrowse track inventory and opening defaults

Use a per-group manifest of available assemblies/tracks. Avoid hardcoded two-role
templates. Register the group reference, each observed assembly, and donor source
sequences when present; donor source annotations stay in donor coordinates,
placement annotations in their target coordinates. Source donor views are
selectable and initially closed. Disable analytics and external data locations.
Portable Desktop 4.3.0 resolvers are the delivery baseline; use a locally served,
pinned Web 4.3.0 runtime for Playwright, with local data only. Reuse locally cached
runtime assets if available; obtaining missing software assets is image/tool
preparation, not downloading biological test data.

| Track/view | Initially visible |
| --- | --- |
| Combined reference assembly BAM SNP/coverage summary | Open when generated; detailed alignment display remains available from the same BAM. |
| Per-sample reference/query synteny | Retained and selectable. Open the first pair for a single comparison; with multiple samples prefer the combined reference view and keep individual pairs selectable. |
| Multisample reference-aligned synteny | Attempt below; retain alongside combined BAM if it works. Never required to suppress the accepted fallback. |
| Query review regions | Open on observed comparison views; use filtered companion when `sequence_end_filter=true`, otherwise complete review regions. Companion remains selectable. Filtered availability follows the [2026-12-10 companion decision](#sequence-end-companions-2026-12-10). |
| Both-frame full and structural/indel VCFs and their filtered companions | Closed, available by sample and owning coordinate assembly. Filtered availability follows the [2026-12-10 companion decision](#sequence-end-companions-2026-12-10). |
| Annotation GFFs | Open on every coordinate view with an open evidence track, if supplied. |
| Full/focused donor GFF and BAM | Normally closed; donor-main-evidence exception opens focused GFF and annotations, never donor BAM. |

Define “donor main evidence” operationally as a group with runnable donor
placements but no enabled/runnable assembly comparison or assembly summary.
This includes reference-plus-donor/no-sample and observed-only donor groups, as
well as deliberately disabled assembly analysis. In a reference group open the
reference if it has evidence; otherwise the first observed target with evidence.
In an observed-only group **start at the first sample in assignment-table order**,
with no common overlay; other observed assemblies are selectable. If that first
sample only has unavailable read work, keep its coordinates/annotations available
and state the absence of M1 evidence rather than silently choosing a later sample.
For comparison views, opening an observed coordinate view must also expose its
review track and annotation; provide deterministic named view/session presets if
native assembly selection does not restore the required tracks.

Two bounded verification items, performed using the same fixture outputs and the
single Playwright pass, never extra pipeline runs:

- **Multisample synteny:** at most 60 minutes, inspect the pinned 4.3.0 adapter/view
  support and try one native configuration of independently reference-aligned
  sample deltas. The existing combined BAM and two per-sample deltas already
  exist. A supported reference-row multi-synteny display is the first choice;
  do not invent sample-to-sample comparisons to force a multi-level view. If it
  cannot render or needs a custom adapter/plugin, record the attempted config,
  error/screenshot and reason, then ship combined BAM plus per-sample synteny.
- **Circular origin-crossing GFF:** at most 30 minutes in that same browser pass,
  inspect both ends of the 10 kb synthetic circle carrying the unchanged
  `9500–10200` feature. Record whether both portions are visible/searchable.
  If the pinned browser fails to display the wrapped portion, report the exact
  limitation while retaining the valid input and external records. No splitting,
  coordinate rewrite, custom renderer or dependency upgrade to fix it in M1.

These outcomes belong in implementation verification notes and bundle docs where
user-visible. Unrelated missing tracks/data or incorrect coordinate routing are
bugs to fix, not covered by these two accepted fallbacks.

## 8. Deterministic fixtures and bounded verification

### Generator and known values

Add one standard-library generator `tests/fixtures/make_fixtures.py --out <dir>`,
using `random.Random(20261022)` and a fixed A/C/G/T draw order. Store its recipe,
README and expected manifest schema in the repo; generate data under the run
directory. Define edits in Python zero-based half-open coordinates; report
expected TSV coordinates explicitly as one-based. No biological downloads or
real-data/full-size runs are needed. Keep each assembly at or below about 20 kb.

Use the following small shared fixture family:

- **Comparison reference R:** one 18,000 bp random linear contig `ref_chr`.
  A: same sequence as `query_chr`, changing only base 6001 to the next base in
  A→C→G→T→A. B: R plus a new seeded 120 bp insertion immediately after reference
  base 9000 (length 18,120; inserted query positions 9001–9120). Choose the inserted
  sequence S deterministically and assert both `S[0] != R[9000]` and
  `S[-1] != R[8999]` (zero-based); this prevents a repeat-equivalent shift at
  either insertion boundary. Expected A: one SNP at 6001 in each frame, reversed VCF
  REF/ALT between frames, no review regions at size threshold 50. Expected B:
  a 120 bp insertion in the query inventory, reference anchoring at the 9000
  junction, and the corresponding frame-aware VCF marker; do not equate VCF
  padded anchors with raw GFF intervals. At default review settings, its query
  review BED interval is `[6000,12120)`, one candidate/coalesced/kept region.
  Include an identical sample C (same bytes/path as R, distinct sample identity):
  zero differences, valid header-only VCFs, zero review regions.
- **Donors shared by these groups:** `exact` is R[2000:4000] (2 kb), with one
  feature at donor positions 101–200. Expect an end-to-end exact placement at
  target GFF 2001–4000 / placement TSV `[2000,4000)` in R/A/B/C, in both full and
  focused products. `changed` is
  R[5000:7000] (2 kb); A contains its known SNP at donor position 1001, so it
  remains focused with differences. `absent` is an independent seeded 2 kb
  sequence with no designed homology: expect not-found inventory and no focused
  BAM/GFF records. If the mapper finds incidental qualifying homology, report
  the fixture assumption instead of suppressing evidence or tuning thresholds
  until it passes.
- **Observed-only circles:** two sample IDs `circle_first`, `circle_second`, each
  owning the same 10,000 bp seeded circle under sequence name `circle_chr` and
  declared circular. Include a donor equal to circle[2000:4000] (2 kb; placement
  2001–4000), ordinary annotation, and the unchanged origin-crossing GFF feature
  at 9500–10200. Place `circle_first` first in assignments; input completion
  order must not affect the browser. No alignment between these samples.
- **Tiny reads:** a few valid 100 bp Q40 records, including an Illumina pair and
  an ONT single file, attached to A and one valid read-only group. They exist
  solely to verify M1 selection/warnings, not depth or mapping accuracy.

One generated input set uses groups `compare` (R, A/B/C, donors), `reference_donor`
(same R and donors, no samples), `observed_donor` (the two circles and their donor),
and `read_only` (reference R plus an assigned read sample with no assembly).
Expected comparison jobs: 3; assembly alignment jobs: 3; combined BAMs: 1;
donor target jobs: 4 + 1 + 2 = 7; produced bundles: 3; `read_only` gets no bundle
and has unavailable-release rows/warnings. Reused R remains a distinct group
coordinate assembly. These nearly free extra cases cover both donor-only target
routes, identity reuse, zero differences, no matches and observed-only ordering.

### Fast script tests: utils container, no Nextflow, aligners or browser

Run `unittest` and the fixture generator in `schav/utils:0.1.0`, with source
read-only and a UID/GID-owned evidence directory mounted for all writes. No
host-installed Python or test framework dependency. One container invocation can
batch these small script checks; “fast” does not mean “outside containers.”

1. Validator/selection: the 16 matrix cases; no-sample group cases; duplicate
   keys, inconsistent repeated sample paths/topology, unknown group/unassigned
   reads, missing file/bad gzip header/malformed first FASTQ record,
   header-only/CSV/TSV/path-base handling, a parsed file cell absent from the
   staging manifest (reject without opening the original path), optional
   annotation; unmatched-seqid default failure vs warning/preservation; circular
   9500–10200 accepted vs identical linear bounds rejected, and circular
   9500–19500 rejected on length 10000 (span 10001); disabled/default-on/
   explicit-enable/read-only release decisions. One invalid row among valid
   groups must yield `valid=false,plan=null`, retained normalized/validation JSON
   and a selection TSV, with no selected analysis. Include a first-record-only
   check that leaves later malformed text unread. The script launches no tools.
2. Assembly product conversion: tiny hand-authored NucDiff-shaped GFF records
   for one SNP, insertion/deletion and an allele-free structural substitution;
   assert both frame labels, opposite coordinates, VCF REF against each FASTA,
   full inventory preservation, exact-substitution vs structural partition and
   valid empty outputs. Do not run NucDiff in each unit test.
3. Donor selection: hand-authored canonical SAM/PAF rows, with gcev-derived chain
   fixtures: 1000/1000 exact; 950/1000 near-full with one mismatch; 949/1000 partial;
   one secondary and one linked split-chain example. Expected focused inclusion
   is exact and 0.95 near-full (including its differences and all selected chain
   members), never the 0.949 partial. Assert exact record-key selection agrees
   between BAM-filter input keys and GFF membership. Include empty/not-found and
   optional GFF. The shared-preparation test `tests/unit/test_donor_reference.py`
   (task 2) includes a parameterized donor-header case for `circular=true` and
   `topology=circular`: each warns, retains unchanged bases/ID and stays linear.
   This fixes policy expectations independently of mapper seeds.
4. Review/end rules: direct query TSV on a 20 kb contig, events at 101–200
   (size 100), 211–270 (60), 1001–1120 (120), and 1501–1549 (49). With flank 10,
   merge distance 10, size threshold 50: 3 candidates merge to `[90,280)` and
   `[990,1130)`; cap 1 retains `[990,1130)`, overflow 1. Counts cover all 4 input
   differences. With zero flank/default window 5000, check linear intervals
   1–100 and 4900–5001 excluded, 4900–5002 retained; 14999–15100 retained,
   15000–15100 excluded; a span crossing both ends of a short contig is not
   excluded unless wholly contained in a single end window. The same valid
   events on circular contigs emit `END_CONTEXT=internal`, carry separate topology,
   remain eligible in filtered BED/JSON, and pass the existing VCF splitter into
   both filtered VCF views. Circular-only `excluded_end_events` is zero.
   Include cap zero, an empty inventory and unchanged generic counts.
   For VCF annotations and companions, run these end-filter assertions with
   the switch enabled per the [2026-12-10 companion decision](#sequence-end-companions-2026-12-10).

These are a few parameterized tests, not independent pipeline executions.

Reuse `tests/lib/nextflow_docker.sh` and `provenance.sh` from `ff07be6` for a
bounded parser/parameter check: one metadata-only helper batch for v2,
plus one unset-parser config check confirming the v2 default. Sample valid one-CPU caps,
zero CPU rejection, unit-bearing memory/time, an invalid Boolean, and normalized
`" FaLsE "`; inspect the loaded config's hard floor and late resource limits.
In this same batch check unknown-option rejection and donor fractions outside
`(0,1]`, and exercise the pure Groovy copy-and-decide function using supplied
status files: success, invalid input, no runnable analysis and failed copying.
Assert report copies precede the returned decision and failed copying cannot
release a plan. This is part of the existing batch, not another Nextflow or
Docker invocation.
No scientific task or Docker socket in this helper batch, no full upstream
resource-vector/transport matrix. The actual v2 capstone supplies task traces
with raw `cpus,memory,time` to check ceilings against its explicit small caps.
This adopts the shared policy, not a claim to rerun gcev's exhaustive acceptance.

For relocation, dereference the work bundle when copying it, as publish does.
Use `assertNoSymlinks` and `localizeUris`, assert every portable config/manifest
data URI resolves inside the new root, and reject absolute paths or work-directory
links. The Desktop template may contain its deliberate root placeholder; test
substitution against the new root. A generated local Desktop session is expected
to contain resolved local paths and is not the portable source config. No extra
browser load for relocation. These checks use the pinned browser container for
Node helpers; do not introduce a new framework or host package install.

### One integrated run and one browser pass

After implementation and fast checks pass, perform **one** Docker-backed Nextflow
run of the shared fixture input set, with the reused test launcher in real-task
mode, engine 26.04.6 and parser v2. Use default analysis settings and generated
paths; no large reference, sequencing simulation or user data. Assertions over
the resulting files cover the expected jobs/products above, sequence/coordinate
ownership, donor-focused membership, no reference review product, no crosstab,
and no published intermediates or per-sample assembly BAMs by default. Check
that validation is the only task preceding the validated plan. Exercise nondefault numeric/filter
and save-intermediates routing with fast tests/config inspection, not another
capstone run. Capture the startup/completion read warnings and trace.

Perform **one agent Playwright pass** on this output set: inspect `compare` deeply
(rendered combined SNP/coverage, query review regions, both-frame closed VCFs,
annotations, sample/coordinate navigation and selected donor tracks), then briefly
inspect the donor-main-evidence defaults in `reference_donor` and observed-only
ordering/separate coordinates/circular GFF in `observed_donor`. Include the bounded
synteny/GFF items above in this pass. Retain screenshots and browser/network logs.
Inspect pixels and interactions, not only JSON or HTTP status. Use the adapted
gcev browser-test container and scripts named in §6. Relocation is covered by the
file-level check above, not another browser load; do not rerun biological analysis
for browser configuration adjustments.

After independent code review fixes, allow **at most one** rerun of the small
end-to-end fixture. Reserve the browser pass until the candidate is stable; if a
later change invalidates its evidence, report the gap and ask the coordinator
for a specifically scoped extra check rather than silently repeating the whole
suite. Do not loop on capstones to diagnose a small script bug.

**Stop rule:** the same failure three times, or Docker failing twice, means stop
that verification effort and report commands, errors, attempted fixes and exact
artifact paths to the coordinator. No repeated image rebuild/pull or pipeline
retry loop, no host-package workaround. Extra runs require a new coordinator
decision; the accepted maximum is not reset by renaming a test or run directory.

### Evidence retention and completion

Every run/probe directory goes under `~/qbk-code/tmp/<run>/`. Before its first
verification command, create `RUN.txt` with:

```text
commit:  <git rev-parse HEAD>   dirty: <yes/no>
started: <ISO-8601>
purpose: <unit / capstone / negatives / probe>
```

Adapt gcev's `provenance.sh` to initialize this record and retain `source.diff`
including untracked source plus its checksum. Use `SCHAV_RUN_BASE` under
`~/qbk-code/tmp/` and rename the helpers' `CC_GCEV_*`/`GCEV_*` prefixes; preserve
the outside-checkout and fresh-directory checks. Replace the upstream helper's
mandatory full-resource-vector hash with hashes of the actually retained SCHAV
plan, parameter/config sources and small fixture generator. Do not copy the large
vector suite solely to satisfy a provenance filename dependency.

Keep the test launcher's pinned Nextflow image/distribution verification,
source read-only mount, identical absolute source/evidence paths inside and
outside containers, and isolated home/cache. Metadata checks use no Docker socket;
only the capstone's outer Nextflow container gets the existing socket to launch
Docker tasks, with the existing helper's per-container group access. Do not change
host groups or daemon settings. Set test temporary/Python cache paths inside the
evidence directory; no deleting temporary helpers. Preserve work/logs, check Git
status around writes, and consult the host skills for machine-specific setup
without replacing the selected container test route with host installs. No test
or browser setup work is authorized during plan revision.

Implementation handoff must give the actual expanded absolute paths, for example
`/home/qbk/qbk-code/tmp/schav-m1-<timestamp>/RUN.txt`, `unit.log`,
`capstone/nextflow.log`, `capstone/results/pipeline_info/trace.tsv`,
`capstone/results/summary/selection.tsv`, `acceptance.json`,
`browser/inspection.md`, `browser/console.log`, `browser/network.log`, and named
screenshots. If unit/capstone/browser phases use separate run directories, each
needs its own matching RUN.txt and exact paths in the handoff. No evidence from
other SHAs or pre-edit dirty states may substantiate the final tree.

At milestone end the coordinator asks the user whether to perform one
representative real-data run under the overview's separate completion policy.
It is not an automatic gate. No pSC101/genome downloads or full-size/real-data run
are part of this implementation plan's routine verification.

## 9. Ordered implementation tasks and acceptance

| Order | Task | Concrete acceptance criterion |
| --- | --- | --- |
| 1 | Input/selection contracts, shared parser/resource contract, launcher and fixture generator | Single container validator stages all referenced inputs and retains failure reports before workflow failure; container unit cases cover all 16 combinations, identity/topology/GFF bounds, bounded read checks and skipping; fixture B asserts both insertion boundaries. Use the utils image prepared in task 2 to execute tests; drafting this task needs no host Python. |
| 2 | Containers, shared preparation and reused verification helpers | Exact versions/digests and cc-resource-v1 limits configured; every process uses Docker UID/GID/bash; small parameter/parser and gate-function checks pass in the existing v2 helper batch and config check; shared preparation preserves IDs, origins, annotations and group identity. This task owns `bin/prepare_donor_reference.py`, `modules/local/{donor_prepare,donor_index}/main.nf` and `tests/unit/test_donor_reference.py`: circular-header cases warn, retain bases/IDs and prepare/index donors linearly. Utils unit checks from task 1 pass. Tasks 1–2 together freeze interfaces before any optional split. |
| 3 | Assembly comparison/products and review | Direct query/reference TSV-to-VCF path and query-only BED/JSON; converter/review fast checks pass; full and filtered companions retained, including empty/circular cases; no crosstab or inherited parent/expected classification. Filtered availability follows the [2026-12-10 companion decision](#sequence-end-companions-2026-12-10). |
| 4 | Independent donor targets/full/focused products | Generic target interface handles reference-only and observed-only, consuming task 2's prepared linear donors and optional annotation; SAM→PAF and summarization run in utils, focused BAM filtering in samtools; exact record-key lineage and fast selection checks pass; not-found is valid. |
| 5 | Combined assembly BAM and group publication | Named query-renaming step, per-sample RG/QNAME identity, one final combined BAM/group; per-sample BAMs only under save_intermediates; no copied input FASTAs under comparisons; explicit products/metadata and no read analysis. |
| 6 | JBrowse group manifest/config/resolvers | All required tracks registered in their correct coordinate assemblies; accepted opening rules implemented; no mandatory pair in donor-only bundles; bounded multisample-synteny attempt prepared without new sample-to-sample work. |
| 7 | Small integrated verification and independent review | One capstone passes expected file/coordinate/job checks; one agent browser pass documents rendering/navigation/defaults plus bounded outcomes; review issues fixed and fast checks rerun only where affected; at most one post-review capstone rerun. |
| 8 | User documentation and completion handoff | README contains prerequisites, exact launch/examples/options/input schemas/topology, selection/warnings, output inventory, coordinate conventions, opening defaults, viewing instructions, versions, limitations and evidence paths. Update `docs/README.md`, example files and `tests/README.md` accordingly; coordinator receives exact reviewed SHA/state and asks separately about real data. |

Tasks 3/4 retain gcev error handling that prevents wrong-coordinate or inconsistent
evidence. Acceptable `shortcut:` comments explain only bounded limitations already
allowed here: no cross-group computation deduplication, copy duplication for bundle
portability, native synteny fallback and unchanged circular-GFF rendering. They
cannot excuse validation, missing products, incomplete coordinate ownership or
omitted required checks.

## 10. Parallelization, risks and questions

**Default: one implementer.** Most work is adapting a small shared contract, and
serial integration is cheaper than splitting input, topology, packaging and tests
among several writers. The smaller option is the recommendation, not a cut in
accepted scope. At dispatch the coordinator may explicitly opt in to this
two-worktree split; otherwise the primary performs every task:

- Complete tasks 1–2 on the primary branch first and name their shared baseline
  SHA. Freeze `target_meta`, the `donor input`/`donor output` tuples in §4, optional
  annotation list shape, donor numeric options, canonical SAM/PAF plus focus-key
  formats and the exact §5 donor product names/columns/coordinates.
- The donor worker takes **task 4 only**, including its fast tests and donor
  documentation notes. Its files are `subworkflows/local/donor_evidence.nf`,
  `modules/local/{donor_align,donor_sam_to_paf,donor_products,donor_focus_bam}/main.nf`,
  `bin/{sam_to_paf.py,summarize_donor_placements.py,filter_donor_sam.awk}` and
  `tests/unit/test_donor_placement.py`, `tests/unit/test_filter_donor_sam.py` and
  `tests/unit/test_sam_to_paf.py`. Shared donor source preparation/header-warning
  code and `tests/unit/test_donor_reference.py` belong to the primary in task 2;
  changes needed there are returned to the primary, not edited concurrently.
- The primary owns tasks 3 and 5 in parallel, then 6–8, and all changes to input
  validation/shared preparation, fixture generator, config, router, bundle code
  and final README. The donor worker supplies proposed config/router wiring and
  docs notes in its handoff rather than modifying those files. No worker runs
  an independent end-to-end or browser suite.
- **Merge point:** integrate the task-4 branch after its focused checks/review,
  before wiring donor tracks in task 6 and before the single task-7 capstone.
  Primary checks the frozen tuple/product contract, applies config/router/docs
  wiring and alone executes the combined verification. No third stream.

Main risks and verification items:

- gcev's parent/query singleton assumptions occur in scripts as well as channels;
  generic donor targets, optional GFF and both-frame allele meaning need explicit
  review. Empty output is valid and must not deadlock group collection.
- Combined BAM summary alignment is new integration glue. Preserve sample and
  contig identity and label its coverage correctly; do not promise quantitative
  inference from duplicated/split assembly alignments.
- Multisample synteny and circular GFF rendering remain unverified; use their
  bounded fallback/report outcomes. Known supplied-origin assembly artifacts
  remain visible rather than “corrected.”
- Some image digests/transitive versions cannot be fixed from source inspection
  alone. Resolve them once during authorized implementation preparation and
  record them; do not claim a build/test was performed for this plan.
- First-record read validation deliberately cannot detect later FASTQ/gzip
  corruption; keep this limit explicit without adding a full-file scan.
- Portable bundles duplicate some data, and upper-padded review BED intervals
  retain gcev behavior. Document both; optimize only on evidence and new scope.

**Questions for the user:** none identified. Routine spellings, filenames,
patch selection, storage policy and fixtures are resolved above. Approval is for
this reviewed plan; later caller selection and parked designs retain their
existing decision points.
