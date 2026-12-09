# Design discussions and research

Start with [the project README](../README.md) for SCHAV's purpose and current checkpoint.
Historical quickalign implementation specifications remain in the quickalign repository.

Start with the [planning index](discussions/planning-index.md) for the proposed
discussion order and current topic. The [2026-10-13 architecture record](discussions/2026-10-13-architecture-record.md)
is updated after the user's review,
covering the user's Opus-sketch and paper-informed feedback, existing code and open
questions. The [full user message](discussions/2026-10-13-user-architecture-feedback.md)
preserves every point. The [continuation handoff](handoffs/2026-10-12-design-continuation.md)
preserves recovery instructions, artifact paths and historical context.

The [three-milestone overview](plans/2026-10-17-milestone-overview.md) consolidates
shared requirements, stage outcomes, mandatory checks, additional proposed examples
and open decisions. Independent overview review completed on October 17. The
[October 21 requirements handback](discussions/2026-10-21-requirements-handback.md)
preserves the whole delegated discussion report and supersedes conflicting older
decisions; its accepted answers are incorporated into the overview. The user
approved the [milestone 1 implementation plan](plans/2026-10-22-milestone-1-plan.md).
The implementation includes input/selection contracts, shared preparation,
assembly comparison/review, combined BAMs, independent donor evidence and group
bundles. [The donor interface](interfaces/donor-evidence.md) records the frozen
contract. The project README covers launch, schemas, options, outputs, coordinates
and viewing; [container locks](containers/README.md) and [bounded
verification](../tests/README.md) give versions and recipes. Independent review
remains a separate gate.

The approved [M2 plan](plans/2026-10-28-milestone-2-plan.md) and frozen [read
interface](interfaces/read-evidence.md) govern read coverage/composition. The
phase 3 candidate includes analytical/browser products and durable acceptance
recipes. The single phase 4 capstone/browser pass, long-read observations and
independent review remain pending. Historical authorization statements below
belong to their dated discussions; later explicit user dispatches authorized
the current implementation.

The [handoff context audit](reviews/2026-10-12-handoff-context-audit.md) checks these
records against the pre-compaction conversation and original research, and records
repairs and the current local-versus-published documentation state.

The sequence-analysis suite is being reconsidered before further implementation:

- [Draw.io architecture starter](diagrams/architecture-start.drawio): historical
  draft, now set aside as a discussion method. [Instructions](diagrams/README.md).
  Files are nodes, processes label arrows, and metadata groups are containers.
  The user chose draw.io to simplify freely; this draft adds no scientific requirements.
- [Architecture worksheet](worksheets/architecture.html): historical local discussion
  aid, also set aside. [Instructions](worksheets/README.md).
  Worksheet proposals and annotations are not automatically settled requirements.
- [Simpler architecture sketch](worksheets/architecture-opus.html): a later,
  independent two-part attempt by Opus 5.5, requested by the user as a model
  comparison. [Instructions](worksheets/architecture-opus.md). Provisional drawing
  only; it settles nothing and leaves the earlier aids untouched.
- [Scope and responsibility record](discussions/sequence-analysis-scope.md): user
  directions, reasoning, repository boundaries, open questions and discussion history.
- [User architecture notes](discussions/2026-10-12-user-architecture-notes.md): verbatim
  substantive user messages from the continuation, preserved for compaction recovery.
- [Plasmidsaurus deliverables](research/2026-10-11-plasmidsaurus-deliverables.md):
  dated vendor research, numerical-evidence preferences and integration uncertainties.
- [Circular-reference findings](research/2026-10-10-circular-reference-findings.md):
  the research motivating the reconsideration, its limits and original evidence locations.

These are the maintained records for the ongoing SCHAV discussion. The original
scope and research records were copied from quickalign commit
`79fc1bfa51bf41d79e274e7e989def4b22d27811` on 2026-10-12, with repository-status
updates; the worksheet and continuation notes were added here later. The quickalign
copies are superseded historical records.
No pipeline implementation or PR17 integration is authorized by these documents.
