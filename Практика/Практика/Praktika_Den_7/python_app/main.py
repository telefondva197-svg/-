from taskflow.events import EventBus
from taskflow.storage import JsonStorage
from taskflow.manager import TaskManager
from taskflow.cli import CLIController


def main():
    # Composition Root: конкретные зависимости собираются только здесь.
    bus = EventBus()
    storage = JsonStorage("tasks.json")
    manager = TaskManager(storage, bus)
    bus.subscribe("task_added", lambda task: print(f"[LOG] Добавлена задача #{task['id']}"))
    bus.subscribe("task_completed", lambda task: print(f"[LOG] Выполнена задача #{task['id']}"))
    bus.subscribe("task_deleted", lambda task: print(f"[LOG] Удалена задача #{task['id']}"))
    CLIController(manager).run()


if __name__ == "__main__":
    main()
