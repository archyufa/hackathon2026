from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
from app import app
import pytest

client = TestClient(app)

@patch('app.get_db')
def test_health(mock_get_db):
    mock_conn = MagicMock()
    mock_cur = MagicMock()
    mock_get_db.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cur
    
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "database" in data
    assert "hostname" in data

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data
    assert "endpoints" in data

@patch('app.get_db')
def test_get_users(mock_get_db):
    mock_conn = MagicMock()
    mock_cur = MagicMock()
    mock_get_db.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cur
    
    mock_cur.fetchall.return_value = [
        {'id': 1, 'name': 'Alice', 'email': 'alice@example.com', 'department': 'Engineering'},
        {'id': 2, 'name': 'Bob', 'email': 'bob@example.com', 'department': 'HR'}
    ]
    
    response = client.get("/api/users")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 2
    assert len(data["users"]) == 2
    assert data["users"][0]["name"] == "Alice"

@patch('app.get_db')
def test_create_user(mock_get_db):
    mock_conn = MagicMock()
    mock_cur = MagicMock()
    mock_get_db.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cur
    
    mock_cur.fetchone.return_value = {'id': 3, 'name': 'Charlie', 'email': 'charlie@example.com', 'department': 'General'}
    
    payload = {"name": "Charlie", "email": "charlie@example.com"}
    response = client.post("/api/users", json=payload)
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Charlie"
    assert data["id"] == 3

@patch('app.get_db')
def test_get_user_not_found(mock_get_db):
    mock_conn = MagicMock()
    mock_cur = MagicMock()
    mock_get_db.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cur
    
    mock_cur.fetchone.return_value = None
    
    response = client.get("/api/users/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"

@patch('app.get_db')
def test_delete_user(mock_get_db):
    mock_conn = MagicMock()
    mock_cur = MagicMock()
    mock_get_db.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cur
    
    mock_cur.fetchone.return_value = {'id': 1}
    
    response = client.delete("/api/users/1")
    assert response.status_code == 200
    assert "deleted" in response.json()["message"]
