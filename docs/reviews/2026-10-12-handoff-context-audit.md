# Handoff context audit — 2026-10-12

Reviewer: GPT-6 Astra (`gpt-6-astra`). Requested by the user after compaction
during documentation preparation. This was a document/source review, not pipeline
verification or a fresh vendor-service survey. No new advisor was launched.

## Scope and conclusion

Audited quickalign documentation at `0d58d15e3051331d4ad971ff5740f34d50fe3f75`
and SCHAV documentation at `a0c7abe`, plus the repairs in this commit.
The core user decisions and their reasons survived. The review found a stale
circular-support implication, an omitted secondary genotyping caveat, and a
research-preservation gap; these are corrected below.

The earlier mapper omission was already repaired before this audit: the current
quickalign handoff explicitly includes Illumina `-x sr -B4` and display-BAM skipping,
while excluding mixed analysis and circular-reference support. Do not revive the
intermediate "only already in PR17" restriction.

## Decisions checked against conversation history

| Context | Maintained location / result |
| --- | --- |
| SCHAV name, private under jonjoet, discussion before implementation | README, scope record, design handoff; private visibility rechecked. |
| Common purpose: reads and/or consensus/assemblies versus reference or intended sequence | Scope record and design handoff retain flexible evidence entry points. |
| Genome/plasmid/amplicon and clonal/mixed/both | Preserved as design direction; exact modes, ploidy assumptions and contracts remain open. |
| One explicit-file Nextflow analysis pipeline; SLS or upper layer handles automated vendor import and Benchling | Preserved, including distinction between explicit evidence parsing and automated discovery/import. |
| Vendor TSV inclusion and independent per-base calculation separately controlled, either alone or side by side | Preserved in scope, research and design handoff; no mandatory recalculation gate. |
| Vendor coordinates, read-selection history and uncertainty | Preserved; vendor evidence is usable, not silently treated as unfiltered reads or intended-reference coordinates. |
| asat separate; splicemid code/lessons reusable but mixed structural-population goal excluded | Preserved, including mitochondrial-inspired revisit and absence of a recorded issue at the earlier check. Ordinary assembly structural comparison remains a proposal. |
| gcev expected/parent/query roles, donor evidence, careful coordinates | Retained as reuse proposals, not an approved rewrite or fixed implementation. |
| Quickalign mapper correction and optional display-BAM skipping | Explicit final requirements; ONT map-ont unchanged, full BAM/coverage retained. |
| No quickalign circular correction; some origin artifacts acceptable for visualization | Explicit final scope; this is not a scientific acceptance rule for SCHAV. |
| Preserve full PR17 features for later SCHAV reuse | Original and dedicated remote preservation branches both verified at `426a4fd8e8a72556868fd9bb67f3999ab9c55cdb`. Main remains `a2863b5d0aa40b66bff768b80437be6f173d09a6`. |
| Opus second opinion later | No architecture advisor started; prior circular-research Opus review is distinct. |

## Gaps repaired

1. The circular research note still said circular support could matter to quickalign.
   Its historical motivation is now retained alongside the explicit later decision
   to accept origin artifacts and omit that work from quickalign.
2. The vendor synthesis omitted the side research's genotyping caveat that PCR
   recombinant chimeras can be reported as ordinary alleles. It is now recorded
   as a dated finding, relevant only if that separate service is later supported.
3. The full Sol research response existed only in the agent timeline. It is now in
   [the source appendix](../research/sources/2026-10-11-plasmidsaurus-research-agent.md),
   preserving exact advertised file inventories, software descriptions, library
   distinctions and caveats that the concise synthesis omitted. Its early packaging
   recommendations are clearly historical and subordinate to the user's later scope.

## Materials compared and preservation checks

- The complete available curated Paseo timeline of parent agent
  `073bbd0e-32b9-4033-ad82-3b3ab4f791d2`, including pre-compaction discussion,
  user corrections and later scope changes.
- Original final Plasmidsaurus response from agent
  `2910eab3-aa8c-4717-833b-7b7fcf926206`.
- Side discussion responses `79495927-27cf-4ed4-b3a0-b269e41a5428` (software
  disclosure/genotyping) and `2567f992-fcc2-4d00-bcf2-e0043660e3e1` (TSV/AB1 trust).
- `/home/qbk/qbk-code/quickalign/.polly/pr17-circular-implementation-handoff-2026-10-11.txt`
  and the report/review in
  `/home/qbk/qbk-code/quickalign/.polly/circle-detection-frequency-2026-10-10/`.
  The original instructions are superseded; bounded scientific findings remain.
- Both research notes copied byte-for-byte from quickalign `79fc1bf` to SCHAV
  `1b1d1f8`. All four historical quickalign documents still retain their original
  bodies beneath superseded notices.
- Checked current local documentation links, diff whitespace, branch refs and privacy.
  No scientific results were rerun or revalidated against raw experiments.

Still intentionally open: SCHAV's exact evidence/file contracts, callers, mode
behavior, circular-coordinate representation, reporting, code-sharing strategy and
migration sequence. These are discussion questions, not context lost in compaction.

At audit completion, the documentation updates after SCHAV's initial `1b1d1f8`
publication were local on `docs/design-handoff-2026-10-12`; quickalign handoffs were
local on `docs/sequence-analysis-scope-2026-10-12`. The user subsequently authorized
pushing both documentation branches. Start the next sessions in these existing
checkouts, or check out those branches in a fresh clone. Publishing the branches does
not put the handoffs on main. PR17 preservation is on its separate remote branch. Original ignored circular reproduction files remain host-local; their
exact locations and the limits of their portability are documented in the research
note. Nothing in this audit merges, publishes or implements pipeline changes.
