import os
from flask import Flask, request, abort
import mysql.connector

app = Flask(__name__)


def query(sql, params=()):
    with mysql.connector.connect(host=os.environ["DB_HOST"], database=os.environ["DB_NAME"],
                                 user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"],
                                 autocommit=True) as db:
        with db.cursor(dictionary=True) as cursor:
            cursor.execute(sql, params)
            if cursor.with_rows:
                return cursor.fetchall()
            return cursor.lastrowid or cursor.rowcount


@app.get("/api/tasks")
def tasks():
    return query("SELECT * FROM tasks ORDER BY id DESC")


@app.post("/api/tasks")
def create():
    title = request.json.get("title")
    if not isinstance(title, str) or not 1 <= len(title.strip()) <= 150:
        abort(400)
    task_id = query("INSERT INTO tasks(title) VALUES (%s)", (title.strip(),))
    return {"id": task_id}, 201


@app.patch("/api/tasks/<int:task_id>")
def update(task_id):
    done = request.json.get("done")
    if not isinstance(done, bool):
        abort(400)
    query("UPDATE tasks SET done=%s WHERE id=%s", (done, task_id))
    rows = query("SELECT * FROM tasks WHERE id=%s", (task_id,))
    if not rows:
        abort(404)
    return rows[0]


@app.delete("/api/tasks/<int:task_id>")
def remove(task_id):
    if not query("DELETE FROM tasks WHERE id=%s", (task_id,)):
        abort(404)
    return "", 204


if __name__ == "__main__":
    query("CREATE TABLE IF NOT EXISTS tasks (id INT AUTO_INCREMENT PRIMARY KEY,"
          " title VARCHAR(150) NOT NULL, done BOOLEAN NOT NULL DEFAULT FALSE)")
    app.run(host="0.0.0.0", port=int(os.environ["APP_PORT"]))
