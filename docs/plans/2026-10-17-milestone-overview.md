# SCHAV milestone overview

Prepared 2026-10-17 by GPT-6 Astra (`gpt-6-astra`) for the user's overall-plan
review, against SCHAV `cd2c8bf92d5132c1f175345b22bd02a9e835a56d` plus uncommitted
planning records. **Discussion and documentation only.**

The agreed delivery order is assembly/donor evidence, read coverage/composition,
then callers. This overview consolidates accepted behavior across all three
milestones. Completion checks are proposed review criteria; unresolved choices
are listed explicitly. Review the complete plan before deriving implementation
tasks. No task breakdown, implementation or review submission is authorized by
this document. The user requested a pause after this write-up.

| Milestone | Useful result | Main source of reusable work |
| --- | --- | --- |
| 1. Assembly and donor evidence | The currently used gcev comparison workflow, generalized to groups and multiple samples | gcev comparison, donor placement and JBrowse products |
| 2. Read coverage and composition | Read evidence on the group reference and each sample's own assembly | quickalign mapping/coverage; PR17 composition; circular research |
| 3. Read callers | Separate clonal and mixed-population caller evidence | PR17 FreeBayes plus new Clair3 integration |

Calling depends on read alignment, not on composition. The delivery order does
not require all development to be strictly serial. ONT/Illumina delivery timing
remains open; the first useful milestone requires neither read technology.

## Shared requirements

SCHAV remains private and presents evidence rather than wanted/unwanted verdicts.
Nextflow operations consume and produce explicit files. Vendor import and external
automation remain outside the core pipeline. Plasmidsaurus supplies examples of
general input categories, not mandatory vendor-specific processing. ASAT FASTA/GFF
can replace vendor assemblies/annotations; supplied per-base tables retain their
own coordinate requirements and remain independent of calculated composition.

### Inputs and identity

- YAML points to groups, sample/group assignments and input-file tables. A later
  per-contig topology table is deferred. Exact schema spelling and empty-value
  conventions remain to specify.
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

Group, sample, read-input and sequence identities must stay distinct from the
first milestone. Outputs retain their coordinate assembly and, where relevant,
original/rotated frame identity. Reusing a sequence does not merge groups.

### Execution and presentation

Analyses are independently selectable. Missing optional inputs skip dependent
operations only when the remaining combination is valid. Invalid supplied files
or table relationships produce actionable errors; structural checks should happen
before expensive work where practical. Low coverage, absent donor matches and
large sequence differences are reportable outcomes, not invalid-input errors.

Produce one JBrowse bundle per group, with data files also usable outside JBrowse.
Observed-only samples can share a bundle but never share a genomic overlay or
implicitly align to one another. Only summaries open initially, even with one
sample; read BAM, composition and caller tracks start closed. Exact assembly
summary layout remains to specify.

Intermediate milestones must distinguish not-yet-implemented operations from
supported operations deliberately disabled by the user. They must not silently
ignore requested analyses. Exact option names and behavior when every operation
is disabled remain open.

## Milestone 1 Assembly and donor evidence

**Outcome:** compare observed assemblies independently with the group's generic
reference and show donor placements on the reference and observed assemblies.
This is the first useful SCHAV, preserving the currently used gcev workflow.

**Inputs:** reference plus one or more observed assemblies, with optional donors;
reference plus donors without samples; or observed assemblies plus group donors
without an external reference. Matching annotations are optional. Reads are not
required, and read analyses arrive in later milestones.

**Required behavior and products:**

- Use the existing gcev NucDiff comparison as the starting point for each requested
  sample/reference pair. Retain per-sample synteny and difference evidence, complete
  difference TSVs in both coordinate systems, review-region BEDs and summary JSON.
- Port review-region selection as-is; improve it later. Preserve the optional
  sequence-end filter, off by default and 5 kb when enabled. Circular contigs pass
  unchanged through the filtered companion track, which must still be produced.
- Place donors on the reference and each observed assembly, independently
  switchable and default-on where the targets exist. For one reference and n
  samples this means n+1 target placements, with the reference placement shared.
  Donor-only groups use the applicable placement branch without dummy samples.
- Carry annotations in their own assembly coordinates. Produce a combined
  assembly BAM track with samples treated as reads after independent reference
  alignment, retaining the SNP/coverage overview. No joint MSA. Add the agreed
  multisample synteny track if the selected JBrowse version supports it.
- Retain supplied circular assembly origins, including split alignments and
  possible origin-related structural labels. Internal query rotation is deferred
  in #8; no dnaapler dependency or user pre-rotation requirement. Special donor
  origin handling is outside current scope.

**Proposed completion checks:** several samples compared against a shared reference
with donors; the same reference reused in distinct groups without identity loss;
both donor-only target cases; annotation and output coordinates matching supplied
sequences; review regions matching retained gcev behavior; circular features
remaining in filtered products; an invalid matrix combination stopping the run.
Inspect the resulting bundle as well as external files.

**Still to specify:** final gcev output keep/defer inventory, full versus focused
donor presentation, structural/indel VCF viewing details, and the JBrowse version
and fallback for conditional multisample synteny. Concrete table examples and
file names belong in the requirements refinement, not an assumed final schema.

## Milestone 2 Read coverage and composition

**Outcome:** inspect read support separately for each sample/read input/target,
including reference-only and observed-only cases.

**Inputs and routing:** align each input to the group reference and its own
observed assembly when supplied, both default-on with independent target switches.
Never align reads to donors or another sample's assembly. Keep technologies and
read inputs separate. The selected mapping directions are ONT `map-ont` and
Illumina minimap2 `-x sr -B4`; their release timing remains to settle.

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
- Retain individual coverage BigWigs and full count tables externally. Open
  coverage summaries, using one distinguishable line per read input on a shared
  reference; use absolute depth, initially linear with a log option. Own-assembly
  overlays include only that sample's inputs. Composition opens on demand with
  reference/non-reference fractions first and detailed bases available.
- Circular read analysis uses original/half-rotated frames with quarter ownership,
  selecting complete per-position count rows into original coordinates. Bundle
  only original-frame BAMs by default; an option adds rotated BAMs together with
  their rotated reference. This option does not disable two-frame analysis.

Coverage depth, composition depth and later caller DP are distinct quantities.
The accepted possibility of duplicated/lost query-base contributions from different
cross-frame placements remains deferred for analysis in #7.

**Proposed completion checks:** separate read inputs and both target choices;
reference-only and observed-only operation; no overlays between observed-only
samples; known base counts, ambiguity/zero-depth behavior, quality boundaries and
eligible mate overlaps; supplementary inclusion; circular cuts/ownership switches;
correct original/rotated bundle inclusion and summary-only opening defaults.
These checks demonstrate mechanics, not an accuracy calibration on real data.

**Still to specify:** ONT/Illumina milestone timing, detailed circular arithmetic
and supported edge cases, output naming/schema, and test fixtures. Linear and
circular behavior can be developed incrementally, but circular support is not
complete until its coordinate/counting checks pass.

## Milestone 3 Read callers

**Outcome:** show separate caller evidence alongside coverage and composition,
without forcing a global clonal/mixed mode or producing a consensus verdict.

**Required behavior and products:**

- Run Clair3 on ONT reads under its clonal calling assumptions and FreeBayes in
  pooled-continuous mode for mixed-population evidence. An Illumina clonal caller
  has not been selected; do not infer that Clair3 will receive Illumina reads.
- Use the full BAM and each caller's native quality handling: FreeBayes MAPQ1/BQ0;
  Clair3 ONT MAPQ5 with no BQ exclusion in the inspected native path. Do not impose
  a shared caller-input filter. Candidate thresholds, model selection and other
  caller settings are not all settled by the quality-default decision.
- Produce separate VCF files/tracks per caller, sample, read input and target.
  Keep SNPs and indels together per caller, tracks closed initially, and retain
  VCFs outside the bundle. Reconciliation between callers is later work; comparing
  calls from different read inputs is separately deferred in #4.
- For circular ownership, use caller-reported POS, including the padding base.
  Translate that anchor from the calling frame to original coordinates and retain
  the whole event only from its owning frame. Do not split a boundary-spanning
  call. Equivalent events represented differently in the two frames can still
  lead to losses or duplicates; the initial approach must be tested and refined.

**Dependency before origin-crossing output:** design how calls crossing the
original sequence origin are represented and translated. VCF circular-adjacency
design remains parked until before implementing that portion. This is neither
a completed solution nor a deferral of the capability beyond v1. It does not
block unrelated milestone work or authorize investigating it now.

**Proposed completion checks:** caller-specific outputs on supported technologies;
REF/coordinate consistency and native representations; visible SNP/indel evidence;
reported-POS ownership for ordinary and boundary-spanning calls, including padding
anchors and repeat-dependent representations; origin-crossing output against the
design once specified. Earlier circular experiments did not run callers or test
spanning indels, so their results cannot substitute for these checks.

**Still to specify:** caller versions/models and remaining parameters, Illumina
clonal calling scope/timing, normalization/translation mechanics, circular-adjacency
representation, and caller acceptance fixtures. Defaults must be verified against
the versions ultimately selected.

## Deferred work and review boundaries

Existing issues retain effect annotation (#1), supplied per-base tracks (#2),
parent/expected/observed comparisons (#3), cross-read-input call comparisons (#4),
far-future ideas (#5), JBrowse clickable difference-table navigation (#6),
cross-frame placement effects (#7) and assembly-origin correction (#8).
Mixed-topology input overrides, sampled display BAMs and caller reconciliation
remain deferred. General HTML reports are deferred without an issue; IGV reports
are outside current scope. Supplied TSV handling must remain independent of the
calculated composition route when it is added.

The next review should assess scope completeness, coordinate/identity consistency,
whether the milestones deliver useful results, and whether their completion checks
expose the important failure modes. Open choices above remain open; neither this
write-up nor review agreement alone authorizes implementation. Requirements for
all three milestones precede task derivation. **Pause here for user instructions;
do not dispatch review or start task planning automatically.**

## Design provenance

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
