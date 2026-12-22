from .stubs import TaskManagerStub


def main() -> None:
    manager = TaskManagerStub()
    print("Все задачи:")
    for task in manager.get_all():
        print(f"#{task.id}: {task.title} | priority={task.priority.name} | tags={task.tags}")
    print("Фильтр по тегу 'учёба':", manager.filter_by_tag("учёба"))


if __name__ == "__main__":
    main()
