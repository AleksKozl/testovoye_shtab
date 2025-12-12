# Task Manager API

REST API для управления задачами с поддержкой:
- полнотекстового поиска через **Elasticsearch**
- фоновых задач через **Celery + Redis**
- автоматической отправки уведомлений о дедлайнах
- разграничения прав доступа


## Для ручного тестирования можно воспользоваться таким путем:

## Поднять контейнеры
```
docker-compose up --build
```
- соберёт контейнеры
- поднимет PostgreSQL, Redis, Elasticsearch
- запустит web / celery / celery-beat сервисы

## Запуск команды на создание пользователей
```
docker-compose exec web poetry run python src/manage.py create_test_users
```

## В проекте есть коллекция Postman:
shtab.postman_collection.json
- Импортируйте коллекцию в Postman
- Замените IP-адрес на адрес своего сервера или localhost
- Выполняйте запросы по порядку в коллекции. В первых трех пользователи получают токены, которые нужны в последующих.

## Celery
После создания задач можно запустить ежедневную digest-задачу вручную:
```
docker-compose exec web poetry run python src/manage.py shell
>>> from tasks.tasks import send_deadline_digest
>>> send_deadline_digest()
```
В консоли появится вывод имитирующий отправку email.

## Тесты
В проекте настроены pre-commit хуки, можно запустить тесты через них вместе с ruff и mypy:
```
pre-commit run --all-files
```

Или через poetry:
```
poetry run pytest -v
```