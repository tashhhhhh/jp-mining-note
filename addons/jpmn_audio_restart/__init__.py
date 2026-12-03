# Install addons/jpmn_audio_restart.ankiaddon with Tools › Add-ons ›
# Install from file…, then restart. Desktop Anki and Kioku both load it.
# AnkiMobile does not, and the note keeps its normal play buttons there
# because the card templates never require this folder.
#
# A manual press always stops the current clip and starts the one that was
# pressed, from the beginning. The R key, F5, and Kioku's Replay audio
# control use Anki's replay command, and that restarts the side the same way.
# Card-flip autoplay still follows Anki's "Interrupt audio when answering"
# setting.

from __future__ import annotations

import sys
from typing import Any, Callable


def idle_value(value: Any) -> bool:
    """mpv reports idle-active as a bool or as yes/no."""
    if isinstance(value, str):
        return value.strip().lower() in {"yes", "true", "1"}
    return value is True or value == 1


def backend_is_idle(player: Any) -> bool:
    """True when this backend has already finished and will not report it again."""
    get_property = getattr(player, "get_property", None)
    if callable(get_property):
        try:
            return idle_value(get_property("idle-active"))
        except Exception:
            return False
    if hasattr(player, "_terminate_flag") and getattr(player, "_process", None) is None:
        return True
    return False


def stop_current_if_playing(av_player: Any) -> None:
    """Stop the current clip, or finish it immediately when the backend is already idle.

    Anki leaves current_player set until the backend says it went idle. A stop
    sent to an already-idle mpv does not send that signal again, so the next
    clip stays queued forever. Finishing here lets that clip start.
    """
    current = av_player.current_player
    if current is None:
        return
    if backend_is_idle(current):
        on_done = getattr(current, "_on_done", None)
        if callable(on_done):
            current._on_done = None
            on_done()
        else:
            av_player.current_player = None
        return
    current.stop()


def play_clicked(
    av_player: Any, play: Callable[..., Any], *args: Any, **kwargs: Any
) -> Any:
    """Run one manual play with interruption forced on, then restore the setting."""
    saved = av_player.interrupt_current_audio
    av_player.interrupt_current_audio = True
    try:
        return play(*args, **kwargs)
    finally:
        av_player.interrupt_current_audio = saved


def rebind_imported(
    modules: Any, name: str, original: Callable[..., Any], wrapped: Callable[..., Any]
) -> None:
    """Point modules that already imported `name` at the wrapper."""
    for module in modules:
        if module is None:
            continue
        try:
            current = getattr(module, name, None)
        except Exception:
            continue
        if current is original:
            setattr(module, name, wrapped)


def install() -> None:
    try:
        import aqt.sound as sound
    except ImportError:
        return
    if not hasattr(sound, "AVPlayer") or not hasattr(sound, "play_clicked_audio"):
        return

    sound.AVPlayer._stop_if_playing = stop_current_if_playing

    original = sound.play_clicked_audio

    def wrapped(pycmd: str, card: Any, _original: Callable[..., Any] = original) -> Any:
        return play_clicked(sound.av_player, _original, pycmd, card)

    sound.play_clicked_audio = wrapped
    rebind_imported(list(sys.modules.values()), "play_clicked_audio", original, wrapped)
    _install_replay(sound.av_player)


def _install_replay(av_player: Any) -> None:
    """R, F5, and Kioku's Replay audio all call aqt.reviewer.replay_audio."""
    try:
        import aqt.reviewer as reviewer
    except ImportError:
        return
    original = getattr(reviewer, "replay_audio", None)
    if not callable(original):
        return

    def wrapped(
        card: Any, question_side: bool, _original: Callable[..., Any] = original
    ) -> Any:
        return play_clicked(av_player, _original, card, question_side)

    reviewer.replay_audio = wrapped
    rebind_imported(list(sys.modules.values()), "replay_audio", original, wrapped)


install()
