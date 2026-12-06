---
name: memory-capture
description: Proactively distills durable lessons, newly discovered footguns, and rejected approaches after solving a tricky bug or finishing a PR, and prunes stale rules so AGENTS.md stays lean. Use at the end of a feature, bugfix, or PR before closing a session or compacting context.
---

# Memory Capture (Post-Task Distillation & Pruning)

Use this skill proactively after resolving a non-trivial bug, rejecting a tempting approach, or completing a PR so hard-won lessons are preserved across sessions without accumulating context bloat.

## Step 1: Audit What Changed in This Session

Review the session's commits, failed attempts, and user corrections to identify candidates:
- **New footgun or invariant**: Something that broke unexpectedly or required a subtle fix.
- **Rejected approach**: An idea tried or considered and ruled out for a concrete reason.
- **Repeated friction**: A manual step or mistake that happened more than once.
- **Stale or superseded rule**: An existing line in `AGENTS.md` or `.agents/references/` that no longer matches the codebase.

If nothing durable was learned, skip making noisy edits and say so.

## Step 2: Route Each Candidate via `never-forget`

Apply the tier hierarchy from `.agents/skills/never-forget/SKILL.md`:
1. **Can automated tests/CI catch it?** -> Add an assertion to the repository's invariant test suite (see `AGENTS.md` for the exact path) or feature test file.
2. **Is it a rejected approach or architectural choice?** -> Append a dated `ADR-NNN` entry to `.agents/references/decisions.md`.
3. **Is it a subsystem detail or procedure?** -> Update `.agents/references/architecture-invariants.md` or the relevant `.agents/skills/<name>/SKILL.md`.
4. **Is it truly universal across every task?** -> Add 1–2 lines (with *why*) to `AGENTS.md`.

## Step 3: Prune Before Growing

Whenever touching `AGENTS.md`:
- Remove rules that are now 100% enforced by tests/CI unless a 1-line warning prevents wasted agent turns.
- Remove stale point-in-time status notes.
- Confirm `AGENTS.md` stays `<=150` lines.

## Step 4: Verify

Run the repository's invariant test command documented in `AGENTS.md` (for example, `pytest tests/test_repo_invariants.py -v`) and confirm exit code `0`.
Summarize any updates (or confirm no durable memory changes were needed) before finishing the task.
