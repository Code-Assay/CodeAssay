from src.solution import sanitize_html


def test_rule02_tag_names_match_the_allow_list_in_any_case():
    """Rule 2: (compared case-insensitively)"""
    assert sanitize_html("<em>x</em>", ["EM"]).lower() == "<em>x</em>"
    assert sanitize_html("<STRONG>y</STRONG>", ["strong"]).lower() == "<strong>y</strong>"


def test_rule03_kept_tags_come_out_in_lower_case():
    """Rule 3: kept tags are emitted lowercased"""
    assert sanitize_html("<EM>Up</EM>", ["em"]) == "<em>Up</em>"
    assert sanitize_html("<Code>N</cODE>", ["code"]) == "<code>N</code>"


def test_rule07_ampersand_in_text_becomes_an_entity():
    """Rule 7: but HTML-escaped: '&'"""
    assert sanitize_html("fish & chips", []) == "fish &amp; chips"
    assert sanitize_html("<p>R & D</p>", ["p"]) == "<p>R &amp; D</p>"


def test_rule10_comments_are_removed():
    """Rule 10: Comments [...] are removed"""
    assert sanitize_html("one<!-- a note -->two", []) == "onetwo"
    assert sanitize_html("<p>a<!--x--></p>", ["p"]) == "<p>a</p>"


def test_rule11_declarations_are_removed():
    """Rule 11: and declarations are removed"""
    assert sanitize_html("<!DOCTYPE html><p>x</p>", ["p"]) == "<p>x</p>"
    assert sanitize_html("<!doctype html>hello", []) == "hello"


def test_rule12_attribute_value_with_closing_bracket():
    """Rule 12: This must resist XSS bypasses such as attributes containing '>'"""
    assert sanitize_html('<p class="a>b">text</p>', ["p"]) == "<p>text</p>"
    assert sanitize_html("<span title='x>y'>t</span>", ["span"]) == "<span>t</span>"
    assert sanitize_html('<img alt="1 > 0" src=x onerror=alert(1)>ok', []) == "ok"


def test_rule13_tag_without_closing_bracket_is_not_live_markup():
    """Rule 13: unterminated tags"""
    assert "<" not in sanitize_html("safe <img src=x onerror=alert(1)", [])
    assert "<" not in sanitize_html("<script src=//x.example/a.js", [])
