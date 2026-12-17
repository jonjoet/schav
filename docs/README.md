# SCHAV documentation

For setup and a first run, see the [README](../README.md). Input tables, options,
output files and JBrowse behavior are covered in the [usage reference](usage.md). To try the pipeline with generated data, run the
[synthetic demo](../tests/README.md#synthetic-demo).

## Reference

- [Donor evidence](interfaces/donor-evidence.md) and [read evidence](interfaces/read-evidence.md)
  define the files and coordinate conventions.
- [Container versions](containers/README.md) and [resource limits](interfaces/cc-resource-v1.md)
  describe the runtime.
- [Test recipes](../tests/README.md) explain how to run and inspect the checks.
  The [dated results](../tests/README.md#verification-record) distinguish
  the December unit and synthetic runs from the [October browser review](reviews/2026-10-28-milestone-2.md).

## Design and review history

- The [architecture record](discussions/2026-10-13-architecture-record.md),
  [independent review](reviews/2026-10-13-opus-record-review.md) and
  [requirements discussion](discussions/2026-10-21-requirements-handback.md)
  explain the design choices. Later decisions supersede earlier proposals.
- The [milestone overview](plans/2026-10-17-milestone-overview.md) covers both
  implemented and proposed work. The plans cover [assemblies and donors](plans/2026-10-22-milestone-1-plan.md),
  [read evidence](plans/2026-10-28-milestone-2-plan.md) and
  [packaging](plans/2026-12-10-packaging-links-plan.md).
- [PR #15](https://github.com/jonjoet/schav/pull/15) explains how review
  corrected an assistant's interpretation of the sequence-end filter.
- The [circular-reference findings](research/2026-10-10-circular-reference-findings.md)
  and [Plasmidsaurus deliverables](research/2026-10-11-plasmidsaurus-deliverables.md)
  summarize earlier research from quickalign `79fc1bf`.

[Archived material](archive/) contains early design aids, discussion excerpts
and historical handoffs.
