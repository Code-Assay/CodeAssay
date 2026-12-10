import pytest

from src.solution import parse_dotenv


def write_env(tmp_path, text):
    p = tmp_path / ".env"
    p.write_text(text, encoding="utf-8")
    return str(p)


def test_rule02_file_is_read_as_utf8(tmp_path):
    """Rule 2: (UTF-8)"""
    p = write_env(tmp_path, 'CITY=Z\u00fcrich\nDRINK="caf\u00e9 au lait"\n')
    assert parse_dotenv(p) == {"CITY": "Z\u00fcrich", "DRINK": "caf\u00e9 au lait"}


def test_rule03_whitespace_around_a_line_is_stripped(tmp_path):
    """Rule 3: Strip each line"""
    p = write_env(tmp_path, '   # indented comment\n\t \n  NAME="Ada"  \n\tLEVEL=3\n')
    assert parse_dotenv(p) == {"NAME": "Ada", "LEVEL": "3"}


def test_rule04_empty_lines_are_skipped(tmp_path):
    """Rule 4: skip it if it is empty"""
    p = write_env(tmp_path, "\nHOST=localhost\n\n\nMODE=dev\n\n")
    assert parse_dotenv(p) == {"HOST": "localhost", "MODE": "dev"}


def test_rule05_lines_that_begin_with_a_hash_are_skipped(tmp_path):
    """Rule 5: or if it begins with '#' (a full-line comment)"""
    p = write_env(tmp_path, "# settings\nUSER=root\n#DEBUG=1\n# old = value # twice\nSHELL=zsh\n")
    assert parse_dotenv(p) == {"USER": "root", "SHELL": "zsh"}


def test_rule07_line_is_split_on_the_first_equals_sign(tmp_path):
    """Rule 7: Split the remaining text on the FIRST '=' into key and raw value"""
    p = write_env(tmp_path, 'QUERY=a=1&b=2\nPAD=dGVzdA==\nEXPR="x=y"\n')
    assert parse_dotenv(p) == {"QUERY": "a=1&b=2", "PAD": "dGVzdA==", "EXPR": "x=y"}


def test_rule09_whitespace_around_the_key_is_stripped(tmp_path):
    """Rule 9: The key is the text left of '=' stripped"""
    p = write_env(tmp_path, "COLOR =blue\nexport   SIZE\t=9\n")
    assert parse_dotenv(p) == {"COLOR": "blue", "SIZE": "9"}


def test_rule11_key_that_does_not_match_the_pattern_raises(tmp_path):
    """Rule 11: raise ValueError if it [...] does not match the regex [A-Za-z_][A-Za-z0-9_]*"""
    for line in ("9LIVES=cat", "-FLAG=on", "MY-KEY=1"):
        p = write_env(tmp_path, line + "\n")
        with pytest.raises(ValueError):
            parse_dotenv(p)


def test_rule12_quote_after_whitespace_does_not_make_a_quoted_value(tmp_path):
    """Rule 12: Determine the value from the raw right-hand side (before any whitespace stripping)"""
    # the raw right-hand side starts with a space, so the value is unquoted and keeps its quote characters
    p = write_env(tmp_path, "TITLE= \"x y\"\nLABEL= 'p q'\n")
    assert parse_dotenv(p) == {"TITLE": '"x y"', "LABEL": "'p q'"}


def test_rule15_backslash_t_becomes_a_tab(tmp_path):
    r'''Rule 15: unescape the sequences [...] \t'''
    p = write_env(tmp_path, 'ROW="col1\\tcol2\\tcol3"\n')
    assert parse_dotenv(p) == {"ROW": "col1\tcol2\tcol3"}


def test_rule16_backslash_r_becomes_a_carriage_return(tmp_path):
    r'''Rule 16: unescape the sequences [...] \r'''
    p = write_env(tmp_path, 'LINE="first\\rsecond"\n')
    assert parse_dotenv(p) == {"LINE": "first\rsecond"}


def test_rule17_two_backslashes_become_one(tmp_path):
    r'''Rule 17: unescape the sequences [...] \\'''
    # the file holds WIN="C:\\Users\\me"
    p = write_env(tmp_path, 'WIN="C:\\\\Users\\\\me"\n')
    assert parse_dotenv(p) == {"WIN": "C:\\Users\\me"}


def test_rule18_backslash_quote_becomes_a_double_quote(tmp_path):
    r'''Rule 18: unescape the sequences [...] \"'''
    # the file holds QUOTE="say \"hi\" now"
    p = write_env(tmp_path, 'QUOTE="say \\"hi\\" now"\n')
    assert parse_dotenv(p) == {"QUOTE": 'say "hi" now'}


def test_rule23_value_ends_before_the_first_comment_hash(tmp_path):
    """Rule 23: the first '#'"""
    p = write_env(tmp_path, "A=one # two # three\nB=x#y # c1 #c2\n")
    assert parse_dotenv(p) == {"A": "one", "B": "x#y"}


def test_rule24_hash_at_the_start_of_the_value_starts_a_comment(tmp_path):
    """Rule 24: at index 0"""
    p = write_env(tmp_path, "EMPTY=#nothing here\nOTHER=#\nLAST=kept\n")
    assert parse_dotenv(p) == {"EMPTY": "", "OTHER": "", "LAST": "kept"}


def test_rule27_path_that_does_not_exist_raises_file_not_found_error(tmp_path):
    """Rule 27: Raises FileNotFoundError if `path` does not exist"""
    with pytest.raises(FileNotFoundError):
        parse_dotenv(str(tmp_path / "settings.env"))
    with pytest.raises(FileNotFoundError):
        parse_dotenv(str(tmp_path / "missing" / ".env"))
