# SCHAV planning index

Prepared by GPT-6 Astra (`gpt-6-astra`), 2026-10-13. The user accepted starting this
discussion sequence ("Excellent! ... let's start on your plan!") and asked the
assistant to manage cross-session coordination. Accepted requirements are identified
in the latest checkpoint and linked records; unresolved recommendations remain
proposals. No pipeline work is authorized.

## Resume

**Coordinator restart, 2026-10-23:** the user asked for fresh agents for milestone 2,
including a fresh coordinator. Start with
[the coordinator handoff](../handoffs/2026-10-23-coordinator-handoff.md), which covers
state, workflow, testing guardrails and lessons learned.

**Checkpoint, 2026-10-22: milestone 1 implemented and accepted.**
- **Authorization:** on 2026-10-22 the user authorized planning and implementation,
  superseding the "no pipeline work" line above for milestone 1.
- **Plan:** [the milestone 1 plan](../plans/2026-10-22-milestone-1-plan.md), Revision 4.
- **Implementation:** branch `m1-assembly-donor`, accepted at `f2f9c5c`, with
  independent Opus 5.5 and Astra code reviews.
- **Full record:** the workflow, reviewer roles, user rulings, evidence paths and
  bounded outcomes are in
  [the handoff's latest checkpoint](../handoffs/2026-10-12-design-continuation.md#latest-checkpoint-2026-10-22--milestone-1-implemented-and-accepted).
- **Next:** milestone 2 planning. The user will run a real-data test after the push.

**Checkpoint, 2026-10-21 — requirements discussion handed back and saved:**
GPT-6 Astra (`gpt-6-astra`) preserved the complete facilitator report in
[the requirements handback](2026-10-21-requirements-handback.md) and reconciled
[the milestone overview](../plans/2026-10-17-milestone-overview.md). The user asked
for handback and durable recording; this is documentation only. The source report
is a summary of the whole delegated conversation, not a verbatim transcript.

Key later decisions superseding historical text below:

- CSV/TSV `groups`, `assignments`, `reads` tables, with assemblies/annotations/topology
  in assignment rows, explicit read-input names, blank cells for absence, and
  specified path/identity rules. All switches are run-wide. The 16-case matrix
  and whole-run failure for invalid inputs remain; extra GFF seqids have an
  explicit opt-in warning exception, without filtering supplied records.
- Intermediate releases run available valid requests and warn at startup/completion,
  treating defaults and explicit enables alike; stop early if nothing can run.
  Native Nextflow trace plus a small selection/skip-reason TSV.
- Milestone 2 delivers both ONT and Illumina. Milestone 3 delivers FreeBayes on
  both, Clair3 ONT, Sniffles2 ONT SVs, and a haploid Illumina clonal caller selected
  after milestone 1/2 delivery and before milestone 3 starts.
- JBrowse 4.3, full/focused donor products, complete assembly TSVs/VCFs in both
  frames, query-only review products directly from difference TSV without any
  crosstab, specific opening defaults/fallbacks, output directories and optional
  `save_intermediates` are accepted. Future reference review summaries are now
  recorded in private [issue #9](https://github.com/jonjoet/schav/issues/9).
- Circular shift `floor(L/2)` and original-frame interval
  `[floor(L/4), floor(3L/4))` with exact complementary rotated ownership are
  accepted. The interval differs by one base from the old 4096-base experiment;
  new verification is required. Composition retains every position, using empty
  cells for undefined fractions and numeric zero for defined zero.
- Specific small checks and agent Playwright inspection are mandatory. Other
  examples remain proposals. Request real-data runs at each milestone for a
  separate user decision; full-size runs are infrequent and are not automatic
  gates. Yeast examples include mitochondria under declared linear mode to assess
  usability, without adding mixed-topology support or claiming results.

**Stopping point:** scoping and requirements refinement are complete enough to
begin individual milestone planning. The user agreed to commit these documents
and start milestone 1 assembly/donor planning in a fresh session. No task breakdown,
implementation, experiments or further overview review occurred here.

The [transcript check](2026-10-21-requirements-handback.md#coordinator-transcript-check-and-stopping-point--2026-10-21)
confirmed that the generic remaining-question list was too broad. Validation
rules, table schemas, output organization, `save_intermediates`, JBrowse 4.3 and
representative scale were answered. Specify remaining option spellings, basenames,
storage reuse, patch pin and concrete fixtures during the relevant milestone
planning; raise actual new validation ambiguities only if encountered. The Illumina
caller/settings retain their later decision point. SV-specific representation is
not settled by adding Sniffles2. Parked VCF design and deferrals #7/#8 stand.

Facilitator: `8fe6aae5-ddd8-4d4f-a836-856251def395`. The two October 17 overview
reviewers below remain reusable; their reviews predate these additional decisions.
Checkpoint preparation began on `docs/design-handoff-2026-10-12` at
`d35c2060d8dcf4affee9345a2b26ff72979d32d4`. The user authorized a local documentation
commit titled `docs: record refined requirements and milestone planning handoff`;
resolve its SHA from Git history when resuming. No push. The handback and overview
are the primary current records; older sections
below preserve history and must not override later explicit answers.

**Previous checkpoint, 2026-10-17 — overview reviewed and refined:** GPT-6 Astra
(`gpt-6-astra`) incorporated the user's approved synthesis of two fresh independent
read-only reviews into the
[three-milestone overview](../plans/2026-10-17-milestone-overview.md). Both reviewers
examined clean `d35c2060d8dcf4affee9345a2b26ff72979d32d4` and found no blocking
problem at overview level. The updated overview restores explicit read-calculation
defaults and composition supporting depth, narrows milestone-1 preservation wording,
corrects donor-target counting, names intermediate-release and circular edge-case
questions, expands proposed completion examples, and clarifies refinement decisions
and shared circular dependencies. The user explicitly agreed that reads in milestone
2 need no renewed approval. Completion examples remain provisional; no tasks,
implementation, new experiments or parked VCF investigation were authorized.

Next proposed discussion: shared input/configuration examples and behavior when an
intermediate release cannot perform requested analyses, followed by technology
delivery boundaries, retained gcev outputs/JBrowse presentation, and remaining
requirements across all three milestones before task derivation. Current request
was to update the plan and report next steps; await further direction.

Reviewers remain available for later reuse as context permits; full reports and
the parent's synthesis are in the Paseo conversation, with no report files created:

- GPT-6.1 Sol, extra high, Fast: `4fb1d950-fccb-4e47-9b1b-c03805fbe98e`.
- Claude Opus 5.5, high: `7684975f-e6d3-4d1d-9a28-5c39376f739d`.

The review follow-up modifies this index and the overview locally on top of
`d35c2060d8dcf4affee9345a2b26ff72979d32d4`; no commit or push was requested.
No review is pending. Earlier checkpoints and the handoff's overview checksum
describe the pre-review snapshot; use current Git state before any later review.

**Previous checkpoint, 2026-10-17 — paused at the user's request:** the
[three-milestone overview](../plans/2026-10-17-milestone-overview.md) is written.
Read it for the consolidated plan; accepted details and reasoning remain in the
architecture record. It covers all three milestones and labels proposed completion
checks and open decisions. Wait for further user instructions. Do not automatically
continue requirements discussions, dispatch review, derive tasks or implement.
Overall-plan review must precede task derivation. No review is pending.

**Fresh-session preparation, 2026-10-17:** the user plans to open a new session,
let it get acclimated, then request review of the current plan. See the
[fresh-session handoff](../handoffs/2026-10-12-design-continuation.md#latest-checkpoint-2026-10-17)
for reading order, exact checkpoint file list, source snapshots, reviewer background
and a startup prompt. Orientation is read-first: briefly summarize the plan and
open decisions, then await the user's review instruction. The user subsequently
requested a local commit of this checkpoint, including the overview and discussion
records; it has not been pushed. Use this branch/local checkout and preserve any
later edits. Historical uncommitted-state warnings below describe earlier states.

**Historical compaction checkpoint, 2026-10-16:** discussion/documentation only. Six modified
docs remain uncommitted at `cd2c8bf92d5132c1f175345b22bd02a9e835a56d` on
`docs/design-handoff-2026-10-12`; exact paths and reviewer state are in the
[current handoff checkpoint](../handoffs/2026-10-12-design-continuation.md#current-compaction-checkpoint--2026-10-16).
No worker is active. Subsequent decision: skip assembly query rotation/origin
correction for now; revisit under [issue #8](https://github.com/jonjoet/schav/issues/8).
No special donor-origin handling is needed for the user's expected inputs.
Keep the full BAM as shared analysis input; no BAM filtering or modification to
enforce analysis policies. Use settings in each downstream application separately.
Accepted quality settings (corrected): FreeBayes native MAPQ1/BQ0; composition
MAPQ1/BQ1; Clair3 ONT only, native MAPQ5 and no BQ exclusion (BQ0 shorthand).
This supersedes the proposed 20/20 and later 5/0 composition/FreeBayes settings,
and explicitly corrects the briefly accepted FreeBayes BQ1. Coverage/composition retain the
accepted exclusion mask 1796 and supplementary inclusion at calculation time;
callers apply their own native filtering rather than a common filtered input.
The user notes rotation ownership removes the original origin-split rationale
for ordinary Illumina reads. Composition denominator is now accepted: A+C+G+T,
strand counts retained, ambiguous/deletion/skip observations outside the denominator;
zero usable depth gives missing fractions, and ambiguous reference bases give no
reference/non-reference fraction. Coverage now accepted after Opus review: retain
quickalign coverage without an added MAPQ/BQ cutoff, including MAPQ0, distinct
from composition depth. Native overlap handling, composition including anomalous
pairs and no depth cap are now accepted. BAQ off initially as in PR17 was explicitly
accepted on 2026-10-17. Donors in observed-only groups are also accepted: place
them on each observed assembly, with no external-reference placement branch.
Reference plus donors without assemblies/reads is now explicitly accepted
(2026-10-17), permitting donor placement in a group with no samples. Full 16-case
input matrix and reasoning are in the architecture record. All 16 combinations
are now accepted (2026-10-17). The earlier proposal to admit observed assemblies
alone was withdrawn: without a reference, require an assembly plus reads or group
donors. Validation failure policy is accepted (2026-10-17): one invalid sample or
group input stops the whole run, explicitly including every disallowed input
combination in the matrix. Skip absent optional inputs only when the remaining
combination is valid; no silent sample omission. The initial delivery proposal
below consolidates the input contract and separates required foundations from
incremental analyses. The user accepted the broad staged plan on 2026-10-17:
assembly/donor evidence first, then read coverage/composition, then callers.
Next define requirements for all three milestones, starting with milestone 1,
then assemble the complete plan for review. User explicitly requires that overall
review before deriving implementation tasks. No implementation is authorized.
BQ1 preserves mpileup's zero-quality overlap suppression; it
does not establish identical overlap behavior in FreeBayes or cover anomalous pairs.
Do not restart parked VCF circular-adjacency research.

Active topic: **round 4 — delivery planning**, following agreement
on the working input model and read-target defaults. Explicit topology declarations
are now agreed (2026-10-16); schema validation and detailed circular/counting/caller
rules remain open. Initial caller-event ownership is now settled by reported POS.
Bundle frame inclusion settled: original-frame read alignments only by default;
optionally add rotated alignments together with the rotated reference itself.
This is packaging, not an analysis switch; read BAMs still start closed.
Assembly-origin discussion is now closed for initial scope: retain supplied origins,
accept split alignments and possible origin-related structural labels, and defer
correction to #8. Opus/Astra research is recorded in the architecture record;
no experiments were run. Keep detailed testing for implementation.
VCF circular-adjacency design is parked at the user's request: resolve it before
implementing the origin-crossing call-output portion, not now or before unrelated
work. This is a design dependency, not a deferral of the capability beyond v1.
Specification comparison retained:
GFF permits an end beyond sequence length; ordinary VCF REF/ALT records have no
equivalent wrap convention, although VCF breakends can describe circular
adjacencies. GATK uses original non-control-region calls plus shifted control-region
calls, not our equal-quarter partition; comparison is in the architecture record.
No detailed origin-crossing representation or bundle-default change chosen.
Earlier clarified concern: user specifically means one query/read base credited at two
different reference positions due to inconsistent placement between rotations.
Reference-position ownership does not prevent this; the inspected GATK coverage
combination step does not reconcile query positions across frames. The architecture
record preserves the clarification and source comparison. User accepts the limitation
for now; [issue #7](https://github.com/jonjoet/schav/issues/7) defers analysis with
both test data and real data. No reconciliation prerequisite for v1. Continue to
remaining coordinate/count/caller design; do not reopen this accepted limitation.
Opus's 2026-10-16 evidence review found deliberate substitution pairs across both
ownership switches, with count/alignment checks, but no caller or spanning-indel
test. The [research audit](../research/2026-10-10-circular-reference-findings.md#ownership-boundary-evidence-audit--2026-10-16)
preserves exact anchors. User direction for the initial approach: plan to build a sensible first
approach, test/refine later; proposes assigning spanning calls by their 5′-most
base and requests Opus review. Opus agrees it is a reasonable starting rule and
recommends caller-emitted VCF POS (including any padding base), mapped from the
calling frame to original coordinates for ownership. User confirmed: “Reported POS
sounds good to me”. Keep the whole record from the owning frame, including spanning
calls. This is the accepted initial rule; detailed normalization/liftover mechanics
remain to specify. No implementation or new tests authorized here. Review reasoning
is in the record.
The user accepted one generic reference per named group, with optional GFF and
donor FASTA/GFF. V1 need not label that reference parent or expected: SCHAV is not
judging differences as wanted/unwanted. Do not reopen this or the clarified
coverage/composition/call defaults.

Read this index, the [current architecture record](2026-10-13-architecture-record.md)
and only the sources relevant to the topic. The [verbatim feedback](2026-10-13-user-architecture-feedback.md)
includes the latest follow-up. The [handoff](../handoffs/2026-10-12-design-continuation.md)
retains older provenance. Earlier aid layouts are not requirements.

**Earlier checkpoint (2026-10-13):** the user answered yes after compaction. They anticipate
adding columns for one expected sequence per group later; that is an extension
direction, not present scope. Assistant assessment: table extension is modest if
group identity and sequence identity remain separate and each artifact identifies
its coordinate sequence. Three-way operations still need separate design.

The user also confirmed observed assembly + reads without an external reference:
each sample's reads are analyzed against its own assembly. They want the option
to put these samples together in one bundle, retaining separate assembly coordinates.
The user tentatively agreed ("Yeah, I think so") to a named group without an
external reference, with sample assignments determining bundle membership. Treat
this as the working table model: refs become groups. Exact missing-reference syntax
and donor behavior remain open.

Read granularity is now resolved: ONT and Illumina stay separate; no extra read-set
layer. Each read input is one FASTQ or an Illumina R1/R2 pair. Users combine any
other FASTQ parts before SCHAV. Do not infer one input per technology per sample.
On 2026-10-14 the user accepted the input-files layout: Sample, Type, Technology,
File and Mate file; assembly and annotation each have their own row. They also
accepted at most one observed FASTA and optional matching GFF per sample as a
standing scope rule, not merely a v1 restriction. Multiple contigs are allowed;
reference-plus-reads cases still need no observed assembly.
The user accepted deferring mixed linear/circular FASTAs while retaining per-contig
topology/coordinate metadata internally and the full target assembly as mapping
context. First interface: one topology per FASTA; override table/mixed support later.
Accepted 2026-10-16: require explicit `linear` or `circular`, with no implicit
default, in `reference_topology` on the groups table and `topology` on observed
assembly input rows (blank for reads/annotations). Observed assemblies do not
inherit reference topology. Tables are authoritative; automatic GFF/header/vendor
YAML extraction is deferred. An external importer may populate these fields later.

Accepted 2026-10-14: analyze each read input against the group's reference and its own
sample's observed assembly when supplied, both default-on with independent switches;
use only the available target in reference-only/observed-only cases. Each target
gets separate coverage/composition/supported calls, with ONT/Illumina kept separate.
The user replied “Yup, sounds right to me.” Reads-to-donor remains excluded.

Review regions resolved 2026-10-14: user finds them extremely useful and wants
gcev's existing behavior and BED/summary JSON ported as-is; improvements later.
Preserve defaults/selection logic while adapting sample/group plumbing. Do not
reopen whether to include them. This does not authorize pipeline implementation
or reinstate HTML/IGV/three-way features. Initial inventory in the architecture
record is grounded in clean gcev `002b0aa`.
Multisample display clarified 2026-10-14: one combined assembly BAM track, samples
treated as reads for display after independent reference alignment, with SNP/coverage
summary retained. No joint MSA. Also add a multisample reference-aligned synteny
track if supported; current JBrowse docs show this capability, but pinned-version
compatibility/file generation remain unchecked. Existing per-sample synteny views
stay; perhaps unopened by default for multiple samples (tentative). This replaces
the assistant's separate BAM tracks/hidden coverage proposal.
Sequence-end filtering accepted 2026-10-14: keep it off by default, keep the 5 kb
default window when enabled, and bypass exclusion for circular contigs. Always
create the filtered track, passing circular events through unchanged; this matters
for later mixed assemblies. Complete evidence stays available. External difference
TSVs in both coordinate frames, review BEDs/summary JSONs and sample/group identity
are accepted. Clickable navigation must be inside JBrowse, deferred for near-term
follow-up in #6.

**2026-12-10:** Create filtered companions, tracks and end annotations only when
`sequence_end_filter=true`. Circular events still pass through when enabled,
including in all-circular comparisons. Off runs publish complete evidence only
and ignore the window.

Coverage presentation accepted 2026-10-15: shared-reference overlay open by default,
one line per read input; individual tracks available, initially closed where
redundant. Each observed assembly's view opens its own coverage. Observed-only
samples **never share a genomic overlay**; do not infer coordinate equivalence.
Multiple inputs of the same sample can overlay on its own assembly. Absolute
depth, linear initially with log option; retain individual BigWigs and full indexed
read BAMs, with read-BAM tracks closed initially.
Composition presentation accepted 2026-10-15: separate results per sample/read
input/target; reference-versus-non-reference base fraction first, detailed base
composition available on demand and counts retained externally. User rejected
adding a separate indel-support display without a clear solution; planned
FreeBayes/Clair3 outputs cover indel calls. Coverage/composition limitations do not
create an extra track requirement. Caller presentation accepted for v1: separate
Clair3/FreeBayes tracks per sample/read input/target, both initially closed when
produced; SNPs and indels together per caller; retain each VCF externally.
Reconciliation is later work, not a v1 prerequisite. Opus completed the read-only
record review on 2026-10-15: no blocking output gap; stale wording corrected.
Final user correction: **just summaries open by default, even for one sample**.
The composition overview and both caller tracks start closed, superseding earlier
initially-visible wording; detailed composition/read BAMs remain closed. Coverage
summaries remain open. Calculations/files are unchanged; no new summary product or
sample-count-dependent opening rule is introduced. Exact assembly-summary layout
can wait for implementation planning. Next substantive topic: coordinates,
including origin-crossing assembly/donor alignments as well as reads/counts/calls,
with topology declarations now resolved as above.

## Proposed discussion order

**Historical discussion sequence:** the October 21 handback records answers across
all four rounds. Consult the latest Resume block and current overview for remaining
questions; this table is not a queue of questions to ask again.

| Round | Questions to resolve | Small durable result |
| --- | --- | --- |
| 1. Inputs and identity | Group versus reference sequence; parent/expected naming; donors; four tables; read sets/pairs; observed-only. | A few example input rows for representative cases, with allowed/unsupported combinations. No final schemas yet. |
| 2. Evidence and coordinates | Which reads map to which sequence; coverage versus composition versus calls; topology; half rotation/quarter ownership and caller events. | Operation/input/output matrix, coordinate/counting rules and unresolved validation cases. |
| 3. Outputs and viewing | Main track/file choices, bundle unit and read-BAM visibility settled; many-sample layout and minor gcev output details remain. | Recorded keep/defer/drop directions and viewing defaults; Opus boundary review complete. |
| 4. Delivery plan | First useful release; what is required up front versus incremental; code reuse; requirements for all three milestones. | Complete milestone requirements, dependencies and acceptance examples for overall review before deriving implementation tasks. |

Example cases for round 1: several observed assemblies sharing reference+donors;
one sample assigned to two donor-defined groups; reference+reads without an assembly;
observed assembly+reads without an external reference. These expose contradictions
earlier than debating column names in isolation. Cases are discussion aids, not
additional required modes.

## Initial delivery proposal — 2026-10-17

**Historical proposal and agreement:** the broad order remains accepted. The
[October 21 handback](2026-10-21-requirements-handback.md) supersedes this section's
older input-file layout, unresolved technology timing, output choices and blanket
provisional status of completion checks. Use the current overview for requirements.

Prepared by GPT-6 Astra (`gpt-6-astra`) at SCHAV `cd2c8bf` plus planning edits.
The user accepted this broad sequence on 2026-10-17 (“yeah, this seems like a good
plan”), including assembly/donor evidence as the first useful milestone. Detailed
task boundaries, acceptance fixtures and technology timing still need specification.
This is planning agreement, not authorization to implement. User clarified on
2026-10-17: define requirements for all three stages and submit the overall plan
for review before deriving any implementation tasks, including milestone 1 tasks.
The architecture record remains authoritative for accepted behavior; intermediate
milestones do not remove capabilities from the agreed overall scope.

**Consolidated input contract:** YAML points to groups, sample/group assignments
and input-file tables; the fourth, per-contig override table is deferred. Groups
own an optional generic reference and optional donors, with associated optional
annotations. Samples own at most one observed assembly with optional annotation,
and separate read inputs (one FASTQ or an Illumina pair each). Samples may be
assigned to multiple groups; groups can have no samples for reference-plus-donors
placement. Explicit topology belongs to each reference/observed FASTA. The
[accepted 16-case matrix and failure policy](2026-10-13-architecture-record.md#assembly-alone-correction-and-full-input-matrix--discussion-2026-10-17)
govern admissibility: any invalid sample/group or combination fails the run.
Final field spelling, blank values, relative paths and empty-table syntax still
need concrete examples before implementing the input layer.

**Foundations to include in the first milestone:**

- Keep group, sample, read-input and sequence identities distinct. Every output
  identifies its sample/group where applicable and the sequence/frame owning its
  coordinates. Shared bundle membership never implies shared coordinates.
- Expand declared topology into per-contig metadata; retain the full assembly as
  mapping context. Accommodate original and derived frame identity without building
  rotation algorithms before they are needed.
- Keep analyses independently selectable, with explicit file inputs/outputs and
  full analysis data separate from viewing defaults. Preserve the Nextflow/file
  boundary, private repository and external import/automation boundary.
- Validate the input relationships and supported operation combinations. An
  intermediate build must state which analyses it supports and must not silently
  ignore requested analyses whose implementation has not arrived yet.

These boundaries support later extensions; they do not require parent/expected
columns, vendor-specific importers, mixed-topology input, a universal plugin
framework or every analysis module from day one.

| Milestone | Useful result | Reuse and remaining work |
| --- | --- | --- |
| 1. Assembly and donor evidence | Generic reference versus multiple observed assemblies, donor placements, annotations, selected synteny/difference products, unchanged review-region behavior and external tables in group bundles. Include donor-only reference groups and observed-plus-donor groups. Add the agreed combined assembly BAM and conditional multisample synteny display. | Port selected gcev behavior; adapt group/sample routing and generic references. Preserve supplied circular assembly origins under #8. Resolve the remaining small gcev output inventory and JBrowse compatibility while specifying this milestone. |
| 2. Read coverage and composition | Each read input against its enabled reference/own-assembly targets, full BAMs, coverage summaries, composition tracks/tables and observed-only bundles. | Adapt quickalign mapping/coverage and PR17 composition to accepted policies. Develop linear handling first within this milestone, then half rotation/quarter ownership with targeted checks before declaring circular support complete. ONT/Illumina sequencing is still to decide. |
| 3. Read callers | Separate Clair3 ONT and FreeBayes evidence, external VCFs and closed-by-default tracks on supported targets. | Port the relevant PR17 FreeBayes work and add Clair3 integration, preserving native quality policies. Develop ordinary-coordinate calls then circular selection/translation. Resolve parked circular-adjacency design before implementing origin-crossing call output; do not investigate it during milestone ordering. |

Milestones 2 and 3 need not be completely serial: ordinary-coordinate caller work
could follow basic read alignment while circular count work proceeds separately.
The table is the agreed broad delivery order, not a claim of a hard dependency
between composition and calling. No dates or effort estimates are established.
Clair3 is ONT-only in the chosen design; the Illumina clonal caller remains open.

**Acceptance examples to detail later:** milestone 1 should demonstrate several
samples against a shared reference with donors, group identity when a reference
is reused, the two donor-only combinations and an invalid combination stopping
the run. Milestone 2 adds reference-only/observed-only read targets, separate
technologies, agreed counts and circular ownership. Milestone 3 adds native caller
outputs and explicit tests of event boundaries/coordinate conversion. These are
planning examples, not tests run or permission to execute them.

Reuse claims come from the architecture record's inspected snapshots: gcev
`002b0aa`, quickalign main `7e66592`, PR17 `426a4fd8`. No fresh source audit or
runtime verification was performed for this proposal. Research is evidence for
an initial approach, not proof that circular caller output is already solved.
Deferred issues #1–#8, sampled display BAMs and HTML/IGV scope remain as recorded.
**Requirements and review sequence — user direction, 2026-10-17:** first define
requirements for all three milestones, then assemble and review the complete
overall plan, then derive implementation tasks. This supersedes the earlier
suggestion to derive milestone-1 tasks immediately after specifying that milestone.
Reviewers and submission timing are not selected by this instruction; no review
has been dispatched. Implementation remains a separate later authorization.

Use the same requirements structure for each milestone:

1. User-visible result and included/excluded scope.
2. Supported input combinations and concrete table/configuration examples.
3. Operations, required output files/tracks and viewing defaults.
4. Coordinate, topology and evidence rules that must hold.
5. Validation/failure behavior and examples demonstrating completion.
6. Dependencies, unresolved decisions and explicit deferrals.

Keep shared input identities, validation rules and file boundaries in one common
contract and describe what each milestone adds. Include the circular-adjacency
dependency in the overall plan without researching its parked design now. An
unresolved dependency must be visible to reviewers, not presented as settled or
silently dropped. Completion examples specify observable outcomes, not code tasks.
Subsequent user direction: write the overall milestone overview now and pause.
That write-up is linked at the top of this index. Further requirements refinement
and review await instructions; do not reopen the accepted stage order.

## Keeping context manageable

- One active topic at a time. Discuss a few consequential questions per turn;
  park tangents under the later round or an existing issue. Cross-topic constraints
  stay linked, rather than being forgotten or forcing every decision at once.
- Keep one current architecture record; keep verbatim messages separately. At a
  topic boundary record **decision, reason, alternatives rejected, still open,
  and source snapshot**. Mark replacements explicitly. A proposal stays a proposal.
- Add a focused topic note only when the current record becomes crowded. This
  index links to it; avoid proliferating empty documents or copying decisions into
  several competing summaries. Historical scope sections remain history.
- Before compaction, update the current topic, the next question and exact file
  paths. Resume from those files rather than relying on either agent's memory.
- Prefer deliberate compaction/new sessions after a topic is recorded, after a
  large research/review detour has been distilled, or before implementation of a
  new milestone. Avoid resetting during an unresolved exchange until both sides
  and the pending question are saved. No fixed turn count is proposed. The parent
  will suggest checkpoints; the user controls clearing or starting a new session.
  A fresh session needs the same checkout plus: `Read docs/discussions/planning-index.md
  and resume the active discussion.` No additional downloaded skill is needed
  for this project workflow; existing Paseo coordination and these records suffice.
- Proposed Opus role: read-only review at consequential topic boundaries, checking
  fidelity, missing cases and later-extension costs. Give it the specific question,
  latest user text and relevant sources. No need for two agents to debate every
  turn or for a fresh implementation worker yet. Opus completed the output-boundary
  review on 2026-10-15 and ownership-evidence/POS-rule reviews on 2026-10-16;
  summaries are in the architecture record and circular research note. No review
  is pending; no new delegation is needed just to resume discussion.
- Before task derivation: consolidate requirements for all three milestones and
  obtain review of the overall plan, as explicitly requested on 2026-10-17. Only
  after that review derive detailed implementation tasks; implementation requires
  its own authorization. This replaces the earlier next-milestone-only detailing
  sequence. Requirements and completion criteria are not implementation tasks.

## Initial assessment to discuss (assistant proposals)

- **Four-table assessment, updated:** groups, sample–group assignments, input items
  and optional contig topology represent different relationships. The earlier
  `read1`/`read2` proposal is superseded by the accepted Sample/Type/Technology/File/
  Mate-file layout, without an extra read-set layer. Renaming the samples table
  to “assignments” was only a naming suggestion; final names remain open. A single
  wide table repeats data; nested YAML was an alternative, not the chosen direction.
- **Accepted since the opening assessment — one generic reference per group:** keep group identity separate
  from sequence identity and preserve the sequence owning each artifact. That can
  leave room for later roles without implementing two-target workflows now.
  The user sees no need for parent/expected labels in v1. Exact columns and
  migration approach remain open.
- **Observed-only use case confirmed:** use each sample's assembly as its own
  read-alignment target and omit external-reference comparisons. User wants the
  option of a shared bundle. A group without an external reference is now the working
  table representation; observed-only samples never share a genomic overlay.
- **Defer sampled display BAMs:** reasonable for a first release. Keep full
  analytical BAMs and coverage/composition; make read-pileup viewing opt-in and
  avoid relying on dense BAM rendering for the evidence summary. This retains
  the display lessons without porting quickalign's sampling system immediately.
- **Circular approach:** treat half rotation plus quarter ownership as the leading
  v1 approach, consistent with the user's confidence, rather than reopen a broad
  mapper search. Distinguish count-row ownership from indel/event ownership,
  caller execution and coordinate conversion. Targeted acceptance checks will
  establish those remaining mechanics; they are not a reason to discard the approach.

## Deferred work

[Effect annotation #1](https://github.com/jonjoet/schav/issues/1) ·
[supplied TSV tracks #2](https://github.com/jonjoet/schav/issues/2) ·
[three-way comparisons #3](https://github.com/jonjoet/schav/issues/3) ·
[call comparisons #4](https://github.com/jonjoet/schav/issues/4) ·
[far-future ideas #5](https://github.com/jonjoet/schav/issues/5).
General pipeline HTML is deferred without an issue, at the user's request.
Near-term deferred: [clickable difference-table navigation inside JBrowse #6](https://github.com/jonjoet/schav/issues/6).
Deferred analysis: [effects of inconsistent mappings between circular rotations #7](https://github.com/jonjoet/schav/issues/7), using test data and real data; limitation accepted for now.
Deferred assembly-origin correction: [issue #8](https://github.com/jonjoet/schav/issues/8).
Future shared-reference review summary across assemblies: [issue #9](https://github.com/jonjoet/schav/issues/9); current review products remain query-only.
Parked design dependency: VCF circular-adjacency representation must be resolved
before implementing origin-crossing call output, not during the present discussion.
