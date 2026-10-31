
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_valid_english_intent():
    response = client.post(
        "/intents/parse",
        json={
            "text": "Connect host1 to host2 with 100 Mbps bandwidth"
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["policy"]["allowed"] is True
    assert data["controller"]["success"] is True


def test_policy_rejects_same_host():
    response = client.post(
        "/intents/parse",
        json={
            "text": "Connect host1 to host1 with 100 Mbps bandwidth"
        },
    )

    assert response.status_code == 403


def test_missing_hosts():
    response = client.post(
        "/intents/parse",
        json={"text": "Connect the network"},
    )

    assert response.status_code == 400
