"""The Jiten button sits with the JPDB button and searches the sentence."""

from pathlib import Path


def partial_text() -> str:
    root = Path(__file__).resolve().parents[2]
    path = (
        root / "overrides" / "jp-mining-note" / "partials" / "custom_back_buttons.html"
    )
    return path.read_text(encoding="utf-8")


def test_jiten_button_follows_jpdb_and_searches_the_sentence():
    html = partial_text()
    jpdb = html.index('class="jpdb-button"')
    jiten = html.index('class="jiten-button"')

    assert jpdb < jiten
    assert 'src="_jiten.png"' in html
    assert "<span>Jiten</span>" in html
    assert "https://jiten.moe/parse?text=" in html
    assert 'class="jiten-sentence" hidden>{{ T("text:Sentence") }}' in html


def test_jiten_icon_is_installed_with_the_other_button_images():
    root = Path(__file__).resolve().parents[2]
    note_files = (root / "tools" / "note_files.py").read_text(encoding="utf-8")
    icon = root / "media" / "_jiten.png"

    assert icon.is_file()
    assert '"_jiten.png"' in note_files
