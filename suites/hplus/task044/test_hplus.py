from src.solution import to_snake


def test_rule04_capital_that_starts_a_word_is_split_from_the_acronym():
    """Rule 4: and only the final capital that starts a new lowercased word is split off"""
    assert to_snake("JSONData") == "json_data"
    assert to_snake("getURLPath") == "get_url_path"
    assert to_snake("XMLHttpRequest") == "xml_http_request"
