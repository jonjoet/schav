# Milestone 2 plan: read coverage and composition

Prepared 2026-10-28 by GPT-6 Astra (`gpt-6-astra`). **Approved by the user with
the final contig-order correction; local plan commit authorized. Implementation
is NOT yet authorized and remains paused pending explicit user approval.**
Examined clean SCHAV `24e13c3322b12c53553c47314632e93f3886c26b` on
`m2-read-evidence`. No tests, experiments, builds or implementation were run.

Revision 2 incorporates the user-approved focused resolutions to Opus's nine
non-blocking findings. Opus accepted the resolutions with zero blockers; the user
approved the plan with the final contig-order correction below.

## 1. Scope and source decisions

Follow the [coordinator handoff](../handoffs/2026-10-23-coordinator-handoff.md),
the latest [design checkpoint](../handoffs/2026-10-12-design-continuation.md),
the [overview](2026-10-17-milestone-overview.md) and
[requirements handback](../discussions/2026-10-21-requirements-handback.md).
The current instruction supersedes the handoff's real-data dependency: the
representative M1 run has **not happened** and is deferred until after M2.

Deliver ONT and Illumina mapping, full indexed BAMs, coverage and composition on
each enabled group reference and sample's own assembly. Keep sample/read-input/
technology/target identities distinct. Never map to donors or another sample's
assembly. Retain M1 assembly/donor products and defaults. No callers, sampled
display BAMs, supplied per-base table integration, mixed-topology input extension,
or circular correction/rejection algorithms. Do not investigate VCF circular
adjacency or reopen #7, #8 or #9; select Illumina callers after M2.

Reuse inspected local sources, not historical results as acceptance evidence:

| Source | Adaptation |
| --- | --- |
| SCHAV current tree; approved M1 plan revision 4 | Container-first validation, normalized plan, explicit file channels, identity encoding, group packaging, JBrowse 4.3.0 and resource contract. |
| quickalign `7e66592af3f8e4d2b56799f0a3e3e93622888437` | `modules/local/minimap2/align/main.nf` streaming sort/thread allocation and `modules/local/mosdepth/main.nf` coverage. Its inspected mapper module is ONT-only: implement the agreed Illumina route explicitly. |
| quickalign PR17 `426a4fd8e8a72556868fd9bb67f3999ab9c55cdb` via `git show` | `bin/qa_composition.py` byte parser, FAI cache, complete-position validation and bedGraph writer; composition pileup and BigWig modules. Replace 20/20 defaults with 1/1 and add accepted fractions. Do not import the mixed-population workflow or caller machinery. |
| gcev `ff07be697a62591c2368c833efcd3036fe28b955` | Infrastructure baseline already adopted by M1, not gcev main. Keep parser v2 and pinned proposed `cc-resource-v1` behavior; adopt approved revisions only. |

Local circular handoff and `circle-detection-frequency-2026-10-10/REPORT.txt`
were consulted under quickalign's `.polly/`, as historical research only. They
describe complete-frame mapping/count selection and correlated multi-lap passages;
they do not establish current-version accuracy for general lengths. No original
raw run was revalidated. Fresh small fixtures below replace any dependency on
old-machine outputs. There is no planning blocker from missing old evidence.

## 2. Public behavior and interfaces

Keep existing run-wide `reads_to_reference`, `reads_to_assembly`, `read_coverage`
and `read_composition` switches, all default true. Add only
`bundle_rotated_reads=false`, controlling browser inclusion of rotated BAM/FASTA.
Coverage starts linear; native JBrowse controls supply the log toggle, with no
pipeline scale option. Verify that control during the planned browser pass.
Calculation is independent of
track visibility. Keep caller switches and unavailable-release warnings; identify
this release as M2 in startup/completion/no-runnable messages.

Mapping is a dependency of selected coverage or composition, once per logical
group/sample/read-input/target/frame, including repeated observed targets across
groups. If both consumers are disabled and only unavailable
callers remain, do not invent a mapping-only analysis. Existing valid-input matrix
and whole-run failure rules stand. Make read analyses contribute to produced-group
and bundle selection **before** deciding whether a group has runnable work:
`select_analyses()` currently decides bundle eligibility before the read loop.
Read-only reference groups and observed-plus-reads groups now produce bundles.
An all-disabled/unavailable run writes its selection report and stops early.

Preserve `input_formats.py`'s bounded first-record read check. Do not scan FASTQs
again, hash reads, enforce whole-file mate matching, or add heavyweight preflight.
Malformed later input may fail in the mapper with an actionable sample/read/target
error and retained stderr; do not quietly publish an apparently complete result.
Use pipefail for shell pipelines and check every tool exit status, including
compression, indexing and conversion. Retain stderr and identify group, sample,
read input, target and frame on failure; propagate nonzero status through Nextflow.
This is ordinary tool failure handling, not an additional whole-file scan.

Extend `routeInputs()` with read jobs. Use explicit fields:

```
meta = {group, sample, read_input, technology, target, assembly_key,
        coordinate_assembly, order, origin_frame, contigs}
target = reference | observed
origin_frame = original | rotated
route tuple = (meta, reads[], fasta, fai, frame_map, enabled_consumers)
aligned tuple = (meta, bam, bai, fasta, fai, frame_map)
frame coverage = (meta, per_base_bed_gz)
frame composition = (meta, counts_tsv_gz)
final products = (meta_without_frame, products_directory)
```

`reads[]` is ordered R1,R2 for paired Illumina, one path otherwise; resolve from
normalized file IDs, with collision-safe staging. Reference jobs keep the read
sample in `meta.sample` (do not inherit the blank sample from reference target
metadata). `assembly_key` remains M1's logical owner. Encode tuple identities using
the existing JSON/base64url scheme, not concatenated IDs. One sample in two groups
gets two group-owned outputs; simple duplicate work is acceptable initially.
Prepare reference frames once per logical target, not per read input.

Use a `READ_EVIDENCE` subworkflow and small modules for frame preparation, mapping,
coverage, pileup, composition conversion, frame selection and track conversion.
Extend `groupProductInputs()`, `GROUP_PRODUCTS` and its Python inventory with
`reads` entries. Pass explicit product directories through channels; no filesystem
discovery of results. Validate presence of every selected read product by the full
group/sample/read-input/target key, not merely sample. Empty valid results count
as products. Reuse collection of small metadata lists; stream genomic tables.

## 3. Mapping and counting contracts

Map the complete FASTA context in each frame, keeping original contig IDs. ONT:
`minimap2 -ax map-ont`. Illumina: `minimap2 -ax sr -B4`, paired with ordered mates;
explicit `--frag=no` for declared single-end Illumina. Set safe RG ID from the
logical read identity, SM to sample, PL to ONT or ILLUMINA. Pipe to coordinate
sort, index and quickcheck; retain unmapped, secondary, supplementary, duplicates
and QC-failed records in the BAM. No consumer filter, downsampling, clipping or
cross-frame BAM stitching. Full BAM means the mapper's complete output under its
selected preset, not every mathematically possible alignment.

Coverage: mosdepth `--flag 1796`, default MAPQ0, no BQ cutoff, native mate-overlap
correction. Keep supplementary records. Do not use fast mode, fragment mode or a
new overlap algorithm. Before frame selection, reuse the zero filling from
quickalign `7e66592:modules/local/ucsc/bedgraphtobigwig/main.nf`: compare covered
contigs with the frame FAI and supply [0,L) depth 0 for entirely uncovered contigs.
Emit zero-filled coverage contigs in FAI order before streaming frame selection;
do not copy quickalign's alphabetical sort at this stage: C-locale contig/position
sorting belongs only immediately before bedGraphToBigWig conversion.
Apply this to both circular frames and the sole linear frame, so final coverage
retains zero-depth contigs. Composition: samtools 1.22.1
`mpileup -aa -A -B -d 0 -q 1 -Q 1 --ff 1796 --reverse-del -f <frame.fa> <full.bam>`.
Keep native eligible proper-pair overlap adjustment; anomalous pairs remain
included and may count overlapping bases twice. No custom reconciliation, depth
cap, BAQ or shared filtered BAM. Record commands and tool versions in provenance.

Adapt PR17's parser into `bin/read_composition.py`, with its malformed-pileup,
position/order and FASTA-reference checks intact. Stream every position, including
entirely uncovered contigs. Upper/lower case retain strands; all non-ACGT base
observations aggregate into N, with DEL and SKIP separate. Insertion payloads and
deletion-length suffixes are markup, not extra base observations. Use columns:

```
contig pos ref source_frame pileup_depth acgt_depth
A_fwd A_rev C_fwd C_rev G_fwd G_rev T_fwd T_rev
N_fwd N_rev DEL_fwd DEL_rev SKIP_fwd SKIP_rev
A_fraction C_fraction G_fraction T_fraction ref_fraction nonref_fraction
```

`pos` is one-based original position in final tables; frame intermediates use
their own positions. Let D=A+C+G+T after summing strands. Base fraction is count/D.
For canonical REF and D>0, ref=count(REF)/D and nonref=(D-count(REF))/D. For D=0,
all fractions are empty; at ambiguous REF only ref/nonref are empty. Defined zeros
are numeric `0`. Never write NaN, dash or zero for undefined. Retain integer counts
and depth even when fractions are missing. `pileup_depth` includes the accepted
N/DEL/SKIP observations; it is not mosdepth coverage or later caller DP.

## 4. Circular frames and ownership

For contig length L, s=L//2; rotated sequence is seq[s:]+seq[:s]. Store
`frames.tsv` columns `contig,length,shift,original_start,original_end` (tab-separated),
with original ownership [L//4,(3*L)//4). In zero-based coordinates r=(p-s) mod L
and p=(r+s) mod L. Original frame supplies rows inside that interval; rotated
supplies its exact complement. Apply the same ownership to coverage values and
whole composition rows, never sum or average frames. Translate selected rows,
emit in original contig/position order and recompute fractions from selected counts.
Check selected REF equals the original FASTA base. Split coverage intervals at
ownership boundaries and modular wrap before translating/merging adjacent equal
values. Keep zero coverage; no missing or duplicate positions.

Selection streams the two frame inputs one contig at a time with bounded memory.
For each contig, spool selected translated rows/intervals into three task-local
files: original-coordinate low complement, original-owned middle, high complement.
Each segment is monotone after splitting at modular wrap; concatenate low, middle,
high into the output, then advance to the next contig in FAI order. Handle empty
segments normally. Use the same approach for count rows and coverage intervals,
retaining only current records and merge state in memory. No whole-genome object
table, whole-contig row list or in-memory sort; spools belong in task work storage.

L=10: rotation order 6–10,1–5; original owns one-based 3–7. L=11: rotation order
6–11,1–5; original owns 3–8. L=4096: zero-based original [1024,3072), not historical
[1023,3071). Lengths 1–3 follow the same integer formulas, without a new rejection
or fallback; L=1 has shift 0 and the rotated owner supplies the sole row. Linear
targets have only original frame. Current inputs declare one topology per FASTA;
carry per-contig metadata and rotate each circular contig independently while
mapping against the complete assembly, never isolated contig subsets.

Long reads spanning most/all of a short circle and multi-lap reads use these same
two mappings and native counting. Preserve their supplementary alignments and
query sequences. Do not trim/split reads, infer molecules, normalize by laps,
remap clips or reject long reads. Two-frame ownership guarantees one selected
row per coordinate, not one contribution per biological molecule. Different
cross-frame placements can lose/duplicate query-base contributions (#7 remains
deferred). BAMs retain native frame coordinates and can disagree visually with
the selected coverage/composition at an origin; explain that in track metadata.

## 5. Products, pins and browser

Under `final_outputs/<group>/reads/<sample>/<read_input>/<reference|observed>/`:

| File | Condition and meaning |
| --- | --- |
| `original.bam`, `original.bam.bai` | Always for a selected read consumer. |
| `rotated.bam`, `rotated.bam.bai`, `rotated.fasta`, `rotated.fasta.fai` | Circular target; retained externally regardless of bundle option. |
| `frames.tsv`, `read_evidence.json` | Frame arithmetic, logical identity, consumer policies, product availability, versions/commands and coordinate ownership. |
| `coverage.bw` | Coverage enabled; selected original-coordinate absolute depth. |
| `composition.counts.tsv.gz`, `.tbi` | Composition enabled; BGZF, indexed one-based pos, every position and exact counts/fractions. |
| `composition.depth.bw` | ACGT supporting depth, including zeros. |
| `composition.{A,C,G,T,ref,nonref}.bw` | Fraction tracks when that metric has any defined positions. Missing positions are gaps, not zero. |

Record a metric with no defined positions as unavailable with its reason in JSON;
omit its BigWig and browser track rather than manufacture a value or fail an empty
bedGraph conversion. Depth/count products still exist. Raw pileup, per-frame count
tables and mosdepth diagnostics publish only with `save_intermediates`, under
`intermediates/<group>/reads/<sample>/<read_input>/<target>/<frame>/`. Work files
remain available normally. Full BAMs and frame metadata are deliverables, not
optional diagnostics. No redundant per-frame final BigWigs are needed.

The hard-link approach below was superseded by the [packaging links plan](2026-12-10-packaging-links-plan.md) because Docker staging mounts caused `EXDEV`.

For immutable read payloads only, intermediate `GROUP_PRODUCTS`/bundle packaging
may hard-link resolved regular source files, with ordinary copy fallback when
linking fails (including unsupported links, permissions or cross-filesystem
sources). Resolve Nextflow staging symlinks first; never hard-link the symlink
itself. Finish payload creation before linking and never modify linked payloads.
Copy failures still fail normally. Published outputs remain portable copies and
existing publish modes stay unchanged. Keep this local to read packaging, without
mount detection, capability probes or a broader storage abstraction. Cover resolved
symlink input and forced link-failure copy fallback in existing packaging tests.

Linux CIFS supports hard links, but availability depends on the server/filesystem
and mount, and `link()` cannot cross mounted filesystems. Thus SMB support is not
a requirement or assumption here; no runtime SMB test is needed. Coordinator's
source references: [Linux CIFS usage](https://docs.kernel.org/admin-guide/cifs/usage.html)
and [link(2)](https://www.man7.org/linux/man-pages/man2/link.2.html).

Retain M1 images for M1. For new read modules pin the inspected quickalign/PR17
images: minimap2 2.31 + samtools 1.23.1 mulled image digest
`966a1318a02cc3cda1785ccf62a4db2390e88dd48f303befa6c4a0a89a241a49`;
mosdepth 0.3.14 digest `63f50e21185f5ce50fb0b6c6d3b3d4b7e50ab19356096f1045ca2538b739793c`;
composition samtools 1.22.1 digest `23dc2c29f457a448a0d341fb97b2632a2c8004925214cb6420562a5b12adf8a2`;
UCSC bedGraphToBigWig 482 digest `40ace9b457123ecd48fc58497b3bf1a1e7c39938f36752bcc8d4bf7a488ec31a`.
Use the full repository/tag strings in those inspected modules. Reuse SCHAV's
existing htslib, utils and JBrowse 4.3.0 pins. Availability is not tested by this
plan. Keep Python standard library transformations and no host package installs.

Extend `build_jbrowse_bundle.mjs` and portable inventory/copy rules. Use native
MultiWiggleAdapter/MultiQuantitativeTrack coverage overlays adapted from quickalign:
one labelled, distinguishable line per sample/read input on the group reference,
only that sample's inputs on an observed assembly. Absolute depth, initially
linear with native browser log control; no sums across inputs. Confirm native
JBrowse 4.3.0 support during integration and exercise the toggle in the existing
Playwright pass; report a missing/nonworking control rather than silently dropping
the requirement or adding a pipeline option. Open coverage and relevant annotations
by default. Preserve M1 visible assembly/review tracks. Reference-only read bundles
start on reference; observed-only start on the first assigned sample. Fix M1's
first-view logic and obsolete “no milestone 1 evidence” labels accordingly.

Read BAMs and all composition tracks start closed. Provide ref/nonref fractions
as the first composition view, A/C/G/T details and ACGT depth on demand; label the
denominator and missing-value policy. Keep individual coverage BigWigs available.
Use read-specific BAM metadata (the current helper calls nonsummary BAMs donor
placements). Default bundles copy original BAMs only; optional rotated BAMs live
with a separately identified rotated coordinate assembly/FASTA, closed, without
misassigned original GFFs. Do not copy rotated assets indirectly through an entire
external-product directory when the option is false. Never label selected final
tracks as rotated. Preserve portable local copies and manifest checksums.

## 6. Mandatory small checks and exact expectations

Implement durable recipes in `tests/fixtures/make_read_fixtures.py`, fast checks
in `tests/unit/test_read_composition.py`, `test_read_frames.py` and affected
selection/group/browser tests; extend integration acceptance for read products.
These implement the mandatory M2 checks, not a new broad benchmark suite.

1. **Exact counts, quality and flags:** use tiny hand-authored SAM records, convert
   to BAM in pinned containers; do not depend on mapper choices for count truth.
   At isolated canonical A sites, use A=2,C=1,G=1,T=0, all MAPQ60/BQ30: D=4,
   fractions .5,.25,.25,0 and ref/nonref .5/.5. Specify strands explicitly (A one
   each, C forward, G reverse). Add a MAPQ0 T and BQ0 T: coverage=6, D stays 4.
   At separate sites test MAPQ1/BQ1 inclusion; each of unmapped/secondary/QC-fail/
   duplicate flags excluded by consumers while supplementary included. Assert full
   source BAM retains all records. Use independent sites to keep expectations simple.
2. **Ambiguity/zero/parser:** pileup row at A with A=2,C=1,N=1,DEL=1,SKIP=1 has
   pileup_depth=6, D=3, A/ref=2/3,C/nonref=1/3,G=T=0. At REF=N with A=1,C=1,
   D=2 and A=C=.5 but ref/nonref empty. At an uncovered position all counts/depth
   are 0 and every fraction empty. Include a fully uncovered contig, both strand
   deletion/skip symbols and indel/start/end markup; malformed payload fails with
   location. Check TSV empties and gap-versus-zero in the bedGraph supplied to
   BigWig conversion, including a metric undefined across the entire target and
   zero filling of an uncovered contig before frame selection. Do not add a
   test-only BigWig reader or image.
3. **Native overlap:** one proper pair of 100M mates beginning at one-based 101
   and 151, same base, Q30, MAPQ60: union 101–250 depth 1 for mosdepth and D=1
   through the overlap after mpileup adjustment. A disagreeing overlap with Q30 A
   versus Q10 C retains A once under native adjustment. An otherwise identical
   anomalous pair demonstrates `-A` inclusion and composition overlap D=2 when
   native adjustment is ineligible. Before freezing exact fixture flags and expected
   counts, derive anomalous-pair coverage from pinned mosdepth 0.3.14 source and
   confirm eligible proper-pair adjustment in the htslib version used by pinned
   samtools 1.22.1. Record source/version anchors and the resulting exact expectation
   in the fixture recipe; do not infer it from a passing observed output. This
   source check is phase 2 work, not an extra experiment. Assert mosdepth separately;
   do not force composition and coverage to equal each other for anomalous pairs.
4. **Routing/selection:** small normalized-plan cases cover ONT, Illumina single
   and paired, two inputs on one sample, reference+own, reference-only and
   observed-only, two samples with distinct observed targets and a repeated group
   assignment. Assert exact job keys, selected/disabled/unavailable rows, target
   switches and read-only bundle eligibility. No donor/other-sample destinations.
5. **Circular arithmetic:** exact synthetic rows for L=1,2,3,10,11,4096. Give every
   original row A=2,C=0 and rotated row A=0,C=3; original-owned positions must have
   D=2/ref=1 and complementary positions D=3/ref=0 at REF=A. Coverage frame values
   2 and 3 select identically. Assert bijective coordinate round trips, exactly L
   final rows, origin and both boundary neighbors, all columns selected together,
   interval splitting, contig order and a two-contig rotated full FASTA. Test REF
   identity separately with a nonconstant sequence; linear target stays unchanged.
6. **Mapper mechanics and long reads:** deterministic seed 20261028, distinct
   nonrepetitive 4096- and 4099-base circles plus a 6000-base linear target. Use
   isolated exact 800-base ONT reads in `read_input=ont_simple`
   (two reference, one planted substitution)
   giving interior D=3/ref=2/3 at the planted site; exact 150-base Illumina reads
   and pairs give known interior coverage/counts, including a proper-pair overlap.
   Include circular origin crossings and adjacent substitutions at new ownership
   boundary neighbors. In a separate `read_input=ont_long`, add ONT sequences of
   3500,4096,5000,9000 bases sampled modulo the 4096 circle from offset 3500;
   they must not contaminate `ont_simple`'s planted-site D=3 expectation.
   Evaluate this entire check from the **one capstone's** retained outputs with
   `save_intermediates=true`; no separate mapper run before it. Retain per-frame
   BAM/CIGAR evidence and frame count tables.
   For these long/multi-lap cases assert all input reads preserved, valid frames,
   selected rows equal the owning frame's retained count-table rows after coordinate
   translation, no cross-frame summing, and complete output positions. Do not add
   a second pileup or CIGAR base-count implementation. The independent scientific
   count checks remain the handcrafted fixtures above.
   Report mapped passage counts versus nominal sequence traversal counts and any
   clipping/loss. Do not assert universal biological depth or tune mapping to make
   those equal. Unexpected behavior is a reported limitation for review, not
   permission to add a correction/rejection algorithm.

Batch the SAM/native-tool checks in Docker and keep their expected tables in the
recipe. Arithmetic fixtures do not require mapping 1-base contigs. The mapper
fixture covers real pipeline integration; the hand-authored fixtures establish
exact consumer semantics independently. A failure must not be “fixed” by replacing
an expected scientific count with observed output without explanation/review.

Use **one** small-fixture full-pipeline capstone per round, combining a shared
reference group, a reference-only read sample, and an observed-only group with two
samples. Include both technologies and circular/linear targets and an existing
small M1 comparison to exercise coexistence; enable `save_intermediates=true` for
check 6 and its passage-count/clipping report. No full-size/real-data inputs. One
Playwright pass inspects the default bundle: loading/rendering, linear coverage
default and native log toggle, closed BAM and
composition tracks, on-demand fraction/depth rendering, sample/coordinate
navigation and no observed-only overlays. Test rotated option on/off in existing
`tests/node/bundle_contract.mjs` tests (via `tests/bundle_contract.sh`), including
asset inclusion and coordinate identities. No extra pipeline or `-resume` run,
custom bundle rebuild harness or second browser configuration pass. Retain
screenshots, console/network logs and a concise inspection.

## 7. Phases and required end-of-turn checkpoints

Default is one implementer, serialized. Each checkpoint means report exact changed
files, SHA/dirty state, check outcomes/artifact paths and unresolved limitations,
then **end the turn** for coordinator review; do not roll into the next phase.

1. **Freeze routing and product contract.** Update parameter defaults/schema/help,
   validator selection/release logic and routing; add frame metadata preparation
   and small arithmetic/routing checks. Confirm pins from local sources. End turn
   after affected fast checks; no capstone/browser pass yet.
2. **Implement analytical products.** Add mapping, mosdepth and adapted composition,
   original/rotated selection and indexing/BigWigs, with exact count/overlap and
   circular checks above. Wire `READ_EVIDENCE` into workflow and group publication.
   End turn with affected fast-check evidence (checks 1–5) and source-derived native
   overlap expectations. Prepare check 6's fixture recipe but leave mapping and
   long-read behavior evaluation to phase 4's single capstone. Stop for user ruling
   if a genuine scientific ambiguity requires scope change.
3. **Integrate browser and documentation.** Extend inventory/config/copies/defaults;
   update README, options/output docs, container/source attribution docs, and
   runnable example YAML/tables for reference/own targets, disabling operations
   and rotated display. Document all count policies and known circular limitations;
   mark capstone-specific long-read observations pending, without claiming evidence.
   Check rotated inclusion/exclusion through the existing Node bundle tests.
   End turn after affected fast checks and before capstone, with reviewed candidate
   SHA ready for the final evidence run under existing commit authorization.
4. **Final mandatory acceptance.** After coordinator continuation, run the single
   capstone and default-bundle Playwright pass under the limits below. Evaluate
   check 6 from retained frame products and produce `long-read-observations.tsv`
   with passage-count/clipping limitations. End turn with exact evidence
   paths for read-only Opus correctness review and original Astra plan-fidelity
   review. User rules on consolidated findings. No automatic real-data run.

**OPT-IN split only:** after phase 1 freezes the tuple/count/product contract, a
second implementer in a separate branch/worktree could own only
`bin/read_composition.py`, its unit test and composition pileup/count modules.
Primary owns routing, frames, coverage, fixtures, packaging, config and browser;
secondary supplies fixture requests rather than editing shared fixtures. Primary
integrates once. The tight circular/product coupling makes serialized work the
recommended default. This proposal dispatches nobody and grants no merge authority.

## 8. Verification discipline and handoff

Only mandatory checks above; rerun only affected checks. Fast containers use
`--cpus 2 --memory 2g`, UID/GID, and no host installs. Pipeline invocation includes
`--max_cpus 4 --max_memory '4 GB'` **and** a run-local
`executor { cpus = 4; memory = '4 GB' }`; per-process caps alone do not bound aggregate
usage. Build serially, leave no containers running, use the Nextflow/Playwright
host skills when running those tools. No CI upload/cache or container refactor.

A failed capstone gets at most one fix/rerun, then stop/report; one browser pass
per round. The same failure three times or Docker failure twice means stop/report,
not another debugging loop. Coordinator/user may explicitly authorize a new round.
No agent real-data/full-size runs. At M2 end request the user's representative run,
including the deferred M1 exercise; it is not an automatic gate.

All verification uses `~/qbk-code/tmp/schav-m2-<UTC>-<purpose>/`; obtain sandbox
write authorization for that host path when necessary, never substitute host
`/tmp`. Before the first run command write `RUN.txt` with actual commit, dirty
yes/no, ISO start time and purpose. Preserve work, outputs and logs. Record dirty
diff if applicable; final capstone follows docs and an authorized candidate commit
so RUN.txt identifies the reviewed code. A later fix changes provenance and needs
the allowed affected rerun; old evidence must not be relabelled as a new SHA.

Handoff must list **actual absolute paths**, including each RUN.txt,
`fast-checks.log`, `capstone/acceptance.json`, Nextflow trace/log,
`long-read-observations.tsv`, `browser/inspection.md` and screenshots/logs. These
are required names within the chosen run directories, not claims that artifacts
already exist. Coordinator verifies provenance read-only. Planning creates only
this document, no verification artifacts, pushes or agent dispatch; the user has
authorized its local commit only.
