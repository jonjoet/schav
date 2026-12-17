# Milestone 3 questions as of 2026-10-28

Written 2026-10-28 by GPT-6 Astra (`gpt-6-astra`) for the user's requested closeout.
Applies to accepted M2 HEAD `5f82e34db9499a46e97dffc471b1426e5e9c20a5`;
the commit containing this handoff adds documentation only. No M3 research,
planning, implementation or new verification was performed during closeout.

See the [milestone 2 review](../../reviews/2026-10-28-milestone-2.md)
for the analytical and browser results and limitations.

> **Superseded 2026-12-09 (real-data timing):** this closeout placed the
> representative real-data run after M3. The user moved it to after M2 and
> **before M3**. The
> [M3 Session 1 handoff](../../handoffs/2026-12-09-m3-session1-handoff.md)
> continues the work from here and governs where the two conflict.

## Questions remaining at closeout

- **Haploid Illumina clonal caller:** select it after M1/M2 and before M3 starts.
  Illumina must not be routed to Clair3 by inference.
- **Caller versions, models and remaining settings:** candidate thresholds and
  other parameters remain to specify. Verify native defaults against selected
  versions; the accepted quality policy does not settle every caller setting.
- **Sniffles2 SV behavior:** parameters, representations and coordinate/ownership
  handling need explicit treatment; small-variant assumptions do not define them.
- **Normalization and translation mechanics:** retain the accepted reported-POS
  ownership rule below while specifying how representations translate correctly.
  Equivalent events represented differently across frames can cause loss or
  duplication; this limitation needs testing and refinement within agreed scope.
- **Origin-crossing VCF/circular adjacency:** representation and translation are
  an unresolved dependency before implementing that output, not a solved problem
  or a deferral beyond v1. It remains parked until the user opens that discussion;
  establish the scope with the user in this session. It does not block unrelated
  M3 work. No such investigation is authorized by this closeout document itself.

Concrete caller fixtures/expected results and normalization implementation details
belong in the subsequent plan once the decisions are made. Account for long reads
relative to circles and multi-lap reads using caller-native alignment inclusion;
do not invent a correction/rejection policy. Mandatory checks are each supported
caller/technology combination, known SNP/indel/SV examples as applicable,
coordinate correctness, circular ownership and Playwright caller-track inspection.
Origin-crossing checks follow the agreed design. These demonstrate behavior,
not calibrated detection accuracy; other overview examples are proposals.

Do not reopen settled scope:

- Clair3 ONT clonal calling; FreeBayes pooled-continuous on ONT and Illumina;
  Sniffles2 ONT SVs; an additional haploid Illumina clonal caller. Separate evidence,
  no global clonal/mixed mode or consensus verdict.
- Full BAMs with independent native consumer policies: FreeBayes MAPQ1/BQ0 and
  Clair3 ONT MAPQ5/no BQ exclusion in the inspected native path. No common BAM filter.
- Separate VCFs/tracks per caller/sample/read input/target; SNPs and indels together
  per small-variant caller; tracks initially closed; VCFs also outside the bundle.
- Circular left shift `floor(L/2)`; original ownership
  `[floor(L/4), floor(3L/4))` and exact rotated complement. Translate caller-reported
  VCF POS, including padding, to original coordinates; retain the whole event from
  its owning frame, without splitting boundary-spanning calls.
- Input schemas/validation, group-first output organization, run-wide switches,
  `save_intermediates`, and representative scale are settled. Routine names, pins
  and fixtures are planner decisions, not a repeated requirements questionnaire.
  Reuse implemented M1/M2 choices (including JBrowse Web 4.3.0) where applicable.
- #7 cross-frame placements, #8 assembly-origin correction and #9 shared-reference
  review summaries remain deferred, as do other recorded deferrals, mixed topology,
  sampled display BAMs and caller reconciliation/cross-input comparisons.
