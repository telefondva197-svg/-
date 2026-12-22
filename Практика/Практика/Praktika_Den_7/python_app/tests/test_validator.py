import pytest
from taskflow.events import EventBus
from taskflow.manager import TaskManager
from taskflow.exceptions import ValidationError


class FakeStorage:
    def load_all(self): return []
    def save_all(self, tasks): self.data = list(tasks)


@pytest.mark.parametrize("title", ["", " ", "a", None])
def test_invalid_titles(title):
    mgr = TaskManager(FakeStorage(), EventBus())
    with pytest.raises(ValidationError):
        mgr.add_task(title)


@pytest.mark.parametrize("priority", [0, 4, -1, "2", True, None])
def test_invalid_priorities(priority):
    mgr = TaskManager(FakeStorage(), EventBus())
    with pytest.raises(ValidationError):
        mgr.add_task("Valid title", priority)


def test_valid_title_is_trimmed():
    mgr = TaskManager(FakeStorage(), EventBus())
    assert mgr.add_task("  Read book  ")["title"] == "Read book"


def test_invalid_filter():
    mgr = TaskManager(FakeStorage(), EventBus())
    with pytest.raises(ValidationError):
        mgr.list_tasks("unknown")
