# Multi-Agent Orchestration & Scaling Architecture

Playbook for running coordinated subagents in this repository today and scaling the exact same layout to larger future projects.

## 1. Core Topology: Orchestrator-Worker + Independent Verifier

Use four specialized roles (defined in `.agents/agents/`), orchestrated by the main agent (**Coordinator**):

1. **Coordinator (Main Agent)**
   - Owns user communication, task decomposition, plan approval, final synthesis, and git/PR actions.
   - Protects its own context window: delegates noisy exploration and adversarial review to subagents so compaction happens later and loses less.
2. **Researcher (`.agents/agents/researcher.md`) — Context Firewall**
   - Read-only exploration across many files, git history, or web docs.
   - Absorbs 10k–30k tokens of raw grep/logs in a throwaway context and returns a **<=400-token structured brief** with exact `file:line` pointers.
   - *Do not spawn* for simple 1–2 file lookups; run those directly.
3. **Implementer (`.agents/agents/implementer.md`) — Scoped Worker**
   - Executes a single well-bounded change slice with explicit **file ownership** and an explicit **verification command**.
   - Parallel implementers must have **disjoint file sets** (never two workers editing the same file).
4. **Verifier (`.agents/agents/verifier.md`) — Adversarial Fresh-Context Reviewer**
   - Invoked after implementation, before opening a PR (pairs with `.agents/skills/pr-reviewer/SKILL.md`).
   - Runs in a fresh context without the implementer's reasoning chain so it catches missed invariants, unforced `overrides/` files, stale `.ankiaddon` zips, or overstated device claims.
5. **Memory Steward (`.agents/agents/memory-steward.md`) — Compaction & Knowledge Curator**
   - Invoked at milestone boundaries, after tricky bug fixes, or before context gets heavy.
   - Runs `.agents/skills/never-forget/SKILL.md`, `.agents/skills/memory-capture/SKILL.md`, and `.agents/skills/session-handoff/SKILL.md` so critical facts move to disk (Tier 1/2/3/4) before compaction.

## 2. Context-Window & Compaction Discipline

- **One task = one branch = one fresh conversation** whenever possible.
- **Structured handoff payloads**: Subagent prompts must specify:
  1. Exact scope & owned files (or read-only boundary)
  2. Relevant Tier-2 skills/references to read
  3. Exact output format and token budget (e.g., `<=400 tokens`)
  4. Exact verification command to run before reporting done
- **Never trust unverified status**: Only mark checklist items complete in progress logs or PR descriptions after observing exit code `0` from the real verification command.
- **Proactive checkpointing**: Before switching sessions or letting a long thread compact, run `.agents/skills/session-handoff/SKILL.md`.

## 3. Tooling Policy: Lean CLIs First, Selective MCP Later

- Tool schemas consume context on **every turn** (~200 tokens per tool; 100 MCP tools ≈ 20,000 tokens of baseline overhead).
- **Prefer CLIs + Skills** whenever a CLI exists (`gh`, `git`, `python3`, `pytest`, `sass`, `node`, `jq`).
- **Keep plugins minimal**: GitHub plugin for authenticated `git` + `gh`.
- **Add MCP servers only when a live external system has no lean CLI**, e.g.:
  - *Context7* for live framework documentation on rapidly changing libraries.
  - *Playwright* for visual browser testing on web applications (never as a stand-in for Anki/Kioku/AnkiMobile acceptance).
  - *Read-only DB / API MCPs* on larger backend projects.

## 4. Scaling Roadmap (Reusable Across Future Projects)

| Stage | Scope | What Runs |
|---|---|---|
| **Stage 1 (Active now)** | Single-repo foundation | Root `AGENTS.md` (`<=150` lines), `.agents/environment.json`, `.agents/references/`, `.agents/skills/` (including `never-forget`), `.agents/agents/`, `test_repo_invariants.py`, `.github/workflows/ci.yml`, PR template |
| **Stage 2 (Practice & polish)** | Supervised multi-agent workflows | Practice Researcher → Implementer → Verifier → Memory Steward loops on real features using `invoke_subagent` / `define_subagent`; optionally add `black --check` and scheduled CI invariant checks |
| **Stage 3 (Template reuse)** | New personal software repos | Copy the project-agnostic core (`AGENTS.md` skeleton, `never-forget`, `memory-capture`, `session-handoff`, `pr-reviewer`, `.agents/agents/`, `decisions.md`, budget/spec invariant tests) into new repos on day 1 |
| **Stage 4 (Larger apps / monorepos)** | High-autonomy multi-agent automation | Nested subdirectory `AGENTS.md` files per package, selective MCP servers, `/teamwork` / `/goal` for multi-PR epics, and automated issue-to-PR + nightly audit pipelines |
