# Handoff

Date: 2026-12-04 (America/Los_Angeles).
Repo: https://github.com/tashhhhhh/jp-mining-note
Upstream: https://github.com/Aquafina-water-bottle/jp-mining-note
`master` at the time of writing: `a316345` (`merge: add a Jiten button beside JPDB`).

This fork is the user's personal Anki note. They review on desktop Anki and on Kioku (unmodified Anki desktop inside a phone webview). AnkiMobile and AnkiDroid do not load this repo's Python add-on and do not answer AnkiConnect. The user tests those devices. Do not invent a pass from a browser fixture.

A December 1 handover uploaded into the agent workspace (`jp-mining-note-handover_1cca.md`) is obsolete. It says `master` is `ed40cc1` and that PRs #1 and #2 are still draft. Both lines of work are already on `master`. Use this file.

## 1. Load-bearing invariants and footguns

### Source, build, and the files Anki actually reads

`tools/make.py` compiles Jinja under `src/` plus `overrides/` into `build/`. `tools/install.py --from-build` pushes `build/jp-mining-note/` to the open Anki profile through AnkiConnect (`updateModelTemplates`, `storeMediaFile`). The committed `jp-mining-note/*.html` and `jp-mining-note/style.css` are a release snapshot. They are not updated by editing `src/` or `overrides/`.

`install.py` without `--from-build` installs that snapshot. The Jiten button, its CSS, and some personal button CSS exist only in source. A snapshot install will not show them.

`config/config.py` is gitignored. It is copied from `config/example_config.py` once and then left alone. `css_folders_with_personal()` in `tools/make.py` appends `"extra"` when `src/scss/extra/style.scss` exists and the local list omitted it. A stale config still compiles the Nadeshiko, JPDB, and Jiten button CSS. Do not delete that function because `example_config.py` already lists `"extra"`.

`overrides/*` is gitignored except `overrides/.gitkeep`. Files that are already tracked (`overrides/jp-mining-note/partials/custom_back_buttons.html` and the other personal partials) can be edited, but `git add` of a new path under `overrides/` fails unless forced. A new override that is not forced never reaches the next machine.

`make.py --to-release` rewrites the committed snapshot and is noisy: it injects `"extra"` into the compile-options comment, pulls personal CSS into `style.css`, and can create `jp-mining-note/sentence_audio/` and `jp-mining-note/write_the_word/` because those templates are `add-if-missing`. Do not commit that whole diff. Commit the source change, build into `build/`, and install with `--from-build`.

### Sentence joining on a narrow screen

Below 850px, `src/scss/responsive/style.scss` hides `br` inside `.full-sentence`, turns `.center-box-1.full-sentence > .center-box-2` into a centered block, and sets `#full_sentence` / `#full_sentence_front` to `overflow-wrap: anywhere`.

Texthooker sentences are often one `<div>` or `<p>` per line. Making those `display: inline` turns the newline between them into a visible space. The fix sets `font-size: 0` on the box and restores the size on the children with `font-size: var(--sentence-join-size)`.

`--sentence-join-size` is a registered `@property` with `syntax: "<length>"`, declared at the top of that file, and set to `1em` on the box before the box's font size becomes 0. A plain custom property re-resolves `1em` against the zeroed parent, and the sentence disappears. Do not remove the `@property`. Do not set the child font size to an untyped custom property. Wider layouts keep the stored line breaks. `full-sentence` is on the outer `.center-box-1` on the front as well (`src/jp-mining-note/partials/full_sentence_front.html`).

### Related cards are a live lookup

Kanji hover, 同, 漢, and 読 are not stored on the note. They POST to `http://127.0.0.1:8765` with no `Content-Type` header. Setting one makes the request non-simple and Anki's webview can fail the preflight.

`jpmnAnkiConnectReady` in `src/modules/anki-connect-actions/probe.js`: if `enable-ankiconnect-features` is already true, it resolves immediately. If it is false (the `mobile` class, which AnkiDroid and AnkiMobile set), it probes `action: "version"` with an 800ms timeout and caches the promise. Kioku often does not set `mobile`, and it does run AnkiConnect, so the probe is what turns the lists on there. `isMobile()` is `document.documentElement.classList.contains("mobile")`, not the viewport width.

Only kanji hover and word indicators use the probe. `src/modules/customize-open-fields/main.js` and `src/modules/check-duplicate-key/main.js` stay behind the raw option. Turning the probe on for those makes AnkiDroid and AnkiMobile hang on actions they cannot serve.

Match queries are settled. Do not change them.

- Kanji hover searches other Mining cards whose Word contains that character and whose reading differs.
- 同 `same_word_indicator`: same `Word` and same `WordReadingHiragana`.
- 漢 `same_kanji_indicator`: same `Word`, different `WordReadingHiragana`.
- 読 `same_reading_indicator`: different `Word`, same `WordReadingHiragana`.

The card type string in the word-indicator query is hard-coded `'Mining Card'`. Limits stay 2 oldest reviewed, 2 newest reviewed, 2 new. `guiBrowse` on a row is a follow-up; the list must render without it.

`jpmnUseTapTooltips()` is true when `isMobile()`, `(hover: none)`, or `max-width: 850px`. Then kanji hover mode 1 searches immediately instead of waiting for `mouseover`, and pitch inside the list is shown without a second hover. A wide desktop window with a mouse keeps hover.

The tap panel is positioned with `translateX` / `translateY` in `jpmnPlaceTapTooltip`. The wrapper's base rule is a 620px box with `background-color: #FF0000` (a hover-bridge debug color). The `.tap-tooltips` rules must set that wrapper's background to transparent and the inner `.hover-tooltip` to `width: 100%`, and they must live outside the 620px media query so their specificity wins. Click targets that are not `Element` nodes (text nodes) have to be normalized or the document handler throws and the list sticks open.

### Audio restart is an add-on, not a template

`{{WordAudio}}` and `{{SentenceAudio}}` become Anki replay buttons. The filename is stripped before the webview sees the card. `pycmd('play:a:N')` calls `play_clicked_audio`. The card cannot play the file itself.

`addons/jpmn_audio_restart/` patches `AVPlayer._stop_if_playing` and wraps `play_clicked_audio` and `aqt.reviewer.replay_audio`. Reviewer, previewer, and the card layout import `play_clicked_audio` by name at import time. Replacing only `aqt.sound.play_clicked_audio` misses them. `rebind_imported` walks `sys.modules`. The add-on is one `__init__.py` because Anki loads the folder as a top-level module and a relative import can fail.

`interrupt_current_audio` is forced true only for the duration of a manual press or a replay, then restored. Card-flip autoplay still follows Anki's "Interrupt audio when answering" setting.

`stop_current_if_playing`: if mpv is already idle, `command("stop")` does not flip `idle-active`, `_on_play_finished` never runs, and `current_player` stays set forever. The next press only sends more stops. When idle, clear `_on_done` and call it once. Do not also send `stop`, or the later idle event finishes the new clip. `idle-active` may be the string `"no"`. `bool("no")` is true in Python. `idle_value` accepts only real true, `1`, `"yes"`, `"true"`, and `"1"`.

Kioku's Gamepad Controls action `replay` runs the main window's `"r"` `QShortcut` (`run_shortcut(..., press_key=False)` in Kioku's `gamepad.py`). That shortcut calls `Reviewer.replayAudio`, which calls `replay_audio`. F5 is the same function. Wrapping `replay_audio` covers the R key and the gamepad. It does not cover a future Kioku that calls `play_tags` on its own.

`PASilence` / `_silence.wav` is a hidden clip auto-clicked on the front of pitch-accent test cards so Anki autoplay consumes silence. Word and sentence buttons never use it. Leave `src/jp-mining-note/main/front.html` (`#pa-silence-audio`) and `src/jp-mining-note/main/js/front.js` alone when changing playback.

AnkiMobile does not load `addons21` Python. Do not gate card buttons on this add-on. Install the `.ankiaddon` on desktop and Kioku only. Note sync does not sync add-ons. `make.py` does not build the package. The zip is `addons/jpmn_audio_restart.ankiaddon`: `__init__.py` and `manifest.json` at the archive root, no `__pycache__`.

### Pitch

Colors live in `src/scss/base/common.scss` as `--text-heiban`, `--text-atamadaka`, `--text-nakadaka`, `--text-odaka`, `--text-kifuku`. `paintDisplay` in `src/modules/auto-pitch-accent/main.js` adds `pa-word-highlight-*` and `pa-sentence-highlight-*`. The sentence rule colors `b` inside `.highlight-bold`. That is the old yellow target mark. Do not paint the whole sentence.

Current AJT Japanese, with pitch style "none", emits `.high` and `.high_drop` instead of `.pitchoverline` and `.downstep`. Both sets are drawn in `src/scss/base/common.scss`. Deleting the old classes blanks cards that still have them. `.low` and `.low_rise` stay unmarked on purpose.

`jpmnMoraCount` in `src/modules/auto-pitch-accent/kifuku.js` folds small kana into the previous mora. A penultimate accent on a verb is colored 起伏. `jpmnIsVerb` treats any non-empty `isVerb` field as a verb and ignores `PartOfSpeech`. Concatenated labels such as `Ichidan verb` have to match as a whole token, not as a prefix of a longer word.

### Lookup buttons

Nadeshiko, JPDB, and Jiten are in `overrides/jp-mining-note/partials/custom_back_buttons.html`, included from `src/jp-mining-note/base_back.html` after the backside. Every card that extends that base gets them, including Sentence Audio and WriteTheWordYouHear.

Each button reads `{{ T("text:Word") }}` or `{{ T("text:Sentence") }}`, which compiles to Anki's `{{text:...}}` plain-text filter. An empty value hides that button. Jiten is `https://jiten.moe/parse?text=` plus `encodeURIComponent(sentence)`. The icon file on `master` is `media/_jiten.png`. The user once asked for `_jiten.moe.png`; that name was not what they uploaded. The button `src` must stay `_jiten.png`, and that name is in the static list in `tools/note_files.py`.

## 2. Rejected approaches

- Clamping the sentence to 4, 6, or 8 lines. The overflow was the longest stored line, not a line-count cap. `.center-box-2 { display: inline-block }` grew to that line.
- Joining the lines with `font-size: 0` and a child `font-size` of an untyped custom property. The children became 0px. The `@property` length is the fix. A later pass also had to add `text-align: center` on the joined box; wrapping alone left the paragraph on the left.
- Precomputing a related-card index, or changing what counts as a match. The broken part on Kioku was the AnkiConnect gate and hover-only UI.
- Turning `enable-ankiconnect-features` on for every client that has the `mobile` class. AnkiDroid and AnkiMobile would call AnkiConnect and hang. The probe is the narrow exception.
- Forking an existing audio add-on. Replay buttons on card (498789867) is obsolete. Don't Stop Currently Played Audio keeps audio across the answer. No Sound Fix (libmpv or VLC) replaces the player, is Windows-oriented, and is the wrong shape for Kioku. Advanced MPV and Progressive Reveal do not restart a button press. None of them clear a stuck idle `current_player`.
- Playing the file from card JavaScript. The webview never receives the filename.
- Changing card HTML so the note requires the audio add-on. AnkiMobile would lose playback.
- Calling `_on_done` and also sending mpv `stop` when already idle. The second finish clears `current_player` while the new clip is playing.
- A full `--to-release` commit for a small template or CSS change. The diff mixes personal CSS, the compile-options comment, and extra card folders into the snapshot.

## 3. Environment and setup

User's Windows machine, from the December 1 notes. Still the machine they test on:

- Repo: `C:\tash\Programming\jp-mining-note`
- Python that matches the pins: 3.15.2. `py -0p` also showed 3.14 and a uv-managed 3.13.2. `uv` was not on PATH. The venv is `C:\tash\Programming\jp-mining-note\.venv`. Do not recreate it unless install fails.
- Dart Sass 1.108.2, `sass.bat` at `%LOCALAPPDATA%\dart-sass\sass.bat`, on PATH. `sass --version` must work. The Sass implementation has to be Dart Sass. `src/scss/base/common.scss` uses `math.unit` and `@use "sass:math"`.
- Classic PowerShell runs each pasted newline as Enter. Give one-liners separated by `;`.

This cloud checkout, verified 2026-12-04:

- `/usr/bin/python3` and `/workspace/.venv/bin/python` are both 3.11.18. The documented floor is 3.12+. Tests have been run here with the venv anyway. Do not treat a green run on 3.11.18 as the user's Windows result.
- `sass` on PATH is Dart Sass 1.108.2.
- Build and test, from `tools/`:

```bash
/workspace/.venv/bin/python make.py
/workspace/.venv/bin/python -m pytest ./tests
```

On Windows, from the repo root:

```powershell
Push-Location tools; ..\.venv\Scripts\python.exe make.py; ..\.venv\Scripts\python.exe -m pytest .\tests; Pop-Location
```

Install into an already-open Anki, AnkiConnect at `http://127.0.0.1:8765`. Do not pass `--no-backup`. The installer backup under `backup\` is not a collection backup.

```powershell
Push-Location tools; ..\.venv\Scripts\python.exe install.py --from-build --update; Pop-Location
```

Pins are in `tools/requirements.txt`: Jinja2 3.1.6, PyYAML 6.0.4, pytest 9.2.0, black 26.10.1, mkdocs 1.6.1. No Anki or `aqt` package. The audio tests load the add-on with `importlib` and fake the player.

The audio package is a zip of the two add-on files at the archive root. Rebuild it from `addons/jpmn_audio_restart/` after any edit, and keep `tools/tests/test_audio_restart.py` in agreement with the bytes. AnkiWeb and a local "Install from file…" both reject a zip that contains the parent folder or `__pycache__`.

There is no env var the note reads for these features. AnkiConnect is hard-coded to `127.0.0.1:8765`.

## 4. Current status and active work

Nothing is in progress. `master` is clean at `a316345`.

Done and merged, in the order they landed after the personal note:

- Build pins and `math.unit`, then the personal templates (Nadeshiko, JPDB, extra CSS, tags footer, copy-without-furigana, mobile furigana observer, KOTU left out).
- Pitch colors, including bold targets. Atamadaka and nakadaka are one step apart. A penultimate verb accent is kifuku. Current AJT `.high` / `.high_drop` are drawn beside the old classes.
- Narrow-screen sentence join and centering.
- Related cards open from a tap when AnkiConnect answers. Desktop hover on a wide window is unchanged.
- Audio restart add-on for play buttons, the R key, and Kioku Replay audio. Package: `addons/jpmn_audio_restart.ankiaddon`.
- README describes this fork and points the demos at Aquafina's original.
- Jiten button to the right of JPDB.

The user was told to rebuild and install after the Jiten merge. This chat does not contain their installer output from that request. Do not assume the open Anki profile already has the Jiten button.

Known limits, still true:

- AnkiMobile and AnkiDroid do not run the related-card lists or the audio add-on. The note still renders.
- The agent cannot open the user's Anki or Kioku. Browser fixtures do not count as device acceptance.
- Kioku 0.2.12 and later can pick a `.ankiaddon` in Install from file. Older builds grey the extension out. The fallback is to close Kioku and place the two files in Files › On My iPhone › Kioku › `Anki2/addons21/jpmn_audio_restart/`.
- Empty sentence hides JPDB and Jiten. Empty word hides Nadeshiko.

No next feature was requested. If the user says the Jiten button is missing, the first check is whether they ran `make.py` and `install.py --from-build --update` after `a316345`, and whether collection.media contains `_jiten.png`.

Working agreement that is still in force:

- Do not merge to `master` until the user says to merge.
- Merge with `git merge --no-ff`. Message shape: `merge: <what landed>`, a short body, and `Co-authored-by: tashhhhhh <tashhhhhh@users.noreply.github.com>`. Do not squash.
- The user names some branches exactly (`feat/...`, `fix/...`). Use that name when they do. Otherwise this cloud agent's branch template is `cursor/<description>-a97d`.

## 5. Key file map

| Path | What it owns |
|---|---|
| `tools/make.py` | `Generator`, `css_folders_with_personal` |
| `tools/install.py` | `missing_from_build_message`, `NoteInstaller.update`, media install |
| `tools/note_files.py` | `NOTE_DATA` templates, `add-if-missing` cards, `media-install.static` |
| `config/example_config.py` | committed compile options, `css-folders`, `templates-override-folder` |
| `config/jpmn_opts.jsonc` | runtime options, including `enable-ankiconnect-features` |
| `src/jp-mining-note/base_back.html` | include of `custom_back_buttons.html` |
| `overrides/jp-mining-note/partials/custom_back_buttons.html` | Nadeshiko, JPDB, Jiten markup and link scripts |
| `src/scss/extra/style.scss` | personal type sizes and the three lookup buttons |
| `src/scss/responsive/style.scss` | `@property --sentence-join-size`, the 850px join rules, `.tap-tooltips` |
| `src/scss/base/common.scss` | pitch colors, `.pitchoverline`, `.downstep`, `.high`, `.high_drop` |
| `src/modules/auto-pitch-accent/main.js` | `paintDisplay`, `applyPAColorTags`, `JPMNAutoPA` |
| `src/modules/auto-pitch-accent/kifuku.js` | `jpmnMoraCount`, `jpmnIsVerb` |
| `src/modules/anki-connect-actions/probe.js` | `jpmnProbeAnkiConnect`, `jpmnAnkiConnectReady` |
| `src/modules/kanji-hover/main.js` | `JPMNKanjiHover.runMode` |
| `src/modules/word-indicators/main.js` | `JPMNSameReadingIndicator` query strings |
| `src/modules/tooltip-builder/tap.js` | `jpmnUseTapTooltips`, `jpmnPlaceTapTooltip`, `jpmnInstallTapTooltips` |
| `src/modules/tooltip-builder/main.js` | `buildCardDiv` skips hover-only pitch when `tap-tooltips` is set |
| `src/modules/customize-open-fields/main.js` | hard AnkiConnect gate, not the probe |
| `src/modules/check-duplicate-key/main.js` | hard AnkiConnect gate, not the probe |
| `src/jp-mining-note/main/front.html`, `main/js/front.js` | `#pa-silence-audio` |
| `addons/jpmn_audio_restart/__init__.py` | `idle_value`, `backend_is_idle`, `stop_current_if_playing`, `play_clicked`, `rebind_imported`, `_install_replay` |
| `addons/jpmn_audio_restart.ankiaddon` | flat zip of that add-on |
| `tools/tests/test_audio_restart.py` | player queue and the zip bytes |
| `tools/tests/test_jiten_button.py` | button order, label, URL, `_jiten.png` |
| `tools/tests/test_personal_css.py` | `css_folders_with_personal` |
| `README.md` | what this fork is, in the user's words from 2026-12-02 |

Card types in `NOTE_DATA`: Mining Card (`main`), PA Sentence Card, PA Word Card, Cloze Deletion Card, Sentence Audio (`add-if-missing`), WriteTheWordYouHear (`add-if-missing`).

## 6. Rules and skills inventory

There is no `.cursor/rules/` directory in this checkout, and no `AGENTS.md`. Nothing in-repo can be copied into a `SKILL.md` as a file. The repeatable workflows below are the ones a skill would have to encode. They come from the December 1 handover and from the work that has landed since.

**Build, test, install.** From `tools/`, run `make.py`, then `python -m pytest ./tests`. Install with `install.py --from-build --update` while Anki is open and AnkiConnect answers. Do not pass `--no-backup`. Do not recreate the user's `.venv` unless that install fails. On their PowerShell, one line with `;`.

**Where a change goes.** Personal templates and scripts go in `src/` or `overrides/`. Personal CSS goes in `src/scss/extra/style.scss` or, for layout that is part of the note's responsive CSS, `src/scss/responsive/style.scss`. A new file under `overrides/` has to be forced into git. Do not hand-edit `jp-mining-note/*.html` or `style.css` and leave the source stale, and do not commit a full `--to-release` tree to smuggle one change into the snapshot.

**Merge.** Wait until the user says to merge. `git merge --no-ff` onto `master`, message `merge: ...`, keep history, include the `Co-authored-by` line used on the recent merge commits. Do not squash.

**Device claims.** State what ran here (pytest, `make.py`, a browser fixture). State what did not (their Anki, Kioku, AnkiMobile). The user accepts or rejects the rendered card.

**AnkiConnect on a phone.** Probe. Do not flip the option on for the `mobile` class. Leave open-on-new and the duplicate-key check on the raw option. Do not set `Content-Type` on the card's XHR. Do not change the 同 / 漢 / 読 queries.

**Audio.** Change `addons/jpmn_audio_restart/` and rebuild the flat `.ankiaddon`. Rebind already-imported `play_clicked_audio` and `replay_audio`. Do not edit card templates to play files. Do not touch `PASilence`.

**Pitch.** Add classes beside the old ones. Color bold targets, not the whole sentence. Count moras with small kana folded in.

**Sentence layout.** Keep the `@property` length. Join lines only under the 850px query. Keep centering on that joined box.

**Lookup buttons.** Copy the JPDB widget. Use `T("text:...")`. Hide the button when the field is empty. The icon filename in the card, in `media/`, and in `NOTE_DATA["media-install"]["static"]` must be the same string.

**KOTU.** It was removed on purpose. Do not add it back.

**Python on Windows.** Documented floor is 3.12+. Do not send the user to a Python 3.11.18 Windows installer. Those pages are source-only. Their working interpreter is 3.15.2. Dart Sass must be on PATH.
