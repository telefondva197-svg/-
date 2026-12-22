"""Демонстрационные заглушки; бизнес-логика намеренно не реализована."""
from .contracts import ITaskManager
from .models import Priority, Task


class TaskManagerStub:
    """Возвращает предсказуемые фиктивные данные для проверки интерфейса."""

    def __init__(self) -> None:
        self._sample = [
            Task(1, "Подготовить отчёт", Priority.HIGH, False, ["учёба", "важное"]),
            Task(2, "Отправить письмо", Priority.NORMAL, True, ["работа"]),
        ]

    def create_task(
        self, title: str, priority: Priority = Priority.NORMAL,
        tags: list[str] | None = None,
    ) -> Task:
        return Task(999, title, priority, False, list(tags or []))

    def get_by_id(self, task_id: int) -> Task | None:
        return next((task for task in self._sample if task.id == task_id), None)

    def get_all(self) -> list[Task]:
        return list(self._sample)

    def update_task(self, task: Task) -> Task | None:
        return task if self.get_by_id(task.id) is not None else None

    def delete_task(self, task_id: int) -> bool:
        return self.get_by_id(task_id) is not None

    def filter_by_tag(self, tag: str) -> list[Task]:
        return [task for task in self._sample if tag in task.tags]


# Проверка совместимости структуры класса с контрактом (статический анализатор типов).
_manager_contract: ITaskManager = TaskManagerStub()
