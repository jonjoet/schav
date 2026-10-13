# Handoff: continue SCHAV design and architecture discussion

Prepared 2026-10-12 by GPT-6 Astra (`gpt-6-astra`).

Updated 2026-10-13 after the user reviewed the record and asked how to organize
discussion across context windows. **Start with the
[planning index](../discussions/planning-index.md), the
[architecture record](../discussions/2026-10-13-architecture-record.md) and
[verbatim feedback](../discussions/2026-10-13-user-architecture-feedback.md).**
These supersede conflicting older scope summaries below. No pipeline implementation
is authorized; do not create another aid unless requested.

**Compaction checkpoint — 2026-10-13:** the user accepted the discussion organization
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

Next proposed discussion: group identity, four input tables and observed-only.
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
