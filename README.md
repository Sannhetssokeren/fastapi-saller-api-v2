Проект: API для продавцов (FastAPI) - Часть 2

01. Описание
Этот проект расширяет предыдущую работу с FastAPI.
- Добавлено кэширование API-методов с использованием Redis.
- Реализован эндпоинт `/statistics/` для запроса отправки отчета.
- Реализована фоновая задача для сбора статистики и отправки её на почту.
- Используется FastAPI, SQLAlchemy ORM, Redis, APScheduler, aiosmtplib.

02. Структура файлов
- `database_config.py`: Конфигурация подключения к БД (engine, SessionLocal, Base, get_db).
- `models.py`: ORM-модели `Saller` и `AbstractBaseModel`.
- `schemas.py`: Pydantic-схемы `SallerBase`, `SallerCreate`, `SallerUpdate`, `SallerResponse`.
- `crud.py`: Функции для работы с БД (CRUD).
- `background_tasks.py`: Функции для фоновой задачи и отправки почты, инициализация APScheduler.
- `main.py`: FastAPI приложение с кэшированием, новым эндпоинтом `/statistics/`, интеграцией жизненного цикла.
- `README.md`: Описание проекта.

03. Запуск
Для запуска API необходим Python 3.x, установленные библиотеки `FastAPI`, `SQLAlchemy`, `Pydantic`, `Redis`, `APScheduler`, `aiosmtplib`, `uvicorn`.

04.Запуск сервера:
1. Откройте терминал в папке проекта.
2. Запустите сервер uvicorn:
```bash
uvicorn main:app --reload
```
3. Сервер запустится по адресу http://127.0.0.1:8000.

05. Использование API
После запуска сервера вы можете:

Перейти по адресу http://127.0.0.1:8000/docs для интерактивной документации (Swagger UI).
Использовать curl или другие HTTP-клиенты для вызова методов.
Примеры вызовов (предполагая, что сервер запущен на http://127.0.0.1:8000):
1. Получить всех продавцов (с кэшированием):

`GET /sallers`
Пример: curl http://127.0.0.1:8000/sallers
Результат будет кэширован на 5 минут.
2. Получить продавца по ID (с кэшированием):

`GET /sallers/1/`
Пример: curl http://127.0.0.1:8000/sallers/1/
Результат будет кэширован на 5 минут.
3. Обновить продавца по ID (инвалидация кэша):

`PUT /sallers/1/update`
Тело запроса (JSON): {"name": "НовоеИмя", "contact_info": "НовыйКонтакт"}
Пример: curl -X PUT http://127.0.0.1:8000/sallers/1/update -H "Content-Type: application/json" -d '{"name": "НовоеИмя", "contact_info": "НовыйКонтакт"}'
Кэш для /sallers будет инвалидирован.
4. Запросить отправку статистики:

`POST /statistics/?email=user@example.com`
Пример: curl -X POST "http://127.0.0.1:8000/statistics/?email=test@example.com"
Запустит фоновую задачу по сбору и отправке отчета на указанный email.
5. Создать нового продавца (инвалидация кэша):

`POST /sallers`
Тело запроса (JSON): {"name": "Имя", "contact_info": "Контакт"}
Пример: curl -X POST http://127.0.0.1:8000/sallers -H "Content-Type: application/json" -d '{"name": "Тест", "contact_info": "ТестКонтакт"}'
Кэш для /sallers будет инвалидирован.
6. Удалить продавца по ID (инвалидация кэша):

`DELETE /sallers/1/`
Пример: curl -X DELETE http://127.0.0.1:8000/sallers/1/
Кэш для /sallers и /sallers/{id} будет инвалидирован.
Настройка отправки почты
Откройте background_tasks.py.
Замените SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD на действительные учетные данные вашего SMTP-сервера.
Убедитесь, что ваш SMTP-сервер разрешает отправку писем с использованием указанных учетных данных.

Установка зависимостей:
```bash
pip install fastapi sqlalchemy pydantic redis APScheduler aiosmtplib uvicorn
```
