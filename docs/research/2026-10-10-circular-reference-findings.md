# Circular reference findings informing sequence verification

Research completed 2026-10-10; implementation handoff prepared 2026-10-11;
discussion summary recorded 2026-10-12 by GPT-6 Astra (`gpt-6-astra`).
Original analysis: GPT-6 Astra; independent research review: Claude Opus 5.5.

This is a summary of saved research, not a new experiment or verification of new
product code. Its scope implications are recorded in the
[suite discussion](../discussions/sequence-analysis-scope.md).

## Separate linear-placement defect and selected mapper direction

The earlier investigation diagnosed incorrect coordinates in the pinned BWA-MEM2
2.3 binary, independently of circular-origin clipping. Exact forward reads from
true one-based starts 2–11 could be placed at POS 1 with `150M`, AS 150 and MAPQ 60
despite NM 109–123. The retained linear panel recorded 10/92 single-read and 21/96
paired-read records at wrong positions. These are fixture-specific counts, not an
estimated error rate for arbitrary datasets.

The saved diagnosis attributes this to loss of accumulated suffix-array walk offset
at a sentinel in the compressed lookup. Index validation, source replay and installed
binary disassembly agreed; fresh indexing reproduced the failure. Changing reference
length changed the affected positions, so masking a fixed edge interval is not a fix.
The binary's printed 2.2.1 banner was stale; package provenance identified 2.3.

Minimap2 2.31 `sr` recovered the frozen 92 single and 96 paired records at their correct
positions. The 2026-10-09 circle-test handoff explicitly records the user's Illumina
switch to minimap2 as settled in direction. The later selected setting was
`-x sr -B4` (uppercase B); ONT remains `-x map-ont`. This is a supported pipeline
choice in response to a diagnosed defect, not a claim of universal superiority.
The linear recovery comparison used `sr`; do not misattribute it to a completed
production acceptance test of the final `sr -B4` route.

Neither main nor PR17 implements that switch at the recorded SHAs. Replacing the
Illumina mapper and adding circular topology/dual-frame behavior are separate changes.
Original BWA-MEM is a distinct implementation and did not show the BWA-MEM2 placement
defect in the later comparator panel.

Exact saved sources for this distinction:

- `/home/qbk/qbk-code/quickalign/.polly/mixed-population-handoff-2026-10-07.md`
  — mechanism and initial raw-SAM reproduction.
- `/home/qbk/qbk-code/quickalign/.polly/mapping-research-paused-handoff-2026-10-07.md`
  — minimap2 layout checks, including explicit `--frag=no` for declared single input.
- `/home/qbk/qbk-code/quickalign/.polly/circular-mapping-round2-2026-10-08/REPORT.md`
  and `SOURCES.md` in the same directory — synthesis and exact evidence provenance.
- `/home/qbk/qbk-code/quickalign/.polly/circle-only-test-handoff-2026-10-09.md`
  — prior decision to switch Illumina mapping.
- `/home/qbk/qbk-code/quickalign/.polly/pr17-circular-implementation-handoff-2026-10-11.txt`
  — selected `sr -B4` direction and implementation coupling.

These are historical findings re-read on 2026-10-12, not fresh execution results.

## Findings and limits

The fixture used one error-free, repeat-free 4,096-base circle, one seed and planted
substitutions only. There were 54 distinct site/ALT entries at 42 positions. It did
not establish performance on real sequencing errors, true indels or varied circles.

Mapping the complete reads to original and half-rotated references, then selecting
one frame's complete count row per original position using fixed quarter ownership,
improved per-position fidelity over either frame alone. The selected prior direction
was minimap2 `sr -B4` for Illumina and standard `map-ont` for ONT.

With an exploratory screen of at least three observations and 1% support, Illumina
supported all 54 exact site/ALT entries. ONT supported 50 exactly; the remaining four
clustered substitutions were represented through an insertion, a shifted mismatch
and a deletion. Those signals came from the same passages and were not additive
mutant populations. At one position, excluding deletions from the A/C/G/T denominator
made the reference fraction appear 100% despite deletion evidence.

In both `sr -B4` layouts, the 46 ALT entries outside the two four-base clusters had
exact frequencies in this fixture, and all eight multiallelic sites had exact REF/ALT
counts. Worst per-base frequency error was about 1.03 percentage points at the difficult
clusters. Good results on this fixture are not a universal accuracy claim.

The five nominal-2% alleles had observable support, but PR17's default 5% reporting
threshold excluded them. Even perfect finite Illumina truth passed only 41 of 54
entries at that screen. Visibility, configured reporting and biological detection
limits are different questions. No decision was made to lower the default.

Truth-located local reconstruction recovered all 36 known local ALT sequences, but
excluded reads without suitable anchors. It was a diagnostic analysis, not blind
variant discovery, and did not erase per-base read-end losses. **FreeBayes was not
run in this circular experiment.** Caller-native representation and frequencies
remain an empirical question for any later implementation.

## Prior implementation direction and unresolved work

Before this scope reconsideration, the user accepted caller-native indel/complex
representations rather than requiring custom reconstruction into the planted SNPs.
That earlier direction does not authorize implementation during the current discussion.

PR17 already retains literal SNV/MNP/insertion/deletion/complex alleles, native caller
outputs and per-ALT `AO/DP`. Its composition denominator and caller denominator differ.
Neither is automatically clone abundance, and ONT multi-lap passages are correlated.

The experiment selected count rows; it did not stitch BAM records or call/merge
two frame-specific VCFs. General odd/tiny contig lengths, event ownership at boundaries,
VCF lifting/anchoring and browser representation still require a defined contract.
The exact tested 4,096-base case used shift 2,048 and native zero-based half-open owned
interval `[1023,3071)` in each frame. Do not generalize that arithmetic without proof.

The useful architectural lesson is to keep alignment representation, count policy,
variant inference and evidence display distinguishable. Circular support was initially
considered for quickalign because it affects coverage and viewing as well as calling.

**Later user decision, 2026-10-12:** omit circular-reference support from quickalign.
Some origin alignment artifacts are acceptable for its quick-visualization purpose.
Retain the separate Illumina mapper correction to minimap2 `-x sr -B4` and optional
display-BAM skipping, excluding mixed analysis. SCHAV's circular evidence/coordinate
requirements remain open; the visualization tolerance does not settle them.

## Source snapshots and original evidence locations

The research handoff examined quickalign main
`a2863b5d0aa40b66bff768b80437be6f173d09a6` and PR17 feature
`426a4fd8e8a72556868fd9bb67f3999ab9c55cdb`.
The current documentation work did not rerun experiments or independently revalidate
the raw artifacts; quantitative statements above are attributed to those saved reports.

Exact local durable source paths, read during this discussion:

- `/home/qbk/qbk-code/quickalign/.polly/pr17-circular-implementation-handoff-2026-10-11.txt`
- `/home/qbk/qbk-code/quickalign/.polly/circle-detection-frequency-2026-10-10/REPORT.txt`
- `/home/qbk/qbk-code/quickalign/.polly/circle-detection-frequency-2026-10-10/OPUS_FINAL_REVIEW.txt`

The same local evidence directory contains `PROVENANCE.json`, `SHA256SUMS`,
`calculate.py`, `supplement.py`, `verify_reconstruction.py` and compact supporting
tables. These ignored `.polly` files are not shipped by Git. This tracked summary
preserves the discussion-relevant findings, not the complete reproducibility packet.

Original retained output locations named in the handoff:

- `/home/qbk/qbk-code/tmp/quickalign/20261010T110629Z-circle-execution-readiness-2172049/tester/execution-01/`
- `/home/qbk/qbk-code/tmp/quickalign/20261010T195042Z-detection-frequency/v2/`
- `/home/qbk/qbk-code/tmp/quickalign/20261010T195042Z-detection-frequency/anchor10/`

Before reusing raw outputs as verification evidence, check their enclosing `RUN.txt`,
commit, dirty state and provenance. These paths may be swept or absent on another host.
Do not mistake historical reports for acceptance of later pipeline changes.

## Ownership-boundary evidence audit — 2026-10-16

At the user's request, Claude Opus 5.5 (high) reviewed the existing evidence
read-only; summary recorded by GPT-6 Astra. Reviewed SCHAV `cd2c8bf` with planning
edits, clean quickalign `7e66592af3f8e4d2b56799f0a3e3e93622888437`, and PR17
`426a4fd8e8a72556868fd9bb67f3999ab9c55cdb` via git grep. The reviewer found the
cited artifacts present; the historical run records identify clean `a2863b5`,
not current SCHAV. No experiments were rerun or current implementation validated.

**Partial coverage:** the 4096-base fixture deliberately plants adjacent
substitutions at zero-based 1022/1023 and 3070/3071, straddling the ownership
switches. All 20 saved local read-window comparisons across frames agree
(five arms, two cohorts, two regions). In the `sr -B4` arms, per-position REF/ALT
counts at all four positions equal truth. This is evidence for count selection
and local alignment agreement on these substitution pairs, not caller-record
selection. A truth-located whole-region calculation chooses the floor-midpoint
owner; that diagnostic rule is not an accepted SCHAV event-ownership rule.

**Not covered:** caller representation as MNP versus separate SNPs, caller-event
loss/duplication at a switch, an insertion/deletion/complex event spanning a switch,
normalization moving an anchor across a switch, or circular-origin VCF lifting.
No caller ran. The ONT `1I3M1D` signal belongs to the 2046–2049 artificial-cut
cluster, away from the ownership switches; it does not fill the indel-at-switch gap.

Exact historical source anchors inspected by Opus:

- `/home/qbk/qbk-code/tmp/quickalign/20261010T110629Z-circle-execution-readiness-2172049/plan-v5/METHOD_PACKET.md`: lines 42–55 (ownership and deliberate join pairs), line 260 (join windows); sibling `sites.tsv`: `join_pair_1023`, `join_pair_3071`.
- `/home/qbk/qbk-code/quickalign/.polly/circle-detection-frequency-2026-10-10/calculate.py`: `owner()` near line 50, midpoint selection near line 110, cross-frame read-window comparison at lines 191–212. Reviewer reports identical hash to the saved v2 copy.
- `/home/qbk/qbk-code/tmp/quickalign/20261010T195042Z-detection-frequency/v2/regions.tsv`: `r1022_1023`, `r3070_3071`; sibling `join_frame_agreement.tsv` and `site_alleles.tsv` hold the comparisons/counts.
- `/home/qbk/qbk-code/quickalign/.polly/pr17-circular-implementation-handoff-2026-10-11.txt`: lines 127, 194 and 219 explicitly leave per-frame FreeBayes/VCF merging and spanning-event tests outstanding.

Suggested next empirical check (not authorized or run): call the saved original
and rotated BAMs around the existing join pairs to inspect MNP/SNP representation.
Testing an indel at an ownership switch needs a new fixture. The unresolved design
question is how to select an event exactly once when its span or normalized anchor
crosses the ownership switch. The separate inconsistent-placement limitation is
accepted for now, with later test/real-data analysis in SCHAV issue #7.
