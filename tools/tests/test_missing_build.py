import os

import pytest

from tools.install import (
    built_css_path,
    ensure_from_build_exists,
    missing_from_build_message,
)


def test_missing_build_message_names_the_css_file_and_the_build_command():
    message = missing_from_build_message(r"build\jp-mining-note\style.css")

    assert r"build\jp-mining-note\style.css" in message
    assert "python tools/make.py" in message
    assert "--from-build" in message


def test_from_build_stops_before_anki_when_the_css_was_never_built(tmp_path, capsys):
    with pytest.raises(SystemExit) as caught:
        ensure_from_build_exists(str(tmp_path), "jp-mining-note")

    assert caught.value.code == 1
    error = capsys.readouterr().err
    assert "style.css" in error
    assert "python tools/make.py" in error


def test_from_build_continues_when_the_built_css_exists(tmp_path):
    css_path = built_css_path(str(tmp_path), "jp-mining-note")
    os.makedirs(os.path.dirname(css_path))
    with open(css_path, "w", encoding="utf-8") as css_file:
        css_file.write("/* built */\n")

    ensure_from_build_exists(str(tmp_path), "jp-mining-note")
