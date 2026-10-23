# Coordinator handoff: milestone 2 and later

Written 2026-10-23 by the outgoing coordinator, Claude Opus 5.5 (`claude-opus-5-5`),
at the user's request. The user wants entirely fresh agents for milestone 2,
including a fresh coordinator. Read this file first, then the
[design handoff's latest checkpoint](2026-10-12-design-continuation.md#latest-checkpoint-2026-10-22--milestone-1-implemented-and-accepted).

## State at handoff

- **Milestone 1** (assembly and donor evidence) is implemented and accepted.
  - Branch `m1-assembly-donor` @ `b43ba86`: accepted code is `f2f9c5c`, plus a docs checkpoint.
  - It is pushed, and private [PR #10](https://github.com/jonjoet/schav/pull/10) targets `main`. The PR also carries all the design/planning docs. **The user merges it, not you.**
- **Real-data run:** the user will do a representative real-data run from that branch.
  - Fixes it prompts go on `m1-assembly-donor`, which updates PR #10.
  - Then merge `m1-assembly-donor` into `m2-read-evidence`.
- **Milestone 2 branch:** `m2-read-evidence`, branched from `b43ba86`, worktree
  `/home/qbk/.paseo/worktrees/3fz6p72h/m2-read-evidence`.
  - Its milestone 2 PR targets `m1-assembly-donor` until #10 merges, then `main`. Alternatively, open it after #10 merges.
  - Do not push or merge without user authorization.
- **Other worktrees:**
  - `/home/qbk/.paseo/worktrees/3fz6p72h/m1-assembly-donor`, branch `m1-assembly-donor`.
  - `/home/qbk/.paseo/worktrees/3fz6p72h/m1-donor-evidence`, branch `m1-donor-evidence` (merged; redundant).
  - The main checkout `/home/qbk/qbk-code/schav` stays on `docs/design-handoff-2026-10-12` @ `b543166` (redundant once #10 merges).
  - The user deletes branches, not you.
- **Milestone 1 agents:** these are idle and are not to be reused. The user asked for fresh agents. Use them as read-only background only if needed:
  - Astra planner `1460b9c7-a5a9-46b4-9ace-08cbaaa18dfe`
  - Opus reviewer `0549027f-6254-4094-8013-e9a37e0bfb91`
  - Sol implementer `b8c21b3c-02f0-4b70-b146-7a08654f164f`
- **Next task:** milestone 2 (read coverage and composition) planning.

## The workflow the user wants (per milestone)

Your role is coordinator. Direct the agents through Paseo, keep your own context lean,
and assemble and report reviews. **Prevent endless test loops.**

1. **Plan.** A fresh GPT-6 Astra writes `docs/plans/<date>-milestone-N-plan.md`, uncommitted.
   - Setup: `codex/gpt-6-astra`, thinking `high`, mode `auto`.
   - Astra resolves routine details itself: names, filenames, version pins and fixtures.
   - Questions to the user are only for genuinely new ambiguities.
   - Astra also proposes a parallel split, opt-in and only if it is natural.
2. **Plan review.** A fresh Claude Opus 5.5 reviews the plan read-only.
   - Setup: `claude/claude-opus-5-5`, thinking `high`, mode `auto`.
   - Findings are labelled BLOCKING or NON-BLOCKING.
   - Opus uses `ponytail:ponytail-review` for leanness, but agreed requirements are never cut.
   - Bring the findings to the user. The user rules on them; Astra revises; Opus re-checks only the changes.
3. **Pause** for the user's plan approval. Then commit the plan.
4. **Implement.** Fresh GPT-6.1 Sol, in a worktree.
   - Setup: `codex/gpt-6.1-sol`, thinking `xhigh`, mode `auto-review` (the user calls this "auto approve"), `features: {service_tier: "priority"}` (= Fast).
   - Sol invokes `ponytail:ponytail` and marks deliberate shortcuts with `shortcut:` comments.
   - Sol must alert the coordinator if docker fails twice.
   - If the user opts into a split: the primary freezes the interfaces first, then a second Sol works in its own worktree and branch, owning named files only. The primary merges it.
   - Make the implementer stop at phase checkpoints by ending its turn.
5. **Code review.** The **same** Opus reviews the code for correctness and leanness, and the **original Astra** reviews it for fidelity to the plan. Both are read-only.
   - Combine the findings into one list, remove duplicates, and give the user a proposed fix scope.
   - After fixes, only Opus re-reviews the fix diff.

No model named "GPT 6.2 Sol" exists. Check `list_models` if the user names one.

## Testing guardrails (user priority)

- Only the milestone's mandatory checks. Fast unit checks run in containers; rerun only what a change affects.
- **One** small-fixture capstone (a full end-to-end pipeline run) per round, and **one** Playwright browser pass. If the capstone fails, allow one fix and rerun at most, then stop and report. The user may reset the counter for the fix round.
- **Stop rules:** the same failure three times, or docker failing twice, means stop and report.
- No real-data or full-size runs by agents. At milestone end, ask the user; they decide and usually run it themselves.
- **Resources:** the host has 20 CPUs but only about 14 GiB RAM, and swap is already used.
  - Pipeline runs: `--max_cpus 4 --max_memory '4 GB'` plus a run-local `executor { cpus = 4; memory = '4 GB' }`.
  - Unit containers: `docker run --cpus 2 --memory 2g`. A second worker gets 2 CPUs / 2 GB.
  - Build images one at a time, and leave nothing running.
- **Evidence:** `~/qbk-code/tmp/<run>/`, with `RUN.txt` written first. Verify that RUN.txt matches the SHA before accepting anything, and do this yourself, read-only.
- Do the docs before the final capstone, so the evidence matches the reviewed SHA.

## Milestone 2 specifics

- **Requirements:** the overview's Milestone 2 section and Accepted circular arithmetic in `docs/plans/2026-10-17-milestone-overview.md`, plus the handback `docs/discussions/2026-10-21-requirements-handback.md`. These are settled; do not reopen them.
- **User direction:** keep heavy read-file handling limited in milestone 2 too. Small read fixtures, and "perhaps changing the fixture". Milestone 1's read check is first-record only.
- **Reuse:**
  - quickalign `7e66592` (mosdepth/coverage, minimap2 `map-ont` and `-x sr -B4`).
  - PR17 `426a4fd` (composition; inspect it with `git show`).
  - The milestone 1 code on this branch.
  - The infrastructure baseline is gcev PR #1 `ff07be6` (parser v2, `cc-resource-v1`), not gcev main.
- **Still parked or deferred:** the VCF circular-adjacency design (do not investigate it), #7, #8, #9, and the Illumina caller selection, which happens after milestone 2 and before milestone 3.

## Practical lessons from milestone 1

- **Approvals:** Codex agents in `auto` mode request approval for Paseo `list_agents`, a read-only writer check. Approve it.
- **Agents messaging agents:** deny an agent's attempt to message other agents unless it is a report to you.
- **Ponytail** is enabled for Codex too, via `~/.codex/config.toml`. `~/.agents/skills` is not the place to check.
- **Truncated reports:** long agent reports arrive truncated in notifications. Fetch the rest with `get_agent_activity` (limit 1).
- **Reviewer writes:** a read-only reviewer once wrote a scratch file to tmp. Tell reviewers to use stdout only.
- **Context checks:** to check an implementer's context without disturbing it, read its Codex session log `~/.codex/sessions/<date>/rollout-*.jsonl`. Look for `"type":"compacted"` and the `last_token_usage.input_tokens` against `model_context_window`.
- **User intervention:** the user steps in on scope and on rationale ("why did it think that exception was OK?"). Report findings in plain terms, with your recommendation, and ask before anything outward-facing.
- **Commits:** the message body names the authoring model as `Model: <id>`.
