---
name: pr-reviewer
description: Fresh-context adversarial PR and diff review checklist verifying changes against AGENTS.md invariants, snapshot cleanliness, overrides tracking, test coverage, and git/device-claim rules. Use inside a fresh-context Verifier subagent (or before opening/merging any PR).
---

# PR Reviewer (Fresh-Context Verification Checklist)

Run this checklist in a fresh context (ideally via a read-only `verifier` subagent using `.agents/agents/verifier.md`) before opening or merging a PR.

## Step 1: Inspect Diff & Working Tree

From the repository root:
```bash
git status -sb
git diff --stat master...HEAD
git diff master...HEAD
```

## Step 2: Run Verification Checklist

Check every item explicitly and cite `file:line` for any violation:

1. **Snapshot cleanliness**: No accidental edits under `jp-mining-note/*.html` or `jp-mining-note/style.css` (from `make.py --to-release`).
2. **Gitignored overrides & media**: Any new file under `overrides/` is tracked in git (`git ls-files`), and any new icon/media referenced in templates exists in `media/` and in `tools/note_files.py`.
3. **Load-bearing invariants (`AGENTS.md`)**:
   - `AGENTS.md` stays `<=150` lines with no shadowing `CLAUDE.md`.
   - `@property --sentence-join-size` (`<length>`) preserved in `src/scss/responsive/style.scss`.
   - Legacy + AJT pitch classes preserved in `src/scss/base/common.scss`.
   - No `Content-Type` header on AnkiConnect XHR; probe not added to `customize-open-fields` or `check-duplicate-key`.
   - No KOTU button re-introduced; `#pa-silence-audio` untouched.
4. **Audio add-on sync**: If `addons/jpmn_audio_restart/` changed, `addons/jpmn_audio_restart.ankiaddon` was rebuilt as a flat zip matching source bytes.
5. **Tests & build**: `python3 make.py` and `python3 -m pytest ./tests -v` pass from `tools/`, and new behavior has matching test coverage.
6. **Security & hygiene**: No hardcoded secrets, tokens, or local machine paths baked into committed scripts/config.
7. **Device-claim & merge discipline**: PR description clearly separates what ran here from untested desktop Anki / Kioku / AnkiMobile devices, and does **not** merge to `master` without explicit user approval.

## Step 3: Report Verdict

Return:
- **Verdict**: `APPROVE` or `CHANGES REQUIRED`
- **Blocking Findings**: bullet list (`file:line` + invariant violated + concrete fix)
- **Non-Blocking Suggestions**: optional improvements
- **Verified Checks**: exact commands run and pass counts
