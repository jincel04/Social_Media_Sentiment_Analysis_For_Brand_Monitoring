from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
def test_health():
    response = client.get('/api/health')
    assert response.status_code == 200
    assert response.json()['status'] == 'ok'
def test_dataset_info(): assert client.get('/api/dataset/info').status_code == 200
def test_empty_prediction_is_rejected(): assert client.post('/api/predict', json={'text':''}).status_code == 400
