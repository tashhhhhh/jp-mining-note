---
name: session-resume
description: Counterpart to session-handoff that restores saved context from .agents/HANDOFF.md, checks live git drift, re-hydrates Do-Not-Compact anchors, prints a 3-line Resume Banner, and gates new work on resolving queued adjustments and never-forget candidates. Use on Turn 1 of every session, after context compaction or session reopen, or whenever the user runs "/session-resume" or says "resume", "restore session", "pick up", or "where did we leave off".
---

# Session Resume & Context Restoration

Use this skill at the start of every new session (Turn 1), immediately after any context compaction or session reopen, or whenever the user runs `/session-resume` or asks to pick up where the last session left off.

---

## Step 1: Load `.agents/HANDOFF.md` & Verify Live Ground Truth

1. Check whether `.agents/HANDOFF.md` exists:
   - **If absent**: Run `git status -sb && git log -n 5 --oneline`, report a clean cold start (no active handoff), and proceed with the user's request.
   - **If present**: Read `.agents/HANDOFF.md` in full.
2. Run live read-only git checks from the repository root:
   ```bash
   git rev-parse --abbrev-ref HEAD && git rev-parse --short HEAD && git status -sb
   ```
3. **Detect drift**: Compare live `branch` and `HEAD` against `.agents/HANDOFF.md`'s YAML frontmatter (`branch`, `head`). Explicitly flag any mismatch (new commits, merged PRs, switched branch, or uncommitted files) instead of silently trusting stale metadata.
4. **Run `## Exact Resume Command` safely**:
   - If the command under `## Exact Resume Command` is strictly read-only (e.g., `git status`, `git log`, `pytest`, `cctl validate`), run it automatically and capture the result.
   - If it would mutate files, install packages, or push to git, ask the user in plain text before running it.

---

## Step 2: Re-Hydrate Compaction-Sensitive Context

Internalize every item under `## Do-Not-Compact Anchors` as active constraints for this session:
- Exact literals (`branch`, `SHA`, `PR #`, `file:line`, thresholds)
- Completed external mutations (do **not** repeat pushed branches, opened/merged PRs, or already-registered skills)
- Dead ends tried and rejected in recent sessions
- Verbatim user preferences/corrections not yet promoted to `AGENTS.md`

Only load additional `.agents/references/` or `.agents/skills/` files if the user's immediate task requires them (preserve progressive disclosure).

---

## Step 3: Print the 3-Line Resume Banner

Always output a concise 3-line **Resume Banner** before taking action:

```markdown
**Resume Banner**
- **State**: `<live-branch>` @ `<live-sha>` (drift: none | `<short drift note>`) · check: `<pass/fail summary>`
- **Anchors**: <compact summary of active Do-Not-Compact Anchors>
- **Next To-Do**: <top 1–2 unchecked [ ] items from Immediate Next-Session To-Do>
```

---

## Step 4: Resolve Queued Questions (`pending_questions: true` Gate)

Check frontmatter `pending_questions` and `## Pending Questions (Re-prompt on Next Turn)`:

- **If `pending_questions: true` OR any `- [?]` bullet exists**:
  1. **STOP before starting new feature work.**
  2. Present every `[?]` item in a concise reviewable `.md` artifact (`RequestFeedback: true` for the "Implement"/Proceed button and inline comment replies; never use `ask_question` modals; fall back to plain numbered chat text only if artifacts are unavailable), grouped into:
     - **A. Adjustments / Critical Details** to confirm or modify (with options & recommended defaults)
     - **B. `never-forget` Candidates** (showing proposed Tier + Why) to lock permanently or skip
     - **C. Git Persistence** (if queued: keep `.agents/HANDOFF.md` local vs. commit on branch/PR)
  3. Expect the user's selections via inline comments (or chat reply).
  4. **Once the user replies**:
     - Flip `RequestFeedback: false` on the review `.md` artifact so mobile clients do not re-trigger stale widgets.
     - Run `.agents/skills/never-forget/SKILL.md` for every approved permanent rule (emitting Memory Receipts).
     - Apply any approved adjustments to `.agents/HANDOFF.md` (`Do-Not-Compact Anchors`, `Immediate Next-Session To-Do`, etc.).
     - Update `.agents/HANDOFF.md` frontmatter (`updated`, live `branch`, live `head`, `pending_questions: false`) and replace `## Pending Questions (Re-prompt on Next Turn)` body with `- None.`.
     - Verify budgets and queue consistency using the repo's invariant test command documented in `AGENTS.md`.
     - Apply the user's chosen git persistence option (keep local on disk, commit to active feature branch, or open a small handoff PR).

---

## Step 5: Confirm Ready-to-Work Action

Once `pending_questions` is `false` (either immediately or after Step 4 completes):
- Ask in one concise plain-text line whether to start on item 1 of `## Immediate Next-Session To-Do` or pivot to another task.
- If the user already gave a specific task in their Turn 1 message (and `pending_questions` is `false`), proceed directly with that task right after printing the 3-line Resume Banner.
