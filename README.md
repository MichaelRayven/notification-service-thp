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
   uv run just docker-up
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

## Production Ready? (Планы на развитие)
- **Redis Pub/Sub:** Текущая реализация хранит WebSocket-подключения в памяти (singleton `ConnectionManager`). Для масштабирования на несколько подов потребуется вынести state/broadcasting в Redis.
- **Аутентификация:** Добавление JWT/Cookie для защиты эндпоинтов WebSocket и HTTP.
