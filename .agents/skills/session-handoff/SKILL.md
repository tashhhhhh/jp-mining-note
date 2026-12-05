---
name: session-handoff
description: Proactively externalizes working memory before context compaction, when switching tools/machines, or when pausing a multi-session task. Use when a session grows long, before switching conversations, or when asked to checkpoint progress.
---

# Session Handoff (Compaction-Proof Checkpointing)

Use this skill to move volatile in-flight state out of conversation history and onto disk before context compaction or a session break.

## When to Run

- A conversation is getting long and you are about to switch phases (e.g., research -> implementation, or implementation -> review).
- You are pausing mid-branch so a fresh conversation or another agent/machine can resume cleanly.
- The user asks for a checkpoint or handoff.

## Step 1: Capture Durable Rules First

Before writing a temporary checkpoint, run `.agents/skills/memory-capture/SKILL.md` for any permanent invariant or rejected approach discovered so far. Do **not** bury permanent rules inside a temporary handoff.

## Step 2: Gather Verified State

Run quick read-only checks from the repository root:
```bash
git status -sb
git log -n 5 --oneline
```

## Step 3: Write the Checkpoint

Write the checkpoint to the session's artifact directory (or a temporary `HANDOFF.md` only if switching between different machines/tools that need it in git). Include these exact sections:

```markdown
# Session Checkpoint — <YYYY-MM-DD>

- **Branch / HEAD**: `<branch>` at `<short-sha>`
- **Goal**: <1–2 sentence objective>

## Completed & Verified (Command-Confirmed Only)
- [x] <item> — verified by `<exact command>` (`<result>`)

## Remaining Work (Ordered)
- [ ] <next step with exact file paths>

## Active Decisions & Open Questions
- <decision already made + why, or question awaiting user>

## Exact Resume Command
```bash
<first command the next session should run>
```
```

## Step 4: Enforce Ground Truth

- **Never** mark an item `[x]` unless its build/test verification actually ran and passed.
- **Clean up on merge**: If a temporary `HANDOFF.md` was committed on a feature branch, remove it once the task is complete and merged so stale status never lingers on `master`.
