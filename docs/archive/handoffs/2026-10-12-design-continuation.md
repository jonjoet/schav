# Design history and milestone 1 review

Prepared 2026-10-12 by GPT-6 Astra (`gpt-6-astra`).

## Latest checkpoint 2026-10-22 — milestone 1 implemented and accepted

Claude Opus 5.5 (`claude-opus-5-5`) recorded this checkpoint.
GPT-6 Astra wrote the plan, which Claude Opus 5.5 reviewed. GPT-6.1 Sol
implemented it. Opus reviewed the code and Astra checked fidelity to the plan.

- **Plan:** [`docs/plans/2026-10-22-milestone-1-plan.md`](../../plans/2026-10-22-milestone-1-plan.md),
  Revision 4, committed `b543166` after four review rounds.
  - User rulings: validation runs as the first in-container pipeline step; read
    files get bounded first-record checks; a donor header marked circular warns and
    the donor stays linear; v2 parser only; gcev `ff07be6`'s shared `cc-resource-v1`
    contract is adopted.
  - That contract is still proposed. The plan pins it by hash and SCHAV follows any
    approved revision.
- **Implementation:** branch `m1-assembly-donor`, accepted at `f2f9c5c`.
  - The opt-in parallel split built donor task 4 on `m1-donor-evidence` (`073c41e`),
    merged as `5d22313`.
  - Opus and Astra reviewed `69c027f` and found no real blocker. The approved fix
    round ended at `f39f9e3`, and Opus re-reviewed it.
  - The two follow-ups at `f2f9c5c` addressed wording and parser consistency.
- **Reported checks at `f39f9e3`.** The 78-task synthetic run and ten Playwright
  scenarios passed. The original local artifacts are unavailable here.
- **Bounded outcomes:**
  - Native JBrowse multisample synteny renders.
  - An origin-crossing circular GFF feature keeps its supplied coordinates but shows
    only the segment up to the sequence end. This is recorded, not fixed.

## October 16 decisions and reviews

- **No BAM filtering or modification** to enforce analysis policy. Each downstream
  application uses its own settings. Coverage/composition exclude flags 1796 and
  retain supplementary pieces at calculation time; callers have native rules.
  This supersedes the earlier common caller-input filter/filtered-BAM wording.
- **Corrected quality decision:** FreeBayes native MAPQ1/BQ0; composition MAPQ1/BQ1;
  Clair3 ONT only, native MAPQ5 and no BQ exclusion (“BQ0” shorthand, not a global
  runner option). FreeBayes BQ1 was briefly accepted then explicitly withdrawn.
  Earlier 20/20 and 5/0 proposals are superseded. BQ1 preserves mpileup's overlap
  suppression for eligible proper pairs; it does not guarantee suppression of
  anomalous pairs or identical FreeBayes counts. Pooled-continuous FreeBayes remains
  selected; “defaults” here means quality handling, not resetting all options.
- **Assembly query rotation skipped for now**, private
  [issue #8](https://github.com/jonjoet/schav/issues/8). Use supplied origins,
  accepting split alignments and possible origin-related structural records.
  No dnaapler integration or user pre-rotation requirement. Special donor-origin
  handling is unnecessary for the user's expected dnaA-standardized targets.
- Require explicit `linear`/`circular` per reference and observed FASTA, no default
  or inheritance. `reference_topology` in groups, `topology` on observed assembly
  rows; tables authoritative. Automatic metadata extraction and mixed-topology
  input/overrides deferred; internal per-contig metadata/full-target mapping retained.
- Half rotation/quarter ownership remains the direction. Inconsistent cross-frame
  placements can credit one query base at different loci; accept this for now.
  Private [issue #7](https://github.com/jonjoet/schav/issues/7) defers analysis with
  test and real data; not a v1 prerequisite.
- Call ownership uses caller-reported VCF `POS`, including padding, translated to
  original coordinates. Keep the whole call from its owning frame. Build the
  sensible initial approach, then test/refine when implementation is authorized.
  Different representations can still cause losses/duplicates; no guarantee claimed.
- Bundle includes original-frame read alignments by default. Optional rotated-frame
  inclusion also supplies its rotated reference. This is packaging, not an analysis
  switch. Only summaries open initially, even with one sample; read BAMs,
  composition and caller tracks start closed.
- **Do not investigate VCF circular adjacencies now.** Resolve representation before
  implementing origin-crossing call output. This parks design work, not the
  capability beyond v1, and does not block unrelated work.
- GATK uses shifted human chrM for the control region and original alignments
  elsewhere; equal-quarter partition is our research approach, not GATK's exact
  rule. Its ordinary liftover/merge does not demonstrate origin-spanning conversion.

Opus 5.5 completed two read-only
reviews on 2026-10-16: existing ownership-boundary evidence, then the proposed
reported-POS rule. Reasoning is in the architecture record; exact evidence anchors
are in the tracked circular research note. Existing tests include substitution
pairs spanning switches, but no caller or spanning-indel test. Raw historical
artifacts were present when reviewed; their old `a2863b5` provenance is not
verification of current SCHAV.

Further completed read-only reviews, recorded with exact source anchors in the
architecture record:
- Same Opus agent: NucDiff/nucmer origin handling and quality-test evidence.
  NucDiff has some circular-start recognition but exact pure-rotation classification
  remains untested. Existing MQ/BQ tests verify mechanics, not optimal cutoffs;
  scientific fixtures mostly use error-free Q40 reads. One 20/20 vs 0/0 comparison
  confounds MAPQ and mate-overlap effects. No real-data threshold validation found.
- Astra: MAFFT and circular alternatives;
  no rotation strategy selected, now deferred under #8.
- Astra: Clair3 defaults, v2.0.3 source
  `81b680f43fd4c9f7ff158f90250d58df052ef53b` and corresponding inspected main.
  Native ONT C paths have no BQ20 filter; full alignment uses BQ as a feature.
  Clair3 excludes supplementary alignments internally despite their preservation
  upstream. No runtime validation or SCHAV version pin selected by this review.

## Early design priorities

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
See also [quickalign PR17](https://github.com/jonjoet/quickalign/pull/17).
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
