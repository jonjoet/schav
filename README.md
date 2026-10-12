# SCHAV — Sequence comparison, heterogeneity analysis, and validation

SCHAV is a planned Nextflow pipeline for comparing sequencing reads and/or
consensus assemblies against reference or intended sequences and reporting
supported differences. Genome, plasmid and amplicon workflows are under discussion,
with clonal and mixed-population analysis options.

**Status: planning and research only.** This private repository currently holds
the discussion and evidence inherited from quickalign. It contains no runnable
pipeline yet. Creating this repository does not authorize pipeline implementation.

## Start here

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
- quickalign retains its simple alignment and basic-track purpose. Existing gcev and
  quickalign implementations are candidates for reuse; the migration is not designed yet.
- Reconstructing mixed structural plasmid populations remains outside SCHAV's intended
  scope. splicemid may contribute code or lessons without contributing that product goal.

The discussion record distinguishes user directions from proposals and unresolved
questions. Continue design there before selecting implementation details.
