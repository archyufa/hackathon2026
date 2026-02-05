from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, ConfigDict
from typing import List, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
import os
import socket

app = FastAPI(
    title="Application API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url=None
)

DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'port': int(os.environ.get('DB_PORT', 5432)),
    'database': os.environ.get('DB_NAME', 'appdb'),
    'user': os.environ.get('DB_USER', 'appuser'),
    'password': os.environ.get('DB_PASSWORD', '')
}

# Pydantic Models
class UserBase(BaseModel):
    name: str
    email: str
    department: str = "General"

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class UserListResponse(BaseModel):
    count: int
    users: List[User]

class HealthResponse(BaseModel):
    status: str
    database: str
    hostname: str
    db_host: str

class Endpoint(BaseModel):
    method: str
    path: str
    description: str

class RootResponse(BaseModel):
    message: str
    version: str
    hostname: str
    endpoints: List[Endpoint]

class DeleteResponse(BaseModel):
    message: str

def get_db():
    return psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)

@app.get("/health", response_model=HealthResponse)
def health():
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute('SELECT 1')
        cur.close()
        conn.close()
        return {
            'status': 'healthy',
            'database': 'connected',
            'hostname': socket.gethostname(),
            'db_host': DB_CONFIG['host']
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                'status': 'unhealthy',
                'error': str(e),
                'hostname': socket.gethostname()
            }
        )

@app.get("/", response_model=RootResponse)
def index():
    return {
        'message': 'Application API',
        'version': '1.0.0',
        'hostname': socket.gethostname(),
        'endpoints': [
            {'method': 'GET', 'path': '/health', 'description': 'Health check'},
            {'method': 'GET', 'path': '/api/users', 'description': 'List all users'},
            {'method': 'GET', 'path': '/api/users/{id}', 'description': 'Get user by ID'},
            {'method': 'POST', 'path': '/api/users', 'description': 'Create new user'},
            {'method': 'DELETE', 'path': '/api/users/{id}', 'description': 'Delete user'}
        ]
    }

@app.get("/api/users", response_model=UserListResponse)
def get_users():
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute('SELECT * FROM users ORDER BY id')
        users = cur.fetchall()
        cur.close()
        conn.close()
        return {'count': len(users), 'users': list(users)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/users/{user_id}", response_model=User)
def get_user(user_id: int):
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute('SELECT * FROM users WHERE id = %s', (user_id,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        if user:
            return user
        raise HTTPException(status_code=404, detail="User not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/users", response_model=User, status_code=201)
def create_user(user: UserCreate):
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            'INSERT INTO users (name, email, department) VALUES (%s, %s, %s) RETURNING *',
            (user.name, user.email, user.department)
        )
        new_user = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        return new_user
    except psycopg2.IntegrityError:
        raise HTTPException(status_code=409, detail="Email already exists")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/users/{user_id}", response_model=DeleteResponse)
def delete_user(user_id: int):
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute('DELETE FROM users WHERE id = %s RETURNING id', (user_id,))
        deleted = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        if deleted:
            return {'message': f'User {user_id} deleted'}
        raise HTTPException(status_code=404, detail="User not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=5000)