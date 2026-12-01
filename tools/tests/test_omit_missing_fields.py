from tools.install import omit_missing_note_fields, referenced_fields


FREQUENCIES = """
<div class="frequencies">
  {{#FrequenciesStylized}}
    {{FrequenciesStylized}}
  {{/FrequenciesStylized}}
</div>
<div id="hidden_word">{{Word}}</div>
<a href="https://jisho.org/search/{{Word}}">jisho</a>
<span>{{furigana:WordReading}}</span>
<span>{{text:Word}}</span>
<div id="tags-container">{{clickable::Tags}}</div>
{{#Hint}}
  <div class="highlight-bold">{{Hint}}</div>
{{/Hint}}
{{^GoneField}}absent{{/GoneField}}
"""


def test_referenced_fields_keeps_filters_and_special_fields():
    names = referenced_fields(FREQUENCIES)
    assert "FrequenciesStylized" in names
    assert "Word" in names
    assert "WordReading" in names
    assert "Hint" in names
    assert "Tags" in names
    assert "GoneField" in names
    assert "text" not in names
    assert "furigana" not in names
    assert "clickable" not in names


def test_omit_missing_fields_drops_only_fields_the_note_does_not_have():
    html, missing = omit_missing_note_fields(
        FREQUENCIES, {"Word", "WordReading", "Hint"}
    )

    assert missing == {"FrequenciesStylized", "GoneField"}
    assert "FrequenciesStylized" not in html
    assert "GoneField" not in html
    assert "absent" in html
    assert "{{Word}}" in html
    assert "{{furigana:WordReading}}" in html
    assert "{{text:Word}}" in html
    assert "{{clickable::Tags}}" in html
    assert "{{#Hint}}" in html
    assert "{{Hint}}" in html


NESTED_PA_GRAPHS = """
{{#PAGraphs}}{{^UtilityDictionaries}}
  <div class="only-graphs">
    {{#PAGraphs}}
      <div class="pa-graphs">{{PAGraphs}}</div>
    {{/PAGraphs}}
  </div>
{{/UtilityDictionaries}}{{/PAGraphs}}{{^PAGraphs}}{{#UtilityDictionaries}}
  <div class="only-dicts">
    {{#UtilityDictionaries}}
      <div class="utility-dicts">{{UtilityDictionaries}}</div>
    {{/UtilityDictionaries}}
  </div>
{{/UtilityDictionaries}}{{/PAGraphs}}{{#PAGraphs}}{{#UtilityDictionaries}}
  <div class="both">
    {{#PAGraphs}}<div class="pa-graphs">{{PAGraphs}}</div>{{/PAGraphs}}
    {{#UtilityDictionaries}}<div class="utility-dicts">{{UtilityDictionaries}}</div>{{/UtilityDictionaries}}
  </div>
{{/UtilityDictionaries}}{{/PAGraphs}}
if ('{{#PAGraphs}}FILLED{{/PAGraphs}}{{#UtilityDictionaries}}FILLED{{/UtilityDictionaries}}') {
  toggle();
}
"""


def test_omit_nested_pagraphs_keeps_utility_dictionaries():
    html, missing = omit_missing_note_fields(
        NESTED_PA_GRAPHS, {"UtilityDictionaries"}
    )

    assert missing == {"PAGraphs"}
    assert "PAGraphs" not in html
    assert "only-graphs" not in html
    assert "both" not in html
    assert "{{UtilityDictionaries}}" in html
    assert "only-dicts" in html
    assert "{{#UtilityDictionaries}}FILLED{{/UtilityDictionaries}}" in html


def test_omit_nested_pagraphs_on_built_back_template():
    from pathlib import Path

    root = Path(__file__).resolve().parents[2].joinpath("jp-mining-note")
    for name in ("main", "pa_sent", "pa_word", "cloze_deletion"):
        back = root.joinpath(name, "back.html").read_text(encoding="utf-8")
        note_fields = referenced_fields(back) - {"PAGraphs"}
        html, missing = omit_missing_note_fields(back, note_fields)

        assert "PAGraphs" in missing
        assert "PAGraphs" not in html
        assert "{{UtilityDictionaries}}" in html


def test_omit_missing_fields_leaves_template_alone_when_every_field_exists():
    html, missing = omit_missing_note_fields(
        FREQUENCIES,
        {"Word", "WordReading", "Hint", "FrequenciesStylized", "GoneField"},
    )
    assert missing == set()
    assert html == FREQUENCIES
