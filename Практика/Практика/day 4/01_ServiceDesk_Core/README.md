# ServiceDesk Core

Модульный монолит REST API по техническому заданию. Реализованы ядро с async SQLAlchemy и EventBus, пользователи/JWT/роли, заявки и комментарии, SLA-дедлайны, журнал уведомлений, Swagger/ReDoc и тесты.

## Запуск Windows
```bat
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
copy .env.example .env
python -m uvicorn app.main:app --reload
```
Swagger: http://127.0.0.1:8000/docs · ReDoc: http://127.0.0.1:8000/redoc

## Основной сценарий
1. POST `/api/users/register` — создать клиента (`email`, `password` от 8 символов, `full_name`).
2. POST `/api/users/login` — получить JWT.
3. Нажать Authorize в Swagger и ввести `Bearer <access_token>`.
4. POST `/api/tickets` — создать заявку от имени client. Для `high` SLA автоматически создаётся на 2 часа.
5. Смена статуса agent/admin вызывает журнал уведомлений.
6. Администратор может назначать исполнителя и запускать POST `/api/sla/check` для проверки просрочки.

Регистрация создаёт только роль `client`. Для первого локального учебного администратора/исполнителя назначьте роль вручную в БД либо добавьте безопасный административный bootstrap перед развёртыванием.

## Тесты
```bat
python -m pytest -v
```

## Примечания
SQLite используется по умолчанию для простого локального запуска; PostgreSQL поддерживается заменой `DATABASE_URL` в `.env` на `postgresql+asyncpg://...` и установкой драйвера asyncpg. Для production задайте длинный случайный JWT_SECRET и используйте миграции БД.
