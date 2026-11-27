
from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("assignments.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending'
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def home():
    conn = get_db()
    assignments = conn.execute(
        "SELECT * FROM assignments"
    ).fetchall()
    conn.close()
    return render_template(
        "index.html", assignments=assignments
    )

@app.route("/add", methods=["POST"])
def add_assignment():
    title = request.form.get("title", "").strip()

    if title:
        conn = get_db()
        conn.execute(
            "INSERT INTO assignments (title) VALUES (?)",
            (title,)
        )
        conn.commit()
        conn.close()

    return redirect("/")

@app.route("/update/<int:id>", methods=["POST"])
def update_status(id):
    status = request.form.get("status")

    if status not in ["Pending", "In Progress", "Completed"]:
        return "Invalid status", 400

    conn = get_db()
    conn.execute(
        "UPDATE assignments SET status=? WHERE id=?",
        (status, id)
    )
    conn.commit()
    conn.close()

    return redirect("/")

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5001)
