"""The restart add-on stops the current clip and starts the one just pressed."""

import importlib.util
import json
import zipfile
from pathlib import Path


def load_addon():
    path = (
        Path(__file__).resolve().parents[2]
        / "addons"
        / "jpmn_audio_restart"
        / "__init__.py"
    )
    spec = importlib.util.spec_from_file_location("jpmn_audio_restart", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


addon = load_addon()


class Backend:
    def __init__(self, idle=False):
        self.idle = idle
        self._on_done = None
        self.stopped = 0
        self._process = object()
        self._terminate_flag = False

    def get_property(self, name):
        assert name == "idle-active"
        return self.idle

    def stop(self):
        self.stopped += 1


class Player:
    """The part of Anki's queue a manual press relies on."""

    def __init__(self, interrupt=False):
        self.current_player = None
        self.interrupt_current_audio = interrupt
        self._enqueued = []
        self.started = []

    def finish(self):
        self.current_player = None
        self._start_if_idle()

    def _start_if_idle(self):
        if self.current_player is None and self._enqueued:
            tag = self._enqueued.pop(0)
            self.started.append(tag)
            self.current_player = tag

    def play_tags(self, tags):
        self._enqueued = []
        if self.interrupt_current_audio:
            addon.stop_current_if_playing(self)
        self._enqueued = list(tags)
        self._start_if_idle()


def press(player, tag):
    def play(_pycmd, _card):
        player.play_tags([tag])

    addon.play_clicked(player, play, "play:a:0", None)


def test_a_different_button_replaces_the_current_clip():
    player = Player(interrupt=False)
    word = Backend(idle=False)
    word._on_done = player.finish
    player.current_player = word
    player.started.append("word")

    press(player, "sentence")

    assert word.stopped == 1
    assert player.started == ["word"]
    word._on_done()
    assert player.started == ["word", "sentence"]


def test_the_same_button_starts_again_from_the_beginning():
    player = Player(interrupt=False)
    word = Backend(idle=False)
    word._on_done = player.finish
    player.current_player = word
    player.started.append("word")

    press(player, "word")
    word._on_done()

    assert word.stopped == 1
    assert player.started == ["word", "word"]


def test_an_already_idle_player_starts_the_new_clip_immediately():
    player = Player(interrupt=False)
    word = Backend(idle=True)
    word._on_done = player.finish
    player.current_player = word

    press(player, "sentence")

    assert word.stopped == 0
    assert player.current_player == "sentence"
    assert player.started == ["sentence"]


def test_idle_yes_and_no_strings_match_mpv():
    assert addon.idle_value("yes") is True
    assert addon.idle_value("no") is False
    assert addon.idle_value(True) is True
    assert addon.idle_value(False) is False


def test_a_busy_player_is_stopped_and_left_for_its_own_callback():
    player = Player()
    word = Backend(idle=False)
    calls = []
    word._on_done = lambda: calls.append("done")
    player.current_player = word

    addon.stop_current_if_playing(player)

    assert word.stopped == 1
    assert calls == []
    assert player.current_player is word


def test_a_stuck_process_player_with_no_process_is_finished():
    player = Player()

    class ProcessBackend:
        def __init__(self):
            self._process = None
            self._terminate_flag = False
            self._on_done = None
            self.stopped = 0

        def stop(self):
            self.stopped += 1

    backend = ProcessBackend()
    finished = []
    backend._on_done = lambda: finished.append("done") or setattr(
        player, "current_player", None
    )
    player.current_player = backend

    addon.stop_current_if_playing(player)

    assert finished == ["done"]
    assert backend.stopped == 0
    assert player.current_player is None


def test_manual_play_forces_interruption_and_restores_the_setting():
    player = Player(interrupt=False)
    seen = {}

    def play(pycmd, card):
        seen["flag"] = player.interrupt_current_audio
        seen["args"] = (pycmd, card)
        raise RuntimeError("play failed")

    try:
        addon.play_clicked(player, play, "play:a:1", "card")
    except RuntimeError:
        pass

    assert seen["flag"] is True
    assert seen["args"] == ("play:a:1", "card")
    assert player.interrupt_current_audio is False


def test_a_property_error_falls_through_to_stop():
    player = Player()

    class Broken(Backend):
        def get_property(self, name):
            raise RuntimeError("mpv gone")

    backend = Broken(idle=True)
    player.current_player = backend

    addon.stop_current_if_playing(player)

    assert backend.stopped == 1


def test_already_imported_reviewer_receives_the_wrapper():
    original = lambda *args: None

    class Reviewer:
        play_clicked_audio = original

    class Other:
        play_clicked_audio = lambda *args: None

    wrapped = lambda *args: None
    addon.rebind_imported(
        [Reviewer, Other, None], "play_clicked_audio", original, wrapped
    )

    assert Reviewer.play_clicked_audio is wrapped
    assert Other.play_clicked_audio is not wrapped


def test_replay_restarts_the_side_from_the_beginning():
    player = Player(interrupt=False)
    sentence = Backend(idle=False)
    sentence._on_done = player.finish
    player.current_player = sentence
    player.started.append("sentence")

    def replay(card, question_side):
        assert card == "card"
        assert question_side is False
        player.play_tags(["sentence", "word"])

    addon.play_clicked(player, replay, "card", False)
    sentence._on_done()

    assert sentence.stopped == 1
    assert player.started == ["sentence", "sentence"]
    assert player._enqueued == ["word"]
    assert player.interrupt_current_audio is False


def test_an_imported_replay_command_receives_the_wrapper():
    original = lambda *args: None

    class Reviewer:
        replay_audio = original

    class Previewer:
        replay_audio = original

    wrapped = lambda *args: None
    addon.rebind_imported([Reviewer, Previewer], "replay_audio", original, wrapped)

    assert Reviewer.replay_audio is wrapped
    assert Previewer.replay_audio is wrapped


def test_ankiaddon_package_is_a_flat_zip_of_the_source():
    root = Path(__file__).resolve().parents[2]
    source = root / "addons" / "jpmn_audio_restart"
    package = root / "addons" / "jpmn_audio_restart.ankiaddon"

    def normalize_newlines(data: bytes) -> bytes:
        return data.replace(b"\r\n", b"\n")

    with zipfile.ZipFile(package) as archive:
        assert archive.namelist() == ["__init__.py", "manifest.json"]
        assert normalize_newlines(archive.read("__init__.py")) == normalize_newlines(
            (source / "__init__.py").read_bytes()
        )
        assert normalize_newlines(archive.read("manifest.json")) == normalize_newlines(
            (source / "manifest.json").read_bytes()
        )
        manifest = json.loads(archive.read("manifest.json"))

    assert manifest["package"] == "jpmn_audio_restart"
    assert manifest["name"] == "JP Mining Note: Restart Audio"
