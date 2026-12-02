import base64

import pytest

from tools.install import (
    MediaInstaller,
    media_is_current,
    options_left_in_place_message,
)


def test_media_is_current_only_when_the_bytes_match():
    new = base64.b64encode(b"new").decode()
    old = base64.b64encode(b"old").decode()

    assert media_is_current(new, new) is True
    assert media_is_current(old, new) is False
    assert media_is_current(False, new) is False
    assert media_is_current(None, new) is False


def test_options_message_names_the_flag_that_replaces_the_file():
    message = options_left_in_place_message("_jpmn-options.js")

    assert "_jpmn-options.js" in message
    assert "--install-options" in message


def test_a_changed_file_is_deleted_before_the_new_bytes_are_stored(tmp_path, monkeypatch, capsys):
    folder = tmp_path / "media"
    folder.mkdir()
    (folder / "_field.css").write_bytes(b"new")
    calls = []

    def fake_invoke(action, **params):
        calls.append(action)
        if action == "retrieveMediaFile":
            return base64.b64encode(b"old").decode()
        if action == "getMediaFilesNames":
            return ["_field.css"]
        if action == "storeMediaFile":
            return params["filename"]
        return None

    monkeypatch.setattr("tools.install.invoke", fake_invoke)
    MediaInstaller(str(folder), str(folder), str(tmp_path / "backup")).install("_field.css")

    assert calls == [
        "retrieveMediaFile",
        "getMediaFilesNames",
        "deleteMediaFile",
        "storeMediaFile",
    ]
    assert "Updated '_field.css'" in capsys.readouterr().out


def test_an_unchanged_file_is_left_alone(tmp_path, monkeypatch, capsys):
    folder = tmp_path / "media"
    folder.mkdir()
    (folder / "_silence.wav").write_bytes(b"same")
    calls = []

    def fake_invoke(action, **params):
        calls.append(action)
        if action == "retrieveMediaFile":
            return base64.b64encode(b"same").decode()
        return None

    monkeypatch.setattr("tools.install.invoke", fake_invoke)
    MediaInstaller(str(folder), str(folder), str(tmp_path / "backup")).install(
        "_silence.wav", static=True
    )

    assert calls == ["retrieveMediaFile"]
    assert "already matches" in capsys.readouterr().out


def test_a_new_file_is_stored_without_deleting(tmp_path, monkeypatch):
    folder = tmp_path / "media"
    folder.mkdir()
    (folder / "_editor.css").write_bytes(b"css")
    calls = []

    def fake_invoke(action, **params):
        calls.append(action)
        if action == "retrieveMediaFile":
            return False
        if action == "getMediaFilesNames":
            return []
        if action == "storeMediaFile":
            return params["filename"]
        return None

    monkeypatch.setattr("tools.install.invoke", fake_invoke)
    MediaInstaller(str(folder), str(folder), str(tmp_path / "backup")).install("_editor.css")

    assert calls == ["retrieveMediaFile", "getMediaFilesNames", "storeMediaFile"]


def test_install_stops_when_anki_stores_the_file_under_another_name(tmp_path, monkeypatch):
    folder = tmp_path / "media"
    folder.mkdir()
    (folder / "_jpmn-options.js").write_bytes(b"opts")

    def fake_invoke(action, **params):
        if action == "retrieveMediaFile":
            return base64.b64encode(b"old").decode()
        if action == "getMediaFilesNames":
            return ["_jpmn-options.js"]
        if action == "storeMediaFile":
            return "_jpmn-options-1.js"
        return None

    monkeypatch.setattr("tools.install.invoke", fake_invoke)
    installer = MediaInstaller(str(folder), str(folder), str(tmp_path / "backup"))

    with pytest.raises(Exception, match="still reads the old file"):
        installer.install("_jpmn-options.js")
