import shlex
from .exceptions import TaskFlowError


class CLIController:
    def __init__(self, manager, input_fn=input, output_fn=print):
        self.manager = manager
        self.input = input_fn
        self.output = output_fn

    def execute(self, line):
        try:
            parts = shlex.split(line)
            if not parts:
                return True
            command, *args = parts
            if command == "exit":
                return False
            if command == "add":
                if not args:
                    raise ValueError("Использование: add Название [приоритет]")
                priority = int(args[-1]) if len(args) > 1 and args[-1].isdigit() else 2
                title_parts = args[:-1] if len(args) > 1 and args[-1].isdigit() else args
                task = self.manager.add_task(" ".join(title_parts), priority)
                self.output(f"Добавлена задача #{task['id']}: {task['title']}")
            elif command == "list":
                self._print_tasks(self.manager.list_tasks())
            elif command == "done":
                task = self.manager.complete_task(self._one_id(args))
                self.output(f"Задача #{task['id']} завершена")
            elif command == "del":
                task = self.manager.delete_task(self._one_id(args))
                self.output(f"Задача #{task['id']} удалена")
            elif command == "stats":
                s = self.manager.stats()
                self.output(f"Всего: {s['total']} | Выполнено: {s['done']} | Открыто: {s['open']}")
            elif command == "filter":
                status = args[0] if args else "all"
                self._print_tasks(self.manager.list_tasks(status))
            else:
                self.output("Неизвестная команда. Доступно: add, list, done, del, stats, filter, exit")
        except (TaskFlowError, ValueError, IndexError) as exc:
            self.output(f"Ошибка: {exc}")
        return True

    @staticmethod
    def _one_id(args):
        if len(args) != 1:
            raise ValueError("Укажите один ID")
        return int(args[0])

    def _print_tasks(self, tasks):
        if not tasks:
            self.output("Список задач пуст")
            return
        self.output("ID | Статус | Приоритет | Название")
        self.output("-" * 48)
        for t in tasks:
            status = "готово" if t["done"] else "открыта"
            self.output(f"{t['id']} | {status} | {t['priority']} | {t['title']}")

    def run(self):
        self.output("TaskFlow. Введите help для списка команд или exit для выхода.")
        while True:
            try:
                line = self.input("taskflow> ")
            except (EOFError, KeyboardInterrupt):
                self.output("")
                break
            if line.strip() == "help":
                self.output("add Название [1-3], list, done ID, del ID, stats, filter [open|done|all], exit")
                continue
            if not self.execute(line):
                break
