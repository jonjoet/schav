# Opus completeness review — 2026-10-13

User-requested read-only review by the same HTML author, Opus 5.5
(`claude-opus-5-5`, high), through Paseo agent
`f2b6325d-0f14-4c76-8b69-bc3a4e83d80c`. Saved by GPT-6 Astra.

## Disposition

All ten points were addressed in the [architecture record](../discussions/2026-10-13-architecture-record.md):
default-on coverage/composition, bundle unit, observed topology and timing, expected
functional uncertainty, unnamed second deferral, existing-NucDiff wording, Clair3
as starting choice, donor provenance/inferences, and tentative sample reassignment.
Open questions remain open for the user; they are not automatic requirement changes.
Opus reviewed the draft, not the subsequent wording edits. No tests or pipeline
implementation were part of this review.

## Reviewer response (verbatim)

Read-only review done; I edited nothing and ran no tests. The record covers nearly every point in the user's message, and I found no inaccurate code or research mapping. It does not turn topology, read-target timing or ONT-only into settled v1 requirements.

**Reviewed** at SCHAV HEAD `e1423848d1d68f0f43e4910c97d2addbbc329b51` (dirty; these two files untracked):
- `docs/discussions/2026-10-13-user-architecture-feedback.md` (sha256 `9cb2554f…e885d`)
- `docs/discussions/2026-10-13-architecture-record.md` (sha256 `f1afc915…4c7b`)

## Omissions or points to confirm with the user

1. **P6 question and its default.** The user asked whether "count" means composition or "just coverage?", then said "definitely by default". That default was given while unsure what P6 meant. As the HTML author: P6 meant SCHAV's own per-base counts (depth plus base counts), the calculated counterpart of the supplied table. It overlapped X2, and my X2 label wrongly attached a mixed assumption, which the user corrected. The record's terminology note matches my intent, but it should say that which calculation is default-on (coverage, composition or both) needs the user's confirmation.
2. **Bundle unit is not recorded.** The user wrote "per reference bundles" alongside n+1. Since donors now define group identity, the earlier "one bundle per parent or expected" preference presumably becomes one per reference group. The user did not say so explicitly; carry it as a confirm item rather than leave it out.
3. **Topology covers references only.** The topology column and the optional contigs file are about ref sequences. This message says nothing about observed-assembly topology, which the earlier vendor-YAML and override direction concerned. The record should say that is unaddressed. Also, "Per-sequence metadata/topology" is broader than the user's proposal, which was topology only.
4. **Two topology statements sit apart.** F9 says per-contig topology "might have to be deferred"; the calls/composition paragraph says "here is where we have to deal with circular topology". The record keeps both, but "remains a separate requirement" implies a schedule the user did not give. One line marking the tension and "timing unset" would help.
5. **F3 uncertainty is softened.** "not sure how this will differ functionally yet" became "mechanics may be the same; biological roles remain distinct". The second half is prior-record wording, not from this message.
6. **The second deferred "thing".** The record rightly does not invent one. Add it to "Resolve next" as a direct question to the user.

## Overstatements or conflated decisions and proposals

7. **NucDiff reads as a tool selection.** The "Keep assembly comparison" row says "NucDiff per requested sample–reference pair". The user described the existing process ("existing process is nucdiff") and asked to review each output. Suggest "existing gcev process (NucDiff)".
8. **Clair3 wording.** "let's start with clair3 for ONT" is a starting choice; "selected direction" is slightly firmer. The ONT-only "may" is correctly tentative.
9. **Donor row mixes three sources.**
   - "n+1" and "keep both" are from this message.
   - "Independently switchable, default on" is carried over from 2026-10-12.
   - "Reusing the reference placement across samples" is an inference.
   - In §4, "expected donor support" as needed work is also an inference: the user wrote "reference" generically.
   
   Label each.
10. **"I think" items stated flatly.** The same-sample-to-several-groups rule and the two-column samples table were both "i think". The Cardinality bullet sits outside the "working table design" hedge.

## Source mapping

I spot-checked the cited sources read-only and found them consistent with the record. Both checkouts were clean.

- **gcev `002b0aa`:**
  - NucDiff per target, with the crosstab, review BED and summary JSON outputs.
  - Parent-only, expected-only and three-way modes, with three-way the default when both are given.
  - Donors are "parent + query only (validated before launch)".
  - Clair3 and snpEff are deferred.
  - The pileup-only display avoids the JBrowse 4.3 1 Mb SNP-coverage limit.
- **quickalign `7e66592`:** full BAM, full-data coverage and sampled display BAMs.
- **PR17 `426a4fd`:**
  - All five cited paths exist.
  - FreeBayes uses `--pooled-continuous`.
  - Composition includes positions without accepted calls.
  - The `INFO/AF` caution is present.
- **Circular `REPORT.txt`:** the linked insertion, shifted-base and deletion signal, and the 100% ACGT-denominator reference fraction at p2049.

Not checked: any runtime behaviour, the quickalign extraction handoff, and the content of gcev's snpEff session brief.

