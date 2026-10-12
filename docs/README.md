# Design discussions and research

Start with [the project README](../README.md) for SCHAV's purpose and planning status.
Historical quickalign implementation specifications remain in the quickalign repository.

Continue with the [design discussion handoff](handoffs/2026-10-12-design-continuation.md),
which now resumes at the editable draw.io starter and includes current decisions, exact
artifact paths, verification provenance and historical quickalign context.

The [handoff context audit](reviews/2026-10-12-handoff-context-audit.md) checks these
records against the pre-compaction conversation and original research, and records
repairs and the current local-versus-published documentation state.

The sequence-analysis suite is being reconsidered before further implementation:

- [Draw.io architecture starter](diagrams/architecture-start.drawio): small native
  editable diagram for the current discussion. [Instructions](diagrams/README.md).
  Files are nodes, processes label arrows, and metadata groups are containers.
  The user chose draw.io to simplify freely; this draft adds no scientific requirements.
- [Architecture worksheet](worksheets/architecture.html): local interactive discussion
  aid with editable mappings and JSON export/import. [Instructions](worksheets/README.md).
  Worksheet proposals and annotations are not automatically settled requirements.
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
