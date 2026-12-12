# M3 Session 1 handoff: caller decisions in progress

Written 2026-12-09 by Claude Opus 5.5 (`claude-opus-5-5`), Paseo agent `85fc996`,
at the user's request because this session is ending. A new agent continues
**M3 Session 1** (settling the remaining caller decisions) from the records below.
This supersedes the [October 28 handoff](2026-10-28-m2-complete-m3-handoff.md)
where they conflict (branch, real-data timing); its settled-scope list, Session 2
workflow and testing limits otherwise stand.

**Updated 2026-12-12** by Claude Opus 5.5, Paseo agent `da2ad1f`, which resumed
Session 1 on 2026-12-10: corrected the worktree path, recorded two merges of
`main`, and added the [order of work](#order-of-work-agreed-2026-12-12) the user
agreed. No pending question was answered in that session.

## Resume here

- **Worktree:** `/home/qbk/.paseo/worktrees/3fz6p72h/m3-callers`. (The
  earlier `…/m2-read-evidence` worktree was removed in a 2026-12-09 cleanup;
  the branch moved here.)
- **Branch:** `m3-callers`, created from `origin/main` at `da67193` (M1 and M2
  merged as PRs #10 and #11), pushed with upstream `origin/m3-callers`. `main`
  was merged in twice with normal merge commits, each authorized by the user:
  `522b16e` (MIT license, PRs #15 and #16) and `87ed05d` (PR #19). Merge `main`
  again when resuming; the user authorizes each merge and push.
- **Verify before editing:**

  ```bash
  W=/home/qbk/.paseo/worktrees/3fz6p72h/m3-callers
  git -C "$W" branch --show-current        # m3-callers
  git -C "$W" fetch origin && git -C "$W" status -sb   # in sync with origin/m3-callers?
  git -C "$W" log --oneline -3             # top commit adds this handoff
  ```

  Resolve the commit containing this handoff from Git history
  (`git -C "$W" log -1 --format=%H -- docs/handoffs/2026-12-09-m3-session1-handoff.md`);
  do not assume a SHA from this text. Check Paseo for other agents in the worktree
  (one writer per checkout) and preserve any intervening tracked or untracked edits.
- The main checkout `~/qbk-code/schav` is on `main`; do M3 work in the worktree
  using `git -C`.

Read, in order: this file; the
[M3 caller decision record](../discussions/2026-10-29-m3-caller-decisions.md);
the [Clair3 model research note](../discussions/2026-10-29-m3-clair3-model-research.md);
the M3 section of the [milestone overview](../plans/2026-10-17-milestone-overview.md#milestone-3-read-callers);
and the October 28 handoff's "Do not reopen settled scope" list.

## Status

The six questions are numbered as in the decision record.

**Decided**

- **Q1, Illumina clonal caller (2026-10-29):** FreeBayes with Snippy's design:
  `-p 2`, `1/1` PASS, `0/1` soft "not clonal" label, Snippy's call-time settings
  and post-call filter with failures labeled rather than dropped, a callable mask
  (format open), native representations, no `samclip` and no `freebayes-parallel`.
  Out of M3: duplicate marking, effect annotation (deferred #1), masked consensus
  FASTA, snippy-core. bcftools rejected; GATK deferred as
  [#12](https://github.com/jonjoet/schav/issues/12). Snippy and FreeBayes still
  need pinning and their flags checking before implementation.
- **Q2, Clair3 version:** v2.0.3 (`81b680f`), the newest release.
- **Q2, basecaller of current data (fact, not a choice):** R10.4.1 E8.2, Dorado
  SUP v4.3.0, from a FASTQ header the user supplied.

**Leaning, awaiting the user** (Q2 details; see the record for reasons)

- Model: one run-wide setting defaulting to the bundled
  `r1041_e82_400bps_sup_v430_bacteria_finetuned`, plus a model-path override and
  a basecaller-mismatch warning. The research note leans toward the general v4.3
  model for yeast, which a run-wide setting cannot express.
- Haploid mode: diploid output plus SCHAV's "not clonal" label, matching the
  Illumina caller.
- RefCall omitted, LowQual kept with its label.
- Head/tail calling enabled.
- Q1 leftover: `0/0` records labeled or dropped, no lean recorded.

**Not started: Q3–Q6.** None has been discussed with the user. The opening
message of Session 1 (2026-10-28) offered these starting points only:

- **Q3, FreeBayes pooled-continuous:** pin a version (PR17 used 1.3.10);
  candidate thresholds (native `-F 0.05 -C 2` or other); ONT runtime at ~100×
  genome depth (`--use-best-n-alleles`, `--haplotype-length`, region chunking
  without duplicating events at chunk boundaries); whether to port PR17's
  per-ALT AO/DP derived products or ship only VCF plus track.
- **Q4, Sniffles2:** pin a version; default mode, `--mosaic`, or both; minimum
  SV length and support; `--reference` for sequence-resolved REF/ALT; translate
  END, SVLEN and BND mate coordinates, not just POS. The substantive issue: on
  5–10 kb plasmids an SV longer than about L/4 may be callable only in the frame
  where it does not wrap while its POS lies in the other frame's owned region,
  so POS ownership would lose it. Keep the POS rule and document the limit, or
  adopt an SV-specific rule.
- **Q5, normalization/translation:** opening lean was to keep native
  representations (no `bcftools norm`, no decomposition) and require each
  translated REF to match the original FASTA exactly; handle equivalent events
  represented differently across frames with fixtures plus a flag, without
  rewriting.
- **Q6, origin-crossing output:** the full design stays parked, but interim
  behavior is needed. Opening lean: exclude such records from the main VCF,
  write them to a sidecar in native rotated coordinates, and report them in
  warnings and the skip-reason TSV. The user must also say when to open the
  full design; the opening suggestion was after core M3 implementation and
  before real-data runs, which the new real-data timing below changes.

## Pending questions for the user

Copied verbatim from the decision record (2026-12-09):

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

## How the user has liked to work (observed)

- **Short options with a recommendation.** Lay out the real choices briefly, say
  which you'd pick and why, then ask one focused question. The user answers
  several items at once, tersely ("all sounds good, i think").
- **Record decisions with provenance.** The user accepts changing their mind
  later as long as decisions are durably recorded and traceable ("if the
  decisions are recorded, i can figure out where they came from"). Label leans
  as leans; don't promote them.
- **Side chats for deep dives.** The user forks Paseo side chats for detailed
  topics (Illumina caller, Clair3 model research) and brings back decisions or
  notes. Fold them into the record and check them against your own reading.
- **Evidence over plausible reasoning.** The user asks whether claims are backed
  (e.g. yeast use of the bacterial model). Separate upstream's claims from your
  own reasoning; the methylation correction in the research note is the example.
- **Newest versions** unless there's a reason otherwise (Clair3: "newest
  version"). Pin exact commits.
- **The user supplies data facts on request** (the FASTQ header). Ask for a
  small concrete check rather than guessing.
- **Session 1 is discussion only.** No experiments, implementation or task plan
  without explicit go-ahead; read-only upstream source/doc reads were fine.
- **Explicit git scope.** Commit exactly the named files, model name in the
  message body, push only when told, no PR or merge.
- For Session 2, the preferred Paseo workflow (Astra plans, Opus reviews, user
  approves, Sol implements, light testing) is in the October 28 handoff.

## Order of work (agreed 2026-12-12)

The user agreed this order on 2026-12-12. Session 1 pauses until steps 1–3 are
done.

0. **Real-data run.** It comes before M3 (below). Issues #17 and #20 refer to a
   LEXseq444 run and its `-resume`; whether that run covers the representative
   scope, or another run is still due, is for the user to say.
1. **[#20](https://github.com/jonjoet/schav/issues/20)**, `SELECT_READ_FRAMES`
   resume-cache misses from provenance arrival order. Separate session. Small;
   filed 2026-12-10 by this agent with the cause, a sort key, a regression test
   and an audit list.
2. **[#17](https://github.com/jonjoet/schav/issues/17)**, publish through
   Nextflow's `output {}` block. Separate session. It decides how M3 caller VCFs
   and tracks are published. If its Batch-like test (cost and user approval
   needed) stalls, the recommendation was to adopt without it rather than hold
   up M3.
3. **[#18](https://github.com/jonjoet/schav/issues/18)**, `bin/` scripts to
   module templates. Separate session, after #17. It decides how M3's new
   scripts are written.
4. **Resume M3 Session 1 here.** Merge `main`; review what #17, #18 and #20
   changed and record anything that affects M3 in the decision record; settle
   the six pending questions, then questions 3–6.
5. **M3 Session 2 in a new session** (plan, review, approve, implement), with
   M3's modules written in the new publishing, template and sorted-input style.

**Why this order:** the three issues are independent of the caller decisions,
but M3 implementation touches what they change (new processes and scripts,
packaging of caller products, `conf/modules.config`, `main.nf`). Run them one
after another, each merged to `main` before the next starts: #17 and #18 both
edit `conf/modules.config` and `main.nf`, and #20 and #17 may both touch
`subworkflows/local/read_evidence.nf`. #18 and #20 each change task cache keys
once, so neither should land in the middle of a production resume.

## Real-data timing

**The representative real-data run now happens after M2 and before M3**
(user, 2026-12-09). This overrides the October 28 handoff's "after M3". The run
comes next. The user runs or directs it; agents do not launch it unless asked.
Its scope is the overview's eight-sample representative set, including
*S. cerevisiae* (with mitochondria, linear mode) at about 100× ONT and Illumina,
which may bear on pending question 2. Whether Session 1 resumes before or after
the run is the user's call.

## Conversation record

| Conversation | Identifiers | What it holds |
| --- | --- | --- |
| Main M3 Session 1 thread (this agent) | Paseo agent `85fc996`; Claude session `5b04c95f-0812-461d-b219-1427a3f7b7df` | Orientation, Q1 recording, Clair3 version/models/haploid/RefCall findings, leans, this handoff |
| Clair3 model side chat | Paseo `df07fb4`; Claude session `b1b9da4c-59d0-4478-b0c8-c2cd76c19c2a` | Bacteria-finetuned model evidence and yeast question; findings in the [research note](../discussions/2026-10-29-m3-clair3-model-research.md) |
| Illumina caller side chat | Paseo `6aef3af`; Claude session `86a49b11-a1f9-433f-8f35-b7233a05cd37` (restored from backup) | Q1 decisions (in the decision record); GATK reasoning (in [#12](https://github.com/jonjoet/schav/issues/12)) |
| `2e8e1b7` | — | Trivial; transcript not kept |
| Resumed Session 1 (2026-12-10 to 2026-12-12) | Paseo agent `da2ad1f` | Merged `main` twice, read PRs #15, #16 and #19 for M3 effects, offered recommendations on the six pending questions (not answered), filed #20, agreed the order of work |

## Authorization boundaries

Session 1 is **discussion and documentation only**: no implementation,
experiments (including the yeast model comparison until authorized), real-data
runs launched by an agent, or M3 task plan. The commit and push of this handoff
was authorized for that action only; it is not blanket push authorization. No PR,
merge, branch deletion, force push or history rewriting. Keep SCHAV private.
Session 2 (plan, review, approve, implement) starts only after the decision
record is complete and the user authorizes it.

## Launch prompt

> Work in /home/qbk/.paseo/worktrees/3fz6p72h/m3-callers on branch m3-callers, using git -C (the main checkout ~/qbk-code/schav is on main). Read docs/handoffs/2026-12-09-m3-session1-handoff.md first, then the decision record docs/discussions/2026-10-29-m3-caller-decisions.md and the research note it links. Verify the branch, sync with origin/m3-callers, status, and Paseo writer ownership. Merge origin/main into m3-callers with a normal merge commit and push (I authorize that merge and push), then review what issues #17, #18 and #20 changed and record any M3 effects. Continue M3 Session 1: help me answer the six pending questions, then work through questions 3–6 with me, recording decisions, leans and rationale durably in the decision record. Discussion and documentation only: no implementation, experiments, agent-launched real-data runs or task plan. The real-data run comes before M3. Keep SCHAV private; no push, PR, merge or branch deletion without my authorization.
