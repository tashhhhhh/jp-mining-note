---
updated: "2026-12-05"
branch: "master"
head: "d98a7e2"
pending_questions: false
---

# Session Handoff

## Do-Not-Compact Anchors
- **Completed external actions (do not repeat)**: `PR #20` (`.agents/environment.json`), `PR #21` (`AGENTS.md`, skills, multi-agent roles, CI), `PR #22` (crash-safe `session-handoff` + `.agents/HANDOFF.md`), and `PR #23` (`session-resume` skill) are all merged on `master` (`d98a7e2`). All 7 project skills are registered in Antigravity.
- **Rejected naming (`STATE.md`)**: Do not rename `.agents/HANDOFF.md` to `STATE.md` (`ADR-011`).
- **Git persistence standard**: Keep `.agents/HANDOFF.md` committed via Git/PR while solo across cloud VMs + Windows; `OPTIONAL_AGENT_REFS` in `tools/tests/test_repo_invariants.py` keeps CI safe if switched to local/MCP later.

## Pending Questions (Re-prompt on Next Turn)
- None.

## Immediate Next-Session To-Do
- [ ] On Windows, pull `master` and verify local pytest passes: `git pull origin master; Push-Location tools; ..\.venv\Scripts\python.exe -m pytest .\tests; Pop-Location`
- [ ] Enable a GitHub Ruleset / branch protection on `master` requiring the `build-and-test` check and keeping merge commits (optionally disabling squash merges).
- [ ] Smoke-test cold-start in a fresh conversation (confirm `.agents/environment.json` runs, `AGENTS.md` triggers `session-resume`, `.agents/HANDOFF.md` loads, and the 3-line Resume Banner prints).
- [ ] Practice the core workflows on a real task: `never-forget` receipt, multi-agent `Researcher -> Implementer -> Verifier -> Memory Steward` loop, `session-handoff` wrap-up, and `session-resume` restore.
- [ ] Reuse the project-agnostic `.agents/` + `AGENTS.md` + `test_repo_invariants.py` core as a starter template when spinning up larger future projects.

## Active Context & Last Verified State
- **Current focus**: Completed live `session-handoff` wrap-up test, locked 2 permanent rules into `AGENTS.md` (cloud startup allowlist + `requestFeedback: false` on completed plans), and cleared `Pending Questions`.
- **Verified here**: `python3 -m pytest ./tests -v` (**80 passed**) on Linux (`Python 3.12.16`, Dart Sass `1.108.2`); GitHub Actions `build-and-test` passed on `PR #20`–`PR #23`.
- **Not verified here**: Desktop Anki, Kioku, AnkiMobile, and AnkiDroid (no card template, SCSS, JS, or add-on files modified).

## Exact Resume Command
```bash
git status -sb && (cd tools && python3 -m pytest ./tests/test_repo_invariants.py -v)
```
