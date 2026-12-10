import csv

import pytest
from src.solution import csv_filter


def _write_csv(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def test_rule04_missing_column_raises_key_error(tmp_path):
    """Rule 4: Raises KeyError if column not in header"""
    inp = tmp_path / "cities.csv"
    out = tmp_path / "result.csv"
    _write_csv(inp, ["id", "city"], [])
    with pytest.raises(KeyError):
        csv_filter(str(inp), str(out), "country", "FI")

    inp2 = tmp_path / "people.csv"
    out2 = tmp_path / "result2.csv"
    _write_csv(inp2, ["id", "city"], [["1", "Oslo"], ["2", "Turku"]])
    with pytest.raises(KeyError):
        csv_filter(str(inp2), str(out2), "country", "FI")


def test_rule05_worked_example(tmp_path, monkeypatch):
    '''Rule 5: Example: csv_filter("data.csv", "out.csv", "status", "active") -> 5'''
    monkeypatch.chdir(tmp_path)
    _write_csv(
        "data.csv",
        ["name", "status"],
        [
            ["ann", "active"],
            ["bo", "inactive"],
            ["cy", "active"],
            ["di", "active"],
            ["ed", "pending"],
            ["fay", "active"],
            ["gus", "active"],
        ],
    )
    assert csv_filter("data.csv", "out.csv", "status", "active") == 5
