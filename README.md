# Task Queue System

Асинхронная система для обработки тяжелых задач с использованием **FastAPI**, **Redis**, **PostgreSQL** и **Docker**.

## Возможности

- Асинхронное API на FastAPI
- Очередь задач на Redis + RQ
- Обработка изображений (ресайз с сохранением пропорций)
- Полная контейнеризация с Docker Compose
- Сохранение результатов в PostgreSQL и на диск
- Health checks
- Volume mounting для разработки

## Быстрый старт

### Предварительные требования
- Docker и Docker Compose
- Git

### Установка и запуск

```bash
# Клонируем репозиторий
git clone https://github.com/halcyonmw/task-queue-system.git
cd task-queue-system

# Запускаем все сервисы
docker-compose up -d

# Проверяем что всё работает
curl http://localhost:8000/health
```

### Создание задачи
```bash
curl -X POST http://localhost:8000/api/v1/tasks/ \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "resize_image",
    "params": {
      "url": "https://media.istockphoto.com/id/524377084/ru/фото/вид-сбоку-ходьбы-в-бенгал.jpg?s=612x612&w=0&k=20&c=BeQVigEynQbt_hUfMlJOhYSErt9CcECRDmjE7ZiiZzE=",
      "width": 300,
      "height": 300
    }
  }'
```

#### Ответ
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "queued",
  "task_type": "resize_image",
  "created_at": "2024-01-01T12:00:00"
}
```

### Проверка статуса задачи
```bash
curl http://localhost:8000/api/v1/tasks/{task_id}
```

#### Ответ после завершения
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "result": {
    "original_size": [612, 588],
    "new_size": [300, 288],
    "saved_to": "/uploads/550e8400_300x300.jpg",
    "url": "http://localhost:8000/uploads/550e8400_300x300.jpg"
  }
}
```
## Основные эндпоинты
### `/api/v1/tasks/`

- **Метод:** `POST`
- **Описание:** Создать задачу

### `/api/v1/tasks/{id}`

- **Метод:** `GET`
- **Описание:** Получить статус задачи

### `/api/v1/tasks/`

- **Метод:** `GET`
- **Описание:** Список всех задач

### `/health`

- **Метод:** `GET`
- **Описание:** Health check сервиса

## Технологии
- FastAPI
- Redis
- RQ
- PostgreSQL
- SQLAlchemy
- Pillow
- Docker
