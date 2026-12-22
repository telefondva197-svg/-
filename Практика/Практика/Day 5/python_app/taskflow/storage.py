"""JSON-хранилище с атомарной записью и резервной копией."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any

from .contracts import StorageProtocol
from .exceptions import StorageError
from .models import Task


class JsonStorage:
    def __init__(self, filepath: str | Path) -> None:
        self.path = Path(filepath)

    def save_all(self, tasks: list[Task]) -> bool:
        """Сохраняет задачи; старый файл предварительно копируется в tasks.bak."""
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            if self.path.exists():
                self._create_backup()

            payload = [task.to_dict() for task in tasks]
            temp_path: Path | None = None
            try:
                with tempfile.NamedTemporaryFile(
                    mode="w", encoding="utf-8", newline="\n",
                    dir=self.path.parent, prefix=f".{self.path.name}.",
                    suffix=".tmp", delete=False,
                ) as temp_file:
                    temp_path = Path(temp_file.name)
                    json.dump(payload, temp_file, ensure_ascii=False, indent=2)
                    temp_file.write("\n")
                    temp_file.flush()
                    os.fsync(temp_file.fileno())
                os.replace(temp_path, self.path)
            finally:
                if temp_path is not None and temp_path.exists():
                    temp_path.unlink(missing_ok=True)
            return True
        except (OSError, TypeError, ValueError) as err:
            raise StorageError(f"Ошибка записи файла '{self.path}': {err}") from err

    def load_all(self) -> list[Task]:
        """Возвращает пустой список, если файла ещё нет; битые данные — StorageError."""
        if not self.path.exists():
            return []
        try:
            raw: Any = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(raw, list):
                raise ValueError("корневое значение JSON должно быть списком")
            tasks: list[Task] = []
            for index, item in enumerate(raw):
                if not isinstance(item, dict):
                    raise ValueError(f"элемент {index} должен быть объектом")
                task_id = item.get("id")
                title = item.get("title")
                priority = item.get("priority")
                is_done = item.get("is_done", False)
                tags = item.get("tags", [])
                if (not isinstance(task_id, int) or isinstance(task_id, bool)
                        or not isinstance(title, str)
                        or not isinstance(priority, int) or isinstance(priority, bool)
                        or not isinstance(is_done, bool)
                        or not isinstance(tags, list)
                        or not all(isinstance(tag, str) for tag in tags)):
                    raise ValueError(f"неверные типы полей в элементе {index}")
                tasks.append(Task(task_id, title, priority, is_done, tags))
            return tasks
        except (OSError, UnicodeError, json.JSONDecodeError, ValueError, TypeError) as err:
            raise StorageError(f"Файл '{self.path}' повреждён или недоступен: {err}") from err

    def _create_backup(self) -> None:
        backup_path = self.path.with_name("tasks.bak")
        temp_backup: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                dir=self.path.parent, prefix=".tasks.bak.", suffix=".tmp", delete=False
            ) as handle:
                temp_backup = Path(handle.name)
            shutil.copy2(self.path, temp_backup)
            os.replace(temp_backup, backup_path)
        finally:
            if temp_backup is not None:
                temp_backup.unlink(missing_ok=True)


_storage_contract: StorageProtocol = JsonStorage("data/tasks.json")
