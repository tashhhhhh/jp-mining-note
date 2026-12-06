"""The Jiten button sits with the JPDB button and searches the sentence, falling back to Word."""

import json
import re
import subprocess
from pathlib import Path
from urllib.parse import quote


def partial_text() -> str:
    root = Path(__file__).resolve().parents[2]
    path = (
        root / "overrides" / "jp-mining-note" / "partials" / "custom_back_buttons.html"
    )
    return path.read_text(encoding="utf-8")


def run_jiten_script(sentence: str, word: str) -> dict:
    html = partial_text()
    match = re.search(
        r"<!-- Jiten Button -->.*?<script>(.*?)</script>",
        html,
        flags=re.DOTALL,
    )
    assert match, "Expected inline <script> for Jiten button"
    widget_script = match.group(1)

    harness = """
const payload = JSON.parse(process.argv[1]);
const link = { href: "#", style: { display: "" } };
const selectors = {
  ".jiten-sentence": { textContent: payload.sentence },
  ".jiten-word": { textContent: payload.word },
  ".jiten-button": link,
};
global.document = {
  currentScript: {
    previousElementSibling: {
      querySelector(sel) {
        if (!(sel in selectors)) {
          throw new Error("Unexpected selector: " + sel);
        }
        return selectors[sel];
      },
    },
  },
};
""" + widget_script + """
process.stdout.write(JSON.stringify({ href: link.href, display: link.style.display }));
"""
    completed = subprocess.run(
        ["node", "-e", harness, json.dumps({"sentence": sentence, "word": word})],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return json.loads(completed.stdout)


def test_jiten_button_follows_jpdb_and_searches_sentence_or_word():
    html = partial_text()
    jpdb = html.index('class="jpdb-button"')
    jiten = html.index('class="jiten-button"')

    assert jpdb < jiten
    assert 'src="_jiten.png"' in html
    assert "<span>Jiten</span>" in html
    assert "https://jiten.moe/parse?text=" in html
    assert 'class="jiten-sentence" hidden>{{ T("text:Sentence") }}' in html
    assert 'class="jiten-word" hidden>{{ T("text:Word") }}' in html


def test_jiten_button_uses_sentence_when_present():
    result = run_jiten_script("猫が好きです。", "猫")

    assert result["display"] == ""
    assert result["href"] == "https://jiten.moe/parse?text=" + quote("猫が好きです。", safe="")


def test_jiten_button_falls_back_to_word_when_sentence_empty():
    for empty_sentence in ("", "   \n\t  "):
        result = run_jiten_script(empty_sentence, "食べる")

        assert result["display"] == ""
        assert result["href"] == "https://jiten.moe/parse?text=" + quote("食べる", safe="")


def test_jiten_button_uses_sentence_when_word_empty():
    result = run_jiten_script("雨が降っている。", "")

    assert result["display"] == ""
    assert result["href"] == "https://jiten.moe/parse?text=" + quote("雨が降っている。", safe="")


def test_jiten_button_hides_when_both_sentence_and_word_empty():
    result = run_jiten_script("   ", "\n ")

    assert result["display"] == "none"
    assert result["href"] == "#"


def test_jiten_icon_is_installed_with_the_other_button_images():
    root = Path(__file__).resolve().parents[2]
    note_files = (root / "tools" / "note_files.py").read_text(encoding="utf-8")
    icon = root / "media" / "_jiten.png"

    assert icon.is_file()
    assert '"_jiten.png"' in note_files
