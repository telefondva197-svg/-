from typing import Protocol
from .models import Task


class StorageProtocol(Protocol):
    def save_all(self, tasks: list[Task]) -> bool: ...
    def load_all(self) -> list[Task]: ...
