import pytest
from intelliopt.policy import recommend
from intelliopt.simulator import generate, FEATURES
from intelliopt.api import app
from fastapi.testclient import TestClient


def test_simulator_columns_and_order():
    data = generate(cells=3, steps=20)
    assert len(data) == 60
    assert all(f in data.columns for f in FEATURES)
    assert data.step.nunique() == 20

@pytest.mark.parametrize('prob,prb,action', [
    (0.90, 92, 'REVIEW_LOAD_BALANCING'),
    (0.60, 65, 'MONITOR_CELL'),
    (0.10, 20, 'NO_ACTION')
])
def test_policy(prob, prb, action):
    assert recommend(prob, prb)['action'] == action

def test_invalid_policy():
    with pytest.raises(ValueError):
        recommend(1.5, 40)

def test_health():
    response = TestClient(app).get('/health')
    assert response.status_code == 200
    assert response.json()['e2_connected'] is False


def test_invalid_telemetry():
    data = {'cell_id': 'CELL_001', 'active_users': 20, 'prb_utilization': 180,
            'rsrp_dbm': -90, 'latency_ms': 20, 'throughput_mbps': 40}
    assert TestClient(app).post('/predict', json=data).status_code == 422
