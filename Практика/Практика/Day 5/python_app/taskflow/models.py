"""Модель задачи для независимой реализации Дня 5."""
from dataclasses import asdict, dataclass, field


@dataclass(slots=True)
class Task:
    id: int
    title: str
    priority: int
    is_done: bool = False
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return asdict(self)
