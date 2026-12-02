from tools.install import CardTemplate, partition_card_templates


def _card(name: str, add_if_missing: bool = False) -> CardTemplate:
    return CardTemplate(name, "front", "back", add_if_missing=add_if_missing)


def test_existing_personal_cards_are_updated_and_cloze_is_not_added():
    templates = [
        _card("Mining Card"),
        _card("PA Sentence Card"),
        _card("PA Word Card"),
        _card("Cloze Deletion Card"),
        _card("Sentence Audio", add_if_missing=True),
        _card("WriteTheWordYouHear", add_if_missing=True),
    ]
    existing = {
        "Mining Card",
        "PA Sentence Card",
        "PA Word Card",
        "Sentence Audio",
        "WriteTheWordYouHear",
    }

    to_update, to_add, to_skip = partition_card_templates(templates, existing)

    assert [card.name for card in to_update] == [
        "Mining Card",
        "PA Sentence Card",
        "PA Word Card",
        "Sentence Audio",
        "WriteTheWordYouHear",
    ]
    assert to_add == []
    assert [card.name for card in to_skip] == ["Cloze Deletion Card"]


def test_missing_personal_cards_are_added():
    templates = [
        _card("Mining Card"),
        _card("Cloze Deletion Card"),
        _card("Sentence Audio", add_if_missing=True),
        _card("WriteTheWordYouHear", add_if_missing=True),
    ]

    to_update, to_add, to_skip = partition_card_templates(templates, {"Mining Card"})

    assert [card.name for card in to_update] == ["Mining Card"]
    assert [card.name for card in to_add] == ["Sentence Audio", "WriteTheWordYouHear"]
    assert [card.name for card in to_skip] == ["Cloze Deletion Card"]
