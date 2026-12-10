from src.solution import merge_files, three_way_merge


def _write(tmp_path, texts):
    for name, text in texts.items():
        (tmp_path / name).write_bytes(text.encode("utf-8"))
    return [str(tmp_path / name) for name in ("base", "ours", "theirs", "out")]


def test_rule02_each_side_can_change_base_in_several_places():
    """Rule 2: three_way_merge aligns ours and theirs against base with difflib.SequenceMatcher(None, base, side, autojunk=False).get_opcodes() for each side"""
    base = ["1", "2", "3", "4", "5"]
    ours = ["A", "2", "3", "4", "E"]
    theirs = ["1", "2", "C", "4", "5"]
    assert three_way_merge(base, ours, theirs) == (["A", "2", "C", "4", "E"], False)
    base = ["h", "i", "j", "k", "l", "m", "n"]
    ours = ["h", "i", "j", "k", "L", "m", "n"]
    theirs = ["H", "i", "j", "k", "l", "m", "N"]
    assert three_way_merge(base, ours, theirs) == (["H", "i", "j", "k", "L", "m", "N"], False)


def test_rule03_long_input_with_one_repeated_line_is_aligned_without_autojunk():
    """Rule 3: autojunk=False"""
    base = ["x"] * 250
    ours = ["new"] + base
    theirs = ["x"] * 249 + ["y"]
    assert three_way_merge(base, ours, theirs) == (["new"] + ["x"] * 249 + ["y"], False)


def test_rule10_overlapping_deletions_are_merged_segment_by_segment():
    """Rule 10: base is first split into the smallest set of segments such that every opcode boundary of both sides falls on a segment boundary"""
    assert three_way_merge(["a", "b", "c"], ["a"], ["a", "b"]) == (["a"], False)
    assert three_way_merge(["1", "2", "3", "4", "5"], ["1", "5"], ["1", "2", "4", "5"]) == (["1", "5"], False)


def test_rule11_replacement_is_attached_to_the_first_segment_of_the_region():
    """Rule 11: its replacement lines are attached to the first of those segments"""
    result = three_way_merge(["p", "q", "r", "s"], ["p", "M", "N"], ["p", "q", "r", "S"])
    assert result == (["p", "M", "N", "<<<<<<< ours", "=======", "S", ">>>>>>> theirs"], True)
    result = three_way_merge(["p", "q", "r"], ["P", "q", "r"], ["T"])
    assert result == (["<<<<<<< ours", "P", "=======", "T", ">>>>>>> theirs"], True)


def test_rule12_later_segments_of_a_region_carry_an_empty_replacement():
    """Rule 12: and the later segments carry an empty replacement"""
    result = three_way_merge(["k", "l", "m"], ["k"], ["k", "l", "M"])
    assert result == (["k", "<<<<<<< ours", "=======", "M", ">>>>>>> theirs"], True)
    result = three_way_merge(["k", "l", "m"], ["k", "l", "M"], ["k"])
    assert result == (["k", "<<<<<<< ours", "M", "=======", ">>>>>>> theirs"], True)


def test_rule15_files_are_read_as_utf8(tmp_path):
    """Rule 15: merge_files reads the three files as UTF-8"""
    # Read as UTF-8, base has one line with a letter outside ASCII, and the two
    # sides replace that line by ASCII lines in different ways, which is a
    # conflict. A reader with a one-byte encoding can take the second byte of
    # the letter (0x85) as a line break and then finds no conflict. The merged
    # lines are ASCII, so the encoding of the output file plays no role, and
    # the output is not read.
    texts = {"base": "Åa\n", "ours": "a\n", "theirs": "a\nb\n"}
    base, ours, theirs, out = _write(tmp_path, texts)
    assert merge_files(base, ours, theirs, out) is True
    texts = {"base": "start\nŅk\nend\n", "ours": "start\nk\nend\n", "theirs": "start\nk\nmore\nend\n"}
    base, ours, theirs, out = _write(tmp_path, texts)
    assert merge_files(base, ours, theirs, out) is True


def test_rule16_final_newline_of_a_file_gives_no_empty_last_line(tmp_path):
    """Rule 16: splits on newlines with splitlines()"""
    texts = {"base": "one\ntwo\nthree\n", "ours": "one\nTWO\nthree\n", "theirs": "one\ntwo\nthree\nfour\n"}
    base, ours, theirs, out = _write(tmp_path, texts)
    assert merge_files(base, ours, theirs, out) is False
    with open(out, encoding="utf-8") as fh:
        assert fh.read().splitlines() == ["one", "TWO", "three", "four"]


def test_rule18_every_line_of_the_output_is_followed_by_one_newline(tmp_path):
    """Rule 18: with one newline after each line"""
    base, ours, theirs, out = _write(tmp_path, {"base": "red\ngreen\n", "ours": "red\nGREEN\n", "theirs": "red\ngreen\n"})
    merge_files(base, ours, theirs, out)
    with open(out, encoding="utf-8") as fh:
        assert fh.read() == "red\nGREEN\n"
    base, ours, theirs, out = _write(tmp_path, {"base": "v\n", "ours": "w\n", "theirs": "u\n"})
    merge_files(base, ours, theirs, out)
    with open(out, encoding="utf-8") as fh:
        assert fh.read() == "<<<<<<< ours\nw\n=======\nu\n>>>>>>> theirs\n"
