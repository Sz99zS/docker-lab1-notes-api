"""Study Notes API — простий REST API для нотаток студента.

Дані зберігаються в PostgreSQL. Параметри підключення беруться зі змінних
оточення, тому той самий код працює і на хості, і в контейнері.
"""
import os

import psycopg
from psycopg.rows import dict_row
from flask import Flask, jsonify, request

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5433"))
DB_NAME = os.getenv("DB_NAME", "notes")
DB_USER = os.getenv("DB_USER", "notes")
DB_PASSWORD = os.getenv("DB_PASSWORD", "notes")
RUN_PLACE = os.getenv("RUN_PLACE", "host")  # де запущено API: host або container

app = Flask(__name__)


def db():
    return psycopg.connect(host=DB_HOST, port=DB_PORT, dbname=DB_NAME,
                           user=DB_USER, password=DB_PASSWORD, row_factory=dict_row)


def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id         SERIAL PRIMARY KEY,
                subject    VARCHAR(100) NOT NULL,
                text       TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT now()
            )""")


@app.get("/health")
def health():
    with db() as conn:
        count = conn.execute("SELECT count(*) AS n FROM notes").fetchone()["n"]
    return jsonify(status="ok", run_place=RUN_PLACE, db_host=DB_HOST, notes=count)


@app.get("/notes")
def list_notes():
    with db() as conn:
        rows = conn.execute("SELECT id, subject, text, created_at::text FROM notes ORDER BY id").fetchall()
    return jsonify(rows)


@app.get("/notes/<int:note_id>")
def get_note(note_id):
    with db() as conn:
        row = conn.execute("SELECT id, subject, text, created_at::text FROM notes WHERE id = %s",
                           (note_id,)).fetchone()
    if row is None:
        return jsonify(error="note not found"), 404
    return jsonify(row)


@app.post("/notes")
def add_note():
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", "")).strip()
    text = str(data.get("text", "")).strip()
    if not subject or not text:
        return jsonify(error="fields 'subject' and 'text' are required"), 400
    with db() as conn:
        row = conn.execute("INSERT INTO notes (subject, text) VALUES (%s, %s) "
                           "RETURNING id, subject, text, created_at::text",
                           (subject, text)).fetchone()
    return jsonify(row), 201


@app.delete("/notes/<int:note_id>")
def delete_note(note_id):
    with db() as conn:
        deleted = conn.execute("DELETE FROM notes WHERE id = %s", (note_id,)).rowcount
    if not deleted:
        return jsonify(error="note not found"), 404
    return jsonify(deleted=note_id)


if __name__ == "__main__":
    init_db()
    print(f"Study Notes API ({RUN_PLACE}) -> PostgreSQL {DB_HOST}:{DB_PORT}/{DB_NAME}", flush=True)
    app.run(host="0.0.0.0", port=5000)
