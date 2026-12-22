import json
from taskflow.events import EventBus
from taskflow.storage import JsonStorage
from taskflow.manager import TaskManager


def test_json_storage_round_trip(tmp_path):
    path = tmp_path / "tasks.json"
    bus = EventBus()
    manager = TaskManager(JsonStorage(path), bus)
    task = manager.add_task("Integration task", 3)
    manager.complete_task(task["id"])
    loaded = JsonStorage(path).load_all()
    assert loaded == [{"id": 1, "title": "Integration task", "priority": 3, "done": True}]


def test_corrupted_json_raises_storage_error(tmp_path):
    from taskflow.exceptions import StorageError
    path = tmp_path / "broken.json"
    path.write_text("{bad json", encoding="utf-8")
    try:
        JsonStorage(path).load_all()
        assert False, "Ожидалась StorageError"
    except StorageError:
        pass
