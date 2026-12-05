"""The JPDB button searches the sentence and falls back to Word when Sentence is empty."""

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


def run_jpdb_script(sentence: str, word: str) -> dict:
    html = partial_text()
    match = re.search(
        r"<!-- JPDB Button -->.*?<script>(.*?)</script>",
        html,
        flags=re.DOTALL,
    )
    assert match, "Expected inline <script> for JPDB button"
    widget_script = match.group(1)

    harness = """
const payload = JSON.parse(process.argv[1]);
const link = { href: "#", style: { display: "" } };
const selectors = {
  ".jpdb-sentence": { textContent: payload.sentence },
  ".jpdb-word": { textContent: payload.word },
  ".jpdb-button": link,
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


def test_jpdb_button_markup_includes_sentence_and_word_and_leaves_nadeshiko_intact():
    html = partial_text()

    assert 'src="_jpdb.png"' in html
    assert "<span>JPDB</span>" in html
    assert "https://jpdb.io/search?q=" in html
    assert 'class="jpdb-sentence" hidden>{{ T("text:Sentence") }}' in html
    assert 'class="jpdb-word" hidden>{{ T("text:Word") }}' in html
    assert 'class="nadeshiko-word" hidden>{{ T("text:Word") }}' in html
    assert "nadeshiko-sentence" not in html


def test_jpdb_button_uses_sentence_when_present():
    result = run_jpdb_script("猫が好きです。", "猫")

    assert result["display"] == ""
    assert (
        result["href"]
        == "https://jpdb.io/search?q=" + quote("猫が好きです。", safe="") + "&lang=english#a"
    )


def test_jpdb_button_falls_back_to_word_when_sentence_empty():
    for empty_sentence in ("", "   \n\t  "):
        result = run_jpdb_script(empty_sentence, "食べる")

        assert result["display"] == ""
        assert (
            result["href"]
            == "https://jpdb.io/search?q=" + quote("食べる", safe="") + "&lang=english#a"
        )


def test_jpdb_button_uses_sentence_when_word_empty():
    result = run_jpdb_script("雨が降っている。", "")

    assert result["display"] == ""
    assert (
        result["href"]
        == "https://jpdb.io/search?q=" + quote("雨が降っている。", safe="") + "&lang=english#a"
    )


def test_jpdb_button_hides_when_both_sentence_and_word_empty():
    result = run_jpdb_script("   ", "\n ")

    assert result["display"] == "none"
    assert result["href"] == "#"
