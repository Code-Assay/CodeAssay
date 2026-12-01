import csv
import os


def _check_header(header) -> None:
    if not isinstance(header, list) or not header:
        raise ValueError("header must be a non-empty list")
    if any(not isinstance(h, str) or not h for h in header):
        raise ValueError("header entries must be non-empty strings")
    if len(set(header)) != len(header):
        raise ValueError("header entries must be unique")


def append_rows(path: str, header: list, rows: list) -> int:
    _check_header(header)
    for row in rows:
        if not isinstance(row, list) or len(row) != len(header):
            raise ValueError("every row must be a list with one cell per header entry")
    exists = os.path.exists(path)
    if exists:
        with open(path, "r", newline="", encoding="utf-8") as fh:
            first = next(csv.reader(fh), None)
        if first != header:
            raise ValueError(f"header mismatch in {path}")
    needs_terminator = False
    if exists:
        with open(path, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            if fh.tell() > 0:
                fh.seek(-1, os.SEEK_END)
                needs_terminator = fh.read(1) != b"\n"
    with open(path, "a", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        if not exists:
            writer.writerow(header)
        elif needs_terminator and rows:
            fh.write("\r\n")
        for row in rows:
            writer.writerow([str(cell) for cell in row])
    return len(rows)


def read_rows(path: str) -> list:
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    with open(path, "r", newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader, None)
        if header is None:
            return []
        return [dict(zip(header, row)) for row in reader]
