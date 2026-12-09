# M3 research note: Clair3 bacteria-finetuned ONT model, and whether it suits yeast

**Status:** research input for M3 open question #2 (Clair3 on ONT). Nothing here is a
decision. The decision record is `2026-10-29-m3-caller-decisions.md`; this note does not
change it.

**Provenance:** written by claude-opus-5-5 as side chat `df07fb4` of main thread `85fc996`,
Claude session `b1b9da4c-59d0-4478-b0c8-c2cd76c19c2a`. Research done 2026-10-29; note
written 2026-12-09 in the `m3-callers` worktree at `da67193`. Only this file was written;
nothing was committed.

## The claim that was checked

The main thread, comparing the two Clair3 v2.0.3 models that match Dorado SUP v4.3.0 on
R10.4.1 E8.2, said of `r1041_e82_400bps_sup_v430_bacteria_finetuned`:

> Bacterial DNA methylation is a known source of ONT errors, and that's what the
> fine-tuning targets. That makes it a good fit for plasmids and E. coli. For yeast, which
> has little of that methylation, it should still be a sound v4.3 SUP model, but that's my
> reasoning, not something upstream benchmarked.

The user asked whether there is evidence that people use this model on yeast successfully.

## Findings

### No yeast evidence either way

Searches of the literature, the Clair3 README and the Clair3 GitHub issues found **no
report of the bacteria-finetuned model, or any Clair3 model, being run or benchmarked on
*S. cerevisiae* or other fungi** (Candida, Aspergillus). The yeast claim was reasoning and
remains unsupported. It is not contradicted either.

### Indirect evidence on transfer across organisms

- Hall et al. (eLife 2024) got median SNP F1 of about 99.99% and indel F1 of about 99.5%
  across 14 bacterial species using Clair3's **general** models, which were trained on human
  data only. So the general models already transferred well to organisms outside their
  training set before any bacterial fine-tuning.
- A 2025 clinical-pathogen study (medRxiv) was more mixed: Clair3 gave more false positives on
  some less-studied species, for example *F. tularensis* with F1 0.83.

### Upstream's fine-tuning note

The Clair3 README links a 4-page note, `docs/fine-tuning_Clair3_with_12_bacteria_samples.pdf`.
It was drafted by Ruibang Luo, Zhenxian Zheng and Lei Chen (HKU), dated 2025-05-19. It credits
William C. Shropshire (MD Anderson) with the idea and the test datasets. Its contents:

- **Training data:** 12 bacterial genomes from the Hall et al. dataset: *Vibrio
  parahaemolyticus*, *Campylobacter jejuni*, *C. lari*, *Listeria ivanovii*, *L. welshimeri*,
  *L. monocytogenes*, *Staphylococcus aureus*, *Klebsiella variicola*, *K. pneumoniae*,
  *Streptococcus pyogenes*, *S. dysgalactiae* and *Mycobacterium tuberculosis*.
- **Training setup:** BAMs subsampled to 80/60/40/20% coverage, learning rate 5e-7, at most
  10 epochs. The epoch with the best validation result was kept.
- **Held-out test set:** 2 genomes, *E. coli* ATCC 25922 (chromosome plus 4 plasmids) and
  *Salmonella enterica* ATCC 10708. They were scored with vcfdist against
  Clair3 **v1.1.0** using the general `r1041_e82_400bps_sup_v430` model.

| Held-out genome | Type | Model | Precision | Recall | F1 | Truth TP / FN | Query FP |
|---|---|---|---|---|---|---|---|
| E. coli ATCC 25922 | SNP | General v4.3 | 100.00% | 98.06% | 99.02% | 4,443 / 88 | 0 |
| E. coli ATCC 25922 | SNP | Bacterial fine-tune | 100.00% | 99.98% | 99.99% | 4,530 / 1 | 0 |
| E. coli ATCC 25922 | Indel | General v4.3 | 100.00% | 99.45% | 99.72% | 359 / 2 | 0 |
| E. coli ATCC 25922 | Indel | Bacterial fine-tune | 100.00% | 100.00% | 100.00% | 361 / 0 | 0 |
| S. enterica ATCC 10708 | SNP | General v4.3 | 100.00% | 99.99% | 100.00% | 18,783 / 1 | 0 |
| S. enterica ATCC 10708 | SNP | Bacterial fine-tune | 99.99% | 99.95% | 99.97% | 18,774 / 10 | 1 |
| S. enterica ATCC 10708 | Indel | General v4.3 | 99.75% | 98.25% | 98.99% | 392 / 7 | 1 |
| S. enterica ATCC 10708 | Indel | Bacterial fine-tune | 100.00% | 98.75% | 99.37% | 394 / 5 | 0 |

Truth totals: E. coli 4,531 SNPs and 361 indels; Salmonella 18,784 SNPs and 399 indels.

What that table supports:

- Precision was already about 100% with both models. The fine-tune's gain is **recall**:
  it finds sites the general model misses, most clearly in *E. coli*.
- The evidence is thin. There are only two test genomes, both Enterobacteriaceae, and the
  *Salmonella* SNP result is slightly worse with the fine-tune.
- Nothing outside bacteria was tested.

## Corrections to the main thread

1. **Methylation.** The main thread said bacterial methylation errors are "what the
   fine-tuning targets." The note never mentions methylation. Its only claim is better
   results on two held-out bacterial genomes. The methylation rationale was the main thread's
   guess and should not appear in the decision record as upstream's.
2. **Benchmark version vs our pin.** The note's numbers are for Clair3 **v1.1.0**, which
   ran TensorFlow models. We pin **v2.0.3**, which runs only PyTorch models, so the bacterial
   model it ships is a conversion. The note does not re-benchmark the converted model, and I
   found no v2.x benchmark of it elsewhere.

## Upstream's recommended command

From page 4 of the note:

```
docker run -it \
  -v ${INPUT_DIR}:${INPUT_DIR} \
  -v ${OUTPUT_DIR}:${OUTPUT_DIR} \
  hkubal/clair3:latest /opt/bin/run_clair3.sh \
  --bam_fn=${INPUT_DIR}/input.bam \
  --ref_fn=${INPUT_DIR}/ref.fa \
  --threads=${THREADS} \
  --platform=ont \
  --model_path=${INPUT_DIR}/r1041_e82_400bps_sup_v430_bacteria_finetuned \
  --output=${OUTPUT_DIR} \
  --include_all_ctgs \
  --print_ref_calls \
  --haploid_precise \
  --no_phasing_for_fa \
  --enable_variant_calling_at_sequence_head_and_tail
```

Flags that bear on open main-thread questions:

- `--haploid_precise`, **not** `--haploid_sensitive`. The user's lean was sensitive mode.
- `--print_ref_calls`: upstream keeps RefCall records. The main thread's lean was to leave
  them out.
- `--enable_variant_calling_at_sequence_head_and_tail`: upstream turns on calling in the
  first and last 16 bp, as the main thread leaned for linear contigs.
- `--no_phasing_for_fa` and `--include_all_ctgs`: expected for non-human haploid use.
  `--include_all_ctgs` was already recorded as a must-have.

## Leans (not decisions)

- **Plasmids and E. coli:** keep the bacteria-finetuned model as the default. The held-out
  *E. coli* result is the strongest evidence for it, and it is bundled in the Clair3 image.
- **Yeast:** the general `r1041_e82_400bps_sup_v430` model is at least as defensible, and
  probably safer. Neither model was trained on yeast. The general model was trained on
  eukaryotic (human) DNA and has the cross-organism transfer evidence above. The fine-tune's
  benefit has been shown only on bacteria. The general model is not bundled, so it would be
  downloaded at image build time or at runtime.
- **Selection mechanism:** this pushes toward a per-run model choice, or a default that
  depends on organism, rather than one fixed default. Keep the path override and the
  basecaller-mismatch warning already proposed in the main thread.
- **Validation:** if yeast is a real use case, compare both models on one yeast sample
  against its Illumina calls. That is an experiment and needs the user's go-ahead.

## Open questions for the main thread

1. Model selection: one default, or organism-dependent or per-run, plus the path override
   and the mismatch warning against `basecall_model_version_id`?
2. Is yeast an in-scope M3 target, and if so, is the Illumina comparison experiment
   authorized?
3. Haploid mode: `--haploid_sensitive` (user's lean), `--haploid_precise` (upstream's
   recommendation), or diploid output with our own "not clonal" label (main thread's lean)?
4. RefCalls: keep them, as upstream's command does, or leave them out, as the main thread
   leaned?
5. Should the decision record cite this note for the model choice, and does the methylation
   wording need correcting where it was used?

## Sources

- Clair3 README: https://github.com/HKU-BAL/Clair3/blob/main/README.md
- Fine-tuning note (blob on `main`):
  https://github.com/HKU-BAL/Clair3/blob/main/docs/fine-tuning_Clair3_with_12_bacteria_samples.pdf
  - Pinned: only one upstream commit has touched the file, `c38a790256fd21932f2200bdebd992247964fbcb`
    ("added docs", 2025-05-19).
    https://github.com/HKU-BAL/Clair3/blob/c38a790256fd21932f2200bdebd992247964fbcb/docs/fine-tuning_Clair3_with_12_bacteria_samples.pdf
    I checked this with `gh api repos/HKU-BAL/Clair3/commits?path=...` on 2026-12-09, when
    Clair3 `main` was at `155339abff3dba82aa19d3ed3ed1bfd7acb094cd`.
  - sha256 of the copy fetched 2026-10-29:
    `fd37913757b15e41fe43025f3eedaa808f9c290eacd7339dcfd4e6078d9d10a2`. On 2026-12-09 the file
    at the pinned commit, streamed without saving, hashed to the same value.
  - The 2026-10-29 tmp copy, its extracted text and the decoder script were in
    `~/qbk-code/tmp/schav-clair3-finetune-note-20261029/`. **That directory no longer exists.**
    The text was extracted with a small ToUnicode-aware Python decoder, because `pdftotext`,
    poppler and Python PDF libraries were not installed on the host. Re-fetch from the pinned
    URL above if needed.
- Hall MB, Wick RR, Judd LM, et al. Benchmarking reveals superiority of deep learning variant
  callers on bacterial nanopore sequence data. eLife 2024;13:RP98300.
  https://elifesciences.org/articles/98300 (PMC:
  https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11466455/)
- Nanopore sequencing enables highly accurate genotyping and identification of resistance
  determinants in key nosocomial pathogens (medRxiv 2025):
  https://www.medrxiv.org/content/10.1101/2025.07.24.25332173v1.full
- Genomic outbreak investigation of biosafety-level-3 pathogens using nanopore sequencing:
  https://pmc.ncbi.nlm.nih.gov/articles/PMC13317016/
- Nanopore genome of *Candida auris* L1537/2020, the only fungal hit; it did not benchmark
  Clair3: https://pmc.ncbi.nlm.nih.gov/articles/PMC8527438/
