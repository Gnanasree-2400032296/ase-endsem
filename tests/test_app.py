
import sqlite3
import pytest
import app as tracker

@pytest.fixture
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"

    def test_db():
        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        return conn

    monkeypatch.setattr(tracker, "get_db", test_db)

    conn = test_db()
    conn.execute("""
        CREATE TABLE assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending'
        )
    """)
    conn.commit()
    conn.close()

    tracker.app.config["TESTING"] = True

    with tracker.app.test_client() as client:
        yield client

def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200

def test_add_assignment(client):
    response = client.post(
        "/add",
        data={"title": "Python Assignment"}
    )

    assert response.status_code == 302

    response = client.get("/")
    assert b"Python Assignment" in response.data

def test_update_status(client):
    client.post("/add", data={"title": "Math Assignment"})

    response = client.post(
        "/update/1",
        data={"status": "Completed"}
    )

    assert response.status_code == 302

    response = client.get("/")
    assert b"Completed" in response.data

def test_invalid_status(client):
    client.post("/add", data={"title": "Test Assignment"})

    response = client.post(
        "/update/1",
        data={"status": "Invalid"}
    )

    assert response.status_code == 400
