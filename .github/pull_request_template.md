## Summary
- <!-- What changed and why -->

## Verification
### Ran here
- [ ] `python3 make.py` (from `tools/`)
- [ ] `python3 -m pytest ./tests -v` (from `tools/`)
- [ ] Fresh-context verifier review (`.agents/skills/pr-reviewer/SKILL.md`)

### Not verified here (user device checks)
- Desktop Anki / Kioku / AnkiMobile / AnkiDroid rendering and playback

## Invariants & Hygiene Checklist
- [ ] No accidental release snapshot edits under `jp-mining-note/` (`--to-release` not committed)
- [ ] Any new file under `overrides/` was force-added (`git add -f`)
- [ ] Any new icon/media exists in `media/` and `tools/note_files.py`
- [ ] If `addons/jpmn_audio_restart/` changed, `addons/jpmn_audio_restart.ankiaddon` was rebuilt as a flat zip
- [ ] Durable lessons/invariants captured via `never-forget` / `memory-capture` (`AGENTS.md` <= 150 lines)
