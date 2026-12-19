#!/usr/bin/env bash
# Скрипт розгортання Study Notes API у Docker.
#   ./run.sh db      - запустити тільки PostgreSQL у контейнері (для API на хості)
#   ./run.sh up      - запустити БД + зібрати образ API та запустити його в контейнері
#   ./run.sh status  - стан контейнерів, volume та мережі
#   ./run.sh down    - видалити контейнери (volume з даними ЗАЛИШАЄТЬСЯ)
#   ./run.sh logs    - логи контейнера API
set -e
export MSYS_NO_PATHCONV=1   # щоб Git Bash на Windows не псував шляхи типу /var/lib/...
cd "$(dirname "$0")"

NET=notes-net
VOLUME=notes-pgdata
DB=notes-db
API=notes-api
IMAGE=notes-api:1.0

start_db() {
    docker network inspect "$NET" >/dev/null 2>&1 || docker network create "$NET"
    docker volume inspect "$VOLUME" >/dev/null 2>&1 || docker volume create "$VOLUME"

    if docker ps -a --format '{{.Names}}' | grep -qx "$DB"; then
        docker start "$DB" >/dev/null
        echo "Контейнер $DB вже існує - запущено."
    else
        docker run -d --name "$DB" --network "$NET" \
            -e POSTGRES_DB=notes -e POSTGRES_USER=notes -e POSTGRES_PASSWORD=notes \
            -v "$VOLUME":/var/lib/postgresql/data \
            -p 5433:5432 \
            postgres:16-alpine
        echo "Створено контейнер $DB (дані у volume $VOLUME)."
    fi

    echo -n "Чекаю, поки PostgreSQL буде готовий"
    until docker exec "$DB" pg_isready -h 127.0.0.1 -U notes -d notes >/dev/null 2>&1; do
        echo -n "."; sleep 1
    done
    echo " готово. БД доступна з хоста на localhost:5433"
}

start_api() {
    docker build -t "$IMAGE" ./api
    docker rm -f "$API" >/dev/null 2>&1 || true
    docker run -d --name "$API" --network "$NET" \
        -e DB_HOST="$DB" -e DB_PORT=5432 -e RUN_PLACE=container \
        -p 5000:5000 \
        "$IMAGE"
    sleep 3
    echo "API запущено в контейнері: http://localhost:5000/notes"
}

case "$1" in
    db)     start_db ;;
    up)     start_db; start_api ;;
    status) docker ps -a --filter "name=notes-"
            docker volume ls --filter "name=$VOLUME"
            docker network ls --filter "name=$NET" ;;
    down)   docker stop "$API" "$DB" >/dev/null 2>&1 || true
            docker rm "$API" "$DB" >/dev/null 2>&1 || true
            echo "Контейнери видалено. Volume $VOLUME з даними залишився." ;;
    logs)   docker logs "$API" ;;
    *)      echo "Використання: ./run.sh {db|up|status|down|logs}"; exit 1 ;;
esac
