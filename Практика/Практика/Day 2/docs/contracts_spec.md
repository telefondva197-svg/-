# Спецификация контрактов TaskFlow — День 2

## Модель `Task`

| Поле | Тип | Значение / назначение |
|---|---|---|
| `id` | `int` | Идентификатор задачи |
| `title` | `str` | Название |
| `priority` | `Priority` (`1..4`) | Приоритет: LOW, NORMAL, HIGH, URGENT |
| `is_done` | `bool` | Признак выполнения, по умолчанию `False` |
| `tags` | `list[str]` | Список тегов; добавлен по домашнему заданию |

`TaskStatus` — производное перечисление `OPEN` / `DONE`, вычисляемое по `is_done`.

## Контракт `IStorage`

- `save_all(tasks) -> bool` — сохранить набор задач.
- `load_all() -> list[Task]` — загрузить набор задач.
- `find_by_id(task_id) -> Task | None` — найти задачу.
- `delete_by_id(task_id) -> bool` — удалить задачу.

## Контракт `ITaskManager`

- `create_task(title, priority, tags) -> Task`
- `get_by_id(task_id) -> Task | None`
- `get_all() -> list[Task]`
- `update_task(task) -> Task | None`
- `delete_task(task_id) -> bool`
- `filter_by_tag(tag) -> list[Task]` — добавлен по домашнему заданию.

Результаты `None` означают, что запрошенная задача не найдена. Реализация методов в этом дне представлена заглушками; алгоритмы хранения и бизнес-логика не входят в объём дня.
