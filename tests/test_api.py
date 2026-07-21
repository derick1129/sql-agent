import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "database_connected" in data


def test_schema_endpoint():
    response = client.get("/schema")
    assert response.status_code == 200
    data = response.json()
    assert "table_names" in data
    assert "tables" in data


def test_history_and_clear_endpoints():
    session_id = "test_session_123"

    # Get empty history
    res1 = client.get(f"/history?session_id={session_id}")
    assert res1.status_code == 200
    assert res1.json()["session_id"] == session_id
    assert res1.json()["history"] == []

    # Clear history
    res2 = client.delete(f"/history?session_id={session_id}")
    assert res2.status_code == 200
    assert res2.json()["message"] == "History cleared successfully."


def test_chat_endpoint_valid_question():
    payload = {
        "message": "What were Q2 sales?",
        "session_id": "test_chat_session"
    }
    response = client.post("/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert len(data["answer"]) > 0


def test_chat_endpoint_empty_message():
    payload = {"message": "   "}
    response = client.post("/chat", json=payload)
    assert response.status_code == 400
