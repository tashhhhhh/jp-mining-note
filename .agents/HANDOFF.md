---
updated: "2026-12-05"
branch: "master"
head: "738f083"
pending_questions: false
---

# Session Handoff

## Do-Not-Compact Anchors
- **Completed external actions (do not repeat)**: `PR #20`–`PR #25` are merged on `master` (`738f083`). `PR #25` shipped the `Sentence` → `Word` fallback for both **JPDB** and **Jiten** buttons in `overrides/jp-mining-note/partials/custom_back_buttons.html` plus Node behavioral tests.
- **Windows toolchain verified by user**: `Python 3.15.2` (`.venv`), Dart Sass `1.108.2`, Node `v26.14.0` (`C:\Program Files\nodejs\node.exe`); `test_jpdb_button.py` passed 5/5 on Windows.
- **Locked permanent rules (this wrap-up)**: (1) `test_ankiaddon_package_is_a_flat_zip_of_the_source` normalizes `\r\n` → `\n` for Windows CRLF checkouts; (2) `AGENTS.md` Toolchain floor now documents `Node.js` (`node --version` on `PATH`).
- **Rejected naming (`STATE.md`) & persistence**: Keep `.agents/HANDOFF.md` (`ADR-011`) and Git/PR persistence while solo across cloud VMs + Windows.

## Pending Questions (Re-prompt on Next Turn)
- None.

## Immediate Next-Session To-Do
- [ ] Merge the `chore/windows-test-and-handoff` PR into `master`, then on Windows run: `git checkout master; git pull origin master; Push-Location tools; ..\.venv\Scripts\python.exe make.py; ..\.venv\Scripts\python.exe -m pytest .\tests; ..\.venv\Scripts\python.exe install.py --from-build --update; Pop-Location` (expect **89/89** passed on Windows).
- [ ] Verify JPDB & Jiten buttons on real cards in desktop Anki / Kioku (empty `Sentence` → falls back to `Word`; non-empty `Sentence` → unchanged; both empty → hidden).
- [ ] Enable a GitHub Ruleset / branch protection on `master` requiring `build-and-test` and merge commits.

## Active Context & Last Verified State
- **Current focus**: Merged `PR #25` (JPDB & Jiten `Sentence` → `Word` fallback), fixed Windows CRLF/LF comparison in `test_audio_restart.py`, added `Node.js` to `AGENTS.md` Toolchain floor, and finalized session handoff.
- **Verified here**: `python3 -m pytest ./tests -v` (**89 passed**) on Linux (`Python 3.12.16`, Dart Sass `1.108.2`); GitHub Actions `build-and-test` passed on `PR #25`; user verified `test_jpdb_button.py` (5/5 passed) on Windows.
- **Not verified here**: Desktop Anki, Kioku, AnkiMobile, and AnkiDroid rendering/clicks of the updated JPDB & Jiten buttons; 89/89 full Windows `pytest` after merging the CRLF fix.

## Exact Resume Command
```bash
git status -sb && (cd tools && python3 -m pytest ./tests/test_repo_invariants.py -v)
```
