from pathlib import Path
from .models import Task
from .storage import JsonStorage


def main() -> None:
    storage = JsonStorage(Path("data") / "tasks.json")
    tasks = [
        Task(1, "Проверить сериализацию", 3, False, ["практика", "JSON"]),
        Task(2, "Сохранить отчёт", 2, True, ["учёба"]),
        Task(3, "Проверить кириллицу: ёжик", 1, False, ["тест"]),
    ]
    storage.save_all(tasks)
    restored = storage.load_all()
    print(f"Сохранено и восстановлено задач: {len(restored)}")
    for task in restored:
        print(task)


if __name__ == "__main__":
    main()
