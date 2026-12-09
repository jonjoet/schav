# M2 complete; two sessions to continue M3

Written 2026-10-28 by GPT-6 Astra (`gpt-6-astra`) for the user's requested closeout.
Applies to accepted M2 HEAD `5f82e34db9499a46e97dffc471b1426e5e9c20a5`;
the commit containing this handoff adds documentation only. No M3 research,
planning, implementation or new verification was performed during closeout.

## Resume here

Continue on **`m2-read-evidence`**, in
`/home/qbk/.paseo/worktrees/3fz6p72h/m2-read-evidence`, for both sessions below.
Verify branch, HEAD, status and Paseo writer ownership before editing; preserve
intervening tracked and untracked changes. One writer per checkout. Use fresh
coordinator/agents for the next milestone; prior M2 workers are idle and must not
be prompted to resume. Historical agent records may be read as background.

The user requested: “well, push. then i guess prepare a handoff for a new session
in which we'll continue working in this branch? probably two sessions - one to
settle the remaining milestone 3 questions, then another to plan and implement”.
**Real-data work is now after M3. No representative real-data run has happened.**
This supersedes the old before-M2 sequence and the M2 plan's after-M2 instruction.
Do not request or launch that run during the decision or implementation sessions;
after M3, the user decides whether and how to run it.

> **Superseded 2026-12-09 (real-data timing):** the user moved the representative
> real-data run to after M2 and **before M3**; it comes next. This overrides the
> "after M3" timing here and in the launch prompts and testing limits below. See
> the [M3 Session 1 handoff](2026-12-09-m3-session1-handoff.md).

This handoff supersedes stale operational next steps in older records, without
replacing their decisions or reasoning. In particular, the M2 plan's historical
“implementation NOT yet authorized” heading records its approval checkpoint;
implementation subsequently proceeded and is now accepted. Historical records
are durable decision summaries, not a lossless transcript of every chat answer.

Read selectively, in this order:

1. This file, applicable `AGENTS.md`, and the installed Paseo skill.
2. [Original coordinator handoff](2026-10-23-coordinator-handoff.md) for workflow.
3. [Milestone overview](../plans/2026-10-17-milestone-overview.md), especially M3,
   accepted circular arithmetic and deferrals.
4. [Requirements handback](../discussions/2026-10-21-requirements-handback.md),
   including the transcript-check clarification, and
   [planning index](../discussions/planning-index.md). Their old restart pointers
   do not override this handoff.
5. [Design checkpoint](2026-10-12-design-continuation.md#latest-checkpoint-2026-10-22--milestone-1-implemented-and-accepted),
   [approved M2 plan](../plans/2026-10-28-milestone-2-plan.md)
   (`d595a47f070f0c56481feb58293b60c4c15e9f0e`) and
   [implemented read contract](../interfaces/read-evidence.md).

## Session 1: settle remaining M3 decisions

Discuss with the user and produce a durable decision record under
`docs/discussions/`, linking the governing requirements. Record decisions,
rationale, rejected alternatives, remaining questions and authorization boundaries.
Do not implement or run experiments. Do not turn this session into an M3 task plan.
Do not resolve the following choices merely from this handoff:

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

Copy/paste launch prompt:

> Work in /home/qbk/.paseo/worktrees/3fz6p72h/m2-read-evidence on m2-read-evidence. Read docs/handoffs/2026-10-28-m2-complete-m3-handoff.md first and verify current SHA/status/Paseo writer ownership. Help me settle the remaining M3 decisions and record them durably, preserving settled requirements and prior edits. This session is discussion/documentation only: no implementation, experiments, real-data runs or task plan. Establish with me when to open the parked circular-output design. Keep SCHAV private; no push, PR, merge or branch deletion without authorization.

## Session 2: plan, review, approve, implement

Start only after the decision record exists and the user authorizes this stage.
Use the same branch/worktree, with fresh agents through Paseo. Read configured
profiles and inspect providers rather than guessing feature names. Desired setup:

1. Fresh **GPT-6 Astra**, high, auto, writes an uncommitted M3 plan. Resolve routine
   details autonomously. Propose a parallel split only if natural and opt-in.
2. Fresh **Claude Opus 5.5**, high, auto, reviews read-only; label findings BLOCKING
   or NON-BLOCKING. Use Ponytail review judiciously without cutting requirements.
   User rules on findings; Astra revises; Opus rechecks only changes.
3. **End turn for user plan approval before committing the plan or implementing.**
4. Fresh **GPT-6.1 Sol**, xhigh, auto-review, Fast/priority, implements the approved
   plan. The original workflow expressed priority as `service_tier: priority`;
   inspect the current provider's supported feature mapping before launch.
   Use Ponytail for the smallest correct changes; correctness outranks efficiency.
   Mark deliberate shortcuts. No “GPT 6.2 Sol”.
5. Require phase end-of-turn checkpoints: exact changed files, SHA/dirty state,
   results and artifact paths, limitations, then stop for continuation. Freeze
   interfaces before any approved split; separate writers need separate worktrees
   and named scopes. This handoff grants no integration/merge authority.
6. The **same Opus** reviews implementation correctness/leanness, and the
   **original Astra** reviews plan fidelity, both read-only. Consolidate findings;
   user rules on fix scope. After fixes, **only Opus** rechecks the fix diff.

Update README/examples with implementation. Do docs before final acceptance so
evidence has truthful provenance. Do not add unnecessary tests or full-file
preflight; stopping on clear errors is acceptable. Preserve bounded first-record
read validation and the explicit-file pipeline architecture.

Copy/paste launch prompt:

> Continue in /home/qbk/.paseo/worktrees/3fz6p72h/m2-read-evidence on m2-read-evidence. Read docs/handoffs/2026-10-28-m2-complete-m3-handoff.md and the completed M3 decision record; verify current SHA/status and Paseo ownership. Start the authorized M3 plan/review workflow with fresh Astra high and Opus 5.5 high. Stop for my plan approval before committing it or implementing. Then use Sol 6.1 xhigh Fast with phase checkpoints and the documented bounded tests/reviews. Preserve all settled decisions. Real-data work waits until after M3 and my separate decision. Keep SCHAV private; no blanket push/PR/merge/delete authorization.

## Testing limits for the future implementation session

- Only agreed mandatory checks, affected fast checks in Docker. One small capstone
  and one browser pass per agreed round. Failed capstone: at most one fix/rerun,
  then stop/report. The user resets budgets; do not silently start a new round.
- Stop/report the same failure three times or Docker failure twice. Build serially,
  leave nothing running, and do not install packages on the host.
- Pipeline per-task **and aggregate** caps: `--max_cpus 4 --max_memory '4 GB'`
  plus run-local `executor { cpus = 4; memory = '4 GB' }`.
  Unit containers: `--cpus 2 --memory 2g`; use invoking UID/GID.
- Use host Nextflow/Playwright skills. Evidence lives in `~/qbk-code/tmp/<run>/`,
  never host `/tmp`; obtain sandbox permission when needed. Write `RUN.txt` before
  the first command: actual commit, dirty yes/no, ISO start and purpose. Preserve
  outputs/work/logs and name exact paths in reports. Check matching provenance
  before citing evidence; never relabel an old run as a final-SHA result.
- No agent real-data/full-size runs. The post-M3 user decision retains the accepted
  eight-sample representative scope from the overview, including yeast mitochondria
  under linear mode; usability and origin effects remain unassessed. Old machine
  paths may be missing. Ask the user if indispensable; do not recreate costly runs.

## Accepted M2 result and historical evidence

M2 is implemented and independently reviewed with no blocking findings at
`5f82e34db9499a46e97dffc471b1426e5e9c20a5`. Final Opus recheck accepted it and closed
visual acceptance; no further tests were recommended. Astra fidelity-reviewed
`29b2526`; Opus reviewed each subsequent fix. Key history:

| Commit | Result |
| --- | --- |
| `15075a217d595c14bda7df68139139a34428c7c5` | Phase 1 routing/frame contracts. |
| `4ab3c2dbb3108d508c8fe07e4bff187a3651348f` | Phase 2 analytical code; source-anchor comment followed in `4fe37ce2439bee853cd95e0a076cad56faa11385`. |
| `29b252627c367e0a0015a5e75640cfee1b7f1d3e` | Phase 3 browser/docs; sole successful capstone source: 215 tasks all exit 0, 21 frame mappings, 12 read products. |
| `1215765b87fc71ef460bb7b67dac365564b05682` | Immutable READ_PRODUCTS payload hardlink/copy fallback; cleanup successful spools only; restore exact M1 donorMain exception; remove network source downloads from native tests. |
| `5f82e34db9499a46e97dffc471b1426e5e9c20a5` | Browser harness/tests README only: remove hidden-body loading check and intrusive URL lifecycle hooks; native navToLocString/exact viewport, filled/no-error/paint readiness, fail-fast. |

M2 preserves full BAMs, independent consumer filters, ACGT fractions, bounded
whole-row circular selection in FAI order and no cross-frame sums. Long/multi-lap
counts are native alignments, not frame-independent unique-molecule depths.
Contig frame preparation holds one sequence contig in memory. The unused mapper
`enabled_consumers` field intentionally remains. Donor focused tracks/annotations
open when donor placements are runnable and neither an assembly comparison nor
assembly summary is runnable; reads do not disable that M1 exception.

Historical totals: one capstone PASS, no rerun; Docker infrastructure failures 0.
Three browser passes: first programmatic PASS but incomplete M1 capture; the
user-authorized second failed due to the harness; user-authorized third 5/5 PASS
and accepted. Known nonblocking observations: initial coverage screenshot prepaint
(other images show linear coverage); stale location text after scripted API nav
with correct viewport/ruler/data; two blob XHR `ERR_FILE_NOT_FOUND` likely native
cancellation, exact URLs unproven; no HTTP asset/console/page/display errors;
faint depth line and clipped long legends.

The following are **historical coordinator reports, not freshly verified artifacts**.
This documentation closeout did not rerun or inspect them. Do not call them all
final-SHA checks. If present, read RUN/provenance before interpreting outputs:

- `/home/qbk/qbk-code/tmp/schav-m2-20261028T053847Z-capstone/`:
  `HANDOFF.md`, `RUN.txt`, `acceptance.json`, `long-read-observations.tsv`,
  `results/pipeline_info/trace.tsv`, `.nextflow.log`, `nextflow.log`.
  Analytical source is `29b2526`.
- `/home/qbk/qbk-code/tmp/schav-m2-20261028T115643Z-fix-bundles/RUN.txt`
  and `results/BUNDLE_PROVENANCE.txt` in that directory: builder `1215765`
  using retained `29b2526` analytical inputs.
- `/home/qbk/qbk-code/tmp/schav-m2-20261028T133412Z-harness-browser/`:
  `HANDOFF.md`, `RUN.txt`, `BUNDLE_PROVENANCE.txt`, `inspection.md`,
  `inspection.json`, `browser.log`, `console.log`, `network.log`.
  PNG basenames (with corresponding `.state.json`/`.txt`): `coverage-linear`,
  `coverage-native-log`, `composition-on-demand`, `reference-read-default`,
  `shared-reference-and-own`, `own-first-linear`, `own-second-circle`,
  `M1-coexistence`. Harness `5f82e34`, builder `1215765`, analytics `29b2526`
  are distinct provenance.
- `/home/qbk/qbk-code/tmp/schav-m2-20261028T051513Z-phase2-final-metadata/HANDOFF.md`:
  reported 38 Python native checks.
- `/home/qbk/qbk-code/tmp/schav-m2-20261028T053532Z-phase3-metadata/HANDOFF.md`.

If needed, retrieve the final review read-only through Paseo `get_agent_activity`
for `9afebd7b-cea2-4d04-a63a-fac178bb844a`; do not prompt the old reviewer.

## Git and authorization at closeout

Origin is `https://github.com/jonjoet/schav.git`, verified private during closeout.
Accepted M2 HEAD was pushed normally and upstream set to `origin/m2-read-evidence`
before this document was written. This document is to be committed and pushed on
that branch under the user's closeout authorization, with remote SHA checked after.
Resolve its containing commit from Git history rather than treating `5f82e34` as
the documentation commit.

No M2 PR exists (all-state head query returned none).
[M1 PR #10](https://github.com/jonjoet/schav/pull/10) is OPEN against `main` as
checked on 2026-10-28. Do not create a PR now. The old proposed M2 base
`m1-assembly-donor` until #10 merges is historical; recheck ancestry/PR state when
the user requests a PR. Continue M3 on this branch as requested. Current push
authorization is for closeout, not future blanket pushes or merges. Keep the
repository private; no merges, branch deletion, force push or history rewriting.
