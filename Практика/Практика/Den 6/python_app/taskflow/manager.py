from copy import deepcopy
from .exceptions import ValidationError, TaskNotFoundError


class TaskManager:
    """Бизнес-логика не создает хранилище или логгер самостоятельно."""

    def __init__(self, storage, bus):
        self._storage = storage
        self._bus = bus
        self._tasks = self._storage.load_all()
        self._next_id = max((int(t.get("id", 0)) for t in self._tasks), default=0) + 1
        self._bus.subscribe("task_added", self._autosave)
        self._bus.subscribe("task_completed", self._autosave)
        self._bus.subscribe("task_deleted", self._autosave)

    def _autosave(self, _payload):
        self._storage.save_all(deepcopy(self._tasks))

    @staticmethod
    def _validate_title(title):
        if not isinstance(title, str) or len(title.strip()) < 2:
            raise ValidationError("Название должно содержать минимум 2 символа")
        return title.strip()

    @staticmethod
    def _validate_priority(priority):
        if isinstance(priority, bool) or not isinstance(priority, int) or priority not in (1, 2, 3):
            raise ValidationError("Приоритет должен быть числом 1, 2 или 3")

    def add_task(self, title, priority=2):
        title = self._validate_title(title)
        self._validate_priority(priority)
        task = {"id": self._next_id, "title": title, "priority": priority, "done": False}
        self._next_id += 1
        self._tasks.append(task)
        self._bus.emit("task_added", deepcopy(task))
        return deepcopy(task)

    def list_tasks(self, status="all"):
        if status not in ("all", "open", "done"):
            raise ValidationError("Фильтр должен быть: all, open или done")
        return [deepcopy(t) for t in self._tasks
                if status == "all" or (status == "done" and t["done"])
                or (status == "open" and not t["done"])]

    def complete_task(self, task_id):
        task = self._find(task_id)
        if task["done"]:
            return deepcopy(task)
        task["done"] = True
        self._bus.emit("task_completed", deepcopy(task))
        return deepcopy(task)

    def delete_task(self, task_id):
        task = self._find(task_id)
        self._tasks.remove(task)
        self._bus.emit("task_deleted", deepcopy(task))
        return deepcopy(task)

    def stats(self):
        total = len(self._tasks)
        done = sum(1 for task in self._tasks if task["done"])
        return {"total": total, "done": done, "open": total - done}

    def _find(self, task_id):
        if isinstance(task_id, bool) or not isinstance(task_id, int) or task_id <= 0:
            raise ValidationError("ID должен быть положительным целым числом")
        for task in self._tasks:
            if task["id"] == task_id:
                return task
        raise TaskNotFoundError(f"Задача с ID {task_id} не найдена")
