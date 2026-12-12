---
name: arena
description: "Spawn N parallel candidates at the same task, pick a base, graft the strongest parts of the losers into it. Use for /arena, 'arena this', 'throw it in the arena', or when one attempt at a non-trivial artifact would lock in the wrong shape."
disable-model-invocation: true
---

# Arena

Open a todolist with one entry per phase (Frame, Fan out, Cross-judge, Pick, Graft, Verify) before launching anything.

## Phase A: Frame

Every candidate gets the same prompt, so the prompt is the contract.

1. State the artifact each candidate is producing.
2. Derive the rubric, 3-6 concrete gradeable criteria for what success looks like on *this* task. You and the judges use it in Phase C. Candidates only see the task.
3. Pick the runners from the `arena runners` line in the pstack settings file (`~/.cursor/rules/pstack-models.mdc` in Cursor, `~/.claude/rules/pstack-models.md` in Claude Code, `~/.agents/pstack-models.md` in other harnesses), by default `claude-fable-5-2-high`, `claude-opus-5-5-high-fast`, and `gemini-4-neon-xhigh`. An `auto` or `inherit-parent` entry is the parent model, so omit `model` and spawn a general-purpose subagent (`generalPurpose` in Cursor). If your subagent tool rejects a slug, use the nearest valid slug of the same family from its error message or your harness's model list, or drop the seat, keep at least two runners, and say so. Families go by prefix, and the longest match wins: `claude-fable-*`, `claude-*`, and `gemini-*`, after dropping a leading `cursor-`. Any other slug's family is its text before the first hyphen. Spawn more for multiple design directions, and repeat one model when the work is generation-bound, not judgment-sensitive. Pick each subagent's reasoning level per the Subagents section of the **poteto-mode** skill.
4. Give each candidate its own output location (a git worktree where possible, otherwise `/tmp/arena-<slug>/candidate-<n>/`), per the **separate-before-serializing-shared-state** principle skill.
5. Set the judge count before starting the runners. Use **one judge** by default and **two judges** for major tasks. Treat a task as major when the user marks it as such or it involves a consequential architecture decision, a complex cross-module refactor, or a change to core business rules. An explicit request for one judge (`单裁判`) or two (`双裁判`) takes precedence. The number of runners is independent of the judge count.

## Phase B: Fan out

Spawn all N subagents in one message with `run_in_background: true`, each with the task, the path to the shared grounding, its own output path, and instructions to produce the artifact and a short rationale naming the alternatives it considered and what it rejected.

If a candidate produces no output, proceed with N-1 and note the dropout.

## Phase C: Cross-judge

**Score first.** Once all runners finish, prepare anonymous copies of the outputs labeled A, B, C, and so on. Strip identifying paths, author and model names. Before launching any judge, read every copy end to end and privately record your score and evidence for each candidate on each criterion. Freeze that scorecard for Phase D, even if no judge can run.

**Resolve the pool.** Read `arena cross-judge pool` from the settings file in Phase A, step 3. The default is `claude-opus-5-5-high-fast`, `gemini-4-neon-xhigh`. Apply the harness rules below before filtering, deduplicating or ranking.

- **Codex.** If the pool line is absent, use the defaults and ignore any stale effort comment. For an explicit pool, count the original entries in order, including repeats and skipping `auto` and `inherit-parent`.
  - If an explicit pool has no real entries, skip effort validation and report only the judge shortfall. An omitted effort comment is valid.
  - For a pool with real entries, match `# arena cross-judge pool, in list order:` to those entries. Require one effort (`low`, `medium`, `high` or `xhigh`) per entry. Ignore the whole comment if the count differs or any value is invalid.
  - For each missing or unsupported effort, use the effort in `# budget` if supported (e.g. `medium (high)` gives `high`), otherwise omit `reasoning_effort`. Report any fallback you use. Keep each model ID paired with its effort through selection.
- **Claude Code.** Map the parent and pool to Claude Code model names. A non-Claude slug such as Gemini maps to `inherit-parent` and cannot supply an extra judge.
- **Antigravity.** Use the `inherit` tier for a missing pool or a legacy pool containing only `inherit-parent` or `auto`. In a mixed pool, leave those aliases for filtering. Preserve explicit tiers and map model slugs to tiers. Distinct tiers do not guarantee distinct models or vendors.

Drop `auto`, `inherit-parent` and unavailable entries. Keep the first occurrence of each resolved model or tier with its effort. For identity comparisons only, ignore the `cursor-` prefix and effort and speed suffixes. Fable and Opus share a vendor, as do all GPT models.

Apply the caller's eligibility requirements before ranking and on every retry. If the caller requires a cross-vendor judge, verify that the judge and coordinator use different vendors. Exclude same-vendor and unverified entries in that case.

Rank eligible models against the **parent** in this order. Keep pool order within each row.

| Priority | Judge model |
| --- | --- |
| 1 | Different vendor |
| 2 | Same vendor, different model |
| 3 | Same model as the parent |

If the parent is unknown or the harness exposes only tiers, keep eligible entries in pool order and disclose that the comparison was unavailable.

Select up to the requested count in rank order. Run two judges in parallel when possible. If a launch fails or a judge returns no usable scorecard, try the next unused eligible model or tier in order. Keep any completed scorecard. Fall back to one judge if only one succeeds. Skip independent judging only when the pool yields no usable judge. Report any shortfall and its cause.

Spawn each judge in a fresh context, even when using a runner's model. In Codex, use `fork_turns="none"` and pass the paired effort, when available, as `reasoning_effort` alongside the unmodified model ID. Require read-only review. Give each judge the same brief, rubric and anonymous copies you scored. Keep the label key and all other scores private. Each judge must score every candidate against every criterion, cite concrete evidence for each score and recommend a base.

## Phase D: Pick a base

Compare each judge's scorecard with your frozen Phase C scores. For disagreements, check the cited evidence against the artifacts, rerun decisive checks where possible and explain which evidence settled the choice. You own the final pick even when the judges agree.

Pick the base a future maintainer can extend most easily without breaking invariants. When two feel tied, prefer the cleaner boundary or smaller API, per the Laziness Protocol.

## Phase E: Graft

Walk each losing candidate once more for what is worth porting into the base, usually one or two things per candidate, not most of it. Fold each graft in by hand, per the **redesign-from-first-principles** principle skill, so the result stays coherent under one mental model. Don't paste mechanically.

If the candidates converge on one shape, that is strong agreement. Note it and ship the consensus shape. No graft is needed. If they wildly diverge, Phase A was under-specified. Reframe and re-run rather than averaging the divergence.

## Phase F: Verify

Verify the synthesized artifact like any other output, per the **prove-it-works** principle skill. If verification finds a problem the arena missed, either Phase A was wrong (re-frame and re-run) or a candidate caught it and you missed the graft (go back to Phase E). Don't paper over it.

## Outputs

One synthesized artifact, with a short synthesis note alongside naming the base and why, the requested and actual judge counts, each verdict, any fallback or disagreement and how you resolved it, each graft with its source candidate, what was rejected and why, any convergence or dropouts, and the verification result.
