# SCHAV scope and responsibility record

Started from discussion on 2026-10-11; current restart pointer updated 2026-10-21.
Recorded by GPT-6 Astra (`gpt-6-astra`).

**Latest detail:** the [October 21 requirements handback](2026-10-21-requirements-handback.md)
and reconciled [milestone overview](../plans/2026-10-17-milestone-overview.md)
supersede conflicting historical summaries below, including table layout,
technology timing, caller scope, browser defaults and completion policy. Overall
review of the October 17 overview is complete; the delegated answers are recorded
and no further review is pending. Consult the latest [planning index](planning-index.md)
and await the user's next instruction. No tasks or implementation are authorized.

**Earlier detail:** [2026-10-13 architecture record](2026-10-13-architecture-record.md),
with [verbatim user feedback](2026-10-13-user-architecture-feedback.md), supersedes
conflicting earlier continuation notes below. Those notes retain the discussion's
history, not the current release scope. The new record separates directions,
tentative input tables, deferrals and unresolved choices, with code/research anchors.
The earlier restart point was orientation to the milestone overview before its
review. VCF circular-adjacency design remains parked until
before implementation of origin-crossing call output. Earlier reviews are recorded
in the architecture/research records; no review of the overview is pending.

The intended scientific task is to take a reference sequence, align reads and/or
consensus sequences, and call differences. The discussion is about which existing
and future projects should own that work. It began by reconsidering the proposed
quickalign PR17 circular implementation, rather than starting it.

**Status:** discussion record, not an implementation specification. The user has
authorized the private `jonjoet/schav` repository and migration of these records.
SCHAV pipeline implementation remains outside the current discussion. The user
separately requested a quickalign handoff that retains independent PR17 improvements
and display-BAM skipping, adds the selected Illumina mapper correction, and excludes
mixed analysis and circular-reference support. That separate assignment does not
authorize SCHAV implementation or a PR17 merge. Earlier circular implementation instructions do not govern either task.

## User directions

| Topic | Direction established in the conversation |
| --- | --- |
| quickalign | Simple read alignment, basic tracks and quick visualization. Retain optional display-BAM skipping; correct Illumina mapping with minimap2 `-x sr -B4`. Exclude mixed analysis and circular-reference support; some origin alignment artifacts are acceptable for this purpose. Variant calling belongs in SCHAV. |
| Successor purpose | Determine how reads and/or assemblies match a reference or intended sequence. Comparison methods should be flexible. |
| Initial priority | Recreate gcev reference-versus-observed with optional donors. User accepted one generic reference per named group, without parent/expected labels in v1. Comparing plasmids/amplicons to their intended sequence uses the same input. An additional expected sequence per group is a later extension; three-way deferred. |
| Evidence presentation | Validation and heterogeneity analysis are overlapping uses of general sequence analysis tasks. Prioritize clear evidence, especially JBrowse bundles, over automated verdicts. The backronym does not define requirements. |
| Population assumptions | Run analyses with their own assumptions rather than a global clonal/mixed mode: Clair3 for ONT clonal calling, FreeBayes mixed calling and composition without a population-model assumption. Illumina clonal caller open; first functional version may be ONT-only. |
| Sequence types | Build around general sequence analysis tasks. Genome/plasmid/amplicon modes were considered earlier; whether such modes belong in the pipeline or a planned higher-level interface remains open. |
| Execution interface | Remain a Nextflow pipeline with input files explicitly specified. |
| Multiple samples and input style | Multiple samples per group, multiple files per sample; working preference for samples assignable to multiple groups. Named group has one optional generic reference and optional donor FASTA/GFF; group and sequence identities distinct. Observed-only groups may share a bundle but never a genomic overlay across samples. Working tables: groups, sample/group assignments, input files; per-contig override table deferred. One observed assembly per sample; each read input is one FASTQ or Illumina R1/R2 pair. Exact schemas still need specification. |
| Browser scope | Preserve synteny/differences and gcev review regions as-is, add combined assembly BAM and multisample synteny if supported, include quickalign's multisample coverage overview. Bundle per group; only summaries open initially even with one sample. Original-frame read alignments included by default; rotated alignments plus rotated reference optional. Sampled display BAM generation deferred. IGV out; general HTML deferred with no issue. |
| Donor defaults | Keep placements on reference and observed; n+1 for n samples and one active reference. Independent/default-on reference/observed options carry over from 2026-10-12. Separate expected/both-role execution deferred. Skip reads-to-donor for now. |
| Topology | Explicit linear/circular per reference and observed FASTA, authoritative table declarations with no default/inheritance. Mixed-topology inputs/overrides deferred; internal per-contig metadata and full-target mapping retained. Half rotation/quarter ownership direction; calls follow reported POS, including padding, mapped to original coordinates. Cross-frame placement inconsistency accepted for now, analysis deferred in #7. VCF circular-adjacency design must precede implementing origin-crossing call output, but is parked now. |
| External automation | Plasmidsaurus detection/import and Benchling interaction belong in SLS or a new automation repo built on SLS and this pipeline. |
| Vendor-specific adaptation | Do not build Plasmidsaurus into the core. Assign its deliverables to general evidence categories. Vendor-specific imports should probably live elsewhere, or in changeable example configuration; exact placement is unresolved. |
| splicemid | Treat its existing approach as an unsuccessful attempt, with potentially useful code and lessons. Revisit later with an approach drawn from mitochondrial genome analysis. Its specific goal of mixed structural plasmid populations does not belong in the gcev successor. |
| Vendor numerical evidence | Prefer Plasmidsaurus per-base TSVs over extracting numbers from AB1. The user generally trusts their bioinformatics and numbers; undocumented internals alone are not a reason to reject their evidence. |
| Independent per-base calculations | Coverage, composition and calls default on, independently of supplied TSVs, with off switches. Supplied per-sample TSV tracks deferred in issue #2; keep routes independent. Scaffolding limits supplied tables mainly to plasmids/amplicons. |

The user selected a new private repository, `jonjoet/schav`, on 2026-10-12.
**SCHAV** expands to **Sequence comparison, heterogeneity analysis, and validation**.
References below to the gcev successor mean SCHAV. How much existing gcev and
quickalign code to reuse or redesign remains open.

## What goes where

| Component | Intended responsibility | Boundary or unresolved detail |
| --- | --- | --- |
| quickalign | Explicit read/reference assignments, alignment, basic calculated tracks and inspectable browser bundles. | Retain display-BAM skipping and correct Illumina mapping. Mixed-analysis composition is excluded from this branch. Circular-origin artifacts are accepted for quick visualization; no circular correction is planned here. |
| gcev successor | Reference/expected comparison, differences, read evidence and analyses with their own assumptions. | Clair3 ONT and FreeBayes directions selected 2026-10-13; schemas, exact outputs, Illumina clonal calling and release staging remain open. |
| SLS or an automation repo above SLS and the pipeline | Automated vendor detection/import, result-file discovery and coordination with Benchling. | This discussion did not inspect SLS or decide whether that automation is inside SLS or a new repo. Generating pipeline input declarations is a plausible integration, not a settled interface. |
| asat | Assembly scaffolding/improvement and annotation transfer. | Remains a separate concern; not a mandatory prerequisite for every future verifier input. |
| splicemid or a future replacement | Reconsider mixed structural plasmid-population analysis separately. | Reuse specific code only after evaluating its assumptions; do not inherit the current clustering strategy or product goal. |

Ordinary structural differences between an observed assembly and its intended
reference can still belong in the successor. That does not imply reconstructing
all distinct structural molecules in a mixed plasmid sample. This is the proposed
interpretation of the user's scope exclusion, not a detailed structural-calling design.

## Why one analysis pipeline currently makes sense

The user summarized the common task as:

> fundamentally, the task is take a reference sequence, align reads and/or consensus, and call differences.

Different vendor deliverables initially suggested either multiple packages or a
vendor importer within the analysis package. The subsequent interface clarification
places automated Plasmidsaurus import and Benchling interaction outside the pipeline.
That removes a major reason to split the scientific analysis by vendor service.

The current working preference is therefore one analysis pipeline, with separate
internal workflows where evidence or assumptions differ. SCHAV is the selected
repository; its eventual internal package structure remains open. Earlier discussion
left service-specific parsers inside the pipeline as an option. The later user
clarification narrows this: build the core around general evidence categories, with
Plasmidsaurus-specific adaptation elsewhere or in changeable example configuration.
This also remains distinct from detecting services, discovering downloads or managing
vendor orders; the precise adapter location has not been selected.

The following are design proposals to carry forward, rather than approved contracts:

- Keep evidence availability (reads, assembly or both), per-contig topology,
  population/ploidy assumptions, and reference roles separate. Genome/plasmid/amplicon
  presets need not silently determine all four.
- Preserve gcev's useful distinction between query/observed sequence, expected
  sequence and parent sequence. Retain coordinate ownership and donor evidence
  where relevant without requiring all inputs for every use case.
- Allow reads-only and assembly-only paths. Current gcev's finished-assembly/GFF
  entry requirements should not be inherited automatically for small constructs.
- Present evidence supporting a clonal interpretation alongside evidence it does
  not explain. Disagreement alone is not proof of a mixture.
- Distinguish supported agreement, supported disagreement and insufficient evidence.
- Preserve whether evidence is vendor-provided or independently calculated, and
  which sequence supplies its coordinates. A vendor-consensus table cannot simply
  be relabelled as an intended-reference table.

## Existing work to preserve and assess

quickalign main already has the simpler alignment-and-tracks scope. Mixed calling,
composition and independent display skipping are implemented on PR17's branch.
Consequently, reconsidering their destination does not itself require a functional
rollback on main. The user's final clarification requests a separate branch from
main that retains independent PR17 improvements and `--skip_display_tracks`, adds
the Illumina switch to minimap2 `-x sr -B4`, and excludes mixed-analysis features.
ONT remains `-x map-ont`. This supersedes the earlier limit to changes already in PR17.
Other independent extractions still need an audit.

Circular-reference support is excluded. The user accepts some alignment errors at
the origin for quickalign's purpose of quick visualization. This is a product-scope
decision, not a claim that those artifacts are scientifically harmless for SCHAV's
quantitative comparisons. The diagnosed BWA-MEM2 linear-placement defect is distinct
and is to be corrected through the mapper switch.

The full PR17 snapshot is preserved remotely in quickalign on
`preserve/pr17-mixed-population-for-schav` at
`426a4fd8e8a72556868fd9bb67f3999ab9c55cdb`, in addition to the original feature
branch. Keep this code for later SCHAV reuse. PR17 remains an open draft; its eventual
closure/merge disposition has not been decided. The exact quickalign task is in
`/home/qbk/qbk-code/quickalign/docs/handoffs/2026-10-12-pr17-improvements.md`.

The [circular-reference research note](../research/2026-10-10-circular-reference-findings.md)
preserves the important scientific findings and limits. Mapper/circular-coordinate
work, caller integration and browser alignment representation are distinct problems;
moving calling between repos does not settle all three.

The [Plasmidsaurus research note](../research/2026-10-11-plasmidsaurus-deliverables.md)
records service differences and the user's preference to use vendor TSV evidence.
Vendor evidence does not require independent recalculation as an acceptance gate,
but the pipeline must still offer its own per-base calculations independently.
Either source can be enabled alone, or both can be presented side by side.

The first local repository survey also identified these adjacent projects:

- `cc_homrecpred`: an upstream source of predicted intended sequences.
- `cc_dna_concat` and `crispr-drawer`: construct/design and donor context.
- `reannot`: annotation work, rather than the proposed comparison product.
- `mmseek`: sequence searching, with a different primary purpose.
- `oe_verify`: descriptive proteome comparison, rather than read/reference verification.
- `jt-dockerfiles/Services/Plasmidsaurus_AutoDownloader`: existing acquisition tooling
  identified in the survey; no decision to modify or incorporate it.

The survey was of available local repositories, not an exhaustive GitHub account audit.
As checked on 2026-10-11, splicemid's two issues concerned
[depth performance](https://github.com/jonjoet/splicemid/issues/1) and
[polished-consensus display](https://github.com/jonjoet/splicemid/issues/2).
Neither recorded the mitochondrial-analysis direction; no issue was created.

## Questions still open

1. Define the code reuse and migration path into SCHAV from gcev and quickalign.
2. Which basic calculated tracks belong in quickalign, and which PR17 components
   should be reused elsewhere or retained independently?
3. What are the exact explicit file/metadata contracts for each evidence type?
4. Beyond the established independent vendor-TSV and per-base-calculation options,
   which vendor outputs should be consumed and how should they influence the report?
   Parameter names, defaults and the exact side-by-side presentation remain open.
5. Which general operations and independently configurable assumptions are needed?
   Should any genome/plasmid/amplicon convenience modes live in the pipeline or in
   the planned higher-level interface?
6. How should circular references, indel/complex representations, counts and coordinate
   transforms be handled in analysis and display?
7. Which current implementations can be reused with confidence? A shared library,
   direct pipeline dependency or copied modules has not been selected.
8. What evidence and reporting are sufficient to help assess clonality without
   implying structural-population reconstruction or calibrated clone abundance?

## Architecture continuation — 2026-10-12

Assessment by GPT-6 Astra (`gpt-6-astra`), based on SCHAV documentation at
`0df2f2065b15195ad0184c519b18793acaf11e9a`, including both research notes and
the preserved vendor research response. This is a design interpretation of those
records, not new vendor research or experimental validation.

**User direction reaffirmed:** continue discussion and documentation one-to-one;
Opus may join later. Keep SCHAV private, retain the explicit-file Nextflow boundary,
independent vendor-TSV and calculated per-base options, and external automation
separation. No implementation is authorized. The assessment below contains
proposals and open choices; no new architecture decision has been made.

### Most consequential choices, in proposed discussion order

1. **What should the first useful report let the user conclude?** Comparing an
   observed sequence with an intended sequence, checking an engineered change
   against a parent, and assessing evidence of heterogeneity overlap but need
   different inputs and explanations. Proposed starting point: choose one concrete
   user workflow and sketch its report before selecting callers or file schemas.
   Separately report sequence agreement and evidence relevant to clonality. An
   assembly match alone cannot settle both. Agreement, disagreement and insufficient
   evidence are candidate report states, not an approved pass/fail policy. Whether
   conclusions apply to specified loci, a construct or an entire genome also needs
   deciding; a successful local check should not imply whole-sequence validation.

2. **How should different evidence sources support a common comparison?** The
   independent vendor/calculated switches are settled; reconciling their outputs
   is not. Proposal: retain each source's sequence, coordinates, read-selection
   history and stated count denominator, with explicit unknowns where necessary.
   Compare corresponding observations where justified and expose disagreement
   without automatically pooling counts or treating recalculation as the arbiter.
   Independent computation does not necessarily mean independent underlying data.
   This permits vendor-only use without requiring undocumented methods to be known.
   Exact metadata requirements and handling of incomplete metadata remain open.

3. **Which sequence owns each comparison and its coordinates?** Intended, parent
   and observed sequences have different roles; a single generic reference field
   may obscure the biological question. Proposal: preserve these roles where
   relevant without making all three mandatory. Keep source coordinates even if
   a report offers an intended-reference view. Insertions, repeated regions and
   rearrangements can prevent a simple one-to-one projection; unavailable or
   ambiguous correspondence should remain distinguishable from zero support.
   Circular rotation/orientation and origin-spanning events belong in this design
   before a specific alignment strategy is selected. The saved dual-frame count
   experiment is a candidate approach, not a validated general BAM/VCF contract.

4. **What do modes assume about the biology?** Genome/plasmid/amplicon could be
   comprehensive workflows or convenient presets over explicit evidence,
   topology, population and ploidy settings. The latter remains my preference:
   it makes assumptions inspectable without forcing every user to configure every
   detail. In particular, a clonal interpretation should not silently mean that
   only one allele is biologically expected at every position. The meaning of
   running clonal and mixed analyses together, how their conclusions are compared,
   and the evidence needed to question either interpretation are still open.
   Allele fractions remain observations under counting rules, not calibrated
   clone abundances. Mixed structural-population reconstruction remains excluded.

Code reuse follows these choices. gcev and PR17 can supply candidates, but choosing
their existing interfaces first could silently import entry requirements or
scientific assumptions. Copied modules, a shared library and direct dependencies
remain alternatives; none is selected here.

**Opening discussion question:** which real use case should anchor the first report:
an engineered isolate compared with intended and parent sequences, a plasmid or
amplicon checked against its intended sequence, or assessment of heterogeneity?
Choosing an example would set discussion order, not remove the other workflows
from the broader scope.

### User response: current gcev subset first

The user answered the four opening choices on 2026-10-12. These directions supersede
any conflicting emphasis in the preceding assessment; its proposals remain recorded
to preserve the reasoning history.

- **First useful scope:** parent versus observed with optional donor sequences is
  the part of gcev currently being used. Recreate that subset first, after further
  discussion. Start with generic reference versus observed; the parent/expected
  distinction can follow. gcev remains a useful, if overly complicated, model.
- **Scientific purposes:** validation asks whether the intended construct/organism
  was made; heterogeneity analysis compares reads expected to be mixed against a
  relevant reference. Their constituent operations overlap enough to share a
  package. Validation may include a heterogeneity component.
- **Presentation before verdicts:** convenient, clear evidence is the immediate
  goal, building on successful JBrowse bundles. The user is not eager for automated
  verdicts yet. The package name is a backronym, not a source of requirements.
- **Parallel interpretations:** a caller used under a clonality assumption (Clair3
  was the user's example) can coexist with composition analysis so the user can
  assess effective clonality. This does not select a caller, model, threshold or
  implementation order. Clonal and mixed analyses need not be mutually exclusive
  top-level modes.
- **General evidence inputs:** the user agreed with preserving source meaning and
  provenance. Categorize Plasmidsaurus data into general evidence types; do not
  build its service model into the core. External imports or changeable example
  configuration are candidate homes for vendor-specific handling.
- **General operations first:** avoid centering the pipeline on organism/product
  modes. Decide later whether convenience modes belong here or in the higher-level
  interface the user envisages. Coordinate handling should be discussed soon.

### Incremental construction: preliminary assessment, not an implementation plan

Read-only inspection of gcev at `002b0aa33199058f212de172afe1ae3855ae1049`
confirmed a useful separation in `subworkflows/local/structural_comparison.nf`,
`donor_placement.nf`, `donor_read_reporting.nf`, `read_evidence.nf`,
`jbrowse_bundle.nf` and their wiring in `workflows/gcev.nf`:

- Assembly comparison retains query- and target-frame differences separately.
- Donors are aligned independently against parent and query assemblies, with
  full and focused placement evidence. They do not construct an expected genome
  or translate coordinates between assemblies.
- Mapping reads against the donor reference is a separate optional operation from
  donor-to-assembly placement and from reads mapped to the observed assembly.
- The JBrowse workflow packages frame-specific assets, donor placements and
  tables. This assessment reads code; it does not revalidate its outputs.

These separations support an incremental SCHAV approach. My proposed early
conventions are deliberately smaller than the eventual feature set:

| Establish before producing durable outputs | Reason |
| --- | --- |
| Identify sequence content separately from its role in a comparison; identify contigs within that sequence set. | A generic reference can later be called parent or expected without changing which sequence owns existing evidence. |
| Associate every coordinate-bearing artifact with its owning sequence and coordinate convention; make comparison direction explicit. | A donor insertion may exist only in observed coordinates. A query-frame VCF can describe the reverse operation from a reference-frame VCF. Neither can safely be relabelled. |
| Preserve evidence type, source, analysis assumptions and processing/counting policy as each capability is added. | Assembly differences, read-based calls and per-base composition can coexist without being mistaken for the same measurement. No need to finalize unused caller schemas now. |
| Separate retained analysis evidence from browser selection and presentation. | Focused displays should not erase complete evidence, and adding a track should not require changing an unrelated analysis. |
| Treat optional analyses as independent operations over explicitly assigned files. | New callers, supplied numerical evidence and later comparison roles can be added without a vendor or organism mode becoming the central dependency. |

Capabilities that appear addable later include expected-sequence comparisons and
three-way interpretation, read-based variant callers, composition calculation,
external per-base evidence adapters, richer summaries, and higher-level presets.
This is an assessment of likely separability, not a release order or a guarantee
that arbitrary existing gcev modules can be copied unchanged.

Circular-aware analysis and general cross-assembly coordinate projection need not
be solved before an explicitly limited first workflow. However, once evidence is
presented quantitatively across an origin or projected into another sequence's
coordinates, the relevant correctness rules cannot be deferred. Explicit sequence
identity, topology and transformation provenance would keep that limitation visible.
No circular scope or algorithm has been selected.

The next donor-scope distinction to discuss is between (a) placing donor sequences
against reference and observed assemblies and (b) also mapping reads to donor
sequences. Both exist in gcev, but the user's request for the donor option does not
yet decide which exact outputs must be present in SCHAV's first useful subset.

### Worksheet scope and latest clarifications — 2026-10-12

The user requested an annotatable mapping of inputs to operations and outputs, then
authorized trying a local HTML worksheet. This authorizes the discussion aid, not
pipeline implementation. The [worksheet](../worksheets/architecture.html) and
[usage guide](../worksheets/README.md) preserve candidate mappings with discussion
statuses and original rationale. Editing a row does not automatically adopt it as
a requirement; exported edits will be reconciled through the conversation.

Latest user directions and preferences:

- Preserve gcev's central synteny and difference tracks while adding tracks/tables.
  Omit IGV reports and general HTML summaries for now. The design worksheet is
  separate from these excluded pipeline products.
- Donor alignment to both parent and observed makes sense as the default because
  it is inexpensive, but each should be individually choosable. This does not yet
  settle expected-frame donor defaults or reads-to-donor alignment.
- Multiple samples per reference are required. Prefer quickalign's YAML pointing
  to separate input tables. One bundle per parent or expected is a working
  preference; combined parent+expected and possible observed-only runs need design.
  This reopens the earlier idea of deferring the parent/expected distinction.
- A FASTA multi-align track relative to parent/expected seems useful, especially
  for amplicons/plasmids, while remaining a generic operation. Its precise meaning
  (stacked pairwise alignments versus a multiple-sequence alignment) is unresolved.
- ASAT FASTA/GFF replace the corresponding Plasmidsaurus files in the current
  workflow; the user sees no current need to display both sources side by side.
- Supplied plasmid/amplicon per-base TSVs should become tracks. Start from actual
  tables when designing a general representation. Which fields to display,
  including whether their depth supplies coverage, remains open.
- Genome deliveries are mainly useful for FASTA/GFF; BUSCO and similar summary
  outputs have no current use. The user reports a YAML containing topology;
  whether equivalent information is in GFF is unverified. Always allow per-contig
  overrides.
- Illumina-polished genome per-base TSVs are outside v1. Retain the idea for a
  later issue; no issue has been created and the producing tool/schema is unverified.

The worksheet's additional candidates (for example pre-aligned BAM inputs and
externally supplied variant calls) are explicitly assistant proposals. Its connection
checkboxes describe relevant categories, not mandatory conjunctions of all inputs or
an executable Nextflow graph. Notes describe alternatives and optional consumers.
Browser storage and exported JSON hold draft feedback; the scope record remains the
maintained decision record.

Source inspection for the worksheet: SCHAV `78251251b1542f39afe309348e8604a449f45aab`
plus the conversation; gcev findings above at `002b0aa33199058f212de172afe1ae3855ae1049`;
quickalign `7e66592af3f8e4d2b56799f0a3e3e93622888437`, specifically
`assets/params.example.yaml`, `assets/samplesheets/references.csv` and
`assets/samplesheets/reads.csv`. No other checkout was edited or tested.

## Discussion history and provenance

- **2026-10-11:** user replaced the implementation handoff with a read-only scope
  discussion; proposed narrower quickalign and a broader gcev successor.
- **2026-10-11:** user clarified splicemid's failed-attempt status and excluded its
  mixed structural-population goal while retaining potential code reuse.
- **2026-10-11:** GPT-6.1 Sol (`gpt-6.1-sol`, Fast/priority) researched the five
  Plasmidsaurus services through Paseo. Parent agent checked key official pages.
- **2026-10-12:** side discussions clarified vendor software disclosure and the
  preference for TSV evidence without mandatory independent recalculation.
- **2026-10-12:** user reaffirmed Nextflow with explicit input files and placed
  automated Plasmidsaurus/Benchling interaction in SLS or an upstream repo.
- **2026-10-12:** user authorized these durable records. No new Opus second opinion
  on the suite architecture has been requested yet; the earlier circular-research
  Opus review is separate.
- **2026-10-12:** user clarified that using vendor TSVs does not replace our per-base
  calculation capability: the two options should be independently controlled and
  support side-by-side output. User also proposed creating the successor repo and
  moving the discussion/research there before further work, specifying private
  visibility under `jonjoet`; the repository name is pending.

- **2026-10-12:** user chose SCHAV, authorized creating private `jonjoet/schav`,
  copying these documents there, and marking the quickalign copies superseded.

- **2026-10-12:** user requested two handoffs: continue SCHAV design discussion,
  and create a quickalign improvements-only branch while preserving PR17 features.
  User explicitly limited the latter to improvements already in PR17. A dedicated
  remote preservation branch was created and verified at the original PR17 SHA.

- **2026-10-12, final handoff clarification:** user explicitly included the selected
  Illumina mapper correction and retained skipping display BAMs entirely, while
  excluding mixed analysis. Circular-reference support is not needed for quickalign:
  some origin alignment artifacts are tolerable for quick visualization. This
  supersedes the earlier restriction to improvements already implemented in PR17.

Repository snapshots examined for this discussion:

| Repository or branch | Commit |
| --- | --- |
| quickalign main | `a2863b5d0aa40b66bff768b80437be6f173d09a6` |
| quickalign PR17 feature checkout | `426a4fd8e8a72556868fd9bb67f3999ab9c55cdb` |
| cc_gcev main | `002b0aa33199058f212de172afe1ae3855ae1049` |
| splicemid main | `f7b45ced640f885fa3fe074277151b6d15ce3703` |
| Other local README survey | cc_asat `5db41dc`; oe_verify `beb6773`; mmseek `0547621`; cc_homrecpred `507a795`; crispr-drawer `e74c1e3`; reannot `20a014f` |

This record originated in quickalign and was copied from commit
`79fc1bfa51bf41d79e274e7e989def4b22d27811` into SCHAV on 2026-10-12, with the
repository decisions updated here. SCHAV is now the maintained home. The original
quickalign documents retain their historical contents under superseded notices.
Keep user directions distinct from proposals when updating this record, and preserve
the reasoning when a decision changes.

## Draw.io discussion starter — 2026-10-12

Recorded by GPT-6.1 Sol (`gpt-6.1-sol`), starting from SCHAV
`615ce3cf4f11f4e9d17638429405befe32fc56a7`.

The user chose the draw.io desktop app because the HTML worksheet impeded
simplification, and requested a small native editable starter grounded in the
conversation rather than the HTML. Their notation preference is data files and
output tracks as nodes, processes as edges, with metadata files possibly acting
as grouping boxes or further associations. The assistant proposed labelled
metadata containers and small junctions for operations that need multiple inputs;
the dots are connectors, not process boxes. Track data files remain separate
from browser configuration.

The [starter](../diagrams/architecture-start.drawio) and
[guide](../diagrams/README.md) illustrate parent versus observed with donor
placements, synteny, native-frame differences and optional GFF association. The
second page is optional and shows independent calculated/supplied per-base
evidence plus a JBrowse grouping idea. Both donor alignments default on when
donors are supplied, while remaining independently selectable; expected-frame
defaults remain open. Metadata groups express associations and coordinate
ownership, not required folders or settled schemas. Multiple samples are shown
by a repetition note to keep the template small.

This authorizes a discussion aid only. Notation and template choices add no new
scientific requirements, caller selections, output-format contracts or mandatory
run branches. Existing role/grouping and coordinate questions remain open. The
HTML worksheet and any user edits are preserved untouched.

## Return to direct discussion — 2026-10-12

Recorded by GPT-6 Astra (`gpt-6-astra`) after the draw.io delivery at `8dd430e`.
The user said the starter was not working for them and requested an updated
reference document, another compaction, and the chance to describe what they want
directly. The HTML worksheet and draw.io diagram are now historical drafts rather
than the active discussion method. Preserve them, but do not require edits or
exports or make another structured aid without a request. Let the user's description
lead the next discussion. This changes the discussion method, not the established
scientific scope; neither template's assistant-chosen structure is an approved
architecture. The latest message is quoted in the continuation handoff.
