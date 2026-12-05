---
updated: "2026-12-05"
branch: "master"
head: "fe0abee"
pending_questions: false
---

# Session Handoff

## Do-Not-Compact Anchors
- **Cloud startup network**: Keep Turbo mode enabled (or allowlist `pypi.org`, `files.pythonhosted.org`, `registry.npmjs.org`) so `.agents/environment.json` succeeds in fresh cloud VMs.
- **Plain-text planning & wrap-up prompts**: Never rely on interactive `ask_question` modals during planning, wrap-up, or resume; present numbered options directly in chat text (`AGENTS.md` rule locked via `never-forget`).
- **Completed external actions (do not repeat)**: `PR #20` (`.agents/environment.json`), `PR #21` (`AGENTS.md`, skills, multi-agent roles, CI), and `PR #22` (crash-safe `session-handoff` + `.agents/HANDOFF.md`) are already merged on `master` (`fe0abee`).
- **Rejected naming (`STATE.md`)**: Do not rename `.agents/HANDOFF.md` to `STATE.md` (`ADR-011`).

## Pending Questions (Re-prompt on Next Turn)
- None.

## Immediate Next-Session To-Do
- [ ] On Windows, pull `master` and verify local pytest passes: `git pull origin master; Push-Location tools; ..\.venv\Scripts\python.exe -m pytest .\tests; Pop-Location`
- [ ] Enable a GitHub Ruleset / branch protection on `master` requiring the `build-and-test` check and keeping merge commits (optionally disabling squash merges).
- [ ] Smoke-test cold-start in a fresh conversation (confirm `.agents/environment.json` runs, `AGENTS.md` triggers `session-resume`, `.agents/HANDOFF.md` loads, and the 3-line Resume Banner prints).
- [ ] Practice the core workflows on a real task: `never-forget` receipt, multi-agent `Researcher -> Implementer -> Verifier -> Memory Steward` loop, `session-handoff` wrap-up, and `session-resume` restore.
- [ ] Reuse the project-agnostic `.agents/` + `AGENTS.md` + `test_repo_invariants.py` core as a starter template when spinning up larger future projects.

## Active Context & Last Verified State
- **Current focus**: Added `session-resume` skill (`.agents/skills/session-resume/SKILL.md`) as the counterpart to `session-handoff` for Turn 1 boot, drift detection, anchor restoration, and queued `[?]` adjustment/`never-forget` execution.
- **Verified here**: `python3 make.py` + `python3 -m pytest ./tests -v` from `tools/` passed on Linux (`Python 3.12.16`, Dart Sass `1.108.2`); GitHub Actions `build-and-test` verified on `master` (`fe0abee`) and `PR #22`.
- **Not verified here**: Desktop Anki, Kioku, AnkiMobile, and AnkiDroid (no card template, SCSS, JS, or add-on files modified).

## Exact Resume Command
```bash
git status -sb && (cd tools && python3 -m pytest ./tests/test_repo_invariants.py -v)
```
