# SCHAV — Sequence comparison, heterogeneity analysis, and validation

SCHAV is a planned Nextflow pipeline for comparing sequencing reads and/or
consensus assemblies against reference or intended sequences and reporting
supported differences. Validation and heterogeneity analysis share general sequence
analysis tasks, with clonal and mixed-population analysis options. Specific biological
modes and their placement in the pipeline or a higher-level interface remain open.

The initial priority is the currently used gcev subset: parent versus observed
sequence, with optional donor sequences, expressed initially as generic reference
versus observed comparison. Clear evidence presentation, particularly JBrowse bundles,
comes first; automated validation verdicts are not an initial goal. Multiple samples
per reference are required. Parent/expected roles, combined runs and possible
observed-only runs are now being considered together. The exact subset, bundle
grouping and coordinate handling still need discussion before implementation.

**Status: milestone 1 implementation, Phase B checkpoint.** Assembly comparisons,
query review, combined assembly BAMs, independent donor evidence and per-group
JBrowse packaging are wired. Fast checks cover conversion, ownership, publication,
opening rules and portability. The single integrated run, browser inspection and
independent review remain pending; this checkpoint is not a verified analysis
release. The approved scope is the [milestone 1 plan](docs/plans/2026-10-22-milestone-1-plan.md).
See [tests](tests/README.md), [container locks](docs/containers/README.md) and the
[frozen donor interface](docs/interfaces/donor-evidence.md).

## Start here

- [Continuation handoff](docs/handoffs/2026-10-12-design-continuation.md) — resume
  direct discussion from the user's description; both structured aids are set aside.
- [Draw.io architecture starter](docs/diagrams/architecture-start.drawio) — historical
  draft; [notation and editing guide](docs/diagrams/README.md).
- [Local architecture worksheet](docs/worksheets/architecture.html) — historical
  draft; [usage notes](docs/worksheets/README.md).
- [Scope and responsibilities](docs/discussions/sequence-analysis-scope.md)
- [Plasmidsaurus evidence and deliverables](docs/research/2026-10-11-plasmidsaurus-deliverables.md)
- [Circular-reference findings](docs/research/2026-10-10-circular-reference-findings.md)
- [Documentation index and provenance](docs/README.md)

## Established boundaries

- Nextflow inputs are explicitly specified files. Automated Plasmidsaurus discovery,
  acquisition/import and Benchling interaction belong in SLS or an automation repo
  above SLS and SCHAV.
- Vendor per-base TSV inclusion and SCHAV's own per-base calculations are independently
  controlled capabilities. Either source can be used alone, or both shown side by side.
- The core should consume general evidence categories, not encode Plasmidsaurus
  services. Vendor-specific adaptation belongs outside the core; its location in
  external tooling or changeable example configuration remains to be decided.
- quickalign retains its simple alignment and basic-track purpose. Existing gcev and
  quickalign implementations are candidates for reuse; the migration is not designed yet.
- Reconstructing mixed structural plasmid populations remains outside SCHAV's intended
  scope. splicemid may contribute code or lessons without contributing that product goal.

The discussion record distinguishes user directions from proposals and unresolved
questions. Continue design there before selecting implementation details.
