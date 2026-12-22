# День 2 — Контракты и проектирование интерфейсов

Самостоятельный учебный проект по заданию из PDF «День 2. Контракты и проектирование интерфейсов».
Python- и C++-реализации находятся в отдельных каталогах. Проект не зависит от папки Дня 5.

## Состав

- `python_app/taskflow/models.py` — типизированная модель `Task`, перечисления приоритета и статуса.
- `python_app/taskflow/contracts.py` — контракты `IStorage` и `ITaskManager` через `Protocol`.
- `python_app/taskflow/stubs.py` — заглушка менеджера с тестовыми данными.
- `cpp_app/include/` и `cpp_app/src/` — те же модели и абстрактные интерфейсы на C++17, плюс заглушки.
- `docs/contracts_spec.md` — спецификация контрактов.

В модель добавлено поле `tags`, а в контракт менеджера — `filter_by_tag(tag)`, как требуется в домашнем задании PDF.

## Запуск Python

Из каталога `python_app`:

```bash
python -m unittest discover -s tests -v
python -m taskflow.demo
```

Проверка типов (необязательно, требуется установить mypy):

```bash
python -m pip install mypy
mypy taskflow
```

## Сборка C++

Из каталога `cpp_app`:

```bash
cmake -S . -B build
cmake --build build
./build/contracts_demo
```

Требуется компилятор с поддержкой C++17 и CMake.
