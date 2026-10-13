# SCHAV planning index

Prepared by GPT-6 Astra (`gpt-6-astra`), 2026-10-13. The user accepted starting this
discussion sequence ("Excellent! ... let's start on your plan!") and asked the
assistant to manage cross-session coordination. **The technical recommendations
remain proposals, not an approved implementation plan.** No pipeline work is authorized.

## Resume

Active topic: **reference groups, the four tables and observed-only inputs**.
The user is reconsidering separate parent/expected fields and wants to avoid both
in v1 unless omission would cause substantial later rework. Start there; do not
reopen already clarified coverage/composition/call defaults.

Read this index, the [current architecture record](2026-10-13-architecture-record.md)
and only the sources relevant to the topic. The [verbatim feedback](2026-10-13-user-architecture-feedback.md)
includes the latest follow-up. The [handoff](../handoffs/2026-10-12-design-continuation.md)
retains older provenance. Earlier aid layouts are not requirements.

Opening proposal, not yet accepted: one generic reference FASTA and optional donor
FASTA per named group, with their optional GFFs. Example groups: yeast parent +
donor A; the same parent + donor B; intended plasmid sequence + no donor. The
group ID identifies the analysis grouping; it is not the FASTA's identity.
Question pending: does one `reference_fasta` input cover v1 parent and intended
sequence use cases? Parent versus expected may remain descriptive metadata without
changing the comparison operation. Observed-only is the next edge case to address.

**Current checkpoint:** user is compacting before answering this opening proposal.
They may paste the previous explanation back; no technical acceptance is implied.
Resume with their response, not another planning overview.

## Proposed discussion order

| Round | Questions to resolve | Small durable result |
| --- | --- | --- |
| 1. Inputs and identity | Group versus reference sequence; parent/expected naming; donors; four tables; read sets/pairs; observed-only. | A few example input rows for representative cases, with allowed/unsupported combinations. No final schemas yet. |
| 2. Evidence and coordinates | Which reads map to which sequence; coverage versus composition versus calls; topology; half rotation/quarter ownership and caller events. | Operation/input/output matrix, coordinate/counting rules and unresolved validation cases. |
| 3. Outputs and viewing | Inventory actual gcev outputs; multisample assembly/coverage tracks; bundle unit; retained tables; minimal BAM viewing without display sampling. | Keep/defer/drop list with reasons, plus a default-view sketch only if useful. |
| 4. Delivery plan | First useful release; what is required up front versus incremental; code reuse; testable milestones. | Ordered implementation slices, dependencies and acceptance examples. Detailed task plans only when a slice is ready and authorized. |

Example cases for round 1: several observed assemblies sharing reference+donors;
one sample assigned to two donor-defined groups; reference+reads without an assembly;
observed assembly+reads without an external reference. These expose contradictions
earlier than debating column names in isolation. Cases are discussion aids, not
additional required modes.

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
  turn or for a fresh implementation worker yet. No new delegation was made here.
- Before implementation: consolidate the agreed design, then sequence milestones,
  then detail only the next milestone. Avoid a complete task-by-task plan for
  features whose inputs and output behavior are still changing.

## Initial assessment to discuss (assistant proposals)

- **Four tables are reasonable:** groups, sample–group assignments, input items,
  optional contig topology represent different relationships. Rename the “samples”
  table to assignments for clarity. For paired reads, consider one read-set row
  with `read1`/`read2` instead of an arbitrary sister-file link; decide alongside
  file type, technology and whether files are combined. A single wide table repeats
  data; nested YAML is another option but makes many-to-many assignments less clear.
- **Start with one generic reference per group:** keep group identity separate
  from sequence identity and preserve the sequence owning each artifact. That can
  leave room for later roles without implementing two-target workflows now.
  Merely labelling a reference “expected” need not trigger new mechanics. Exact
  columns and migration approach remain open.
- **Observed-only:** use the sample's assembly as its read-alignment target;
  omit assembly-versus-external-reference comparisons. Preserve its observed role
  rather than pretending it is expected. Whether this uses a group with no external
  reference, and whether bundles are per sample or contain multiple assemblies,
  needs discussion; cross-sample coverage has no common coordinate axis by default.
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
