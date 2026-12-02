import json
import subprocess
from pathlib import Path

from tools.install import field_index_to_add


ROOT = Path(__file__).resolve().parents[2]
KIFUKU_JS = ROOT / "src" / "modules" / "auto-pitch-accent" / "kifuku.js"

DEFAULT_PATTERNS = [
    "Ichidan verb",
    "Godan verb",
    "Ichidan verbGodan verb,",
    "Ichidan verbGodan verb",
]


def decide(pos, reading, is_verb="", part_of_speech="", patterns=None, pitch_mora_count=None):
    if patterns is None:
        patterns = DEFAULT_PATTERNS
    script = """
const kifuku = require(process.argv[1]);
const cases = JSON.parse(process.argv[2]);
const result = kifuku.jpmnIsAutoKifuku(
  cases.pos,
  cases.reading,
  cases.isVerb,
  cases.partOfSpeech,
  cases.patterns,
  cases.pitchMoraCount
);
process.stdout.write(JSON.stringify({
  auto: result,
  moras: kifuku.jpmnMoraCount(cases.reading),
  verb: kifuku.jpmnIsVerb(cases.isVerb, cases.partOfSpeech, cases.patterns),
}));
"""
    payload = {
        "pos": pos,
        "reading": reading,
        "isVerb": is_verb,
        "partOfSpeech": part_of_speech,
        "patterns": patterns,
        "pitchMoraCount": pitch_mora_count,
    }
    completed = subprocess.run(
        ["node", "-e", script, str(KIFUKU_JS), json.dumps(payload)],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(completed.stdout)


def test_penultimate_ichidan_verb_is_kifuku():
    result = decide(2, "たべる", part_of_speech="Ichidan verb, Transitive verb")

    assert result["moras"] == 3
    assert result["auto"] is True


def test_godan_with_a_longer_dictionary_label_is_kifuku():
    result = decide(2, "しゃべる", part_of_speech="Godan verb with 'ru' ending")

    assert result["moras"] == 3
    assert result["auto"] is True


def test_is_verb_overrides_a_part_of_speech_that_is_not_a_verb():
    result = decide(2, "たべる", is_verb="1", part_of_speech="Noun")

    assert result["verb"] is True
    assert result["auto"] is True


def test_empty_is_verb_falls_through_to_part_of_speech():
    result = decide(2, "たべる", is_verb="   ", part_of_speech="Noun")

    assert result["verb"] is False
    assert result["auto"] is False


def test_two_mora_godan_on_the_first_mora_is_kifuku():
    result = decide(1, "きく", part_of_speech="Godan verb")

    assert result["moras"] == 2
    assert result["auto"] is True


def test_odaka_heiban_and_other_positions_stay_off():
    assert decide(3, "たべる", part_of_speech="Ichidan verb")["auto"] is False
    assert decide(0, "たべる", part_of_speech="Ichidan verb")["auto"] is False
    assert decide(1, "たべる", part_of_speech="Ichidan verb")["auto"] is False


def test_one_mora_word_is_not_auto_kifuku():
    result = decide(0, "き", is_verb="yes")

    assert result["moras"] == 1
    assert result["auto"] is False


def test_manual_kifuku_position_is_not_the_automatic_rule():
    assert decide(-1, "たべる", is_verb="yes")["auto"] is False


def test_spaces_do_not_change_the_mora_count():
    assert decide(2, " たべる ", part_of_speech="Ichidan verb")["auto"] is True


def test_small_kana_combine_into_one_mora():
    assert decide(2, "しゃしん", part_of_speech="Godan verb")["moras"] == 3
    assert decide(2, "しゃべる", part_of_speech="Godan verb")["auto"] is True


def test_a_longer_word_that_only_shares_a_prefix_does_not_qualify():
    result = decide(2, "たべる", part_of_speech="Godan verbal noun")

    assert result["auto"] is False


def test_concatenated_dictionary_verb_labels_qualify():
    joined = "Ichidan verbGodan verb"
    with_comma = "Ichidan verbGodan verb,"

    assert decide(2, "たべる", part_of_speech=joined)["auto"] is True
    assert decide(2, "たべる", part_of_speech=with_comma)["auto"] is True


def test_default_part_of_speech_lists_the_concatenated_labels():
    text = (ROOT / "config" / "jpmn_opts.jsonc").read_text(encoding="utf-8")
    lines = [line.strip().removesuffix(",") for line in text.splitlines()]

    assert '"Ichidan verbGodan verb,"' in lines
    assert '"Ichidan verbGodan verb"' in lines


def test_configured_strings_can_add_another_part_of_speech():
    result = decide(
        2,
        "たべる",
        part_of_speech="Suru verb",
        patterns=["Ichidan verb", "Godan verb", "Suru verb"],
    )

    assert result["auto"] is True


def test_missing_reading_does_not_qualify():
    assert decide(2, "", is_verb="yes")["auto"] is False


def test_drawn_pitch_moras_count_when_the_hiragana_field_is_empty():
    result = decide(2, "", is_verb="yes", pitch_mora_count=3)

    assert result["auto"] is True


def test_kanji_in_word_reading_hiragana_does_not_hide_a_penultimate_verb():
    result = decide(2, "食べる", part_of_speech="Ichidan verb", pitch_mora_count=3)

    assert result["moras"] == 2
    assert result["auto"] is True


def test_a_middle_accent_stays_off_even_when_the_word_is_a_verb():
    result = decide(2, "たべられる", is_verb="yes", pitch_mora_count=5)

    assert result["auto"] is False


def test_field_is_appended_when_missing_and_left_alone_when_present():
    assert field_index_to_add(["Word", "WordReading"], "isVerb") == 2
    assert field_index_to_add(["Word", "isVerb", "WordReading"], "isVerb") is None
