from src.solution import parse_email_headers


def test_rule03_line_that_begins_with_a_space_continues_the_value():
    """Rule 3: a continuation line begins with whitespace (space [...]) and is part of the previous header's value"""
    result = parse_email_headers("Received: from mail.example.org\n by mx.example.net\nTo: carol@example.org")
    assert result["Received"] == "from mail.example.org by mx.example.net"
    result = parse_email_headers("To: one@example.org,\n two@example.org,\n three@example.org")
    assert result["To"] == "one@example.org, two@example.org, three@example.org"


def test_rule07_lines_after_the_blank_line_are_not_parsed():
    """Rule 7: Parsing stops at the first blank line (the header/body separator); the body is ignored"""
    raw = "From: carol@example.org\nSubject: Report\n\nNote: this line belongs to the body\nDate: so does this one"
    assert parse_email_headers(raw) == {"From": "carol@example.org", "Subject": "Report"}
    raw = "To: dave@example.org\n\n an indented line of the body\n\nX-Late: after a second blank line"
    assert parse_email_headers(raw) == {"To": "dave@example.org"}
