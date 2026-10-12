# Handoff: continue SCHAV design and architecture discussion

Prepared 2026-10-12 by GPT-6 Astra (`gpt-6-astra`).

## Task

Continue the user's design/architecture discussion in
`/home/qbk/qbk-code/schav`. **Discuss first; do not implement a pipeline.**
Read the existing record before proposing architecture. Begin with a concise
assessment of the most consequential remaining choices and discuss them with the
user. Keep decisions, alternatives and reasoning durable in the existing docs;
distinguish user decisions from your proposals.

The repository is private: [jonjoet/schav](https://github.com/jonjoet/schav).
Keep it private. SCHAV means **Sequence comparison, heterogeneity analysis, and
validation**. The user wants to bring Opus in for second opinions later, but has not
requested a new advisor yet. Start one-to-one; use Paseo if later asked to delegate.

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
  and SCHAV. Explicit parsing of supplied vendor evidence can still belong here.
- Consider genome, plasmid and amplicon modes, with clonal, mixed or both analysis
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

## Current state and parallel work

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
quickalign main is `a2863b5d0aa40b66bff768b80437be6f173d09a6`;
mixed analysis was never merged into it. Preserve the archived feature ref.

## What was tried and what remains open

An earlier handoff would have continued circular/caller implementation on PR17.
The user paused that direction to reconsider repository responsibilities. Its
scientific findings remain relevant; its implementation instructions are superseded.

The circular experiment tested selected count rows from two alignment frames on one
error-free 4096-base fixture. It did not run FreeBayes, stitch BAMs, establish general
boundary rules, or validate real-world sensitivity. Historical artifacts are not
acceptance evidence for new code.

Useful next discussion topics, without turning them into a preselected design:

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
