# Milestone 3 caller decisions

Session 1 of the [M2-complete/M3 handoff](../handoffs/2026-10-28-m2-complete-m3-handoff.md),
started 2026-10-28 and recorded by Claude Opus 5.5 (`claude-opus-5-5`) against
`m2-read-evidence` at `d46f2d9`; updated 2026-12-09 on `m3-callers` (created from
`origin/main` at `da67193`, after M1/M2 merged as PRs #10 and #11); updated
2026-12-12 by Paseo agent `da2ad1f` after merging `main` (PRs #15, #16, #19) into
`m3-callers`. Session 1 continues from the [M3 Session 1 handoff](../handoffs/2026-12-09-m3-session1-handoff.md).
**Discussion and documentation only:** no
implementation, experiments, real-data runs or M3 task plan. This record governs
alongside the [milestone overview](../plans/2026-10-17-milestone-overview.md#milestone-3-read-callers)
and the [October 21 requirements handback](2026-10-21-requirements-handback.md);
settled scope listed in the handoff is not reopened here.

## Status of the open questions

| # | Question | Status |
| --- | --- | --- |
| 1 | Haploid Illumina clonal caller | **Decided** 2026-10-29 (below); `0/0` handling awaits the user (pending question 6) |
| 2 | Clair3 ONT version, model, haploid mode, record handling | Version v2.0.3 **decided**; basecaller known; model selection, haploid mode, RefCall/LowQual and head/tail have **leans awaiting the user** (pending questions 1–5) |
| 3 | FreeBayes pooled-continuous version, thresholds, ONT runtime, PR17 derived products | Not started |
| 4 | Sniffles2 version, mode, thresholds, SV translation and ownership | Not started |
| 5 | Normalization and frame-translation mechanics | Not started |
| 6 | Origin-crossing output: interim behavior and when to open the design | Not started |

Initial positions on questions 3–6 were offered in the session's opening message
(2026-10-28) but never discussed with the user; they are summarized in the
[Session 1 handoff](../handoffs/2026-12-09-m3-session1-handoff.md) as starting
points only. The [pending questions](#pending-questions-for-the-user) below are
the user's to answer.

## 1. Illumina clonal caller — decided 2026-10-29

Decided in a user side conversation and brought back to this session.

**Caller.** FreeBayes, following [Snippy](https://github.com/tseemann/snippy)'s
design. This is a separate FreeBayes run from the pooled-continuous
mixed-population run; it is the `read_clonal` operation for Illumina.

**Ploidy `-p 2`, keeping homozygous-alternate calls.** Snippy calls with a diploid
model and keeps only `GT="1/1"`. A diploid model lets non-clonal sites (paralogs,
reads mismapped from repeats, contamination, real mixtures) appear as `0/1`;
ploidy 1 would force them to one allele and make them look confident. This
supersedes the session's initial `--ploidy 1` lean. **Departure from Snippy:**
`1/1` calls PASS; `0/1` calls are retained with a soft "not clonal" FILTER label
rather than dropped.

**Call-time settings (from Snippy):**
`-P 0 -C 2 -F 0.05 --min-coverage 10 --min-repeat-entropy 1.0 -q 13 -m 60 --strict-vcf`.
Accepted consequence: with `-m 60` there are no clonal calls inside repeats.

**Post-call filter (from Snippy):** `QUAL>=100 && FMT/DP>=10 && AO/DP>=minfrac`,
combined with the genotype rule above. Failing records are labeled in FILTER, not
dropped.

**Callable mask.** Add a product marking positions with depth below 10, plus
heterozygous and low-QUAL sites, so "no variant" is distinguishable from "could
not call". Thresholds match the caller's. Format (BED or track) is undecided.

**Filters are per task.** This clonal run uses its own settings above. The
accepted [quality policy](2026-10-13-architecture-record.md) for the
pooled-continuous FreeBayes run and composition is unchanged.

**Independence.** M2's `samtools mpileup` composition tracks
([README](../../README.md), read products and composition policy at `d46f2d9`)
are an independent check on clonal SNPs. Clonal indels have no independent check
for now.

**Departures from Snippy.** Native VCF representations are kept (no
`bcftools norm`; see question 5). No `samclip`: it conflicts with the full-BAM
design and with clipping at rotated-frame ends. No `freebayes-parallel` for
Illumina.

**Rejected or deferred alternatives.**

- GATK HaplotypeCaller: deferred, see [#12](https://github.com/jonjoet/schav/issues/12).
- bcftools call: rejected — least independent of the composition track and the
  weakest indel calling.
- FreeBayes `--ploidy 1`: rejected, for the reason above.
- breseq or Snippy run as whole pipelines: not considered further; they perform
  their own alignment, which conflicts with the full-BAM design.
- snippy-core: out of scope; it relates many isolates, which SCHAV does not do.

### Clarifications for question 1

The user accepted these on 2026-10-29 ("all sounds good"), except that the
`0/0` choice between a label and dropping remains open.

- **Genotype rule at multiallelic sites.** Read literally, `GT="1/1"` fails a
  homozygous second-ALT call such as `2/2`, and `AO/DP` is a per-ALT vector.
  Because native representations are kept (no decomposition), the rule needs
  wording that holds for multiallelic records, for example "homozygous for a
  single ALT, and that ALT's AO/DP meets minfrac".
- **`0/0` records.** With `-P 0`, FreeBayes can emit candidate sites genotyped
  `0/0`. Snippy's genotype filter drops them; under label-not-drop they need a
  FILTER label of their own, or an explicit decision to drop them.
- **Callable-mask depth definition.** "Same thresholds as the caller" means depth
  counted at MAPQ≥60 and BQ≥13, not M2's `coverage.bw` (mask 1796, MAPQ0, no BQ
  cutoff). On circular targets the mask needs the same frame selection as other
  M2 read products.
- **MAPQ 60 under minimap2.** Snippy's `-m 60` was set for BWA-MEM. SCHAV maps
  Illumina with minimap2 `-ax sr -B4`, which also caps MAPQ at 60, but the two
  mappers' MAPQ distributions are not identical. Recorded as a known difference,
  not a blocker.

### Scope questions for question 1 — settled 2026-10-29

The user accepted keeping all three out of M3: no duplicate marking, effect
annotation stays deferred as #1, and no masked consensus FASTA.

- **Duplicates.** Checked at `d46f2d9`: M2 performs no duplicate marking. Coverage
  and composition exclude flag 1024 only if it is already set, and FreeBayes
  skips duplicate-flagged reads by default, so in practice FreeBayes sees all
  reads. Snippy removes duplicates with `samtools markdup -r`. Adding marking
  would either change the shared full BAM (and so coverage/composition) or need
  a caller-specific BAM, which conflicts with the no-BAM-filter decision.
- **Effect annotation (Snippy's snpEff `.tab`).** Already deferred as issue #1 in
  the overview's deferral list; including it would reopen settled scope.
- **Masked consensus FASTA.** Not in any recorded scope; would be a new feature.

### To verify before implementation

- Pin a Snippy release or commit as the cited source. The settings above came
  from `tseemann/snippy` master, fetched 2026-10-29, with no SHA recorded.
- Check what `minfrac=0` ("AUTO") does in that pinned Snippy.
- Pin the FreeBayes version (PR17 used 1.3.10) and check every flag above against
  it.

## 2. Clair3 on ONT — in progress

**Version — decided 2026-10-29:** the newest release, **v2.0.3** (published
2026-09-09, commit `81b680f43fd4c9f7ff158f90250d58df052ef53b`). This is the same
commit the [October 16 Clair3 review](2026-10-13-architecture-record.md) inspected,
so its quality-handling findings (MAPQ5 floor, no BQ exclusion in the ONT C path,
native supplementary exclusion) apply unchanged.

**Basecaller of the current data — established 2026-10-29** from a FASTQ header
the user supplied: `basecall_model_version_id=dna_r10.4.1_e8.2_400bps_sup@v4.3.0`
(flow cell `PBM…`, i.e. PromethION). So the data are R10.4.1 E8.2, **Dorado SUP
v4.3.0**. MinKNOW-style headers carry this field; whether every supplier keeps it
is unknown. Two v2.0.3 models match it: HKU's
`r1041_e82_400bps_sup_v430_bacteria_finetuned` (bundled in the Clair3 image) and
ONT's general `r1041_e82_400bps_sup_v430` (converted Rerio catalog; not bundled,
so it must be downloaded at image build or at runtime).

**Findings from the v2.0.3 README and source**, read 2026-10-29 at commit
`81b680f43fd4c9f7ff158f90250d58df052ef53b` (`README.md`,
`clair3/CallVariants.py`, `preprocess/MergeVcf.py`, `scripts/clair3.sh`). The
tmp copies saved then (`~/qbk-code/tmp/schav-m3-clair3-docs-20261029/`) no longer
exist as of 2026-12-09; re-read from the pinned commit if needed.

- **Models.** v2 needs PyTorch models; v1 TensorFlow models, including ONT's
  Rerio originals, do not work. The Docker image bundles ONT-trained R10.4.1 E8.2
  models for Dorado v4.1.0 (4 kHz) SUP/HAC, v5.0.0 SUP/HAC, v5.2.0 SUP/HAC and
  v6.0.0 HAC. It also bundles HKU models, including
  `r1041_e82_400bps_sup_v430_bacteria_finetuned` (fine-tuned on 12 bacterial
  genomes, for Dorado v4.3 SUP data). Other chemistries and basecaller versions
  are downloadable from HKU's converted Rerio catalog. Upstream says ONT models
  generally beat the HKU baselines and should match the chemistry and basecaller
  version of the data.
- **Signal-aware `_with_mv` models need Dorado move tags in the BAM.** SCHAV maps
  reads itself, so those tags are not present; these models do not apply.
- **`--haploid_precise` / `--haploid_sensitive`** (both marked EXPERIMENTAL) act
  only when writing output; model inference is identical. Precise drops every
  heterozygous call. Sensitive keeps `0/1` calls but rewrites their genotype to
  `1`, the same as a `1/1` call, and drops multiallelic (`1/2`) sites. The AF field
  is retained.
- **RefCall** is a candidate site that the model genotyped `0/0`. Candidates come
  from allele-fraction thresholds (SNP AF 0.08, ONT indel AF 0.15, coverage 2).
  The final VCF omits RefCall records unless `--print_ref_calls` is set.
- **LowQual** is a non-reference call with QUAL below `--qual` (runner default 2).
  It stays in the VCF with FILTER `LowQual` instead of `PASS`.
- **Flags needed for SCHAV inputs:** `--include_all_ctgs`, because by default only
  human chromosome names are called. Upstream's haploid example also uses
  `--no_phasing_for_fa` and `--enable_variant_calling_at_sequence_head_and_tail`.
  Without the latter, the first and last 16 bp of each sequence are not called.

**Research note.** A side chat (`df07fb4`) checked the bacteria-finetuned model
and its suitability for yeast:
[Clair3 model research note](2026-10-29-m3-clair3-model-research.md). It is
research input, not a decision. Checked against this session's own reading:

- Agreed: the v2.0.3 README lists the bacteria-finetuned model as bundled and the
  general v4.3 SUP model only in the converted Rerio catalog; v1 TensorFlow models
  do not run on v2, so the bundled bacterial model is a PyTorch conversion whose
  benchmark (Clair3 v1.1.0) has not been repeated for v2.
- Agreed: upstream's fine-tuning note shows a recall gain on held-out *E. coli*,
  near-identical results on *Salmonella*, and nothing outside bacteria. No yeast
  evidence exists for either model.
- Not independently re-checked here: the note's statements about which data the
  general models were trained on and the cross-species literature it cites.
- Added observation: a **run-wide** model setting cannot give different models
  to different organisms in one run (the representative scale mixes a plasmid,
  *E. coli* and *S. cerevisiae*). An organism-dependent choice would need a
  per-group or per-read-input setting, which reopens the settled input schema,
  or separate runs.
- Upstream's recommended bacterial command uses `--haploid_precise`,
  `--print_ref_calls`, `--no_phasing_for_fa`, `--include_all_ctgs` and
  `--enable_variant_calling_at_sequence_head_and_tail`.

**No methylation claim.** In conversation on 2026-10-29 the session said the
fine-tuning targets bacterial methylation errors. That was the session's guess,
not upstream's claim: the fine-tuning note never mentions methylation. This record
makes no methylation claim and must not acquire one unless a source supports it.

**Leans awaiting the user** (offered in conversation 2026-10-29, after the last
write of this record; none is decided):

- **Model selection:** one run-wide model setting, defaulting to the bundled
  `r1041_e82_400bps_sup_v430_bacteria_finetuned`; also accept a path to a
  downloaded model directory; and, since first-record read validation already
  reads a header, warn when `basecall_model_version_id` is present and does not
  match the selected model. Full auto-detection was judged not worth the code:
  it still has to choose between the bacterial and general v4.3 models, and
  headers may be stripped. The research note leans toward the general model for
  yeast; see the observation above about run-wide settings.
- **Haploid mode:** run Clair3's normal diploid output and label it as the Illumina
  clonal caller does: `1/1` PASS, `0/1` soft "not clonal" FILTER label. Reason:
  `--haploid_sensitive` rewrites `0/1` to the same genotype as `1/1` and drops
  `1/2` sites, hiding exactly the non-clonal signal. The user leaned toward
  `--haploid_sensitive` before that finding; upstream's bacterial command uses
  `--haploid_precise`.
- **RefCall / LowQual:** keep LowQual records (label, don't drop); omit RefCall
  records, because FreeBayes pooled-continuous already shows sub-threshold
  alternate signal. Upstream's bacterial command keeps RefCalls
  (`--print_ref_calls`).
- **Head/tail:** enable `--enable_variant_calling_at_sequence_head_and_tail` and
  let QUAL labels speak (upstream's bacterial command does too). Rotation already
  covers circular contig ends; this matters for linear contigs.

## Pending questions for the user

Merged 2026-12-09 from this session's open items and the research note's
questions 1–4, without duplicates. The research note's question 5 is answered
above (cite the note; no methylation claim).

1. **Clair3 model selection.** One run-wide model setting with the bundled
   bacteria-finetuned model as default, or an organism-dependent choice (which
   needs a per-group/per-input setting that reopens the input schema, or separate
   runs)? In either case, add the path override for downloaded models and the
   warning when `basecall_model_version_id` does not match the selected model?
2. **Yeast (new).** Is *S. cerevisiae* an M3 Clair3 target? If so, is a yeast
   model comparison authorized: bacteria-finetuned versus general v4.3 SUP on
   one yeast sample, checked against its Illumina calls? That is an experiment,
   and it would also decide whether the general model must be downloaded into
   the image or at runtime.
3. **Clair3 haploid mode.** `--haploid_sensitive` (the user's earlier lean),
   `--haploid_precise` (upstream's bacterial recommendation), or diploid output
   with SCHAV's own "not clonal" label (this session's lean, matching the
   Illumina clonal caller)?
4. **Clair3 RefCall and LowQual records.** Keep RefCalls, as upstream's bacterial
   command does, or omit them (this session's lean)? Keep LowQual records with
   their FILTER label (this session's lean)?
5. **Clair3 sequence heads and tails.** Enable calling in the first and last
   16 bp of each sequence (this session's lean and upstream's), or leave it off
   and document the gap on linear contigs?
6. **FreeBayes clonal `0/0` records** (question 1 leftover). Give candidate sites
   genotyped `0/0` their own FILTER label, or drop them as Snippy does?

### Recommendations offered 2026-12-10 (not answered)

Offered by agent `da2ad1f` in conversation. The user said they would not simply
accept them and has not answered. Where these differ from the leans above, both
stand until the user decides.

1. **Model:** as the existing lean: one run-wide setting, bundled
   bacteria-finetuned default, path override, basecaller-mismatch warning. An
   organism-dependent setting would reopen the input schema; yeast can use a
   separate run with the path override.
2. **Yeast:** yes, an M3 Clair3 target (it is in the representative set). Keep
   the bacterial default; document that no yeast evidence exists for either
   model and suggest the general v4.3 model through the path override. **Do not
   run the comparison as an experiment now:** once M3 exists it is two SCHAV
   runs the user can make. No local Clair3 image unless the general model later
   has to be a default; such an image would follow the PR #16 pattern (below).
3. **Haploid mode:** as the existing lean (diploid output plus SCHAV labels).
4. and 6. **Treat RefCall and FreeBayes `0/0` alike, and drop both.** Both are
   candidate sites genotyped as reference, not variant calls, so
   "label, don't drop" does not apply to them. Sub-threshold alternate signal
   is already visible in pooled-continuous FreeBayes and the composition
   tracks, and the callable mask covers "could not call". Keep LowQual records
   with their label (as the existing lean).
5. **Head/tail:** as the existing lean (enable).

## Effects of later `main` changes on M3 — recorded 2026-12-12

Read from `main` as merged into `m3-callers` (`522b16e`, `87ed05d`). These are
constraints on Session 2, not caller decisions.

- **PR #16, local images.** Caller tools are expected to come from third-party
  images pinned by digest, which #16 does not change. Any SCHAV-built image for
  M3 (for example a Clair3 image with the general v4.3 model baked in) must
  follow #16: a `schav/…` build tag and a recipe under `containers/`, an entry in
  `bin/schav_local_image.sh`, the image ID resolved once at launch in `run.sh`,
  and `--pull=never` in `conf/modules.config`. See
  [docs/containers/README.md](../containers/README.md).
- **PR #15, sequence-end filter.** It affects assembly-comparison products only;
  no M3 caller is planned to use end context. A caller that does must note that
  `END_DISTANCE`, `END_SIDE`, `END_CONTEXT` and `TOPOLOGY` exist only when
  `sequence_end_filter=true`, and that `sequence_end_window` is ignored (and
  recorded as `null`) when it is off. This is unrelated to Clair3's head/tail
  flag (pending question 5).
- **PR #19, packaging by links.** Caller VCFs and tracks will pass through
  `READ_PRODUCTS`, `GROUP_PRODUCTS` and the JBrowse bundle, so they follow the
  link rules in the [packaging plan](../plans/2026-12-10-packaging-links-plan.md)
  (files linked, directories real, never write through a link). Issue #17 may
  replace this before M3 implementation.
- **Order of work.** Issues #20, #17 and #18 are fixed in separate sessions
  before Session 1 resumes, then M3 is planned and implemented in a new session.
  See the handoff's
  [order of work](../handoffs/2026-12-09-m3-session1-handoff.md#order-of-work-agreed-2026-12-12).
  When Session 1 resumes, review what they changed and add M3 effects here.

## Authorization boundaries

This record authorizes no implementation, experiments, real-data runs, task plan,
push, PR, merge or branch deletion. Session 2 (plan, review, approve, implement)
starts only after this record is complete and the user authorizes that stage.
