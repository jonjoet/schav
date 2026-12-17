# Milestone 2 planning context

Claude Opus 5.5 (`claude-opus-5-5`) recorded this transition on 2026-10-23.
The starting revision was `b43ba86`, comprising the accepted milestone 1 code
at `f2f9c5c` and its [documentation checkpoint](2026-10-12-design-continuation.md).
See [PR #10](https://github.com/jonjoet/schav/pull/10).

## Milestone 2 specifics

- **Requirements:** the overview's Milestone 2 section and Accepted circular arithmetic in `docs/plans/2026-10-17-milestone-overview.md`, plus the handback `docs/discussions/2026-10-21-requirements-handback.md`. These are settled; do not reopen them.
- **User direction:** keep heavy read-file handling limited in milestone 2 too. Small read fixtures, and "perhaps changing the fixture". Milestone 1's read check is first-record only.
- **Reuse:**
  - quickalign `7e66592` (mosdepth/coverage, minimap2 `map-ont` and `-x sr -B4`).
  - PR17 `426a4fd` (composition; inspect it with `git show`).
  - The milestone 1 code on this branch.
  - The infrastructure baseline is gcev PR #1 `ff07be6` (parser v2, `cc-resource-v1`), not gcev main.
- **Still parked or deferred:** the VCF circular-adjacency design (do not investigate it), #7, #8, #9, and the Illumina caller selection, which happens after milestone 2 and before milestone 3.
