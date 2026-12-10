from src.solution import mask_email


def test_rule01_every_address_in_the_text_is_masked():
    """Rule 1: mask_email(s) finds email addresses in s and masks the username (the part before @)"""
    assert mask_email("mary@site.org and peter@shop.net") == "m***y@site.org and p***r@shop.net"
    assert mask_email("anna@a.example bert@b.example carl@c.example") == (
        "a***a@a.example b***t@b.example c***l@c.example"
    )


def test_rule05_one_character_username_gives_the_character_twice():
    """Rule 5: For a single-character username the same character is used as both first and last"""
    assert mask_email("q@host.net") == "q***q@host.net"
    assert mask_email("ask z@b.org today") == "ask z***z@b.org today"


def test_rule08_address_without_a_tld_is_masked():
    """Rule 8: addresses without a TLD such as user@localhost are masked too"""
    assert mask_email("root@server") == "r***t@server"
    assert mask_email("ping admin@intranet today") == "ping a***n@intranet today"


def test_rule10_worked_examples():
    """Rule 10: e.g. john.doe@example.com -> j***e@example.com [...] a@x.io -> a***a@x.io [...] user@localhost -> u***r@localhost"""
    assert mask_email("john.doe@example.com") == "j***e@example.com"
    assert mask_email("a@x.io") == "a***a@x.io"
    assert mask_email("user@localhost") == "u***r@localhost"
