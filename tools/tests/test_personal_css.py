from tools.make import css_folders_with_personal


def test_personal_stylesheet_is_appended_when_a_local_config_omits_it():
    folders = css_folders_with_personal(["base", "responsive", "dictionaries"])

    assert folders == ["base", "responsive", "dictionaries", "extra"]


def test_personal_stylesheet_stays_where_the_config_placed_it():
    folders = css_folders_with_personal(
        ["base", "extra", "responsive", "dictionaries"]
    )

    assert folders == ["base", "extra", "responsive", "dictionaries"]
