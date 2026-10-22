# Handoff: continue SCHAV design and architecture discussion

Prepared 2026-10-12 by GPT-6 Astra (`gpt-6-astra`).

## Latest checkpoint 2026-10-22 — milestone 1 implemented and accepted

Written by the coordinating agent, Claude Opus 5.5 (`claude-opus-5-5`). On 2026-10-22
the user replaced the October 21 planning-only instruction. In one session they
authorized a coordinated plan → review → implement → review workflow through Paseo:

- GPT-6 Astra (high) planned the milestone.
- Claude Opus 5.5 (high) reviewed the plan and later the code.
- GPT-6.1 Sol (xhigh, Fast) implemented it.
- Astra also reviewed the code, for fidelity to the plan.

The user asked for light testing: only the mandatory checks, one integrated run
per round and a stop rule.

- **Plan:** [`docs/plans/2026-10-22-milestone-1-plan.md`](../plans/2026-10-22-milestone-1-plan.md),
  Revision 4, committed `b543166` after four review rounds.
  - User rulings: validation runs as the first in-container pipeline step; read
    files get bounded first-record checks; a donor header marked circular warns and
    the donor stays linear; v2 parser only; gcev `ff07be6`'s shared `cc-resource-v1`
    contract is adopted.
  - That contract is still proposed. The plan pins it by hash and SCHAV follows any
    approved revision.
- **Implementation:** branch `m1-assembly-donor`, accepted at `f2f9c5c`.
  - The opt-in parallel split built donor task 4 on `m1-donor-evidence` (`073c41e`),
    merged as `5d22313`.
  - Opus and Astra reviewed `69c027f` and found no real blocker. The approved fix
    round ended at `f39f9e3`, and Opus re-reviewed it.
  - Two cosmetic follow-ups ended at `f2f9c5c`; these were wording and parser
    consistency changes, so the evidence from `f39f9e3` still applies.
- **Evidence at `f39f9e3`** (RUN.txt clean and matching that commit):
  - `~/qbk-code/tmp/schav-m1-fixes/capstone-20261022T210329Z-2450283/acceptance.json`:
    78 tasks, all assertions pass.
  - `~/qbk-code/tmp/schav-m1-fixes/relocation-20261022T210414Z-2471379/relocation.json`.
  - `~/qbk-code/tmp/schav-m1-fixes/browser-20261022T210417Z-2471509/inspection.md`:
    10 Playwright scenarios pass.
  - The implementer handoff is `~/qbk-code/tmp/schav-m1-fixes/handoff-20261022T210636Z-2473485/HANDOFF.md`.
  - Fast checks at `f2f9c5c`: `~/qbk-code/tmp/schav-m1-nits/`.
  - These tmp paths are subject to the dated sweep.
- **Bounded outcomes:**
  - Native JBrowse multisample synteny renders.
  - An origin-crossing circular GFF feature keeps its supplied coordinates but shows
    only the segment up to the sequence end. This is recorded, not fixed.
  - One `shortcut:` comment remains, at `bin/build_jbrowse_bundle.mjs:181`.
- **Not yet run:** a representative real-data run. The user will run one after the
  branch is pushed. Milestone 1 uses no reads.

**Next:** milestone 2 (read coverage and composition) planning, using the same workflow.
The user wants heavy read-file handling limited in milestone 2 as well; adjust the
fixtures if needed. The parked VCF circular-adjacency design and deferrals
#7, #8 and #9 still stand.

## Checkpoint 2026-10-21

Updated by GPT-6 Astra (`gpt-6-astra`). The user completed the delegated
requirements discussion, checked the claimed outstanding questions against the
available transcript, and requested a local documentation commit. Scoping is
complete enough to move to individual milestone planning in a fresh session. Read:

1. `docs/discussions/planning-index.md`, latest Resume block.
2. `docs/discussions/2026-10-21-requirements-handback.md`, the complete facilitator
   report, including accepted tables, output choices, caller scope, arithmetic,
   mandatory checks, representative-run constraints and still-open details.
3. `docs/plans/2026-10-17-milestone-overview.md`, reconciled to those answers.

The October 17 overview review completed with fresh Sol and Opus reviewers; it
predates the October 21 answers. **Next session: milestone 1 planning, covering
assembly and donor evidence.** Resolve routine filenames, option spellings,
version pinning and concrete fixtures there; do not restart answered questions.
No task breakdown was performed in this session. Implementation, experiments and
another review dispatch are not authorized by this checkpoint.
The read-only facilitator is `8fe6aae5-ddd8-4d4f-a836-856251def395`; reusable reviewer
IDs are in the planning index. No review is pending.

Checkpoint preparation began on `docs/design-handoff-2026-10-12` at
`d35c2060d8dcf4affee9345a2b26ff72979d32d4`. The earlier overview/index refinements
were preserved. The user authorized the local commit titled
`docs: record refined requirements and milestone planning handoff`, containing
the new handback, reconciled overview/index and current-state pointers in the
docs README, architecture, user-feedback, scope and handoff records. Resolve that
commit's SHA from Git history and preserve any subsequent edits. No code changes,
pipeline tests or push. Private [issue #9](https://github.com/jonjoet/schav/issues/9)
now records the requested future shared-reference review summary; current review
products are query-only. VCF circular-adjacency design stays parked; #7/#8 stay
deferred. The old overview checksum and all earlier restart prompts below are
historical, not evidence for this checkpoint.

The transcript check and its access limitations are recorded near the top of the
requirements handback. The earlier remaining-question list was too broad; do not
treat routine specification details as an unfinished user questionnaire. Caller
selection/settings remain scheduled after milestones 1/2 and before milestone 3;
VCF circular-adjacency design remains parked until before the affected output work.

Suggested fresh-session instruction:

> Work in /home/qbk/qbk-code/schav on docs/design-handoff-2026-10-12. Verify the latest local documentation checkpoint and preserve subsequent edits. Read the latest handoff, planning-index Resume block, requirements handback (including its transcript-check clarification), and milestone overview. Start planning milestone 1 assembly and donor evidence, specifying routine details as needed. Keep SCHAV private. Do not implement, run experiments, dispatch reviewers, or investigate parked VCF circular-adjacency design.

## Latest checkpoint 2026-10-17

**Historical checkpoint, superseded by October 21 above.**

**Fresh-session intent:** the user will start a new session, let it get acclimated,
then ask it to send the current plan for review. This handoff preparation does
not authorize dispatching reviewers now or on startup. First read, summarize
the state briefly and wait for the user's review instruction. Do not restart
the earlier question-by-question requirements discussion automatically.

**Paused at the user's request after writing the overall plan.** Read
`docs/plans/2026-10-17-milestone-overview.md`, then the planning index and architecture
record as needed. All three stages are covered: assembly/donor evidence, read
coverage/composition, then callers. The broad order is agreed; completion checks
are proposed and remaining decisions are explicit. Overall review precedes any
implementation-task derivation. No review is pending. Await instructions; older
resume prompts below are historical and must not restart work automatically.

Since the previous checkpoint, composition denominators, coverage including MAPQ0,
native overlap behavior, anomalous-pair inclusion, uncapped composition and BAQ
off are settled. All 16 input combinations are settled, including reference plus
donors without samples and rejection of observed assemblies alone. Any invalid
sample/group/file relationship or disallowed combination stops the run. The
architecture record contains the decisions and the overview consolidates them.
Assembly rotation remains deferred in #8; VCF circular-adjacency design remains
parked until before implementing origin-crossing call output.

Preparation started at `cd2c8bf92d5132c1f175345b22bd02a9e835a56d`, branch
`docs/design-handoff-2026-10-12`. The user subsequently requested a local commit
before leaving. This handoff and the following files are included in the checkpoint
commit titled `docs: save milestone plan and fresh-session handoff`; obtain its SHA
with `git log -1 --format=%H` when orienting. No push or pipeline changes.
Changes included in that commit:

- New: `docs/plans/2026-10-17-milestone-overview.md`.
- Modified: `docs/README.md`.
- Modified: `docs/discussions/planning-index.md`.
- Modified: `docs/discussions/2026-10-13-architecture-record.md`.
- Modified: `docs/discussions/2026-10-13-user-architecture-feedback.md`.
- Previously modified and preserved: `docs/discussions/sequence-analysis-scope.md`.
- Modified: `docs/handoffs/2026-10-12-design-continuation.md` (this file).
- Previously modified and preserved: `docs/research/2026-10-10-circular-reference-findings.md`.

### Fresh session reading order

1. `docs/discussions/planning-index.md`: latest Resume block and the agreed
   delivery/review sequence. Older checkpoints are historical.
2. `docs/plans/2026-10-17-milestone-overview.md`: the current plan to review.
3. `docs/discussions/2026-10-13-architecture-record.md`: accepted decisions,
   reasons, the 16-case matrix and unresolved questions. This is a chronological
   record; explicit later acceptance/correction supersedes earlier proposals.
4. `docs/discussions/2026-10-13-user-architecture-feedback.md`: inspect relevant
   verbatim exchanges when checking intent; newest entries appear first.
5. `docs/research/2026-10-10-circular-reference-findings.md` and
   `docs/discussions/sequence-analysis-scope.md`: targeted background as needed.
   The older scope prose does not override later recorded decisions.

The overview is a consolidation, not a new source of unapproved requirements.
Its proposed completion checks and open decisions must remain visibly provisional.
The overall plan must be reviewed before deriving tasks for any of the three
milestones. Pipeline implementation remains outside the authorized work.

### Review packet and source state

Give future reviewers the exact first four paths above, with the overview as the
primary artifact and the others as fidelity references. Include the circular
research note for coordinate/counting questions. Review should assess omissions,
contradictions, promoted proposals, useful stage boundaries, dependencies and
completion criteria; return findings read-only rather than editing or implementing.
Reviewer/model selection and review dispatch await the user's next instruction.

Overview SHA256 at handoff:
`85a469b4514a45bfa51f79ca1b08d6d582d3f6ad343195a509afe5820b27667c`.
The review target is the plan in the local checkpoint commit containing this
handoff. The overview and discussion decisions were uncommitted during preparation;
the user's later commit request supersedes those historical dirty-state warnings.
Use this branch/local checkout: the checkpoint has not been pushed, so a remote
clone will not include it. Check for any subsequent edits before reviewing and
preserve them. `git diff --check` passes before committing.

Source availability checked read-only on 2026-10-17:

- `/home/qbk/qbk-code/cc_gcev`: clean, HEAD
  `002b0aa33199058f212de172afe1ae3855ae1049`.
- `/home/qbk/qbk-code/quickalign`: clean, HEAD
  `7e66592af3f8e4d2b56799f0a3e3e93622888437`; preserved PR17 commit
  `426a4fd8e8a72556868fd9bb67f3999ab9c55cdb` exists. Inspect with `git show`,
  not by changing its branch or checkout.
- Historical tmp artifacts were not revalidated. On the migrated host they may
  be missing; use tracked summaries and ask the user if raw evidence is needed.
  Old artifact paths and `.polly` notes do not establish current test evidence
  or live coordination.

Paseo is the coordination system. At this handoff only the outgoing parent was
running in SCHAV; all other listed agents were idle. No worker or review is pending.
The outgoing session releases writing after this preparation. Recheck live status
before edits in the new session and keep one writer in the checkout. Review
assignments are read-only. Keep SCHAV private and do not upload private inputs.
Preserve the explicit-file/Nextflow and external-automation boundaries. Do not
investigate parked VCF adjacency or implement deferred assembly rotation during
orientation. Follow the user's current host instructions; use their home for
inspection and `~/qbk-code/tmp` with provenance if later work needs artifacts.

Existing reviewer identities are background, not pending assignments:
Opus 5.5 high `f2b6325d-0f14-4c76-8b69-bc3a4e83d80c` reviewed record fidelity,
circular/quality evidence and coverage MAPQ0; Astra high
`00972232-5642-483b-8d25-c65ea971ba8f` reviewed Clair3 defaults. They have not
reviewed this milestone overview. A new session must use current Paseo discovery;
these IDs may not be accessible from a new agent tree. Their substantive findings
are preserved in the architecture record, so orientation does not depend on reuse.

Suggested startup prompt:

> Work in /home/qbk/qbk-code/schav on docs/design-handoff-2026-10-12, preserving any existing edits. Read the latest checkpoint in docs/handoffs/2026-10-12-design-continuation.md, docs/discussions/planning-index.md, docs/plans/2026-10-17-milestone-overview.md and docs/discussions/2026-10-13-architecture-record.md. Get acclimated, verify the local checkpoint and working-tree state, and briefly summarize the agreed plan and open decisions. This is private discussion/documentation work. Do not derive implementation tasks, implement, dispatch reviewers or investigate parked VCF circular-adjacency design yet. Wait for my next instruction; I intend to send the overall plan for review after orientation.

## Historical checkpoint context

Updated 2026-10-16 for compaction after assembly-origin deferral and quality-policy
decisions. **Start with the
[planning index](../discussions/planning-index.md), the
[architecture record](../discussions/2026-10-13-architecture-record.md) and
[verbatim feedback](../discussions/2026-10-13-user-architecture-feedback.md).**
These supersede conflicting older scope summaries below. No pipeline implementation
is authorized; do not create another aid unless requested.

## Current compaction checkpoint — 2026-10-16

**Next topic: composition denominators and remaining counting details.** Quality
settings and the no-BAM-modification boundary are settled below. Discuss how A/C/G/T,
N, deletions/skips and zero usable depth affect composition, grounded in PR17;
then finish coverage-quality and mate-overlap details as needed. Avoid expanding
scope into new indel displays (already rejected). After the remaining input
validation choices, move toward delivery milestones. Do not begin implementation
or new experiments, or reopen assembly rotation/quality thresholds by default.

Resume prompt:

> Read docs/discussions/planning-index.md and the current architecture record. Resume with composition denominators and remaining counting details. Quality policy is settled: unchanged BAMs, FreeBayes native MAPQ1/BQ0, Clair3 ONT native MAPQ5/no BQ exclusion, composition MAPQ1/BQ1. Assembly query rotation is deferred in #8; VCF circular-adjacency design remains parked.

Newly settled since the earlier checkpoint:

- **No BAM filtering or modification** to enforce analysis policy. Each downstream
  application uses its own settings. Coverage/composition exclude flags 1796 and
  retain supplementary pieces at calculation time; callers have native rules.
  This supersedes the earlier common caller-input filter/filtered-BAM wording.
- **Corrected quality decision:** FreeBayes native MAPQ1/BQ0; composition MAPQ1/BQ1;
  Clair3 ONT only, native MAPQ5 and no BQ exclusion (“BQ0” shorthand, not a global
  runner option). FreeBayes BQ1 was briefly accepted then explicitly withdrawn.
  Earlier 20/20 and 5/0 proposals are superseded. BQ1 preserves mpileup's overlap
  suppression for eligible proper pairs; it does not guarantee suppression of
  anomalous pairs or identical FreeBayes counts. Pooled-continuous FreeBayes remains
  selected; “defaults” here means quality handling, not resetting all options.
- **Assembly query rotation skipped for now**, private
  [issue #8](https://github.com/jonjoet/schav/issues/8). Use supplied origins,
  accepting split alignments and possible origin-related structural records.
  No dnaapler integration or user pre-rotation requirement. Special donor-origin
  handling is unnecessary for the user's expected dnaA-standardized targets.
- Require explicit `linear`/`circular` per reference and observed FASTA, no default
  or inheritance. `reference_topology` in groups, `topology` on observed assembly
  rows; tables authoritative. Automatic metadata extraction and mixed-topology
  input/overrides deferred; internal per-contig metadata/full-target mapping retained.
- Half rotation/quarter ownership remains the direction. Inconsistent cross-frame
  placements can credit one query base at different loci; accept this for now.
  Private [issue #7](https://github.com/jonjoet/schav/issues/7) defers analysis with
  test and real data; not a v1 prerequisite.
- Call ownership uses caller-reported VCF `POS`, including padding, translated to
  original coordinates. Keep the whole call from its owning frame. Build the
  sensible initial approach, then test/refine when implementation is authorized.
  Different representations can still cause losses/duplicates; no guarantee claimed.
- Bundle includes original-frame read alignments by default. Optional rotated-frame
  inclusion also supplies its rotated reference. This is packaging, not an analysis
  switch. Only summaries open initially, even with one sample; read BAMs,
  composition and caller tracks start closed.
- **Do not investigate VCF circular adjacencies now.** Resolve representation before
  implementing origin-crossing call output. This parks design work, not the
  capability beyond v1, and does not block unrelated work.
- GATK uses shifted human chrM for the control region and original alignments
  elsewhere; equal-quarter partition is our research approach, not GATK's exact
  rule. Its ordinary liftover/merge does not demonstrate origin-spanning conversion.

Opus 5.5/high agent `f2b6325d-0f14-4c76-8b69-bc3a4e83d80c` completed two read-only
reviews on 2026-10-16: existing ownership-boundary evidence, then the proposed
reported-POS rule. Reasoning is in the architecture record; exact evidence anchors
are in the tracked circular research note. Existing tests include substitution
pairs spanning switches, but no caller or spanning-indel test. Raw historical
artifacts were present when reviewed; their old `a2863b5` provenance is not
verification of current SCHAV. No reviewer or implementation worker is active.

Further completed read-only reviews, recorded with exact source anchors in the
architecture record:
- Same Opus agent: NucDiff/nucmer origin handling and quality-test evidence.
  NucDiff has some circular-start recognition but exact pure-rotation classification
  remains untested. Existing MQ/BQ tests verify mechanics, not optimal cutoffs;
  scientific fixtures mostly use error-free Q40 reads. One 20/20 vs 0/0 comparison
  confounds MAPQ and mate-overlap effects. No real-data threshold validation found.
- Astra `64c31a8f-3c4a-48c8-b17d-fcba0f233adb`: MAFFT and circular alternatives;
  no rotation strategy selected, now deferred under #8.
- Astra `00972232-5642-483b-8d25-c65ea971ba8f`: Clair3 defaults, v2.0.3 source
  `81b680f43fd4c9f7ff158f90250d58df052ef53b` and corresponding inspected main.
  Native ONT C paths have no BQ20 filter; full alignment uses BQ as a feature.
  Clair3 excludes supplementary alignments internally despite their preservation
  upstream. No runtime validation or SCHAV version pin selected by this review.
All reviews are complete; no pending delegation. Check live Paseo state before reuse.

Checkout: `/home/qbk/qbk-code/schav`, branch `docs/design-handoff-2026-10-12`, HEAD
`cd2c8bf92d5132c1f175345b22bd02a9e835a56d`. Planning updates remain **uncommitted**
in these exact six files; preserve them:

- `docs/discussions/planning-index.md`
- `docs/discussions/2026-10-13-architecture-record.md`
- `docs/discussions/2026-10-13-user-architecture-feedback.md`
- `docs/discussions/sequence-analysis-scope.md`
- `docs/handoffs/2026-10-12-design-continuation.md`
- `docs/research/2026-10-10-circular-reference-findings.md`

No pipeline code, runtime tests, installations, commit or push in this checkpoint.
SCHAV remains private; explicit-file Nextflow and separation from external
automation remain fixed. Read-only source checks and issues #7/#8 creation were done.
Delivery milestones and detailed schemas/validation remain to plan. Historical
checkpoints below are not instructions to restart old questions.

## Historical restart point — 2026-10-13/14 (superseded)

The user accepted the
single generic reference per group, with optional reference GFF and donor FASTA/GFF.
They see no need to specify parent versus expected in v1 because SCHAV does not
judge differences as wanted/unwanted. One expected FASTA/GFF per group can be a
later table extension; dual-role operations remain deferred. The current record
distinguishes that extension assessment from agreed v1 scope. The user also confirmed
observed-only (each sample's reads against its own assembly) and wants the option
to collect these samples in one bundle. They tentatively accepted a named group
without an external reference, with sample assignments determining bundle membership;
this is the working table model. Read inputs now have one FASTQ or one Illumina
R1/R2 pair; users precombine other FASTQ parts. ONT/Illumina stay separate, with no
extra read-set layer. On 2026-10-14 the user accepted the Sample/Type/Technology/
File/Mate file layout and at most one observed assembly with optional matching GFF
per sample as a standing rule beyond v1. Multiple contigs remain allowed. The user
accepted deferring mixed-topology FASTAs/override table while retaining per-contig
topology/coordinate metadata internally. The user also accepted default read analyses to
both the group reference and the sample's own observed assembly when supplied,
with independent switches and separate evidence per target. The user wants gcev's
review regions ported as-is in the initial assembly-comparison work, with
improvements later: they find the existing behavior extremely useful. Continue
the remaining output inventory; do not re-ask whether to keep review regions.
Detailed circular/counting/caller rules remain open. Consult the planning index and current record for qualifications and
remaining questions. No worker is active.
This documentation update starts from `cd2c8bf92d5132c1f175345b22bd02a9e835a56d`;
no pipeline work or push.

**Historical compaction checkpoint — 2026-10-13 (answered above):** the user accepted the discussion organization
and asked to begin. The assistant introduced the single-reference group proposal;
the user has not answered it yet and is compacting because context is low. They
saved the last explanatory paragraphs and may paste them back. Resume at this
question, without repeating the planning overview or treating the proposal as agreed:

> Would this single-reference model cover your v1 cases, with either a parent or an intended sequence supplied in the same `reference_fasta` column?

Proposal examples: yeast parent + donor A; same parent + donor B; intended plasmid
sequence + no donor. Each named group has optional reference/donor GFFs. Group identity
is distinct from sequence identity; parent/expected could be descriptive metadata
without different v1 operations. Observed-only is the next case to discuss, not a
settled input model. The accepted discussion order and restart protocol are in the
planning index. Existing Paseo skills suffice; no new skill was installed.

Checkpoint starts from clean `38827f01edc45e4b1ff0dd2904320442a76049f4` on
`docs/design-handoff-2026-10-12`; this note adds a local documentation commit.
No push. No active review or implementation worker; no pipeline work authorized.

The same Opus 5.5 HTML author completed the requested read-only review through
Paseo agent `f2b6325d-0f14-4c76-8b69-bc3a4e83d80c`. Its
[findings and dispositions](../reviews/2026-10-13-opus-record-review.md) are saved;
clarifications were incorporated. The user then supplied a follow-up, recorded
verbatim, which reopens reference roles and settles analysis defaults. This later
update was not reviewed by Opus. Preserve HTML drafts; no agent work is pending.

Historical pre-answer discussion position (superseded above): group identity, four input tables and observed-only.
The user wants to avoid both parent and expected in v1 and is considering one
generic reference instead. Do not treat a distinct expected input as settled scope.
Coverage, composition and calls default on; include quickalign's multisample coverage
overview. Sampled display-BAM generation may be deferred. Bundle preference is one
per reference group, whose donor/parent/expected identity is still being discussed.
The user strongly favors half rotation/quarter ownership for v1; retain research
limits without reopening a broad mapper search. General pipeline HTML is deferred
without an issue; forget the withdrawn unnamed second deferral.

Private GitHub issues #1–#5 now hold effect annotation, supplied TSV tracks,
three-way comparisons, call comparisons and one far-future list; exact links are
in the planning index. No code was pushed and no pipeline work was performed.

## Task

Continue the user's design/architecture discussion in
`/home/qbk/qbk-code/schav`. **Discuss first; do not implement a pipeline.**
Read the existing record before proposing architecture. The user wants to describe
what they want directly after compaction. Let their description lead; do not require
an edited diagram or worksheet export, or repeat the opening assessment. Clarify
specific ambiguities as they arise and record decisions separately from proposals.
Keep decisions, alternatives and reasoning durable in the existing docs;
distinguish user decisions from your proposals.

The repository is private: [jonjoet/schav](https://github.com/jonjoet/schav).
Keep it private. SCHAV means **Sequence comparison, heterogeneity analysis, and
validation**. Continue one-to-one after the specifically requested Opus completeness
review. Use Paseo for authorized delegation.

## Historical recovery point: return to direct discussion — 2026-10-12

User message at that recovery point, preserved verbatim:

> sorry, this isn't working for me. i think we should probably update your reference document, compact again, and let me just describe what i want. i apologize for wasting your effort

Both aids are set aside as the active discussion method. The HTML worksheet was
too constraining for simplification; the draw.io starter also did not work for the
user. No more specific diagnosis of the diagram was supplied. Do not infer that
this rejects the previously established scientific scope, or that the contents of
either assistant-generated aid were approved requirements. Preserve those files
as historical drafts without asking the user to repair or annotate them.

Continue one-to-one in plain conversation. No additional delegation is needed to
resume listening. The earlier template delegation was completed; coordination
messages surfaced in the user's chat and confused them, so avoid exposing internal
worker handoffs as user instructions. No Opus advisor has been requested.

At this recovery update, the starting checkout was clean at
`8dd430e8fbd55cd4ccf85fcd0d706f0c299827c7` on
`docs/design-handoff-2026-10-12`, five commits ahead of its tracked remote.
This update adds a documentation commit. Nothing has been pushed or implemented.
The scope record and primary user excerpts remain authoritative discussion context;
the earlier decisions and open questions below are preserved.

### Subsequent request: simpler Opus HTML attempt — 2026-10-12

Added by Opus 5.5 (`claude-opus-5-5`, high effort), delegated through Paseo by the
parent agent, starting from clean HEAD `e1423848d1d68f0f43e4910c97d2addbbc329b51`.
After the direction above ("do not start another template... unless requested"),
the user made this new request, which supersedes it for this one aid only:

> Hey, as an exercise to help me explore differences between models, can you dispatch an opus 5.5 high subagent to try its hand at the original HTML idea. Tell it to make it simpler than last time. There are two parts---how plasmidsaurus files (including fasta gff fastq etc), samples, refs, ref and donor files relate, and then how the files combine via various processes to produce output components. Don't worry about the jbrowse bundle this time. If this doesn't work, I'll just tell you what I want. Thanks for bearing with me 🙂.

- `/home/qbk/qbk-code/schav/docs/worksheets/architecture-opus.html` — the page to open.
- `/home/qbk/qbk-code/schav/docs/worksheets/architecture-opus.md` — opening,
  annotation and limitations.

It is a model-comparison exercise and a discussion aid. Its boxes, lines, defaults
and "not drawn" list are assistant drawings, not requirements; it decides no
schema, format, caller or mandatory step, and leaves browser packaging out. It was
designed from the two parts of the request, not from the earlier worksheet's schema.
The earlier worksheet, draw.io starter and any browser drafts are untouched. If the
user says this does not work either, return to their direct description.

**User feedback received 2026-10-13:** the actual pasted export and paper-informed
comments are preserved in the new verbatim-feedback file linked at the top.
Browser-only marks are not in Git. The page was uncommitted when originally delivered;
check current `git status`.

Browser check of the uncommitted page (hashes in `RUN.txt`), headless Chromium via
the host's existing `playwright-core`, no installs:

- `/home/qbk/qbk-code/tmp/schav-opus-html-20261012-03/RUN.txt`
- `/home/qbk/qbk-code/tmp/schav-opus-html-20261012-03/verify.cjs`
- `/home/qbk/qbk-code/tmp/schav-opus-html-20261012-03/verify.log`
- `/home/qbk/qbk-code/tmp/schav-opus-html-20261012-03/verification.json`
- `/home/qbk/qbk-code/tmp/schav-opus-html-20261012-03/desktop-full.png`,
  `part1.png`, `part2.png`, `selected.png`, `marked.png`, `narrow.png`
- `/home/qbk/qbk-code/tmp/schav-opus-html-20261012-03/feedback-download.txt` —
  **synthetic test marks, not user feedback**; `marked.png` shows the same test marks.

That evidence applies only to the file hashes it records. Tmp may be swept later.

### Historical draw.io starter

The user chose draw.io because the HTML worksheet impeded simplification. The
starter uses files as nodes (including track data files), processes on arrows,
metadata associations as containers and small shared-input connector dots.
Containers do not establish a folder layout or metadata schema. The parent agent
explained this notation before delegating creation through Paseo.

- `/home/qbk/qbk-code/schav/docs/diagrams/architecture-start.drawio` — uncompressed
  native editable XML. Main page: parent/observed, optional donor placements,
  synteny, native-frame differences and optional observed GFF association. A second
  optional page shows independent calculated/supplied per-base tracks and the
  separation of JBrowse data files from browser configuration.
- `/home/qbk/qbk-code/schav/docs/diagrams/README.md` — notation, open choices,
  source documents and local opening/editing/saving instructions.

Prepared by GPT-6.1 Sol (`gpt-6.1-sol`) from the discussion records at starting HEAD
`615ce3cf4f11f4e9d17638429405befe32fc56a7`. It was not based on the HTML's schema
or rows. Parent/expected/both and observed-only grouping, formats, schemas and
callers remain unresolved. These templates add no scientific requirements and
do not authorize implementation. Preserve the historical worksheet and its edits.

### Historical worksheet delivery and recovery

Working branch: `docs/design-handoff-2026-10-12`. Worksheet delivery
commit: `6acb0cd0c6a298aa8a66980f0ca683d1a9a4b254`. At compaction preparation the
checkout was clean, with three local commits beyond the tracked remote branch;
this handoff update adds a documentation commit. This continuation has not pushed,
merged, changed visibility, run scientific experiments or implemented a pipeline.
Recheck current Git state; do not assume the latest work is published remotely.

Paseo conversation/agent ID: `a6e02ab5-4666-4418-bab5-e6c42579f7bf`.
If a nuance is still missing, its available activity history is an additional
read-only recovery source. The files below are intended to be sufficient without it.

Exact durable paths:

- `/home/qbk/qbk-code/schav/docs/worksheets/architecture.html` — self-contained local
  worksheet. The user has been given this exact path and agreed to try it.
- `/home/qbk/qbk-code/schav/docs/worksheets/README.md` — opening, editing,
  browser-storage limits, JSON exchange and reproducible verification instructions.
- `/home/qbk/qbk-code/schav/docs/worksheets/verify.cjs` — browser verification recipe.
- `/home/qbk/qbk-code/schav/docs/discussions/sequence-analysis-scope.md` — maintained
  decisions, reasons, proposals and latest scope; read the later continuation sections.
- `/home/qbk/qbk-code/schav/docs/discussions/2026-10-12-user-architecture-notes.md`
  — verbatim substantive user messages from this continuation, to recover nuances
  or check whether the summarized requirements overstate a preference.

The worksheet has editable inputs, operations, outputs and relationships, operation
flow diagrams, a relationship map, per-row notes, general notes and status filters.
Statuses are Established / Proposed / Open / Later / Excluded. Each row retains its
starting rationale. A row's established broad purpose does not settle every detail
in its notes. Connections describe categories, not an executable task graph or a
requirement that all connected inputs be supplied. Diagram entity types are fixed
in this first version; the user can suggest new ones in notes.

Edits autosave in the browser if storage permits and can be exported/imported as
JSON. Format `schav-design-worksheet`, version `1`, seed `2026-10-12-a`;
`baseCommit` is the pre-worksheet discussion snapshot `78251251b1542f39afe309348e8604a449f45aab`,
not the browser verification commit. Stable row IDs connect inventories. Preserve
them when reconciling feedback. Do not change the seed/import schema casually while
the user may be editing a copy. Imports replace a browser draft after confirmation;
they do not merge exports or write back to the repository.

**No user-edited export has been received yet.** Browser-only edits are not in Git
and are not recoverable from this conversation. When the user provides an export,
read the entire JSON, compare it with the HTML's embedded seed, discuss ambiguities,
and record actual decisions with their reasoning. Never treat the test export below
as user feedback. Do not reset or replace the user's browser draft.

The user requested the worksheet before further design work. The assistant built
it locally using the Sites local-only and host Playwright workflows. No site was
registered or hosted, no server remains running, no external assets are required,
and no packages were installed for this work. Keep the file private/local.

### Most important latest directions

- First useful scope is the currently used gcev subset: parent versus observed,
  optional donor sequences. Evidence presentation comes before verdicts. Preserve
  central JBrowse synteny and difference tracks, adding tracks/tables. Omit IGV
  reports and gcev's general HTML summaries for now. The worksheet is a separate
  discussion aid, not a requested pipeline HTML report.
- Validation and heterogeneity analysis share operations. Validation can include
  clonal-assumption calls alongside composition evidence for human interpretation.
  Clair3 was an example, not a selected caller. The package name is a backronym,
  not a requirement to produce automated verdicts.
- Multiple samples per reference are required. Prefer YAML pointing to tables by
  input type, following quickalign's broad pattern. Exact schemas remain open.
- The user first suggested deferring parent/expected roles, then reconsidered in
  light of bundle grouping: likely include the distinction from the beginning and
  think through both-role runs, possibly observed-only runs. One bundle per parent
  or expected is a working preference, not a complete contract.
- Donors should default to alignment against both parent and observed when supplied,
  with each operation independently selectable. Donor-to-expected defaults and
  reads-to-donor support are not yet settled. Excluding IGV is not by itself a
  decision to exclude reads-to-donor alignment.
- A FASTA multi-align track against parent/expected is a user suggestion; distinguish
  stacked pairwise alignments from a true multiple-sequence alignment before design.
- ASAT FASTA/GFF replace vendor FASTA/GFF in the current workflow. No current need
  to display both versions alongside each other.
- Per-base vendor TSVs should become tracks via general evidence categories. Whether
  to use their depth as coverage and which columns to expose remains open. They
  remain independently optional alongside our calculated per-base evidence.
- Genome evidence priorities are FASTA/GFF, not BUSCO and similar summaries. The
  user reports topology in a vendor YAML; presence in GFF is unverified. Always
  allow per-contig topology overrides.
- Illumina-polisher per-base TSV support is outside v1; preserve the possibility
  for a later issue. No issue has been created and no producer/schema verified.
- General sequence-analysis tasks should organize the pipeline. Specific biological
  modes may belong in a future upper interface. Keep vendor-specific conversion
  outside the core or in changeable example configuration; location remains open.

### Incremental-design reasoning to retain

The user wants to know what can be built piece by piece and what needs early
architecture. The assistant's proposal was to establish sequence identity separately
from biological role, coordinate ownership/conventions and comparison direction,
evidence provenance/assumptions, and separation of retained evidence from browser
presentation. These are design suggestions, not a selected schema or module plan.
Callers, composition, richer interpretation and adapters can likely be added later;
do not assume parent/expected can still be wholly deferred after the latest correction.
General coordinate projection and circular algorithms remain unresolved. Native-frame
display can avoid premature projection, but quantitative transformed evidence will
need correctness rules before being presented as such.

Read-only gcev inspection at `002b0aa33199058f212de172afe1ae3855ae1049` confirmed
separate assembly comparison, independent donor-to-parent/query placement,
reads-to-donor alignment, ordinary observed-frame read evidence and browser packaging.
Relevant files are listed in the scope record; this was not a fresh runtime test.
quickalign input examples were read at `7e66592af3f8e4d2b56799f0a3e3e93622888437`:
`assets/params.example.yaml`, `assets/samplesheets/references.csv`, and
`assets/samplesheets/reads.csv`. No other checkout was edited.

### Exact worksheet verification evidence

Browser verification passed at clean commit
`6acb0cd0c6a298aa8a66980f0ca683d1a9a4b254`. This is evidence for that worksheet
snapshot only, not a scientific pipeline acceptance result or a test of later edits.
The present compaction update changes documentation only. No rerun was needed.

- `/home/qbk/qbk-code/tmp/schav-worksheet-browser-20261012-01/RUN.txt`
- `/home/qbk/qbk-code/tmp/schav-worksheet-browser-20261012-01/verification.json`
- `/home/qbk/qbk-code/tmp/schav-worksheet-browser-20261012-01/check.log`
- `/home/qbk/qbk-code/tmp/schav-worksheet-browser-20261012-01/desktop.png`
- `/home/qbk/qbk-code/tmp/schav-worksheet-browser-20261012-01/relationships.png`
- `/home/qbk/qbk-code/tmp/schav-worksheet-browser-20261012-01/mobile.png`
- `/home/qbk/qbk-code/tmp/schav-worksheet-browser-20261012-01/exported-worksheet.json`
  — **synthetic test annotations, not user feedback**; the relationships screenshot
  also shows a deliberately edited test relationship, not a settled architecture.
- `/home/qbk/qbk-code/tmp/schav-worksheet-browser-20261012-01/storage-unavailable-export.json`
  — also synthetic test data.

Checks covered offline file opening, editable connections and diagram updates,
reload persistence, literal annotation text, lossless export/import, confirmation
on reset/import, invalid version/reference/duplicate-ID rejection without data loss,
deferred/excluded filtering, narrow layout, storage-disabled export and absence of
JavaScript errors or HTTP requests. Screenshots were visually inspected. Tmp may
eventually be swept; `verify.cjs` and its README preserve the recipe.

## Read these exact files first

Paths relative to `/home/qbk/qbk-code/schav`:

1. `README.md` — purpose and planning-only status.
2. `docs/README.md` — documentation map and migration provenance.
3. `docs/discussions/sequence-analysis-scope.md` — decisions, rationale, boundaries,
   open questions and surveyed repository snapshots.
4. `docs/research/2026-10-11-plasmidsaurus-deliverables.md` — dated vendor research,
   source links and unresolved delivery details.
5. `docs/research/2026-10-10-circular-reference-findings.md` — findings, limitations
   and exact paths to the original reports.
6. This file: `docs/handoffs/2026-10-12-design-continuation.md`.
7. `docs/diagrams/README.md` and `docs/diagrams/architecture-start.drawio` — historical
   discussion aid, now set aside along with the HTML worksheet. Reading their full
   contents is unnecessary to resume the conversation. Do not reset user drafts.
8. `docs/discussions/2026-10-12-user-architecture-notes.md` — primary conversation
   excerpts from this continuation; especially useful if a summarized choice is ambiguous.

Useful external local context:

- `/home/qbk/qbk-code/cc_gcev` at examined snapshot
  `002b0aa33199058f212de172afe1ae3855ae1049`: expected/parent/query comparisons.
- `/home/qbk/qbk-code/quickalign/docs/handoffs/2026-10-12-pr17-improvements.md`:
  separate quickalign implementation assignment.
- `/home/qbk/qbk-code/quickalign/.worktrees/qbk-polly/mixed-population/feature`:
  existing PR17 implementation to inspect for reusable components.
- `/home/qbk/qbk-code/splicemid`: possible code/lessons, not a product template.

Recheck Git state and applicable instructions before using another checkout.
Do not change these other repositories during this discussion.

## Established directions and reasoning

- The common scientific task is to compare reads and/or consensus/assemblies with a
  reference or intended sequence and report differences and evidence. The working
  preference is one Nextflow analysis pipeline. Internal architecture remains open.
- Inputs are explicitly declared files. Automated Plasmidsaurus detection, download
  discovery/import and Benchling interaction belong in SLS or a layer above SLS
  and SCHAV. The core consumes general evidence categories; vendor-specific
  conversion belongs elsewhere or in changeable example configuration.
- Build around general analysis tasks; genome/plasmid/amplicon modes and whether
  they belong in an upper interface remain open. Support clonal, mixed or both analysis
  assumptions. The user wants help judging whether a sample is actually clonal.
  Do not equate a reported allele fraction with calibrated clone abundance.
- Vendor per-base TSV inclusion and our own per-base calculation are independent
  options. Either can run alone; both can appear side by side. Retain our calculation
  for samples without TSVs. The user trusts vendor numerical evidence; independent
  recalculation is not a mandatory acceptance gate for vendor data.
- Preserve evidence provenance and coordinate systems: a vendor consensus-coordinate
  table cannot simply be relabelled as an intended-reference table.
- quickalign should remain simple alignment plus basic tracks/browser bundles.
  Variant calling belongs in SCHAV. Exact basic-track boundaries remain open.
- asat remains separate. splicemid's mixed structural plasmid-population reconstruction
  goal is excluded; revisit its approach later with mitochondrial-analysis ideas.
  Ordinary observed-versus-intended assembly structural comparison may still fit.
- Reuse gcev and PR17 selectively. No shared library, direct pipeline dependency,
  caller set, file schema, mode contract or implementation plan has been selected.

Vendor research found different evidence availability across bacterial/fungal WGS,
plasmid, standard amplicon and Premium PCR. In particular, plasmid/standard amplicon
downloads can be consensus-filtered; Premium PCR preserves full-length molecules
but does not promise an inventory of minority haplotypes. Consult the detailed
research for service-specific deliverables and uncertainties before generalizing.
These differences motivate explicit evidence contracts, not necessarily separate
top-level packages. Recheck official sources when resolving time-sensitive details.

## Historical repository setup and separate quickalign assignment

The following records the earlier handoff's snapshots and authorized quickalign task,
not a fresh statement of its current implementation status. Recheck its checkout
before drawing conclusions; later SCHAV worksheet inspection used the SHA above.

SCHAV was created with planning documentation only. Its initial main commit is
`1b1d1f88786af5fc41322eb7bab7c79cba4f4861`. The prior discussion/research copies
in quickalign are marked superseded. SCHAV is their maintained home.

The user separately requested a quickalign branch based on main that retains
independent PR17 improvements and the ability to skip display BAMs entirely, adds
the selected Illumina minimap2 `-x sr -B4` correction, and excludes mixed-analysis
features. ONT retains `-x map-ont`. This final clarification supersedes the earlier
restriction to changes already implemented in PR17.

Circular-reference support is excluded from quickalign: the user accepts some
alignment artifacts at the origin for quick visualization. Keep that product decision
distinct from SCHAV's still-open requirements for quantitative evidence and circular
coordinates. The BWA-MEM2 linear-placement defect is a separate correction and is
included in the quickalign task. No reconfirmation of these choices is needed.
This parallel assignment does not authorize SCHAV implementation or a feature port.

The complete PR17 code and history are preserved in quickalign on the remote branch
`preserve/pr17-mixed-population-for-schav` at
`426a4fd8e8a72556868fd9bb67f3999ab9c55cdb`.
The original `qbk-polly/feature/mixed-population` branch and draft
[PR17](https://github.com/jonjoet/quickalign/pull/17) also remain.
At the original handoff, quickalign main was `a2863b5d0aa40b66bff768b80437be6f173d09a6`;
mixed analysis was never merged into it. Preserve the archived feature ref.

## What was tried and what remains open

An earlier handoff would have continued circular/caller implementation on PR17.
The user paused that direction to reconsider repository responsibilities. Its
scientific findings remain relevant; its implementation instructions are superseded.

The circular experiment tested selected count rows from two alignment frames on one
error-free 4096-base fixture. It did not run FreeBayes, stitch BAMs, establish general
boundary rules, or validate real-world sensitivity. Historical artifacts are not
acceptance evidence for new code.

Earlier opening topics (now partly answered above), retained for context:

- Which user questions and outputs should define the first useful SCHAV workflow?
- Which evidence combinations should be first-class: reads, assembly, vendor tables,
  or combinations? What reference roles and coordinate transforms do they need?
- What should genome/plasmid/amplicon modes control, versus independent population,
  ploidy, topology and evidence settings?
- How should agreement, disagreement and insufficient evidence be presented?
- Which existing code should be reused, and through what dependency boundary?

The repository survey was local and not an exhaustive audit of the GitHub account.
SLS was not inspected. Do not present proposed integration details as existing SLS
capabilities. No splicemid issue documenting the mitochondrial direction was found
during the earlier check; no issue was created.

## Acceptance and constraints

A successful continuation advances the architecture discussion and records settled
decisions, reasons and unresolved questions without prematurely implementing them.
Preserve prior reasoning when decisions change. Check and re-read memory documents
immediately before targeted edits; coordinate writers through Paseo.

Do not scaffold runtime code, run new pipeline experiments, port features, change
repository visibility, merge branches or treat these notes as implementation approval.
No tests are needed merely to continue the discussion. When new experiments are
later authorized, follow applicable Docker, provenance and artifact-retention rules.
Commit planning docs with the writing model identified in the commit-message body.
