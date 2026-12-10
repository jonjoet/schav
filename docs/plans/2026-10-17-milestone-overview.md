# SCHAV milestone overview

Prepared 2026-10-17 by GPT-6 Astra (`gpt-6-astra`) for the user's overall-plan
review, against SCHAV `cd2c8bf92d5132c1f175345b22bd02a9e835a56d` plus uncommitted
planning records. **Discussion and documentation only.**

Updated 2026-10-17 by GPT-6 Astra (`gpt-6-astra`) after independent read-only
reviews of checkpoint `d35c2060d8dcf4affee9345a2b26ff72979d32d4` by GPT-6.1 Sol
(extra high, Fast) and Claude Opus 5.5 (high). Both found no blocking problem at
overview level. The user approved the consolidated refinements. At that stage
completion examples remained proposals; the later decisions below supersede that
status only for the expressly accepted mandatory checks.

Updated 2026-10-21 by GPT-6 Astra (`gpt-6-astra`) from the user's completed
[delegated requirements discussion](../discussions/2026-10-21-requirements-handback.md).
That record preserves the full handback, accepted examples, exact quoted intent,
remaining questions and provenance. No implementation tasks have been derived.

The agreed delivery order is assembly/donor evidence, read coverage/composition,
then callers. This overview consolidates accepted behavior across all three
milestones. Mandatory completion checks are identified separately from additional
proposed examples; unresolved choices remain explicit. Overall-plan review of the
October 17 checkpoint is complete; later requirements are recorded below. This
document does not authorize task breakdown,
implementation or further review dispatch.

| Milestone | Useful result | Main source of reusable work |
| --- | --- | --- |
| 1. Assembly and donor evidence | The currently used gcev assembly-comparison and donor-evidence workflow, generalized to groups and multiple samples | gcev comparison, donor placement and JBrowse products |
| 2. Read coverage and composition | Read evidence on the group reference and each sample's own assembly | quickalign mapping/coverage; PR17 composition; circular research |
| 3. Read callers | Separate clonal, mixed-population and ONT structural-variant caller evidence | PR17 FreeBayes; Clair3 and Sniffles2 integration; haploid Illumina clonal caller to select |

Calling depends on read alignment, not on composition. The delivery order does
not require all development to be strictly serial. Circular calling shares the
original/rotated reference frames and ownership definitions used for circular
read analysis in milestone 2. Both ONT and Illumina coverage/composition arrive in
milestone 2; the caller/technology requirements are specified under milestone 3.
The first useful milestone requires neither read technology.

## Shared requirements

SCHAV remains private and presents evidence rather than wanted/unwanted verdicts.
Nextflow operations consume and produce explicit files. Vendor import and external
automation remain outside the core pipeline. Plasmidsaurus supplies examples of
general input categories, not mandatory vendor-specific processing. ASAT FASTA/GFF
can replace vendor assemblies/annotations; supplied per-base tables retain their
own coordinate requirements and remain independent of calculated composition.

### Inputs and identity

- YAML keys `groups`, `assignments` and `reads` point to CSV or TSV tables with
  the headers below. Unused keys/tables may be omitted and header-only tables are
  allowed, subject to valid remaining inputs. Blank cells mean absent, never
  inheritance; `NA`, `none` and `-` are not special missing-value tokens.
  A later per-contig topology table remains deferred.
- A group owns at most one generic reference FASTA with optional GFF and one
  optional donor FASTA with optional GFF. Donors may contain multiple molecules.
  Different donor files distinguish groups even when the reference is reused.
  No parent/expected label or simultaneous parent-plus-expected inputs in v1.
- Samples own at most one observed assembly FASTA with optional matching GFF,
  plus independent read inputs. Each read input is one FASTQ or an Illumina R1/R2
  pair; users combine other FASTQ parts themselves. No additional read-set table.
  A sample may have several inputs, including several of one technology, and
  may be assigned to multiple groups.
- Reference-plus-donors groups may have no samples. Observed-only groups omit
  the external reference and may contain donors. Without a reference, each sample
  needs an observed assembly plus reads or group donors. Assembly-only browsing
  and reads-to-donors are outside the accepted combinations.
- The complete [16-case input matrix](../discussions/2026-10-13-architecture-record.md#assembly-alone-correction-and-full-input-matrix--discussion-2026-10-17)
  is authoritative. Optional annotations do not create an otherwise missing
  analysis target. One invalid sample, group input or combination stops the run;
  no silently omitted samples or apparently complete partial bundles.
- Require explicit `linear` or `circular` for each reference and observed FASTA,
  independently, without a default or inheritance. Tables are authoritative.
  Initially one topology applies to the whole FASTA; internally retain topology
  per contig and the full assembly as mapping context.

| Table | Headers |
| --- | --- |
| groups | `group, reference_fasta, reference_gff, reference_topology, donor_fasta, donor_gff` |
| assignments | `sample, group, assembly_fasta, assembly_gff, topology` |
| reads | `sample, read_input, technology, file, mate_file` |

Assembly paths, annotation and topology now belong to assignment rows, repeated
consistently for samples assigned to several groups. This supersedes the earlier
mixed input-file table. Accepted illustrative configuration:

```yaml
groups: /data/project/groups.tsv
assignments: /data/project/assignments.tsv
reads: /data/project/reads.tsv
```

```tsv
sample	group	assembly_fasta	assembly_gff	topology
A	group_1	/data/A.fasta	/data/A.gff	circular
A	group_2	/data/A.fasta	/data/A.gff	circular
```

Prefer absolute paths. Relative table paths in YAML resolve beside the YAML;
paths within a table resolve beside that table, with optional `./`. Repeated
sample paths must resolve to the same normalized/expanded path or the same actual
file when directly checkable; no content-hash equality rule is selected. IDs are
case-sensitive and allow letters, numbers, underscores and hyphens. Display IDs
directly, without separate labels. Explicit `read_input` names are unique within
each sample; automatic filename-derived naming is future convenience. Duplicate
assignment/read rows and read samples without group assignments fail validation.

GFFs may omit FASTA contigs. Extra seqids fail by default, with a run-wide opt-in
exception that warns clearly about unmatched seqids and affected features. Keep
supplied records intact, including browser-prepared GFFs; do not filter unmatched
features without an actual problem requiring a change. Unknown sequences will
not display. Accept standard origin-crossing GFF3 records unchanged on declared
circular sequences (e.g. 9500–10200 on length 10000); linear out-of-bounds records
fail. Rendering both circular portions needs verification; no display fix is chosen.

Group, sample, read-input and sequence identities must stay distinct from the
first milestone. Outputs retain their coordinate assembly and, where relevant,
original/rotated frame identity. Reusing a sequence does not merge groups.

### Execution and presentation

Coverage, composition and supported calls default on for each enabled read target
when the required inputs and technology are supported, with independent off
switches. All switches are run-wide. Closed browser tracks do not disable
calculation or file generation.
Analyses are independently selectable. Missing optional inputs skip dependent
operations only when the remaining combination is valid. Invalid supplied files
or table relationships produce actionable errors; structural checks should happen
before expensive work where practical. Low coverage, absent donor matches and
large sequence differences are reportable outcomes, not invalid-input errors.

Produce one JBrowse bundle per group, with data files also usable outside JBrowse.
Observed-only samples can share a bundle but never share a genomic overlay or
implicitly align to one another. Use JBrowse 4.3, with exact patch still to select.
Read BAM, composition and caller tracks start closed; read summaries start open.
Milestone 1 below defines the assembly/donor opening defaults and exceptions.
An observed-only group starts with the first sample in assignment-table order;
other assemblies remain selectable. Open annotation GFFs for any coordinate view
with an open track.

Intermediate milestones must distinguish not-yet-implemented operations from
supported operations deliberately disabled by the user. They must not silently
ignore requested analyses. For valid requests, run what is available and warn at
startup and completion about analyses unavailable in that release. Treat default-on
requests and explicit enables alike. Stop early if nothing can run. This does not
relax whole-run failure for invalid files, relationships or input combinations.
Use native Nextflow trace and a small supplementary selection/skip-reason TSV for
disabled operations, missing inputs and unavailable release capabilities, without
duplicating task-status reporting. Exact optional-switch names remain to specify.

Publish extra raw diagnostics only with run-wide `save_intermediates` enabled
(default off); retain files needed for agreed deliverables regardless. Do not
produce a crosstab even with this option. Accepted output organization:

```text
outdir/final_outputs/<group>/comparisons/<sample>/
outdir/final_outputs/<group>/donors/
outdir/final_outputs/<group>/reads/<sample>/<read_input>/<target>/
outdir/final_outputs/<group>/<group>.jbrowse/
outdir/summary/
outdir/pipeline_info/
outdir/intermediates/       # save_intermediates only
```

Target distinguishes group reference from own observed assembly. Inner filenames
and the storage-reuse strategy remain open.

**Proposed shared completion examples:** distinguish default-on calculations,
explicit disabling and unsupported analyses; report supported operations in an
intermediate release; exercise invalid supplied files and table relationships as
well as invalid input combinations, including an invalid group with no samples.
Inspect bundles at representative sequence/sample scale and check the agreed
opening behavior. These examples supplement the specifically mandatory checks
below; their inclusion here does not make every example an additional gate.

## Milestone 1 Assembly and donor evidence

**Outcome:** compare observed assemblies independently with the group's generic
reference and show donor placements on the reference and observed assemblies.
This is the first useful SCHAV, preserving the currently used gcev
assembly-comparison and donor-evidence workflow. Read evidence follows in
milestone 2 under the accepted delivery sequence.

**Inputs:** reference plus one or more observed assemblies, with optional donors;
reference plus donors without samples; or observed assemblies plus group donors
without an external reference. Matching annotations are optional. Reads are not
required, and read analyses arrive in later milestones.

**Required behavior and products:**

- Use the existing gcev NucDiff comparison as the starting point for each requested
  sample/reference pair. Retain per-sample synteny and difference evidence, complete
  difference TSVs and VCFs in reference and query coordinates, review-region BEDs
  and summary JSON. Full and structural/indel VCF views are available, initially
  closed; these assembly differences are separate from milestone-3 read calls.
- Preserve review-region selection behavior: size, padding, merging, ranking,
  caps and end-filter semantics. Feed the generator directly from query-frame
  difference TSV; omit the crosstab entirely, even with `save_intermediates`.
  Use generic difference summary counts, not parent/expected classifications.
  Generate review products/tracks only in observed/query coordinates; no
  reference-frame review tracks now. Future shared-reference review summaries
  are deferred in [#9](https://github.com/jonjoet/schav/issues/9). Preserve the optional
  sequence-end filter, off by default and 5 kb when enabled. Circular contigs pass
  unchanged through the filtered companion track, which must still be produced.
  **2026-12-10:** This requirement and the circular examples below apply when
  the filter is enabled, including all-circular comparisons. Off runs publish
  complete evidence without end annotation and ignore the window.
- Place donors on the reference and each observed assembly, independently
  switchable and default-on where the targets exist. Count available observed
  assembly targets plus the reference when present, subject to enabled placement
  operations; samples without assemblies add no observed target. With all placement
  operations enabled, one reference and n observed assemblies give n+1 placements,
  with the reference placement shared.
  Donor-only groups use the applicable placement branch without dummy samples.
  Retain full and focused products externally and in the bundle, preserving gcev
  selection: full includes partial/split/secondary matches; focused selects
  end-to-end/near-full matches, including differences, without partial chains in
  focused BAM/GFF.
- Carry annotations in their own assembly coordinates. Produce a combined
  assembly BAM track with samples treated as reads after independent reference
  alignment, retaining the SNP/coverage overview, initially open. No joint MSA.
  Genuinely attempt multisample synteny in JBrowse 4.3; the accepted fallback is
  the combined assembly BAM summary plus retained per-sample synteny.
- Observed-assembly views open review regions. Donor tracks generally start closed;
  when donor placements are the group's main evidence, open focused donor GFF and
  annotations initially. Donor BAMs remain closed. These opening defaults can be
  revisited later.
- Retain supplied circular assembly origins, including split alignments and
  possible origin-related structural labels. Internal query rotation is deferred
  in #8; no dnaapler dependency or user pre-rotation requirement. Special donor
  origin handling is outside current scope.

**Mandatory completion checks:** small automated input-validation,
assembly-difference, donor-placement and review-region checks, plus agent
Playwright inspection of a representative JBrowse bundle under the shared
completion policy below.

**Additional proposed examples:** several samples compared against a shared reference
with donors; the same reference reused in distinct groups without identity loss;
both donor-only target cases; annotation and output coordinates matching supplied
sequences; review regions matching retained gcev behavior; circular features
remaining in filtered products; an invalid matrix combination stopping the run.
Inspect the resulting bundle as well as external files.

Additional proposed examples: linear sequence-end filtering alongside circular
bypass; a valid donor placement with no matches; differing circular assembly
origins with split alignments retained and outputs in the supplied coordinate
frames; and an observed-only donor group containing several samples with separate
coordinate views, without an implied shared-reference assembly track or overlay.
Include the accepted intermediate-release behavior when reads are supplied.

**Details for milestone planning:** exact JBrowse 4.3 patch, inner filenames and
concrete fixtures. Accepted validation rules stand; discuss new ambiguities if
encountered rather than reopen a generic validation questionnaire. Multisample synteny feasibility and
circular GFF rendering need implementation verification; no untested rendering
behavior is claimed as established.

## Milestone 2 Read coverage and composition

**Outcome:** inspect read support separately for each sample/read input/target,
including reference-only and observed-only cases.

**Inputs and routing:** align each input to the group reference and its own
observed assembly when supplied, both default-on with independent target switches.
Never align reads to donors or another sample's assembly. Keep technologies and
read inputs separate. The selected mapping directions are ONT `map-ont` and
Illumina minimap2 `-x sr -B4`. Both technologies' coverage/composition are delivered
in this milestone.

**Required behavior and products:**

- Preserve full indexed BAMs. Do not filter or modify them to enforce downstream
  analysis policy; each consumer applies its own settings. Sampled display BAMs
  remain deferred.
- Coverage uses the quickalign mosdepth approach, excluding unmapped, secondary,
  QC-failed and duplicate-marked records (mask 1796), retaining supplementary
  alignments and MAPQ0, with no added BQ cutoff and native mate-overlap correction.
- Composition uses the same flag exclusions, MAPQ1/BQ1, native mpileup overlap
  adjustment, anomalous-pair inclusion, no depth cap and BAQ off initially as in
  PR17. Anomalous overlaps may count twice; these are not unique-molecule counts.
- Base fractions use A+C+G+T, summing strands while retaining strand-specific
  counts. Keep ambiguous-base, deletion and reference-skip counts separately in
  the table, outside the denominator. Zero usable depth gives missing fractions.
  An ambiguous reference base gives no reference/non-reference fraction while
  retaining A/C/G/T composition. No additional indel-support display is required.
  Tables retain every position and counts/supporting depth. Undefined fractions
  use empty cells, including zero-denominator positions and reference/non-reference
  fractions at ambiguous reference bases; defined zero is numeric zero.
- Retain individual coverage BigWigs and full count tables externally. Open
  coverage summaries, using one distinguishable line per read input on a shared
  reference; use absolute depth, initially linear with a log option. Own-assembly
  overlays include only that sample's inputs. Composition opens on demand with
  reference/non-reference fractions first, with detailed A/C/G/T fractions and
  their A+C+G+T supporting depth available on demand. Coverage depth is not a
  substitute for that composition denominator.
- Circular read analysis uses original/half-rotated frames with quarter ownership,
  selecting complete per-position count rows into original coordinates. Bundle
  only original-frame BAMs by default; an option adds rotated BAMs together with
  their rotated reference. This option does not disable two-frame analysis.

**Accepted circular arithmetic:** for each contig of length L, left rotate by
`s = floor(L/2)`, moving the first s bases to the end. In original zero-based
coordinates the original frame owns `[floor(L/4), floor(3L/4))`; the rotated frame
owns the exact complement, translated back to original coordinates. At L=10 the
rotated order is 6–10,1–5 and one-based original-frame ownership is 3–7, with
rotated-frame ownership 1–2/8–10. At L=11 the rotated order is 6–11,1–5 and
ownership is original 3–8, rotated 1–2/9–11.

These are selected rules, not universal standards. At L=4096 the original interval
is `[1024,3072)`, one base later than the historical experiment's `[1023,3071)`;
fresh boundary verification is required. Include long-read/short-circle and
multi-lap cases within the current mapping/counting approach, without adding a
correction or rejection mechanism. Consult the old tests when available; the
user's recollection of successful wrapping ONT mappings is not current evidence.

Coverage depth, composition depth and later caller DP are distinct quantities.
The accepted possibility of duplicated/lost query-base contributions from different
cross-frame placements remains deferred for analysis in #7.

**Mandatory completion checks:** small ONT and Illumina fixtures with known depth
and base counts, filters/overlaps, undefined fractions, target routing and circular
rotation/ownership boundaries; agent Playwright inspection of read tracks under
the shared completion policy below. These verify behavior, not detection accuracy.

**Additional proposed examples:** separate read inputs and both target choices;
reference-only and observed-only operation; no overlays between observed-only
samples; known base counts, ambiguity/zero-depth behavior, quality boundaries and
eligible mate overlaps; supplementary inclusion; circular cuts/ownership switches;
correct original/rotated bundle inclusion and summary-only opening defaults.
These checks demonstrate mechanics, not an accuracy calibration on real data.

Additional proposed examples: multiple inputs of the same technology; one sample
assigned to several groups with output identities preserved; independently declared
reference and observed-assembly topology; and MAPQ0 observations contributing to
coverage but excluded from composition. Circular examples should include multiple
circular contigs within the full-assembly mapping context, small or odd contig
lengths, and reads long relative to contig length, including reads spanning most
or all of a circle and multi-lap reads. These cases are included within the current
approach; exact fixtures and expected results remain to specify. They do not
select a new alignment or counting method.

**Still to specify:** detailed fixtures and expected results, remaining output
columns/inner filenames and validation edge cases. Linear and circular behavior
can be developed incrementally, but circular support is not complete until its
coordinate/counting checks pass using the newly selected arithmetic.

## Milestone 3 Read callers

**Outcome:** show separate caller evidence alongside coverage and composition,
without forcing a global clonal/mixed mode or producing a consensus verdict.

**Required behavior and products:**

- Run Clair3 on ONT reads under its clonal calling assumptions and FreeBayes in
  pooled-continuous mode on both ONT and Illumina for mixed-population evidence.
  Add Sniffles2 ONT structural-variant calling. Select and deliver a haploid
  Illumina clonal caller in this milestone; selection occurs after milestone 1/2
  delivery and before milestone 3 starts. Do not route Illumina to Clair3 by
  inference. Versions/models/remaining settings belong to that later discussion.
- Use the full BAM and each caller's native quality handling: FreeBayes MAPQ1/BQ0;
  Clair3 ONT MAPQ5 with no BQ exclusion in the inspected native path. Do not impose
  a shared caller-input filter. Candidate thresholds, model selection and other
  caller settings are not all settled by the quality-default decision.
- Produce separate VCF files/tracks per caller, sample, read input and target.
  Keep SNPs and indels together within each small-variant caller's track; keep
  caller tracks closed initially and retain
  VCFs outside the bundle. Reconciliation between callers is later work; comparing
  calls from different read inputs is separately deferred in #4.
- Retain the accepted circular ownership rule: use caller-reported POS, including
  the padding base.
  Translate that anchor from the calling frame to original coordinates and retain
  the whole event only from its owning frame. Do not split a boundary-spanning
  call. Equivalent events represented differently in the two frames can still
  lead to losses or duplicates; the initial approach must be tested and refined.
  Sniffles-specific SV parameters, representations and their coordinate/ownership
  handling remain to specify; do not silently apply small-variant assumptions to SVs.

**Dependency before origin-crossing output:** design how calls crossing the
original sequence origin are represented and translated. VCF circular-adjacency
design remains parked until before implementing that portion. This is neither
a completed solution nor a deferral of the capability beyond v1. It does not
block unrelated milestone work or authorize investigating it now.

**Mandatory completion checks:** each supported caller/technology combination,
known SNP/indel/SV examples as applicable, coordinate correctness and circular
ownership, plus agent Playwright inspection of caller tracks. Origin-crossing
checks follow the still-parked design. These demonstrate behavior, not calibrated
detection accuracy.

**Additional proposed examples:** caller-specific outputs on supported technologies;
REF/coordinate consistency and native representations; visible SNP/indel evidence;
reported-POS ownership for ordinary and boundary-spanning calls, including padding
anchors and repeat-dependent representations; origin-crossing output against the
design once specified. Earlier circular experiments did not run callers or test
spanning indels, so their results cannot substitute for these checks.
Include caller behavior for reads long relative to circular contigs and multi-lap
reads when defining supported cases, accounting for caller-native alignment
inclusion. Rotation alone is not a guarantee that every such read avoids a split;
no new caller policy or circular-adjacency design is selected by this example.

**Still to specify:** the haploid Illumina clonal caller selection at the agreed
time, caller versions/models and remaining parameters, SV-specific representation,
normalization/translation mechanics, circular-adjacency representation and caller
fixtures. Defaults must be verified against the versions ultimately selected.

## Completion policy and representative scale

The specifically mandatory checks above were accepted in the October 21 handback.
Other overview examples remain proposals; they were not all promoted into gates.
Browser inspection means an agent using Playwright to check loading/rendering,
opening defaults and sample/coordinate navigation, retaining screenshots and logs
with host-required provenance. It does not require manual user inspection.

At each milestone, request a representative real-data run; the user decides each
time whether to run it. Full-size runs are not automatic completion gates and
should be performed as seldom as makes sense, not repeatedly during routine work.
The requested representative scale is eight samples: a 5–10 kb plasmid, E. coli
and S. cerevisiae genome examples, donor inserts of 2 kb with 500 bp homology arms
(optionally 2 kb arms), plasmid 20–40× ONT only, and genomes about 100× ONT plus
100× Illumina. This is a future-run scope, not permission to execute now.

For yeast, include mitochondrial sequence with the nuclear genome and test the
input in linear mode to assess current-version usability, superseding the earlier
nuclear-only proposal. Inspect/report origin effects; this neither claims
biological linearity nor authorizes mixed-topology support or a correction. The
acceptability of any limitations remains unknown. pSC101 (`NC_002056`, 9263 bp)
is only a candidate, not a selected fixture; exact genome strains/accessions and
fixtures remain open.

## Deferred work and review boundaries

Existing issues retain effect annotation (#1), supplied per-base tracks (#2),
parent/expected/observed comparisons (#3), cross-read-input call comparisons (#4),
far-future ideas (#5), JBrowse clickable difference-table navigation (#6),
cross-frame placement effects (#7), assembly-origin correction (#8), future
[shared-reference review summaries (#9)](https://github.com/jonjoet/schav/issues/9),
and [GATK HaplotypeCaller as an optional second Illumina clonal caller (#12)](https://github.com/jonjoet/schav/issues/12).
Mixed-topology input overrides, sampled display BAMs and caller reconciliation
remain deferred. General HTML reports are deferred without an issue; IGV reports
are outside current scope. Supplied TSV handling must remain independent of the
calculated composition route when it is added.

The independent October 17 overview reviews assessed scope completeness,
coordinate/identity consistency, useful milestone boundaries and proposed
completion checks. They predate the October 21 requirements handback. Open
choices above remain open; neither this write-up nor review agreement alone
authorizes implementation. Requirements for all three milestones precede task
derivation.

**Details for milestone planning:** remaining option spellings (the name
`save_intermediates` is already accepted), output basenames/storage reuse, exact
JBrowse 4.3 patch and concrete fixtures. The transcript check confirmed that input
validation rules, schemas, output organization and representative scale were
answered; it identified no specific outstanding validation question. Caller
selection/settings have their explicit later decision point;
SV-specific behavior is not designed by adding Sniffles2 to scope. The parked VCF
design remains a dependency only before origin-crossing call-output implementation.
Full-size usability, particularly yeast mitochondrial behavior in linear mode,
is unknown. No implementation tasks have been derived. **The user agreed to close
scoping with a documentation commit and begin milestone 1 assembly/donor planning
in a fresh session.** Resolve routine details there as needed. This checkpoint
does not authorize implementation, experiments or another review dispatch.

## Design provenance

The [October 21 requirements handback](../discussions/2026-10-21-requirements-handback.md)
preserves the latest accepted answers and supersedes conflicting older text.
The [architecture record](../discussions/2026-10-13-architecture-record.md) preserves
decisions and reasoning; [verbatim feedback](../discussions/2026-10-13-user-architecture-feedback.md)
preserves the user's wording. The [planning index](../discussions/planning-index.md)
is the restart point. Reuse mappings refer to inspected snapshots: gcev
`002b0aa33199058f212de172afe1ae3855ae1049`, quickalign
`7e66592af3f8e4d2b56799f0a3e3e93622888437`, and PR17
`426a4fd8e8a72556868fd9bb67f3999ab9c55cdb`. They are sources to adapt, not proof
that SCHAV already implements these requirements. Historical research artifacts
may be unavailable on the migrated host; the tracked research record preserves
their interpretation and limits.
