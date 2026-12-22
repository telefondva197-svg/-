"""Типизированные модели для учебного проекта TaskFlow."""
from dataclasses import dataclass, field
from enum import Enum, IntEnum


class Priority(IntEnum):
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4


class TaskStatus(str, Enum):
    OPEN = "open"
    DONE = "done"


@dataclass(slots=True)
class Task:
    id: int
    title: str
    priority: Priority = Priority.NORMAL
    is_done: bool = False
    tags: list[str] = field(default_factory=list)

    @property
    def status(self) -> TaskStatus:
        """Статус вычисляется из is_done, чтобы не дублировать состояние."""
        return TaskStatus.DONE if self.is_done else TaskStatus.OPEN
