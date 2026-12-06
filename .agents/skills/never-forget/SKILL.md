---
name: never-forget
description: Deterministically locks a critical fact, rule, invariant, or preference into the highest enforceable memory tier (pytest/CI guardrail, AGENTS.md, skill/reference, or ADR) without bloating context. Use whenever the user says "never-forget", "never forget this", "remember this permanently", or gives a standing rule that must survive context compaction and future sessions.
---

# Never Forget (Deterministic Memory Lock)

Use this skill whenever the user gives you information, a constraint, or a preference that **must never be lost to context compaction or future sessions**. Never leave durable rules only in conversation history.

## Step 1: Classify Into the Highest Enforceable Tier

Evaluate top-to-bottom and pick the **first** tier that fits (use two tiers only when a Tier-3 test also needs a 1-line human-readable warning in Tier 1):

1. **Tier 3 — Deterministic Guardrail (Strongest, 0 prompt tokens)**
   - *Use when*: The rule can be checked programmatically (file presence, forbidden strings, schema validity, parity checks, line budgets, security invariants, build outputs).
   - *Target*: Add an assertion to the repository's repo-invariant test suite (check `AGENTS.md` for the exact path, e.g., `tests/test_repo_invariants.py` or `tools/tests/test_repo_invariants.py`).
2. **Tier 1 — Always-On Core (`AGENTS.md`, hard cap `<=150` lines)**
   - *Use when*: The rule applies to **every** task (commands, git/merge policy, verification boundaries) OR is a high-blast-radius footgun that cannot be caught only by tests.
   - *Target*: Add 1–2 concise, imperative lines in `AGENTS.md` with an explicit **why**.
3. **Tier 2a — Repeatable Workflow Skill (`.agents/skills/<name>/SKILL.md`)**
   - *Use when*: The rule is a step-by-step procedure or checklist for a specific task type (release flow, PR review, handoff, sync).
   - *Target*: Update the matching skill (or create a new skill if a brand-new repeatable workflow emerges; in `control-center`, keep `standards/skills/` and `.agents/skills/` in parity).
4. **Tier 2b — On-Demand Reference or ADR (`.agents/references/`)**
   - *Use when*: The rule is deep subsystem context (`architecture-invariants.md`) OR a settled architectural decision / rejected approach (`decisions.md`).
5. **Tier 4 — Temporary Working Memory (`session-handoff`)**
   - *Use when*: The information is only true for an in-flight branch/task. Do **not** put temporary task state into `AGENTS.md`.

## Step 2: Attach a Rationale ("Why")

Every prose rule added to `AGENTS.md`, a skill, or `.agents/references/decisions.md` **must** state *why* it exists in one short clause (preventing "Catastrophic Remembering", where future sessions cannot tell if an old rule is still needed).

## Step 3: Enforce the `AGENTS.md` Budget (`<=150` Lines)

Before saving an edit to `AGENTS.md`, check `wc -l AGENTS.md`:
- If the edit would exceed `150` lines, **first** graduate an enforceable rule into the repo's Tier-3 invariant tests or demote subsystem detail into `.agents/references/architecture-invariants.md`, leaving only a short pointer in `AGENTS.md`.
- Never silently let `AGENTS.md` cross `150` lines.

## Step 4: Verify & Emit a Memory Receipt

1. Run the repository's repo-invariant test command documented in `AGENTS.md` (for example, `pytest tests/test_repo_invariants.py -v` or the repo-specific equivalent).
2. Report a concise **Memory Receipt** back to the user:
   - **Tier**: Tier 3 / Tier 1 / Tier 2a / Tier 2b / Tier 4
   - **File**: exact path updated
   - **Rule + Why**: 1-line summary of what was recorded
   - **Verification**: `AGENTS.md` line count (`N/150`) and test result
   - **Git reminder**: note whether this should be committed on the current branch or a dedicated PR.
