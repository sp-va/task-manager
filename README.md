# API менеджер задач

## Инструкция по локальному развертыванию
### 1. клонировать репозиторий
```bash
git clone github.com/sp-va/task-manager
cd task-manager
```

### 3. Собрать образы и запустить контейнеры:
```bash
docker compose up --build
```

### 4. Взаимодействие с API по адресу: http://localhost:8000
Swagger-документация: http://localhost:8000/docs


### 5. Запуск тестов
Для управления зависимостями используется poetry, поэтому она должна быть установлена.
```bash
poetry install
poetry run pytest
```