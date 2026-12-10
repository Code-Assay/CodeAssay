from src.solution import MemDB


def test_rule03_delete_returns_an_int():
    """Rule 3: delete(table, **filters)->int"""
    db = MemDB()
    db.insert("pets", {"kind": "cat", "age": 3})
    db.insert("pets", {"kind": "dog", "age": 5})
    assert isinstance(db.delete("pets", kind="cat"), int)
    assert isinstance(db.delete("pets", kind="fish"), int)


def test_rule04_worked_example():
    '''Rule 4: Example: db=MemDB(); db.insert("t", {"x":1}); db.find("t", x=1) -> [{"x":1}]'''
    db = MemDB()
    db.insert("t", {"x": 1})
    assert db.find("t", x=1) == [{"x": 1}]
