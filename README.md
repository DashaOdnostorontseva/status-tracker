# Status-tracker

FastAPI-сервис для управления тендерами и их статусами.

## Модели

- **`tenders`** — `id (UUID)`, `title`, `description`, `status (enum)`, `created_at`, `updated_at`.
- **`tender_status_history`** — `id`, `tender_id (FK с CASCADE)`, `old_status`, `new_status`,
  `changed_by`, `reason`, `changed_at`.

## Переходы статусов

| Из статуса | Разрешенные переходы   |
|------------|------------------------|
| `DRAFT`    | `ACTIVE`               |
| `ACTIVE`   | `ACTIVE`, `WON`, `LOST`|
| `WON`      | — (терминальный)       |
| `LOST`     | — (терминальный)       |

Нарушение правил возвращает `HTTP 400` с описанием недопустимого перехода.

## Транзакционность

Изменение статуса тендера и запись в историю выполняются в единой ACID-транзакции:
если запись в историю падает с ошибкой, изменение статуса откатывается (`rollback`).

## Старт сервиса

### Docker

```bash
docker compose up --build
```

Контейнер `web` при старте автоматически прогоняет миграции: `alembic upgrade head`.

### Локально

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # укажите доступ к Postgres в DATABASE_URL
alembic upgrade head
uvicorn src.main:app --reload
```

## Swagger

После старта: http://localhost:8000/docs

## Использование

### 1. Создать тендер

```bash
curl -X POST http://localhost:8000/api/v1/tenders \
  -H "Content-Type: application/json" \
  -d '{
        "title": "Поставка серверов",
        "description": "Закупка 10 серверных стоек",
        "changed_by": "user-1"
      }'
```

**Ответ `201 Created`** — тендер создается в статусе `DRAFT`, в той же транзакции пишется
первая запись истории: `old_status=null`, `new_status=DRAFT`, `reason="Создание тендера"`.

### 2. Перевести `DRAFT` → `ACTIVE`

```bash
curl -X PATCH http://localhost:8000/api/v1/tenders/<tender_id>/status \
  -H "Content-Type: application/json" \
  -d '{"new_status": "ACTIVE", "changed_by": "user-1", "reason": "Тендер опубликован"}'
```

### 3. Перевести `ACTIVE` → `WON`

```bash
curl -X PATCH http://localhost:8000/api/v1/tenders/<tender_id>/status \
  -H "Content-Type: application/json" \
  -d '{"new_status": "WON", "changed_by": "user-1", "reason": "Победили"}'
```

### 4. Ошибка: недопустимый переход `DRAFT` → `WON`

```bash
curl -X PATCH http://localhost:8000/api/v1/tenders/<tender_id>/status \
  -H "Content-Type: application/json" \
  -d '{"new_status": "WON", "changed_by": "user-1", "reason": "Тест"}'
```

**Ответ `400 Bad Request`**:

```json
{"detail": "Недопустимый переход статуса: DRAFT -> WON"}
```

### 5. Ошибка: переход из терминального статуса `WON`

```bash
curl -X PATCH http://localhost:8000/api/v1/tenders/<tender_id>/status \
  -H "Content-Type: application/json" \
  -d '{"new_status": "ACTIVE", "changed_by": "user-1", "reason": "Откат"}'
```

**Ответ `400 Bad Request`**:

```json
{"detail": "Недопустимый переход статуса: WON -> ACTIVE"}
```

## Конфигурация

Все параметры задаются через переменные окружения или файл `.env`
(см. `.env.example`)

## Структура

```
src/
├── main.py            # Точка входа в FastAPI-приложение
├── exceptions.py      # Исключения
├── core/
│   ├── config.py      # Настройки (pydantic-settings)
│   └── db.py          # Async engine, AsyncSession, Base
├── models/
│   └── tender.py      # Tender, TenderStatusHistory, TenderStatus (enum)
├── schemas/
│   └── tender.py      # Pydantic-модели входа/выхода
├── services/
│   └── tender_service.py  # бизнес-логика и state-machine
└── api/
    └── v1/
        └── tenders.py # POST /api/v1/tenders, PATCH /api/v1/tenders/{id}/status
```

## Логирование

Установите `DEBUG=True`, чтобы видеть логи работы с БД

## Что можно добавить (в планах)

- **Брокер сообщений**: можно добавить отправку Email-уведомлений, push-нотификаций. При смене статуса тендера сервис будет публиковать событие в брокер, а воркеры будут асинхронно обрабатывать его.
- **Гарантия доставки сообщений**: сохранять события в техническую таблицу БД в той же транзакции, что и смену статуса, чтобы фоновый воркер отправлял их в брокер без риска потери из-за сбоев сети.
- **Кэширование данных**: внедрить Redis для сохранения списков активных тендеров в кэш, чтобы снизить нагрузку на основную базу данных при частых запросах на чтение.
- **Ограничение частоты запросов**: добавить Middleware для лимитирования количества запросов с одного IP-адреса, чтобы защитить сервис от DDoS-атак и автоматического парсинга.