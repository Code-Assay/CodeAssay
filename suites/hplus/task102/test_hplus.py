from src.solution import Observer, Subject


class PlainObserver(Observer):
    def update(self, event, data):
        pass


def test_rule01_worked_example():
    """Rule 1: Example: s=Subject(); s.attach(obs); s.notify("change", 42)"""
    obs = PlainObserver()
    s = Subject()
    s.attach(obs)
    s.notify("change", 42)
