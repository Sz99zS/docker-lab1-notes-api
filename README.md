# Study Notes API — Docker

Практичний проект №1 «Контейнеризація додатку» (середній рівень).

REST API для нотаток студента (Python/Flask) + PostgreSQL у Docker-контейнері.
Дані БД зберігаються в іменованому volume `notes-pgdata`, тому вони залишаються
після видалення та повторного створення контейнера.

| Endpoint            | Метод  | Опис |
|---------------------|--------|------|
| `/health`           | GET    | стан API, де він запущений (host/container), кількість нотаток |
| `/notes`            | GET    | список усіх нотаток |
| `/notes`            | POST   | додати нотатку `{"subject": "...", "text": "..."}` |
| `/notes/<id>`       | GET    | одна нотатка |
| `/notes/<id>`       | DELETE | видалити нотатку |

## Структура

```
api/app.py            код API
api/requirements.txt  залежності (flask, psycopg)
api/Dockerfile        образ API
run.sh                bash-скрипт розгортання
```

## Запуск

1. API на хості + БД у контейнері:
```
./run.sh db
cd api
python -m venv .venv && source .venv/Scripts/activate   # Linux: .venv/bin/activate
pip install -r requirements.txt
python app.py                                           # http://localhost:5000/notes
```

2. API і БД у контейнерах (спільна мережа `notes-net`):
```
./run.sh up        # http://localhost:5000/notes
./run.sh status
./run.sh logs
./run.sh down      # контейнери видаляються, volume залишається
```

Приклад запиту:
```
curl -X POST http://localhost:5000/notes -H "Content-Type: application/json" \
     -d '{"subject": "DevOps", "text": "Docker volume keeps data"}'
```
