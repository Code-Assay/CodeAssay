from src.solution import parse_robots


def test_rule02_allow_values_are_returned_in_allowed():
    '''Rule 2: "allowed": list [...] "Allow:"'''
    result = parse_robots("User-agent: *\nAllow: /docs\nAllow: /img\n", "*")
    assert sorted(result["allowed"]) == ["/docs", "/img"]
    result = parse_robots("User-agent: crawler\nDisallow: /tmp\nAllow: /tmp/open\n", "crawler")
    assert list(result["allowed"]) == ["/tmp/open"]


def test_rule05_several_user_agent_lines_share_one_group():
    '''Rule 5: A group starts with one or more "User-agent:" lines'''
    content = "User-agent: alpha\nUser-agent: beta\nDisallow: /shared\nAllow: /shared/open\n"
    for name in ("alpha", "beta"):
        result = parse_robots(content, name)
        assert list(result["disallowed"]) == ["/shared"]
        assert list(result["allowed"]) == ["/shared/open"]


def test_rule06_blank_line_separates_two_groups():
    """Rule 6: A blank line ends the current group."""
    content = "User-agent: alpha\nDisallow: /a\n\nUser-agent: beta\nDisallow: /b\nAllow: /c\n"
    first = parse_robots(content, "alpha")
    assert list(first["disallowed"]) == ["/a"]
    assert list(first["allowed"]) == []
    second = parse_robots(content, "beta")
    assert list(second["disallowed"]) == ["/b"]


def test_rule07_commented_directives_are_not_read():
    """Rule 7: Lines beginning with '#' are comments: they are ignored"""
    content = "User-agent: *\nDisallow: /a\n# Disallow: /b\n#Allow: /c\n#Crawl-delay: 9\n"
    result = parse_robots(content, "*")
    assert list(result["disallowed"]) == ["/a"]
    assert list(result["allowed"]) == []
    assert result["crawl_delay"] != 9


def test_rule10_empty_allow_value_is_not_added():
    """Rule 10: Empty Allow [...] values are ignored (not added to the lists)"""
    result = parse_robots("User-agent: *\nAllow:\nDisallow: /x\n", "*")
    assert list(result["allowed"]) == []
    result = parse_robots("User-agent: *\nAllow: /open\nAllow:\n", "*")
    assert list(result["allowed"]) == ["/open"]


def test_rule11_empty_disallow_value_is_not_added():
    """Rule 11: Empty [...] Disallow values are ignored (not added to the lists)"""
    result = parse_robots("User-agent: *\nDisallow:\nAllow: /x\n", "*")
    assert list(result["disallowed"]) == []
    result = parse_robots("User-agent: *\nDisallow: /closed\nDisallow:\n", "*")
    assert list(result["disallowed"]) == ["/closed"]


def test_rule13_no_matching_group_and_no_star_group():
    '''Rule 13: if that is absent too, return {"allowed": [], "disallowed": [], "crawl_delay": None}'''
    content = "User-agent: alpha\nDisallow: /a\nCrawl-delay: 3\n"
    assert parse_robots(content, "beta") == {"allowed": [], "disallowed": [], "crawl_delay": None}


def test_rule14_worked_example():
    '''Rule 14: Example: parse_robots("User-agent: *\\nDisallow: /private", "*") -> {"allowed": [], "disallowed": ["/private"], "crawl_delay": None}'''
    assert parse_robots("User-agent: *\nDisallow: /private", "*") == {
        "allowed": [],
        "disallowed": ["/private"],
        "crawl_delay": None,
    }
