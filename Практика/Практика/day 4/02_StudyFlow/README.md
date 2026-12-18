# StudyFlow — учебное приложение

Реализовано по практическому руководству: FastAPI + SQLite + SQLAlchemy, CRUD задач, веб-интерфейс, журналирование, тесты. Добавлены самостоятельные улучшения уровня B/C: фильтр по статусу и приоритету, поиск, статистика, защита от названия из пробелов, редактирование задачи и подтверждение удаления.

## Запуск Windows
```bat
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```
Открой http://127.0.0.1:8000 и документацию http://127.0.0.1:8000/docs.

## Проверка
```bat
python -m pytest -v
```
База `studyflow.db` и журнал `studyflow.log` создаются в корне проекта.
