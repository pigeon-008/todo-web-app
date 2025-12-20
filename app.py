from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import date

app = Flask(__name__)
DB_NAME = "todos.db"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL,
            due_date TEXT,
            completed INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        task = request.form["task"]
        due_date = request.form.get("date")

        conn = get_db()
        conn.execute(
            "INSERT INTO todos (task, due_date) VALUES (?, ?)",
            (task, due_date)
        )
        conn.commit()
        conn.close()
        return redirect(url_for("index"))

    conn = get_db()
    todos = conn.execute(
        "SELECT * FROM todos ORDER BY due_date IS NULL, due_date"
    ).fetchall()
    conn.close()

    return render_template(
        "index.html",
        todos=todos,
        today=str(date.today())
    )


@app.route("/complete/<int:todo_id>", methods=["POST"])
def complete(todo_id):
    conn = get_db()
    conn.execute(
        "UPDATE todos SET completed = 1 WHERE id = ?",
        (todo_id,)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


@app.route("/delete/<int:todo_id>", methods=["POST"])
def delete(todo_id):
    conn = get_db()
    conn.execute(
        "DELETE FROM todos WHERE id = ?",
        (todo_id,)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)