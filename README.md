# Сервис Уведомлений (Notification Service)

Мини-сервис на **Python / FastAPI / SQLAlchemy / PostgreSQL**, предназначенный для получения событий жизненного цикла асинхронных задач (job) по HTTP и рассылки их актуального состояния подключенным клиентам по **WebSocket**.

---

## Требования
- **Docker** и **Docker Compose**
- **uv**

---

## Запуск проекта

### Локальная разработка

1. Поднимите базу данных:
   ```bash
   uv run just infra-up
   ```
2. Установите зависимости:
   ```bash
   uv sync
   ```
3. Выполните миграции:
   ```bash
   uv run alembic upgrade head
   ```
4. Запустите сервер локально:
   ```bash
   uv run just dev
   ```

### Развертка приложения

```bash
docker compose -f infra/docker/docker-compose.yml up --build -d
```

---

## Тестирование

Для валидации логики предусмотрены тесты (требуется поднятая БД postgres):
```bash
uv run just test
```

## Примеры запросов
Отправка события начала задачи
```bash
curl -X POST http://localhost:8000/events \
  -H "Content-Type: application/json" \
  -d '{
    "type": "job.started",
    "product": "import",
    "job_id": "123",
    "timestamp": "2026-03-13T10:00:00Z",
    "payload": {
      "status": "started"
    }
  }'
```

Отправка события прогресса
```bash
curl -X POST http://localhost:8000/events \
  -H "Content-Type: application/json" \
  -d '{
    "type": "job.progress",
    "product": "import",
    "job_id": "123",
    "timestamp": "2026-03-13T10:01:00Z",
    "payload": {
      "progress": 42,
      "status": "running"
    }
  }'
```

Отправка события завершения
```bash
curl -X POST http://localhost:8000/events \
  -H "Content-Type: application/json" \
  -d '{
    "type": "job.finished",
    "product": "export",
    "job_id": "123",
    "timestamp": "2026-03-13T10:05:00Z",
    "payload": {
      "status": "success",
      "download_url": "https://example.com/file.csv"
    }
  }'
```

## Планы на развитие
- **Redis Pub/Sub:** Текущая реализация хранит WebSocket-подключения в памяти (singleton `ConnectionManager`). Для масштабирования на несколько подов потребуется вынести state/broadcasting в Redis.
- **Аутентификация:** Добавление JWT/Cookie для защиты эндпоинтов WebSocket и HTTP.
