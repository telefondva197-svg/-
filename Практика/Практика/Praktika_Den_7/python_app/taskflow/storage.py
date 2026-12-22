import json
from pathlib import Path
from typing import Protocol
from .exceptions import StorageError


class IStorage(Protocol):
    def load_all(self) -> list[dict]: ...
    def save_all(self, tasks: list[dict]) -> None: ...


class JsonStorage:
    def __init__(self, path: str | Path):
        self.path = Path(path)

    def load_all(self) -> list[dict]:
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, list):
                raise ValueError("Корень JSON должен быть списком")
            return data
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            raise StorageError(f"Не удалось прочитать хранилище: {exc}") from exc

    def save_all(self, tasks: list[dict]) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp_path = self.path.with_suffix(self.path.suffix + ".tmp")
            temp_path.write_text(
                json.dumps(tasks, ensure_ascii=False, indent=2),
                encoding="utf-8"
            )
            temp_path.replace(self.path)
        except OSError as exc:
            raise StorageError(f"Не удалось сохранить задачи: {exc}") from exc
