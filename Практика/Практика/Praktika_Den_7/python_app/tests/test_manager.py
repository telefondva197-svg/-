import pytest
from taskflow.events import EventBus
from taskflow.manager import TaskManager
from taskflow.exceptions import TaskNotFoundError, ValidationError, StorageError


class FakeStorage:
    def __init__(self, initial=None, fail_on_save=False):
        self.data = list(initial or [])
        self.fail_on_save = fail_on_save
        self.save_calls = 0
    def load_all(self): return list(self.data)
    def save_all(self, tasks):
        self.save_calls += 1
        if self.fail_on_save:
            raise StorageError("Имитация ошибки записи")
        self.data = list(tasks)


def make_manager(storage=None):
    storage = storage or FakeStorage()
    return TaskManager(storage, EventBus()), storage


def test_add_task_and_autosave():
    mgr, storage = make_manager()
    task = mgr.add_task("Write tests", 1)
    assert task["id"] == 1 and storage.data[0]["title"] == "Write tests"


def test_complete_task():
    mgr, _ = make_manager()
    task = mgr.add_task("Task")
    assert mgr.complete_task(task["id"])["done"] is True


def test_delete_task():
    mgr, _ = make_manager()
    task = mgr.add_task("Task")
    mgr.delete_task(task["id"])
    assert mgr.list_tasks() == []


def test_stats():
    mgr, _ = make_manager()
    mgr.add_task("One")
    second = mgr.add_task("Two")
    mgr.complete_task(second["id"])
    assert mgr.stats() == {"total": 2, "done": 1, "open": 1}


def test_missing_id_raises():
    mgr, _ = make_manager()
    with pytest.raises(TaskNotFoundError):
        mgr.complete_task(999)


@pytest.mark.parametrize("bad_id", [0, -5, "1", True])
def test_bad_id_raises_validation_error(bad_id):
    mgr, _ = make_manager()
    with pytest.raises(ValidationError):
        mgr.delete_task(bad_id)


def test_filter_open_and_done():
    mgr, _ = make_manager()
    a = mgr.add_task("Open")
    b = mgr.add_task("Done")
    mgr.complete_task(b["id"])
    assert [t["id"] for t in mgr.list_tasks("open")] == [a["id"]]
    assert [t["id"] for t in mgr.list_tasks("done")] == [b["id"]]


def test_empty_storage_is_supported():
    mgr, _ = make_manager()
    assert mgr.list_tasks() == []
    assert mgr.stats()["total"] == 0


def test_storage_failure_is_propagated():
    mgr, _ = make_manager(FakeStorage(fail_on_save=True))
    with pytest.raises(StorageError):
        mgr.add_task("Will fail")
