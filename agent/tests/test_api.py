from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_and_list_user():
    resp = client.post('/users', json={'name':'Test User', 'email':'test@example.com', 'hobbies':['музыка']})
    assert resp.status_code == 200
    data = resp.json()
    assert 'id' in data

    resp2 = client.get('/users')
    assert resp2.status_code == 200
    users = resp2.json()
    assert any(u['email']=='test@example.com' for u in users)
