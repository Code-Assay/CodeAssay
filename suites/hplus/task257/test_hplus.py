import threading

import pytest

from src.solution import Pipeline, PipelineError, map_stage


def test_rule12_error_is_raised_only_after_every_call_has_finished():
    """Rule 12: and it does so only after every submitted call has finished and the executor has shut down [...] and by the executor being shut down before the error is raised, observed as every item of the failing stage having been processed"""
    never_set = threading.Event()
    processed = []
    lock = threading.Lock()

    def stage(item):
        if item == "a":
            raise LookupError(item)
        never_set.wait(0.3)
        with lock:
            processed.append(item)
        return item

    with pytest.raises(PipelineError):
        map_stage(stage, ["a", "b", "c", "d"], 2)
    with lock:
        seen = sorted(processed)
    assert seen == ["b", "c", "d"]


def test_rule13_map_stage_raises_value_error_for_workers_below_one():
    """Rule 13: map_stage raises ValueError when workers < 1"""
    with pytest.raises(ValueError):
        map_stage(abs, [2, -2, 5], 0)
    with pytest.raises(ValueError):
        map_stage(str, ["a", "b"], -3)


def test_rule14_map_stage_raises_type_error_for_stage_that_is_not_callable():
    """Rule 14: and TypeError when stage is not callable"""
    with pytest.raises(TypeError):
        map_stage("upper", ["a", "b"], 2)
    with pytest.raises(TypeError):
        map_stage(None, [1, 2, 3], 1)


def test_rule15_nothing_runs_when_workers_is_below_one():
    """Rule 15: both before running anything"""
    calls = []
    with pytest.raises(ValueError):
        map_stage(calls.append, [7, 8, 9], 0)
    assert calls == []
    with pytest.raises(ValueError):
        map_stage(calls.append, ["x"], -1)
    assert calls == []


def test_rule16_pipeline_init_raises_value_error_for_workers_below_one():
    """Rule 16: Pipeline.__init__ raises ValueError when workers < 1"""
    with pytest.raises(ValueError):
        Pipeline([abs, str], workers=-1)
    with pytest.raises(ValueError):
        Pipeline([len], workers=0)


def test_rule17_pipeline_init_raises_type_error_for_stage_that_is_not_callable():
    """Rule 17: and TypeError when any stage is not callable"""
    with pytest.raises(TypeError):
        Pipeline([42])
    with pytest.raises(TypeError):
        Pipeline([abs, None, str], workers=2)


def test_rule19_all_items_pass_a_stage_before_any_item_enters_the_next():
    """Rule 19: each one with map_stage over the outputs of the previous stage, so all items pass stage 0 before any item enters stage 1"""
    events = []
    lock = threading.Lock()

    def make_stage(name):
        def stage(item):
            with lock:
                events.append(name)
            return item + 1

        return stage

    stages = [make_stage("s0"), make_stage("s1"), make_stage("s2")]
    Pipeline(stages, workers=1).run([10, 20, 30])
    assert events == ["s0"] * 3 + ["s1"] * 3 + ["s2"] * 3
    events.clear()
    Pipeline(stages, workers=3).run([1, 2, 3, 4])
    assert events == ["s0"] * 4 + ["s1"] * 4 + ["s2"] * 4
