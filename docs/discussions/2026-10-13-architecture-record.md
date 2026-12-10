# Architecture record — 2026-10-13

## Later requirements decisions — 2026-10-21

Recorded by GPT-6 Astra (`gpt-6-astra`): the user's completed delegated discussion
is preserved in the [requirements handback](2026-10-21-requirements-handback.md)
and incorporated into the [current overview](../plans/2026-10-17-milestone-overview.md).
Those later answers supersede conflicting historical text below. In particular:

- The mixed input-file table is replaced by `groups`, `assignments` and `reads`;
  assembly/GFF/topology move to assignment rows. Naming, paths, blanks, duplicates
  and GFF exception behavior are now specified in the handback.
- Intermediate releases run available valid requests with startup/completion
  warnings; stop if nothing can run. Invalid inputs still fail the whole run.
- Both technologies arrive in milestone 2. Milestone 3 adds Sniffles2 ONT SVs
  and must deliver a haploid Illumina clonal caller selected after milestones 1/2.
- Review selection behavior stays, but its generator consumes query difference
  TSV directly with no crosstab, even as an intermediate. Review products are
  query-only; future reference summaries are [#9](https://github.com/jonjoet/schav/issues/9).
  Retained VCF/donor products, JBrowse 4.3, opening defaults and output directories
  are now specified. The donor GFF/annotation opening exception refines the older
  summaries-only wording; read-detail tracks remain closed.
- Circular arithmetic is fixed at shift `floor(L/2)` with original ownership
  `[floor(L/4), floor(3L/4))` and exact complementary rotated ownership. Do not
  substitute the one-base-different historical fixture interval.
- Specific small checks and agent Playwright inspections are now mandatory;
  real-data runs require a user decision each time and remain infrequent.

The older record is retained intact as decision history, not a current checklist
of unresolved questions. Quality/counting policy, the 16-case matrix, parked VCF
design and deferrals #7/#8 remain in force. No task derivation or implementation.

Recorded by GPT-6 Astra (`gpt-6-astra`) from [the user's full feedback](2026-10-13-user-architecture-feedback.md), including paper-informed comments. **For user review; discussion only, no pipeline implementation.** Explicit directions supersede conflicting earlier notes; tentative wording stays tentative. The same Opus 5.5 HTML author [reviewed the draft read-only](../reviews/2026-10-13-opus-record-review.md); its clarifications are incorporated. Sections 1–3 are the discussion record; section 4 supplies code/research references.

Updated after the user's follow-up review, also preserved verbatim. Opus's initial review
predates that follow-up. See the [proposed discussion order](planning-index.md);
the generic-reference direction and observed-only use case are now accepted. The
user wants the option to collect observed-only samples in one bundle; table details
remain open. Coverage/composition/call defaults are clarified. A second Opus
review at the output boundary is summarized below.

## 1. Inputs and identity

- **Reference group — accepted v1 direction:** a group with an external reference has one generic reference FASTA, optional reference GFF and one optional donor FASTA/GFF. Donors belong to the whole group and help define identity. Different donor files mean different groups even with the same reference; one multifasta may contain multiple donor molecules. A transformation is the useful analogy, including for other applications. Group identity is distinct from sequence identity. Observed-only groups may omit the external reference, as described below.
- **Cardinality:** multiple samples per group and multiple files per sample. Working preference: allow the same sample to be assigned to several groups.
- **Read input granularity — user direction:** keep ONT and Illumina inputs separate, without adding a separate read-set layer/table. One read input is one FASTQ, except paired Illumina uses R1/R2. Users must combine other FASTQ parts before supplying them; SCHAV does not aggregate arbitrary file lists into read sets. This replaces the assistant's proposed extra read-set identity layer. It does not establish a one-input-per-technology limit for a sample, or settle Illumina release timing.
- **Input-file row layout — accepted working design, 2026-10-14:** columns are Sample, Type, Technology, File and Mate file. A read row contains one FASTQ or an Illumina R1/R2 pair; assembly and annotation each have their own row, with technology/mate blank. Example: sample A has ONT reads in `A_ont.fastq.gz`, Illumina reads in `A_R1.fastq.gz` + `A_R2.fastq.gz`, assembly `A.fasta` and annotation `A.gff`. Exact machine-readable spelling and validation still need specification.
- **Observed assembly cardinality — standing scope rule, 2026-10-14:** at most one observed assembly FASTA and its optional matching GFF per sample; multiple contigs in that FASTA are allowed. User explicitly extends this beyond v1: comparing competing assemblies of one sample is outside this pipeline's intended applications. Assembly remains optional for reference-plus-reads cases; this rule does not require one for every sample.
- **Reference roles — resolved for v1:** after compaction the user accepted the generic reference input and said parent/expected need not be specified because SCHAV is not judging differences as wanted or unwanted. This supersedes the earlier dual-role proposal and the assistant's optional role-metadata suggestion. An intended plasmid/amplicon sequence uses the same reference input. Later columns for one expected sequence per group are an extension direction, not a v1 requirement; three-way comparison remains deferred in #3.
- **Extension assessment (assistant):** adding optional expected FASTA/GFF columns should be a small input-schema change if group IDs remain independent of FASTA identity and artifacts identify their coordinate sequence. Extra comparisons, coordinate relationships and browser organization require later design; adding columns alone does not implement them. No need to reserve empty expected columns or implement dual-role execution now.
- **Bundle preference:** one JBrowse bundle per reference group, originally expressed as donor × parent/expected (“×” does not prescribe automatic Cartesian expansion). For observed-only, the user wants the option to put multiple samples in one bundle even though each sample serves as its own reference. Sharing a bundle does not imply sharing a coordinate sequence.
- **Observed-only — accepted use case:** supply each sample's observed assembly, optional annotations and reads; align its reads to its own assembly and calculate coverage, composition and calls. No external-reference assembly comparison. The user confirmed this case and requested the shared-bundle option above; exact presentation and input syntax are not yet selected.
- **Table representation — working agreement:** the user answered “Yeah, I think so” to a named group without an external reference for observed-only samples. Generalize refs to groups; sample assignments determine membership in the shared bundle, with each sample contributing its own assembly and tracks. No fifth table is needed for this model. Exact missing-reference syntax, validation and donor handling in this case remain open. Assistant consequence: preserve sample/assembly identity on outputs; bundle membership does not imply all-to-all read alignments or a shared coordinate axis.
- **Working four-table design** (reference content updated to the accepted direction; column names, identifiers and validation remain open):

| Table | Proposed contents |
| --- | --- |
| Groups (formerly refs): one group per row | One generic reference FASTA, optional reference GFF, optional donor FASTA/GFF. External reference may be absent for observed-only groups. Explicit `reference_topology` when a reference is supplied. No separate expected input or parent/expected label in v1. |
| Samples: assignments | `sample`, `group` (formerly `ref`); repeated sample with different group allowed. Final column names open. |
| Input files | Sample, Type, Technology, File, Mate file; add `topology` on observed assembly rows (accepted 2026-10-16), blank for reads/annotations. One FASTQ or one pair per read row; assembly and annotation on separate rows. User precombines other FASTQ parts. No separate read-set table. At most one observed assembly and optional matching GFF per sample. |
| Optional contig topology table — deferred | Later per-contig overrides for reference/observed FASTAs. Initial interface declares one topology per FASTA; internal metadata is already per-contig. |

**Earlier topology discussion (superseded by the agreement below):** per-contig handling was reopened, especially for yeast carrying a plasmid. The initial table proposal covered reference sequences; subsequent discussion extended the design to observed assemblies.

**Earlier topology proposal:** a default topology per FASTA
plus optional per-contig overrides, covering both external references and observed
assemblies. Establish whether mixed linear/circular assemblies (e.g. yeast with
plasmids) are needed in the first useful release before choosing the detailed
metadata representation. The following agreement resolves the mixed-case timing.

**Deferring mixed topology — working agreement, 2026-10-14:** after the assistant's
recommendation below, the user replied “Great, thanks. What's next?” Proceed with
mixed linear/circular FASTAs deferred initially and these architectural boundaries:

- Initially accept one declared topology per reference or observed FASTA, expanded
  internally into per-contig metadata keyed by assembly identity and contig ID.
  This is not a single topology for the entire run or bundle.
- Coordinate transformations/ownership use each contig's length and topology;
  linear contigs have an identity transform, circular contigs have their own
  rotation metadata. Outputs remain tied to their original assembly coordinates.
- Per-contig metadata does not imply independent alignment against each contig.
  Preserve the full target assembly as the mapping context; later mixed support
  must account for competition among chromosome/plasmid mappings and avoid
  duplicate linear evidence across frames.

Defer the user-facing per-contig override table and mixed-case support/acceptance
tests. Later work adds overrides and exercises mixed targets through mapping,
counts, callers and display; it is not merely relaxing validation. This should
bound the extension rather than require a new group/sample model. It is an
architectural direction, not an effort guarantee or new validation claim;
the existing circular research did not establish general caller/event handling.
Topology declarations were resolved in the following exchange; detailed schema
validation remains to be specified.

**Explicit topology declarations — accepted, 2026-10-16:** require `linear` or
`circular` for each supplied reference and observed assembly FASTA. Use
`reference_topology` in the groups table and `topology` on the observed assembly's
input-file row; leave the latter blank on read and annotation rows. Each value
applies to every contig in that FASTA. Observed topology is declared independently,
not inherited from the reference: an observed assembly may contain linear fragments
of a circular reference. No implicit linear default. The table declarations are
authoritative; automatic extraction from GFF, FASTA headers or vendor YAML is
deferred. An external importer could populate these same fields later.
Reason: omitted topology can change analysis and sequence-end filtering while
leaving plausible-looking results. Mixed topology and per-contig overrides remain
deferred; internal per-contig metadata remains required. This exchange concerned
reference and observed assemblies, not a new donor-topology contract.
The user replied: “I agree with you. Good thinking”. Documentation only at
SCHAV `cd2c8bf92d5132c1f175345b22bd02a9e835a56d` plus local planning edits.

**Earlier next step (subsequent decisions below supersede this checkpoint):** apply the existing half-rotation/quarter-ownership direction
to coverage and composition in original coordinates, then address caller events,
retained BAMs and origin-crossing assembly/donor alignments separately. Detailed
ownership arithmetic and event handling are still open; no new algorithm is
accepted by the topology declaration decision.

**Double-counting question and GATK comparison — discussion, 2026-10-16:** the user
asked whether selecting counts from two frames double-counts reads and how GATK
handles shifted-reference coverage. The assistant's explanation: the same read
can contribute at different positions through both frames, but selecting one
complete row per original position avoids adding both frames' depth at that
position. This is per-position ownership, not unique-read counting across the
genome. It does not by itself resolve overlapping mates/supplementary alignments,
multi-lap ONT reads or inconsistent placements between frames (the same query
bases could contribute at different loci). Those policies remain open.

Read-only source check of Broad's public `master` WDLs on 2026-10-16:
[MitochondriaPipeline.wdl, CoverageAtEveryBase](https://github.com/broadinstitute/gatk/blob/master/scripts/mitochondria_m2_wdl/MitochondriaPipeline.wdl)
uses Picard CollectHsMetrics on non-control-region intervals from the original
BAM and control-region intervals from the shifted BAM, translates shifted
positions back and concatenates the complementary rows. It does not sum the two
depth estimates at a locus. The code is specific to human chrM and an 8000-base
shift, not generic half-rotation/quarter ownership.
[AlignAndCall.wdl](https://github.com/broadinstitute/gatk/blob/master/scripts/mitochondria_m2_wdl/AlignAndCall.wdl)
separately computes headline mean/median coverage with CollectWgsMetrics on the
original-reference BAM only; these are distinct from the combined per-base table.
This supports the regional-selection principle, not general SCHAV correctness or
a new tool choice. No runtime verification; public branch URLs are unpinned.
SCHAV examined at `cd2c8bf92d5132c1f175345b22bd02a9e835a56d` plus local planning
edits. The user's question is not acceptance of the detailed count policy.

**User clarification — 2026-10-16:** the concern is specifically one query/read
position receiving coverage credit at two different original-reference positions
because the read aligns differently between rotations. It is not ordinary coverage
of multiple positions by a read, mate overlap or multiple ONT laps. The assistant's
initial explanation addressed the broader question rather than this precise case.
Reference-position ownership cannot prevent it: if query base q maps to A in one
frame and B in the other, and each destination is owned by its respective frame,
both contributions survive. Conversely, both may be discarded if neither
destination is owned by the frame placing it there. This is a reasoning example,
not a measured incidence in the research fixture. The inspected GATK coverage
combination step has no read/query-position reconciliation across frames; regional
selection alone offers no guarantee against this case. At this clarification,
acceptance versus reconciliation remained open; the following decision resolves
the immediate scope.

**Accepted limitation; analysis deferred — 2026-10-16:** accept inconsistent
cross-frame placement effects for now and continue with the circular count-selection
direction. At the user's request, [issue #7](https://github.com/jonjoet/schav/issues/7)
records later analysis with both our test data and real data: quantify duplicated
or lost query-base contributions and effects on coverage/composition, then assess
whether correction is warranted. This is not a v1 prerequisite and does not
require a reconciliation mechanism now. It does not settle the remaining count
filters, general ownership arithmetic, caller/event handling or BAM representation.

**Opus ownership-boundary evidence review — 2026-10-16:** existing tests deliberately
place adjacent substitution pairs across both ownership switches and check local
cross-frame agreement and per-base counts. They provide partial evidence, not
caller-event validation: no caller ran, and no indel/complex event was planted at a
switch. The observed ONT indel signal is at an artificial cut, not an ownership
switch. See the [durable evidence audit and exact source anchors](../research/2026-10-10-circular-reference-findings.md#ownership-boundary-evidence-audit--2026-10-16).
Normalization, event selection/loss/duplication and VCF lifting remain open.
The parent's proposal to call each frame separately, select events and translate
back remains a proposal; the existing midpoint diagnostic does not settle its
ownership rule. Opus suggested an existing-BAM caller probe and a separate indel
fixture as possible later checks; neither was run or authorized here.

**User-proposed initial event rule — 2026-10-16, Opus review requested:** a
boundary-spanning call follows its 5′-most base: keep the whole call from the frame
owning the half containing that base. User wants to plan a sensible initial
implementation, then test/refine later rather than require more research first.
This does not authorize implementation in this documentation discussion. Parent
interprets this as a reference-direction start position, not read/gene strand;
VCF padding anchor versus first affected base and normalization order were raised
for a minimal operational definition. The POS convention is accepted below;
other implementation details remain as qualified in the review.

**Opus assessment — 2026-10-16 (POS convention subsequently accepted below):**
the rule is a reasonable simple starting approach; apply it to every record and
keep the whole event. Use caller-emitted VCF `POS` in the calling frame, map that
single position to original coordinates, and retain the record only if that frame
owns the position. Reference forward direction determines the start, not read or
gene strand. Do not take the minimum of all translated span coordinates: an
origin-wrapping event could then acquire the wrong start.
Opus recommends no extra normalization before initial selection; if added later,
its ordering must be specified consistently. Retained records are then translated,
REF-checked against the original FASTA, sorted and indexed. These are proposed
implementation conventions, not completed behavior.

The clarification was whether the start includes the VCF padding/anchor
base, rather than the first altered base. Parent checked the
[VCF 4.5 specification, section 1.6.1](https://samtools.github.io/hts-specs/VCFv4.5.pdf):
`POS` identifies the first REF base; simple indels usually include the preceding
unchanged base (with a position-1 exception), and complex alleles may also be padded.
Using `POS` gives a uniform record-level convention, including multiallelic records.

This rule does not guarantee one final representation of each biological event:
different anchors or MNP-versus-SNP representations between frames can leave losses
or duplicates. Their frequency is unmeasured; the benign substitution fixture is
not evidence that they are rare generally. Opus sees no blocker to selecting this
initial approach and testing later. Suggested later checks: existing join pairs,
origin-crossing cluster, indels with anchors adjacent to switches, and repeat-driven
anchor shifts. Origin-crossing VCF representation remains an implementation design
item; no silent-dropping policy is proposed. No tests or implementation performed.

**Reported POS ownership — accepted initial rule, 2026-10-16:** the user replied
“Reported POS sounds good to me”. Use the caller-reported `POS`, including any
padding base, as the ownership anchor. Translate that position from the calling
frame to the original reference coordinates; retain the whole record only from
the frame owning that position. Apply this to all calls, including those spanning
an ownership switch; do not split an event there. This settles the initial anchor
rule, not a guarantee against losses/duplicates from different representations
between frames. Build the initial approach and test/refine later when implementation
is authorized; no additional up-front experiment is required for this decision.
Detailed normalization/liftover mechanics and origin-crossing representation
still need implementation planning. Bundle frame inclusion is resolved below.

**Read-alignment frames in the bundle — accepted, 2026-10-16:** include only the
original-frame read alignments by default. Offer an option to add the rotated-frame
alignments; enabling it also includes the corresponding rotated reference sequence
as its own coordinate assembly. This applies to circular read-alignment targets,
whether group reference or observed assembly. The option controls bundle inclusion,
not the two-frame analysis. It does not request a stitched BAM. Read-BAM tracks
remain initially closed under the summary-only opening rule. Coordinate ownership
of calculated coverage/composition/calls remains as agreed. This exchange does not
specify additional rotated-frame summary products or change external-file retention.

**Origin-crossing formats — specification check, 2026-10-16:** user asked whether
VCF supports circular wrapping as GFF does. The
[GFF3 specification](https://github.com/The-Sequence-Ontology/Specifications/blob/master/gff3.md)
explicitly allows end coordinates beyond sequence length for origin-crossing
features (end = wrapped end + sequence length). The
[VCF 4.5 specification](https://samtools.github.io/hts-specs/VCFv4.5.pdf), sections
1.6.1 and 5.4, provides no equivalent automatic circular wrap for an ordinary
literal REF/ALT record. It does support breakend records for adjacencies, including
an explicit circular-adjacency example in section 5.4.2. Thus “VCF cannot represent
circular events” would be too broad; ordinary short-variant lifting cannot simply
reuse GFF's beyond-length interval convention. Breakend conversion and downstream
display support are separate work, not accepted requirements. Keeping a native
record in rotated coordinates is another possible representation, not a decision
to include rotated calls/reference by default. Original-coordinate origin-crossing
call representation remains open; reported-POS ownership remains settled.

**Circular-adjacency direction and GATK clarification — 2026-10-16:** user wants
to work out circular adjacencies for origin-crossing calls, then asked for GATK's
approach to be explained. Investigation timing was subsequently deferred below;
no detailed BND conversion or display contract is selected yet.
The exact quarter-ownership partition belongs to our research approach, not
GATK's mitochondrial workflow. GATK shares the broader two-alignments plus
complementary-regions pattern.

The inspected [AlignAndCall.wdl](https://github.com/broadinstitute/gatk/blob/master/scripts/mitochondria_m2_wdl/AlignAndCall.wdl)
calls Mutect2 on original human chrM positions 576–16024 and shifted positions
8025–9144. With its 8000-base shift of the 16569-base reference, the latter maps
to original 16025–16569 and 1–575: the control region across the original origin.
Thus most sequence uses the original alignment; only the origin-containing control
region uses the shifted alignment. It uses Picard LiftoverVcf followed by MergeVcfs,
with a rejected-record VCF output, and has no BND conversion step. These source
reads do not establish successful lifting of an event whose REF crosses the
original origin. Its [per-base coverage task](https://github.com/broadinstitute/gatk/blob/master/scripts/mitochondria_m2_wdl/MitochondriaPipeline.wdl)
similarly joins complementary-region rows. Our equal-quarter rule is a generic
partition without a human mitochondrial control-region definition. No decision
to change that rule or the bundle defaults follows from this comparison.

**Circular-adjacency design deferred until the relevant implementation stage —
accepted, 2026-10-16:** the user explicitly says not to work out VCF circular
adjacencies now. Record their representation as a design task that must be resolved
before implementing the origin-crossing call-output portion of the project.
This supersedes the immediate-investigation direction above. It does not defer
the capability beyond v1, require resolving it before unrelated work, or choose
an encoding. Continue the overall architecture discussion without further
circular-adjacency investigation at this stage.

**Compaction checkpoint — 2026-10-16:** next discuss circular assembly and donor
alignments (NucDiff, combined assembly BAM, multisample synteny, donor placements).
The user has not selected their origin-crossing mechanics. Preserve existing
output choices and the accepted circular bypass for sequence-end filtering.
Do not apply read count/caller ownership to assembly alignment without discussion.
Exact restart instructions and checkout state are in the handoff linked by the
planning index. All work remains documentation; no review is pending.

**Circular assembly/donor discussion resumed — proposal, 2026-10-16:** preserve
the supplied reference and observed origins as the public coordinate systems.
An origin-crossing alignment may appear as pieces at opposite ends of a linear
view; that alone should not imply a biological rearrangement or incomplete donor
placement. Proposed first presentation contract: permit this split display while
retaining the relationship between pieces. Whether/how to recognize circular
continuity in comparison and donor summaries remains to design; this is not a
claim that existing gcev already does so. Pending user question: is split display
acceptable, rather than requiring automatic reorientation to make one continuous
row? Internal alignment methods remain open; do not automatically apply read
quarter ownership to assembly blocks or donor chains. No VCF-adjacency research.

Source check: clean gcev `002b0aa33199058f212de172afe1ae3855ae1049`, read-only,
against SCHAV `cd2c8bf92d5132c1f175345b22bd02a9e835a56d` plus planning edits.
`subworkflows/local/structural_comparison.nf` and `modules/local/nucdiff/main.nf`
pass supplied target/query FASTAs directly to NucDiff 2.0.3.
`modules/local/donor_align/main.nf` directly aligns donors with minimap2 `asm5`,
retaining secondary/supplementary evidence; neither inspected path adds a rotation
step. README's donor section and `bin/prepare_donor_reference.py` restrict donor
molecules to linear sequences. That existing restriction is separate from placing
a linear donor across a circular target's origin; SCHAV donor-topology scope is
not newly decided here. No runtime test or general circular-correctness claim.

**Arbitrary-origin plasmids — user constraint and delegated research, 2026-10-16:**
the user does not want users to pre-rotate Plasmidsaurus plasmid assemblies or to
add dnaapler to SCHAV. They asked whether nucmer/NucDiff, MAFFT or alternatives
can handle rotation. Their expectation of dnaA-oriented circular chromosomes is
context, not a newly mandated validation rule. The split-display proposal above
remains unanswered. Opus 5.5 high and Astra high completed read-only research;
no tools were run on sequence data, installed or selected for implementation.

- **Nucmer/NucDiff:** no native rotation option found. Nucmer can supply linear
  alignment blocks in supplied coordinates, rather than a reoriented sequence.
  NucDiff's paper describes recognizing a changed circular start, and its source
  contains `circular_genome_start`. However, Opus inferred that a pure two-block
  rotation may follow the reshuffling branch instead. Exact classification is
  untested; do not promote the review's categorical opening to a demonstrated
  failure. Sources: [MUMmer manual](https://mummer4.github.io/manual/manual.html),
  [NucDiff paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC5508607/),
  [NucDiff source](https://github.com/uio-cels/NucDiff/blob/master/nucdiff/class_nucmer.py)
  (`circular_genome_start` near lines 555–651; reshuffling near 953–1016;
  `FIND_MISJOIN_GROUP` near 1906–1932 in the inspected public master).
  gcev at clean `002b0aa` assumes ASAT-scaffolded/reoriented inputs (README),
  and pins NucDiff 2.0.3; actual container MUMmer version was not checked.
- **MAFFT:** its [direction options](https://mafft.cbrc.jp/alignment/software/adjustdirection.html)
  reverse-complement sequences, not cyclically rotate them. It is not a direct
  solution to arbitrary cuts. [CSC](https://github.com/solonas13/csc) finds a
  pairwise relative rotation; [MARS](https://github.com/lorrainea/MARS) produces
  rotated ungapped sequences for subsequent alignment. Neither supplies the full
  SCHAV difference/BAM workflow; current build compatibility was not checked.
- **Candidates, not decisions:** infer an offset/orientation from an initial
  alignment, internally rotate the observed circular contig relative to its
  reference, then compare and map outputs back; or use a doubled circular target
  for BAM placement (including linear donors crossing its origin), as in
  [Ryan Wick's assembly assessment method](https://rrwick.github.io/2023/05/15/short-read-polishing-short-read-assemblies.html).
  These need no biological marker or user preprocessing. Neither alone solves
  every output: offset/strand conversion, ambiguous repeats, contig matching,
  differences at the remaining cut, and duplicate computational copies need care.
  Assembly alignment conversion is distinct from parked VCF-adjacency design.
  Parent's provisional preference is to retain the existing comparison tools
  and handle relative origins internally, rather than add MAFFT. No algorithm,
  new display contract or experiment is approved by this research.

**User scope correction and unchanged-origin display — 2026-10-16:** do not
design special donor-origin alignment handling: the user expects dnaA
standardization to keep that case out of their actual donor use. This supersedes
the donor-doubling candidate above, without adding input validation or changing
ordinary donor placement. They ask what happens if assembly-origin correction
is omitted, by default or option; neither choice is accepted yet.
Illustrative expectation, not a rendered test: identical nonrepetitive circular
sequences written `ABCDEF` and `DEFABC` can align as two same-direction blocks.
Synteny links connect opposite portions of the two coordinate axes; the combined
assembly BAM can place both pieces along the reference, potentially on separate
display rows. A pure rotation need not create SNP mismatches or missing coverage
if both blocks align fully and are included. Small/repetitive pieces and cut-adjacent
differences can align less cleanly. NucDiff structural labels at the cut remain
the specific untested caveat from the review, not proof that the overall alignment
is unusable. No rotation option, new experiment or special correction selected.

**Assembly query rotation deferred — accepted, 2026-10-16:** “Lets skip it for
now and leave an issue noting we should address it later.” Keep supplied assembly
origins for the initial implementation; no internal query rotation or rotation
option is required now. Accept split alignments and possible origin-related
structural labels as discussed. [Issue #8](https://github.com/jonjoet/schav/issues/8)
records later assessment and potential correction, including NucDiff behavior,
relative offset/orientation selection and restoration of original coordinates.
This supersedes the parent's provisional rotation preference; it does not require
user preprocessing, add dnaapler, or change circular read analysis. Special donor
origin handling remains excluded. VCF-adjacency design remains a separate parked
dependency. Documentation/issue only at SCHAV `cd2c8bf` plus local edits.

**PR17 alignment baseline — source inspection, 2026-10-16:** read preserved
quickalign `426a4fd8e8a72556868fd9bb67f3999ab9c55cdb` via `git show`, without
checkout changes or runtime tests (main clean at `7e66592`). ONT uses minimap2
`map-ont`; Illumina still uses BWA-MEM2, predating SCHAV's selected `sr -B4`.
`modules/local/mosdepth/main.nf`, `samtools/composition_pileup/main.nf` and
`samtools/calling_input/main.nf` all exclude flags 1796 and retain supplementary
records. Coverage has no added MQ/BQ threshold; composition and FreeBayes default
to MQ20/BQ20. Coverage uses mosdepth mate-overlap correction; composition uses
htslib proper-pair adjustment with anomalous pairs admitted and BAQ off; caller
overlaps follow native FreeBayes behavior. The full BAM is preserved and analysis
does not use sampled display BAMs. PR17 README lines 528–558 records that these
are alignment observations, not unique molecule counts. These are source findings,
not wholesale adoption of PR17 settings.

**Alignment inclusion — accepted, 2026-10-16:** retain the proposed PR17 policy:
exclude unmapped, secondary, QC-failed and duplicate-marked records (mask 1796)
from coverage/composition and, at this point in the discussion, caller-input filtering
(the later full-BAM clarification below supersedes that caller-input wording); keep supplementary
alignments and preserve the full BAM. Excluding marked duplicates does not add a
duplicate-marking process. Caller-native processing remains a separate concern.
User clarification: rotation ownership makes artificial-origin split reads no
longer the motivating issue, at least for Illumina. For ordinary short reads the
owning frame places the locus away from its artificial cut; supplementary pieces
can still contain evidence of other split alignments. This is not a guarantee for
every read length/contig size or unique-molecule counting. Quality thresholds,
mate-overlap policy, coverage/composition consistency and denominators remain
separate open decisions; the user's acceptance does not settle them.

**Quality-filter evidence audit — Opus 5.5 high, 2026-10-16:** requested by the
user before deciding whether to retain PR17's MQ20/BQ20 versus broader coverage.
Read-only review of PR17 `426a4fd8`, clean quickalign main `7e66592`, and historical
runs identifying clean `a2863b5`; no new tests. Reviewer found cited artifacts
present. These are historical evidence, not acceptance of current SCHAV code.

- Composition fixtures exercise MQ19/20 and BQ19/20 boundaries, deletion-quality
  filtering and proper-mate overlap adjustment. PR17 paths:
  `tests/lib/make_composition.py:111-116,172`, `tests/composition.sh:84-86`,
  `tests/integration/check_composition.py:172-227`. FreeBayes synthetic tests run
  the caller and exercise the MQ prefilter, but BQ20 is only command-checked:
  all fixture bases are Q40 (`tests/lib/make_mixed_caller.py:110-116`,
  `tests/integration/check_mixed_caller.py:125-126,301-302`).
- Circular research used error-free Q40 reads apart from controls. Its K5 quality
  controls passed, showing thresholds/overlap adjustment affect composition while
  mosdepth stays unchanged. This checks mechanics, not optimal thresholds.
  Method: `/home/qbk/qbk-code/tmp/quickalign/20261010T110629Z-circle-execution-readiness-2172049/plan-v5/METHOD_PACKET.md`
  (quality controls and mpileup policy); generator sets quality `I` (Q40).
- One historical 20/20-versus-0/0 comparison exists:
  `/home/qbk/qbk-code/tmp/quickalign/20261009T032003Z-rotation-stitch-composition/tester/execution-01/REPORT.v2.md`
  (lines 57,81,357,1077–1078). Differences reflect MQ filtering and mate-overlap
  handling; Q40 planted-site observations do not evaluate BQ choice. BQ0 also
  retains the zero-quality mate observations normally suppressed, so this is
  not a clean quality-threshold comparison. No caller ran in that experiment.
  Durable background: quickalign `.polly/rotation-stitch-results-2026-10-09.md`.
- No real-data threshold comparison found; no evidence calibrates BQ20 for real
  ONT reads or establishes 20/20 as optimal. Coverage, composition depth and
  caller DP remain distinct quantities. Shared thresholds alone would not make
  them equal because their counting/overlap semantics differ.

Reviewer's suggestion: broad coverage plus filtered composition is defensible;
20/20 could be inherited as configurable starting values, explicitly not validated.
Later real-data checks and a caller BQ-boundary fixture could inform refinement.
Parent clarification: a threshold comparison should keep mate-overlap treatment
fixed (or report its change separately), rather than treat raw 0/0 as an equivalent
baseline. These remain proposals, not new requirements or prerequisites. Quality
thresholds and coverage/composition consistency are still awaiting user choice.

**Clair3 defaults — Astra high read-only review, 2026-10-16:** user requested a
separate worker to investigate caller defaults before choosing quality filtering.
Inspected v2.0.3 commit `81b680f43fd4c9f7ff158f90250d58df052ef53b`; relevant code
matches inspected main `eb625c7697df7e1af81071ad4c7adec3acbc0538`. Documentation
advertises v2.0.4, but the reviewer found v2.0.3 as the latest published tag;
these findings are tied to the inspected source, not a SCHAV version selection.

- Standard runner uses MAPQ minimum 5, clamping lower requested values to 5
  ([runner](https://github.com/HKU-BAL/Clair3/blob/81b680f43fd4c9f7ff158f90250d58df052ef53b/run_clair3.py#L421-L426)).
  Internal MAPQ20 haplotag eligibility is separate from tensor inclusion.
- No runner-wide BQ20 cutoff for default ONT calling: C pileup counts without a
  BQ filter; full alignment encodes BQ as a feature (cap 40, scaled to 0–100).
  Lower-level `minBQ` default 0 is not applied as a filter by those C paths.
  Illumina uses a Python fallback with different plumbing. Sources:
  [pileup](https://github.com/HKU-BAL/Clair3/blob/81b680f43fd4c9f7ff158f90250d58df052ef53b/src/clair3_pileup.c#L142),
  [full alignment](https://github.com/HKU-BAL/Clair3/blob/81b680f43fd4c9f7ff158f90250d58df052ef53b/src/clair3_full_alignment_dwell.c#L665-L670).
- Native supplementary filtering differs from SCHAV's input mask: C pileup
  excludes 3844 (unmapped, secondary, supplementary, QC-fail, duplicate);
  C full alignment excludes 2316 (unmapped, mate-unmapped, secondary,
  supplementary) and deduplicates read names. Sources:
  [pileup mask](https://github.com/HKU-BAL/Clair3/blob/81b680f43fd4c9f7ff158f90250d58df052ef53b/src/medaka_bamiter.c#L24-L28),
  [full-alignment mask](https://github.com/HKU-BAL/Clair3/blob/81b680f43fd4c9f7ff158f90250d58df052ef53b/src/clair3_full_alignment_dwell.h#L26-L27).
  Keeping supplementary records upstream does not force their use inside Clair3.
- Candidate defaults (coverage 2, SNP AF .08, ONT indel AF .15), stage-selection
  proportions and final variant QUAL labeling are separate controls, not BQ/MQ
  filters. Runner QUAL defaults to 2; final merge labels QUAL <=2 LowQual
  ([merge](https://github.com/HKU-BAL/Clair3/blob/81b680f43fd4c9f7ff158f90250d58df052ef53b/preprocess/MergeVcf.py#L49-L57));
  intermediate code has a different equality boundary.

Implication/proposal: do not impose PR17's 20/20 globally on Clair3; retain
caller-specific native quality handling as the initial candidate design.
MAPQ20 prefiltering would remove reads Clair3 ordinarily uses, and zeroing low
BQs would not implement base exclusion in its default C path. This does not
establish optimal accuracy or change the accepted common input flag policy.
No SCHAV quality policy is accepted yet; no tests or implementation performed.

**Full BAM input; analysis-specific filtering — accepted clarification,
2026-10-16:** after the Clair3-default review, the user said “right - i see no
reason to filter the bams!” Keep the full alignment BAM as the shared input to
coverage, composition and callers; do not create a prefiltered caller BAM or impose
one global quality cutoff. Each consumer applies its own filtering during analysis.
This supersedes the earlier common caller-input filtering wording and the implied
port of PR17's filtered calling BAM. The accepted coverage/composition flag policy
remains a calculation rule, not removal of records from the BAM; caller-native
rules can differ, including Clair3's supplementary exclusion. Exact composition
quality thresholds and caller overrides remain open. No implementation performed.

**Quality policy — accepted from user's side conversation and corrected below,
2026-10-16:** the table reflects the latest correction.

| Consumer | Minimum MAPQ | Minimum BQ / behavior |
| --- | --- | --- |
| FreeBayes | 1, native default | 0, native default |
| Composition | 1 | 1 |
| Clair3, ONT only | 5, native default | No BQ exclusion in default ONT path; “BQ0” shorthand, not a global runner switch |

No BAM filtering or modification to implement these policies: configure each
downstream application separately. This supersedes the parent's 20/20 proposal
and subsequent MAPQ5/BQ0 proposal for composition/FreeBayes. Clair3 receives no
Illumina inputs in the chosen design; Illumina clonal caller remains undecided.
The user's BQ1 rationale is avoiding double counting overlapping Illumina mates.
Technical qualification: this preserves mpileup's suppression of zeroed
observations in eligible proper-pair overlaps; anomalous pairs and FreeBayes's
native overlap handling remain distinct. BQ1 alone is not evidence of universal
mate deduplication. Sources already checked: FreeBayes v1.3.10
[defaults](https://github.com/freebayes/freebayes/blob/v1.3.10/src/Parameters.cpp#L456-L457),
[samtools overlap semantics](https://www.htslib.org/doc/1.22/samtools-mpileup.html),
and versioned Clair3 review above. No new thresholds for coverage, allele
fractions, candidate depth or final variant quality are implied. This is an
initial policy decision, not a claim that accuracy has been validated.

**Correction to FreeBayes BQ — 2026-10-16:** the user recognized that zeroing
overlapping mate observations belongs to mpileup, not a universal BAM convention.
Leave FreeBayes and Clair3 at their native quality defaults; only composition
uses MAPQ1/BQ1. This explicitly replaces the preceding side-conversation choice
of FreeBayes BQ1. Composition is intended to be permissive while preserving
mpileup's overlap suppression for eligible proper pairs. Anomalous-pair behavior
remains as qualified above. “Defaults” in this exchange concerns quality handling,
not a reversal of the selected FreeBayes pooled-continuous mode or other analysis
choices. No BAM filtering or modification; application-specific settings only.

**Composition denominator and missing values — accepted, 2026-10-16:** user
replied “This all sounds fine” to retaining PR17's A+C+G+T denominator with the
accepted MAPQ1/BQ1 settings. Sum forward and reverse counts for each base when
calculating fractions; retain strand-specific counts in the external table.
Ambiguous observations (N and other ambiguity codes), deletions and reference
skips remain separately represented in the table but are excluded from the
denominator. Ambiguity codes share the ambiguous-base category. Inserted bases
do not enter these reference-position base fractions; no new indel display.
Zero usable A/C/G/T depth produces missing fractions, not zero non-reference
fraction, while retaining the position and its counts. Where the reference base
itself is ambiguous, retain A/C/G/T composition but leave reference/non-reference
fractions undefined. This last convention extends the PR17 base-fraction products
to SCHAV's overview. Composition's supporting depth is A+C+G+T, distinct from
coverage and caller DP. Example: at reference A, 80 A + 10 G + 5 N + 5 deletion
observations yields denominator 90, reference 80/90 and non-reference 10/90.
These are base-observation fractions, not fractions of unchanged molecules.
Source rechecked read-only: PR17 `426a4fd8e8a72556868fd9bb67f3999ab9c55cdb`,
`bin/qa_composition.py` (`observation_counts` and `summarize` counting loop).
SCHAV remains at `cd2c8bf` plus documentation edits; no implementation/tests.

**Coverage choice — accepted, 2026-10-16:** retain quickalign's
mosdepth coverage behavior without an added MAPQ/BQ cutoff, using the already
accepted flag exclusions. This includes MAPQ0 alignments in coverage while they
are excluded from composition at MAPQ1. Keep coverage as broad alignment depth
and composition depth as the support for base fractions; do not imply they match.
PR17 `modules/local/mosdepth/main.nf` was rechecked at `426a4fd8`: the command
sets `--flag 1796` and threads, with no added quality threshold. Remaining
mate-overlap/counting conventions are still to discuss separately.

**Opus coverage advice — read-only review, 2026-10-16; subsequently accepted:**
the existing Opus 5.5 high quality-evidence reviewer recommends retaining MAPQ0
in coverage. Excluding ambiguous placements can make repeated sequence look
uncovered; including them preserves broad alignment depth, but does not establish
per-copy coverage because placement among copies may be arbitrary. MAPQ1 would
not establish unique mapping either. Coverage versus composition depth can reveal
differences in usable evidence, but is not a specific ambiguity measure: quality,
base categories and mate-overlap handling also differ. No extra track proposed.
Parent agrees with this recommendation, not with interpreting depth differences
as a diagnostic on their own. Source: PR17 `426a4fd8`, mosdepth module and
`bin/qa_bundle.py:38-42`; quickalign main clean `7e66592`; SCHAV dirty `cd2c8bf`.
Reviewer recalled cross-frame repeat effects from earlier research without
rechecking raw artifacts; no numerical results are adopted as fresh evidence.
That limitation remains covered by #7. No edits/tests by reviewer. User replied
“Alright, this makes sense to me”, accepting coverage with MAPQ0 included and no
added base-quality cutoff. Remaining overlap/counting conventions are separate.

**Remaining counting conventions — accepted across the exchanges below:** carry
over PR17's native mosdepth overlap correction for coverage and mpileup's eligible
proper-pair overlap adjustment for composition, without custom mate reconciliation.
Retain mapped reads from anomalous pairs for composition (`-A`), accepting that
those overlaps may contribute twice. Keep composition uncapped (`-d 0`) and BAQ
disabled (`-B`, no extra alignment-based base-quality adjustment). These choices
preserve the inspected PR17 composition command apart from the already accepted
MAPQ1/BQ1 change. They do not impose these settings on either caller, establish
unique-molecule counting, or alter BAMs. Source: PR17 `426a4fd8`,
`modules/local/samtools/composition_pileup/main.nf` and mosdepth module.

**Counting follow-up — 2026-10-16:** user replied “All sounds good, but I don't
understand BAQ”. Record native overlap handling, anomalous-pair inclusion and
uncapped composition as accepted; leave BAQ off as a recommendation awaiting
clarification. BAQ estimates uncertainty in a base's local alignment position,
distinct from confidence in its nucleotide identity. mpileup applies its quality
adjustment before overlap handling and minimum-BQ filtering, helping suppress
false SNP evidence from misalignment. It is enabled when a reference is supplied
unless `-B` disables it. Source: [samtools 1.22 manual, BAQ section](https://www.htslib.org/doc/1.22/samtools-mpileup.html).
Parent recommends retaining PR17's BAQ-off composition as an initial policy for
direct evidence presentation, accepting local alignment artifacts rather than
claiming BAQ off is more accurate. Mate-overlap adjustment remains enabled
independently; this discussion neither modifies the BAM nor changes caller settings.

**BAQ off — accepted initial policy, 2026-10-17:** user confirmed “alright,
sounds good. BAQ off initially as in PR17”. Use `-B` for composition; retain the
accepted MAPQ1/BQ1, native mate-overlap adjustment, anomalous-pair inclusion and
no depth cap. This completes the current counting-policy choices, without
claiming comparative accuracy or settling remaining circular implementation
details. BAM preservation and caller-native policies are unchanged.

**Donors in observed-only groups — accepted, 2026-10-17:** allow
optional group donors in an observed-only group. Align them to each supplied
observed assembly, omitting the reference-placement branch because no external
reference exists. This reuses an already wanted operation and respects the shared
bundle's separate assembly coordinates. Donors remain group-level inputs. User
replied “sounds fine”. This resolves the earlier open donor-handling question;
exact missing-reference syntax and validation still need specification.

**Earlier minimum sample inputs — assistant proposal, 2026-10-17; corrected below:**
with an external group reference, allow observed assembly only, reads only, or
both. Without an external reference, require an observed assembly for every
assigned sample; reads are optional. Thus assembly-only comparison is allowed,
and an observed-only assembly can provide sequence/annotation viewing plus donor
placement when donors exist. Reads without any reference/observed target are
invalid; SCHAV does not assemble them. Reject assigned samples with neither
reads nor an observed assembly. Missing optional reads should skip read analyses
rather than make an otherwise valid assembly input fail. This is about valid
input combinations, not requiring every analysis or allowing malformed files.

**Assembly-alone correction and full input matrix — discussion, 2026-10-17:**
user challenged what SCHAV would do with only observed assemblies, since assemblies
are independently aligned to an external reference. Parent withdrew the proposal
to admit those inputs merely for sequence/annotation browsing. Revised proposal:
without an external reference, each sample needs an observed assembly plus reads
or group donors. No implicit assembly-to-assembly alignment or automatic choice
of a sample as reference. The user then requested all 16 input combinations.
The full matrix is now accepted: after the reference-plus-donors decision, the
user said “everything else in the 16 row table made sense to me”. This settles
input combinations, not all file-validation details. Reference/donors are group-level; assembly/reads are per
sample when samples exist. Optional annotations do not change these combinations.

| Reference | Donors | Assembly | Reads | Available work | Allowed |
| --- | --- | --- | --- | --- | --- |
| No | No | No | No | None | No |
| No | No | No | Yes | No read-alignment target | No |
| No | No | Yes | No | Sequence/annotation viewing only | No |
| No | No | Yes | Yes | Reads to assembly; read analyses | Yes |
| No | Yes | No | No | No donor target | No |
| No | Yes | No | Yes | Would need excluded reads-to-donors operation | No |
| No | Yes | Yes | No | Donors to assembly | Yes |
| No | Yes | Yes | Yes | Donors and reads to assembly; read analyses | Yes |
| Yes | No | No | No | Sequence/annotation viewing only | No |
| Yes | No | No | Yes | Reads to reference; read analyses | Yes |
| Yes | No | Yes | No | Assembly/reference comparison | Yes |
| Yes | No | Yes | Yes | Assembly comparison; reads to both targets; read analyses | Yes |
| Yes | Yes | No | No | Donors to reference | Yes — explicitly accepted below |
| Yes | Yes | No | Yes | Donors and reads to reference; read analyses | Yes |
| Yes | Yes | Yes | No | Assembly comparison; donors to both targets | Yes |
| Yes | Yes | Yes | Yes | Assembly comparison; donors and reads to both targets; read analyses | Yes |

Read analyses mean coverage, composition and technology-supported calls; switches
still control enabled operations. A missing input skips its dependent operation.

**Reference plus donors without samples — accepted, 2026-10-17:** user chose to
include donor-to-reference placement without observed assemblies or reads. A named
group may therefore have no assigned samples when it supplies both reference and
donors; do not invent a dummy sample to represent the group-level operation.
That table/schema consequence is the parent's interpretation of the accepted
combination, with exact empty-table syntax still to specify. Produce the usual
donor-placement evidence in the group's reference coordinates; no read analysis
or assembly comparison is implied. User describes this as a simpler check distinct
from planned CRISPR Drawer work. No CRISPR Drawer behavior was researched or
imported as a requirement; the user's conditional request to consult its issues
was unnecessary to understand this scope choice. No implementation authorized.

**Validation failure policy — accepted, 2026-10-17:**
distinguish absent optional input from invalid supplied input. Omission skips only
dependent operations; a supplied missing/malformed file or inconsistent table
relationship fails the run with an actionable sample/group/file message.
Any disallowed input combination in the accepted 16-row matrix also fails the
whole run, even when the individual files are otherwise valid. User explicitly
confirmed that one invalid sample stops the run and called out these combinations.
This also applies to invalid group-level inputs, including groups without samples.
Prefer checking structural problems before expensive work and reporting multiple
discoverable errors together. Examples: unknown group/sample IDs, more than one
observed assembly, missing required topology, or GFF contig names absent from its
associated FASTA. Exact checks, valid circular GFF conventions and validation
cost belong in the schema/task specification; no exhaustive FASTQ pre-scan is
required by this policy. Low coverage, no donor match and large biological
differences are analysis outcomes, not malformed-input errors. Stop on invalid
inputs rather than silently omit samples and present a partial bundle as complete.
Partial-success execution is not the initial policy. Behavior when switches disable
all operations remains a separate configuration question, not implicitly settled.

**Delivery planning opened — 2026-10-17:** after validation acceptance, the user
agreed to continue. The [initial delivery proposal](planning-index.md#initial-delivery-proposal--2026-10-17)
consolidates the input contract, identifies foundations needed from the first
milestone and proposes assembly/donor evidence, read coverage/composition, then
callers as useful increments. This order and its milestone boundaries are
assistant proposals; the user's “alright” authorized continued planning, not
implementation or acceptance of the new sequence. No code or tests performed.

**Delivery sequence — accepted, 2026-10-17:** after seeing the three-stage plan,
the user replied “yeah, this seems like a good plan”. Assembly/donor evidence is
the first useful SCHAV milestone, followed by read coverage/composition and then
callers, with the upfront identity/coordinate/file boundaries described in the
planning index. This supersedes the proposal status of the broad sequence above.
Detailed milestone boundaries, concrete input/output examples, completion checks
and ONT/Illumina delivery timing still need specification. The initial next-step
proposal was the milestone-1 contract followed by implementation tasks; the user
superseded that sequence in the following clarification. No pipeline coding,
tests or execution are authorized by this agreement.

**All milestone requirements before task derivation — user direction,
2026-10-17:** define the requirements for all three stages, assemble the overall
plan and submit it for review before starting implementation task derivation.
Do not derive milestone-1 tasks immediately after its requirements are discussed.
The common requirements structure and review sequence are in the planning index.
Preserve unresolved items as such, including the parked circular-adjacency design;
the request for an overall plan does not authorize resolving deferred design now.
Reviewer selection and review submission remain later actions; no worker was
dispatched in this exchange. Work remains discussion/documentation only.

**Overview written and work paused — user direction, 2026-10-17:** user clarified
that milestone 1 already seemed defined at overview level, requested a write-up
of all milestones, and asked the assistant to pause afterward. The consolidated
[milestone overview](../plans/2026-10-17-milestone-overview.md) now covers shared
requirements and each stage's inputs, products, proposed completion checks and
open decisions. This is not final detailed specification or task derivation.
No new design choices were silently settled, review dispatched or implementation
started. Wait for further instructions rather than continue the earlier staged
question sequence automatically.

## 2. Analyses and outputs

**Read-target defaults — accepted, 2026-10-14:**
for each assigned sample/group and each read input, analyze against the group's
reference when present and the sample's own observed assembly when present,
defaulting to both when both exist, with independent target switches. Each target
gets its own alignment and coverage/composition/supported calls. Reference-only
and observed-only inputs use their available target. Keep ONT/Illumina separate;
no reads-to-donor or reads-to-other-sample alignments. The user replied “Yup,
sounds right to me.” This resolves target selection and the intended default
behavior in reference-bearing groups; implementation milestones remain unplanned.

| Direction | Record |
| --- | --- |
| Keep assembly comparison | Existing gcev process: NucDiff per requested sample–reference pair. Retain synteny/differences; review **each gcev output** before choosing the SCHAV set. Dual-role comparisons deferred. |
| Keep donor placements | Reference plus each observed assembly: **n+1 alignments** for n samples and one active reference. Shared reference placement is the implied reuse. Independent switches/default-on carry over from 2026-10-12. No separate expected-target routing in v1. |
| Keep annotations | Carry reference, observed and donor GFFs through in their owning coordinates. A separate expected GFF belongs to the later extension. Effect annotation is separate, deferred below. |
| Keep differences as data — accepted 2026-10-14 | Retain complete difference TSVs in reference and observed coordinates, review-region BEDs and summary JSONs outside JBrowse, with sample/group identity preserved. Clickable table-to-locus navigation must be inside JBrowse; deferred for near-term follow-up in [#6](https://github.com/jonjoet/schav/issues/6). |
| Keep sequence-end filtering — accepted 2026-10-14 | Off by default; retain gcev's configurable 5 kb default window when enabled and its whole-interval/single-end rule for linear contigs. Always create the filtered companion track, including for entirely circular assemblies: circular-contig events pass through unchanged. Complete difference data remain available. **2026-12-10:** The circular clarification applies when the filter is enabled, including all-circular inputs. With the switch off, publish complete evidence only, omit end annotations and ignore the window. |
| Port review regions as-is — accepted 2026-10-14 | User finds gcev's review regions extremely useful and says they work well. Include their existing selection behavior and BED/summary JSON products in the initial assembly-comparison port; preserve current behavior/defaults while adapting sample/group plumbing. Improvements are later work, not a prerequisite. This does not reinstate deferred HTML/IGV reports or three-way comparison. |
| Add multisample assembly tracks — clarified 2026-10-14 | One combined BAM track containing independently reference-aligned sample assemblies, treated like reads for display, analogous to donor alignments. Retain the SNP/coverage summary to reveal recurring differences. Also add a multisample reference-aligned synteny track if supported. No joint MSA. Wanted for plasmids/amplicons; consider genomes. |
| Read evidence | Reads belong to samples. Analyze against the assigned group reference and sample's own observed assembly when supplied, both default-on with independent switches. Keep ONT/Illumina separate. Many BAMs expected; user anticipates generally low depth in many-sample runs. Coverage and read-BAM viewing defaults are settled below. |
| Calculation default | **Coverage, composition and calls default on**, independently of supplied TSVs and with off switches, on each enabled read target. Applies when relevant inputs/technology are supported; implementation milestones still need planning. |
| Coverage overview and display | Include quickalign's multisample coverage summary/overlay in SCHAV. User favors deferring its sampled display-BAM calculation/generation; this does not defer full analytical BAMs or coverage/composition. |
| Calls and composition | Run analyses with their **own** assumptions; no global clonal/mixed run distinction needed now, possibly ever. **Start with Clair3 for ONT** under a clonal assumption. **FreeBayes** under a mixed assumption and **composition without a clonality/mixture assumption** are also wanted. |
| Illumina | Clonal caller undecided. User expects reuse of FreeBayes and composition; PR17 supplies a starting point, not proof of accuracy. First functional release **may** be ONT-only. |

**Terminology (confirmed by the HTML author):** P6 meant depth plus base counts and overlapped X2; X2's mixed-assumption label was wrong. Coverage = depth; composition = base counts/fractions; calling = inferred variants. Composition still has alignment/filter/denominator choices, without a population model.

**Coverage presentation — accepted, 2026-10-15:**

- Open the shared-reference coverage overlay by default, one labelled line per
  read input. Keep sample, technology and input identity distinguishable; ONT and
  Illumina are not pooled. Individual coverage tracks remain available, initially
  closed where the overlay already presents them.
- In each observed assembly's view, open its own coverage. Multiple read inputs
  from that sample may overlay there. **Observed-only samples never share a
  genomic overlay**, even if their sequences might match; SCHAV need not determine
  whether they share coordinates. A shared bundle still contains separate sample
  coordinate views. This supersedes the assistant's conditional shared-coordinate
  exception.
- Use absolute depth, initially linear scale, with a log-scale option. Retain
  individual coverage BigWigs outside JBrowse. This is separate from the combined
  assembly BAM's SNP/coverage display.
- Retain full indexed read BAMs and make their tracks available but closed by
  default. Sampled display-BAM generation remains deferred.

The user accepted the coverage proposal with the observed-only clarification.
This settles presentation defaults, not depth/count filter semantics or circular
BAM construction. Composition and caller presentation are updated below.
Source for the reuse proposal: clean quickalign `7e66592`, README coverage/display
section; documentation only at SCHAV `cd2c8bf` plus local planning edits.

**Composition presentation — accepted, 2026-10-15:** keep results separate per
sample, read input and alignment target; never pool samples or technologies.
For example, ONT and Illumina mapped to both reference and own observed assembly
produce four composition results. The user accepted the reference/non-reference
base-fraction overview as the first composition view, with detailed A/C/G/T fractions and their
supporting depth available on demand, and the full per-position count table retained
externally. “Reference” here means the sequence used as that alignment target,
including the observed assembly. Exact fractions/denominators and layout with many
samples are not settled by this display choice. Indels belong in the planned
caller outputs; no separate indel-support display is required. The parent's earlier
interpretation of “first” as initially visible is superseded by the user's final
viewing-default correction below: the composition overview also starts closed.

**Caller presentation — accepted for v1, 2026-10-15:** separate Clair3 and FreeBayes
tracks per sample/read input/target, both initially closed when produced (updated
by the user's final viewing-default correction below). Keep
SNPs and indels together within each caller's track and retain each caller's VCF
outside JBrowse. No merged consensus verdict in v1. The user explicitly wants
reconciliation later; its method and timing remain deferred, not a prerequisite.
This is distinct from the already deferred comparison of calls from separate read
inputs (#4); no additional issue was requested in this exchange. Caller support
by technology and the undecided Illumina clonal caller remain as recorded above.

**Final viewing-default correction — accepted, 2026-10-15:** “Just summaries open
by default, even with a single sample.” In response to the explicit question about
the composition overview and both caller tracks, the user chose to start all of
those closed. This supersedes the initially-visible caller choice and the parent's
initially-visible composition interpretation. Read BAMs and detailed composition
remain closed; summary views such as the agreed coverage overview remain open.
The rule does not depend on sample count and does not disable calculation or file
generation. It does not require a new summary product; exact layout of the already
agreed assembly summaries remains an implementation-planning detail.

**Indel clarification and scope correction — 2026-10-15:**
the user suggested coverage accounts for indels. Coverage alone is insufficient:
insertions need not alter reference-position depth, and deletion depth depends on
the counting convention. An A/C/G/T-only denominator can show 100% reference among
remaining bases while deletion evidence exists, as recorded in the
[circular findings](../research/2026-10-10-circular-reference-findings.md).
The [samtools depth manual](https://www.htslib.org/doc/samtools-depth.html) also
documents differing deletion treatment in depth versus mpileup. These are limits
to explain, not grounds for adding an output requirement. The user rejected the
assistant's proposed extra indel-support display without a clear solution: rely
on the planned FreeBayes/Clair3 outputs for indel calls. The assistant's earlier
wording “presentation requirement to resolve” is withdrawn. No separate track,
new issue or prerequisite design task is added. This does not claim callers detect
every indel; revisit additional displays only if a concrete need and solution arise.

**Assembly display correction, 2026-10-14:** the user clarified that “BAM” meant
one combined track with sample assemblies treated as reads, like the donor
alignment display. This supersedes the assistant's separate-per-sample BAM-track
proposal and its suggestion to hide coverage. Retain the SNP/coverage summary:
the user wants common error regions highlighted. Interpret these as recurring
differences for inspection, without automatically judging them errors. These
assembly alignments stay separate from read-based coverage/composition/call inputs.
Sample/contig identity must remain recoverable; split or overlapping alignments
can occupy several rows, and raw alignment depth is not necessarily sample count.

Retain existing per-sample synteny views. The user's suggestion to leave them
unopened by default when there is more than one sample is tentative (“perhaps”).
The user additionally wants a multisample reference-aligned synteny track if
JBrowse supports it, alongside the combined BAM rather than as a replacement.
Official JBrowse [multigenome example](https://jbrowse.org/jb2/docs/tutorials/allvsall_synteny/)
documents a linear-reference synteny display grouped by aligned assembly. This
supports feasibility in current JBrowse; compatibility with the eventual pinned
version and reuse/conversion of NucDiff outputs remain to be checked. No all-vs-all
sample analysis is requested merely because the documentation example uses it.
Alignment generation, file adapters and rendering remain implementation choices;
no SCHAV rendering test has been run.

**Initial output inventory (review-region selection now decided below):** re-read
gcev's README and `subworkflows/local/structural_comparison.nf` on 2026-10-14 at
clean `002b0aa33199058f212de172afe1ae3855ae1049`. Existing products include NucDiff
delta/blocks for synteny, normalized difference TSVs in query and target frames,
full and structural/indel VCF tracks, and query review-region BED/summary JSON.
Review regions involve size selection, padding, merging, ranking and capping;
they are not the complete difference inventory. gcev initially displays structural
differences/review regions, with full VCF tracks hidden. SCHAV already wants
synteny/difference tracks and external data files. The user explicitly chose to
port automatic review regions as-is, with improvements later. Sequence-end filtering
is now settled as above, including the circular-contig exception. Remaining
keep/defer/drop inventory and other output details remain open. Detailed circular
event/count rules are still outstanding; this output discussion does not settle them.

**Sequence-end filter reasoning, 2026-10-14:** retain the useful optional presentation
filter and existing 5000-base cutoff semantics; do not hide evidence by default.
Circular contigs have no biological ends, so their events remain eligible in the
filtered presentation and filtered review-region selection. Use the topology of
the contig owning the event's coordinates. User clarification: bypassing exclusion
must not omit the filtered track. Keep it even when all contigs are circular;
future mixed assemblies use that same track with linear events filtered and
circular events retained. This adapts the filter's eligibility,
not the review-region size/padding/merge/ranking/cap logic. It fits the agreed
internal per-contig metadata without bringing mixed-topology input support forward.
Topology declarations are now resolved in section 1. Source: clean gcev `002b0aa` README,
sequence-end filtering section, re-read 2026-10-14; no implementation or tests run.

**2026-12-10:** The circular clarification applies when `sequence_end_filter=true`,
including comparisons where both owners are circular. With the switch off,
publish complete evidence only, omit end annotations and ignore the window.

## 3. Deferrals and questions to retain

**Output-boundary review, 2026-10-15:** Opus 5.5 reviewed the planning index,
this record and verbatim feedback read-only at dirty SCHAV `cd2c8bf92d5132c1f175345b22bd02a9e835a56d`.
It found no misquotes, promoted proposals or blocking output gaps; source code was
not re-audited. Parent corrected stale generic-reference, table-layout and checkpoint
wording. The subsequent user correction resolves the sample-count question:
only summaries open initially, even for one sample. Track styling,
observed-only first-view choice, full/focused donor presentation, structural/indel
VCF defaults and JBrowse version/fallback can be specified during implementation
planning. Three-way products remain deferred under #3, not revived by this review.

Carry into the coordinate discussion: origin-crossing behavior for NucDiff
comparisons, combined assembly BAM, multisample synteny and donor placements,
alongside reads/counts/callers. Explicitly decide their scope rather than assume
read rotation solves assembly alignment. The review's question about where
observed-assembly topology is supplied was resolved on 2026-10-16 in section 1.
These are unresolved mechanics of existing scope, not new output requirements.

**Near-term deferred navigation:** [JBrowse clickable difference tables #6](https://github.com/jonjoet/schav/issues/6), created at the user's request on 2026-10-14. Navigation belongs within JBrowse; it does not reopen standalone HTML reports. Exact table/UI mechanism remains to be designed.

**Deferred issues created in private SCHAV:** [effect annotation #1](https://github.com/jonjoet/schav/issues/1), [supplied TSV tracks #2](https://github.com/jonjoet/schav/issues/2), [three-way comparisons #3](https://github.com/jonjoet/schav/issues/3), [cross-read-set call comparison #4](https://github.com/jonjoet/schav/issues/4), [far-future holding list #5](https://github.com/jonjoet/schav/issues/5). These are backlog records, not implementation approval.

- **Skip reads-to-donor alignment for now.** Donor-to-assembly placement remains wanted.
- **Defer comparisons of calls from different read sets of the same sample.** The user withdrew the unnamed “second thing”; no outstanding question or inferred feature remains.
- **Far future, together in #5:** parent/reference reads, Illumina-polisher per-base TSV, ASAT remapping of supplied tables after scaffolding. This supersedes the earlier preference not to file them.
- **General pipeline HTML summaries:** deferred, no issue; the user will raise them again if wanted. IGV remains out of present scope.
- **Supplied TSV coordinates:** scaffolding disrupts their relationship to the observed assembly. Primarily useful for plasmids/amplicons, which the user says almost never need scaffolding. ASAT FASTA/GFF replacement does not make vendor table coordinates interchangeable. Calculated and supplied evidence remain independent options despite TSV deferral.
- **Questions to unpack in plain language:** exact observed-only syntax and donor behavior; file-table machine-readable spelling/validation; which gcev outputs are retained. FASTQ aggregation, observed-assembly cardinality, read-target defaults and authoritative topology declarations are resolved above. Detailed circular/counting/caller rules and release milestones remain open. The user found the earlier combined “Resolve next” paragraph confusing; discuss these separately.
- **Circular working direction:** user has strong confidence in minimap2 `-x sr -B4` and half rotation plus quarter ownership for v1, still open to discussion. Retain that confidence alongside the historical test limits in section 4. `sr -B4` concerns Illumina; the existing ONT direction is `map-ont`. General ownership, call/event handling and implementation acceptance still need planning.

Private SCHAV, explicit-file Nextflow, external vendor/import automation, evidence before verdicts, and omission of IGV/general pipeline HTML reports remain unchanged.

## 4. Existing work and gaps

Read-only inspection on 2026-10-13; **no runtime tests or new accuracy claims**. SCHAV starting HEAD `e1423848d1d68f0f43e4910c97d2addbbc329b51` with the five Opus draft files pending. Other source checkouts clean:

| Source snapshot | Existing work → SCHAV work still needed |
| --- | --- |
| gcev `002b0aa33199058f212de172afe1ae3855ae1049` | NucDiff, query/target variant TSVs, crosstab, review BED/summary JSON, synteny and donor evidence exist. Parent-only, expected-only and three-way comparison exist; **donors currently reject expected-only/three-way**. SCHAV v1 adapts many-sample orchestration and donor placement to the accepted generic reference, including intended sequences; that is settled. Separate expected-sequence routing belongs to later #3. Select outputs rather than copy every report. Clair3 and snpEff are deferred there. |
| quickalign `7e66592af3f8e4d2b56799f0a3e3e93622888437` | YAML/tables, repeated read-group/reference assignments, full BAM, coverage and sampled display BAMs exist. SCHAV's separate sample assignment/file tables and assembly comparison track need design/integration. Main does not supply the PR17 caller/composition arm. |
| Preserved PR17 `426a4fd8e8a72556868fd9bb67f3999ab9c55cdb` | Separate full-BAM composition and FreeBayes `--pooled-continuous` paths, counts/BigWigs, native VCF and derived products, and display-BAM skipping exist. Reuse selectively; its combined mixed-mode interface is not SCHAV's chosen design. No circular correction implemented there. |

**Display lessons:** gcev uses pileup-only BAM display at whole-genome scale to avoid the recorded JBrowse 4.3 1 Mb SNP-coverage limit; combination display is available after zooming. quickalign handles dense BAM decoding with sampled display copies and full-data coverage. Calculations must use full analytical data, not display samples. Their coverage/count filters differ; do not silently equate their depth tracks.

**Research lessons:** PR17 composition includes uncalled positions and uses A/C/G/T denominators; caller fractions use per-ALT AO/DP, not genotype INFO/AF or clone abundance. Preserve native complex/indel representations and provenance. Circular research's original/half-rotated frame selection improved counts on one error-free 4096-base fixture; it did **not** run FreeBayes, stitch BAMs or establish general event ownership/VCF lifting. ONT clustered changes can appear as linked indel/wrong-base signals, even alongside “100% reference” on an ACGT-only denominator. Thresholds can hide supported alleles. These unresolved issues must inform SCHAV calling/composition, rather than importing the prototype as a solved circular algorithm.

The separate diagnosed BWA-MEM2 linear-placement defect led to the selected Illumina minimap2 `-x sr -B4` direction (ONT `map-ont`); its quickalign extraction is a separate task, not demonstrated complete by the inspected checkout. No new mapper/caller validation was run here.

### Exact source anchors for later work

- gcev: [README](/home/qbk/qbk-code/cc_gcev/README.md), [structural comparison](/home/qbk/qbk-code/cc_gcev/subworkflows/local/structural_comparison.nf), [read evidence](/home/qbk/qbk-code/cc_gcev/subworkflows/local/read_evidence.nf), [JBrowse history](/home/qbk/qbk-code/cc_gcev/docs/sessions/05-jbrowse2-bundle.md), [snpEff brief](/home/qbk/qbk-code/cc_gcev/docs/sessions/02-snpeff-annotation.md). Effect annotation must match the VCF's sequence and REF→ALT direction; the old brief itself flags this unresolved choice.
- quickalign: [input example](/home/qbk/qbk-code/quickalign/assets/samplesheets/reads.csv), [display policy](/home/qbk/qbk-code/quickalign/README.md), [separate extraction handoff](/home/qbk/qbk-code/quickalign/docs/handoffs/2026-10-12-pr17-improvements.md).
- **Read at the PR17 SHA above**, using `git -C /home/qbk/qbk-code/quickalign show <SHA>:<path>`: `docs/research/2026-10-06-mixed-population-callers.md`, `subworkflows/local/count_composition.nf`, `modules/local/samtools/composition_pileup/main.nf`, `modules/local/freebayes/call/main.nf`, `bin/qa_composition.py`. The research also retains safe caller read-group IDs, exact REF/FASTA validation for IUPAC ambiguities, supplementary/mate-overlap semantics, and the distinction between observed support and calibrated detection.
- [Tracked circular findings](../research/2026-10-10-circular-reference-findings.md); original quickalign `.polly/circle-detection-frequency-2026-10-10/REPORT.txt` and `OPUS_FINAL_REVIEW.txt` were re-read. These are historical research, not current acceptance evidence; no tmp results are being reused as fresh tests.
